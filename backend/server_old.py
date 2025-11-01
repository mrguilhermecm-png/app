from fastapi import FastAPI, APIRouter, HTTPException, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field, ConfigDict
from typing import List, Optional
import uuid
from datetime import datetime, timezone, date, timedelta
import bcrypt
import jwt
from enum import Enum

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# JWT Secret
JWT_SECRET = os.environ.get('JWT_SECRET', 'your-secret-key-change-in-production')
JWT_ALGORITHM = 'HS256'

# Create the main app without a prefix
app = FastAPI()

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")

security = HTTPBearer()

# Enums
class UserRole(str, Enum):
    ADMIN = "admin"
    USER = "user"

class ToolStatus(str, Enum):
    IN_USE = "em_uso"
    MAINTENANCE = "manutencao"
    AVAILABLE = "disponivel"

class ExpenseCategory(str, Enum):
    SUPPLIES = "suprimentos"
    EQUIPMENT = "equipamentos"
    UTILITIES = "utilidades"
    MAINTENANCE = "manutencao"
    LABOR = "mao_de_obra"
    OTHER = "outros"

# Models
class User(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    username: str
    role: UserRole
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class UserCreate(BaseModel):
    username: str
    password: str
    role: UserRole = UserRole.USER

class UserLogin(BaseModel):
    username: str
    password: str

class Token(BaseModel):
    token: str
    user: User

class OperationalExpense(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    date: str  # ISO format date string
    description: str
    category: ExpenseCategory
    amount: float
    responsible_person: str
    created_by: str
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class OperationalExpenseCreate(BaseModel):
    date: str
    description: str
    category: ExpenseCategory
    amount: float
    responsible_person: str

class OperationalExpenseUpdate(BaseModel):
    date: Optional[str] = None
    description: Optional[str] = None
    category: Optional[ExpenseCategory] = None
    amount: Optional[float] = None
    responsible_person: Optional[str] = None

class Tool(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    serial_number: str
    responsible_person: str
    status: ToolStatus
    acquisition_date: str  # ISO format date string
    created_by: str
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class ToolCreate(BaseModel):
    name: str
    serial_number: str
    responsible_person: str
    status: ToolStatus
    acquisition_date: str

class ToolUpdate(BaseModel):
    name: Optional[str] = None
    serial_number: Optional[str] = None
    responsible_person: Optional[str] = None
    status: Optional[ToolStatus] = None
    acquisition_date: Optional[str] = None

class AdditionalExpense(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    date: str  # ISO format date string
    reason: str
    amount: float
    created_by: str
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class AdditionalExpenseCreate(BaseModel):
    date: str
    reason: str
    amount: float

class AdditionalExpenseUpdate(BaseModel):
    date: Optional[str] = None
    reason: Optional[str] = None
    amount: Optional[float] = None

class Settings(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = "settings"
    weekly_expense_limit: float = 10000.0
    monthly_additional_expense_limit: float = 5000.0

class SettingsUpdate(BaseModel):
    weekly_expense_limit: Optional[float] = None
    monthly_additional_expense_limit: Optional[float] = None

class Notification(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    message: str
    type: str  # 'warning', 'error', 'info'
    read: bool = False
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

# Helper functions
def prepare_for_mongo(data):
    """Convert datetime objects to ISO strings for MongoDB storage"""
    if isinstance(data, dict):
        result = {}
        for key, value in data.items():
            if isinstance(value, datetime):
                result[key] = value.isoformat()
            else:
                result[key] = value
        return result
    return data

def parse_from_mongo(item):
    """Convert ISO strings back to datetime objects"""
    if isinstance(item, dict):
        for key, value in item.items():
            if key in ['created_at'] and isinstance(value, str):
                item[key] = datetime.fromisoformat(value)
    return item

def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

def verify_password(password: str, hashed: str) -> bool:
    return bcrypt.checkpw(password.encode('utf-8'), hashed.encode('utf-8'))

def create_token(user_id: str, username: str, role: str) -> str:
    payload = {
        'user_id': user_id,
        'username': username,
        'role': role,
        'exp': datetime.now(timezone.utc) + timedelta(days=7)
    }
    return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)

def verify_token(token: str) -> dict:
    try:
        payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
        return payload
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token expirado")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Token inválido")

async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    token = credentials.credentials
    payload = verify_token(token)
    user = await db.users.find_one({"id": payload['user_id']}, {"_id": 0})
    if not user:
        raise HTTPException(status_code=401, detail="Usuário não encontrado")
    return parse_from_mongo(user)

async def get_admin_user(current_user: dict = Depends(get_current_user)):
    if current_user['role'] != UserRole.ADMIN:
        raise HTTPException(status_code=403, detail="Acesso restrito a administradores")
    return current_user

# Authentication Routes
@api_router.post("/auth/register", response_model=Token)
async def register(user_data: UserCreate):
    # Check if user exists
    existing = await db.users.find_one({"username": user_data.username})
    if existing:
        raise HTTPException(status_code=400, detail="Nome de usuário já existe")
    
    # Create user
    user = User(
        username=user_data.username,
        role=user_data.role
    )
    
    user_doc = prepare_for_mongo(user.model_dump())
    user_doc['password'] = hash_password(user_data.password)
    
    await db.users.insert_one(user_doc)
    
    token = create_token(user.id, user.username, user.role)
    return Token(token=token, user=user)

@api_router.post("/auth/login", response_model=Token)
async def login(credentials: UserLogin):
    user = await db.users.find_one({"username": credentials.username}, {"_id": 0})
    if not user or not verify_password(credentials.password, user['password']):
        raise HTTPException(status_code=401, detail="Credenciais inválidas")
    
    user_obj = User(**parse_from_mongo(user))
    token = create_token(user_obj.id, user_obj.username, user_obj.role)
    return Token(token=token, user=user_obj)

@api_router.get("/auth/me", response_model=User)
async def get_me(current_user: dict = Depends(get_current_user)):
    return User(**current_user)

# Operational Expenses Routes
@api_router.post("/expenses/operational", response_model=OperationalExpense)
async def create_operational_expense(
    expense_data: OperationalExpenseCreate,
    current_user: dict = Depends(get_current_user)
):
    expense = OperationalExpense(
        **expense_data.model_dump(),
        created_by=current_user['username']
    )
    
    doc = prepare_for_mongo(expense.model_dump())
    await db.operational_expenses.insert_one(doc)
    
    # Check weekly limit
    await check_weekly_expense_limit()
    
    return expense

@api_router.get("/expenses/operational", response_model=List[OperationalExpense])
async def get_operational_expenses(
    week: Optional[str] = None,
    category: Optional[ExpenseCategory] = None,
    current_user: dict = Depends(get_current_user)
):
    query = {}
    
    if week:
        # Week format: YYYY-Www (e.g., 2025-W01)
        query['date'] = {'$regex': f'^{week}'}
    
    if category:
        query['category'] = category
    
    expenses = await db.operational_expenses.find(query, {"_id": 0}).to_list(1000)
    return [OperationalExpense(**parse_from_mongo(exp)) for exp in expenses]

@api_router.put("/expenses/operational/{expense_id}", response_model=OperationalExpense)
async def update_operational_expense(
    expense_id: str,
    expense_data: OperationalExpenseUpdate,
    current_user: dict = Depends(get_current_user)
):
    expense = await db.operational_expenses.find_one({"id": expense_id}, {"_id": 0})
    if not expense:
        raise HTTPException(status_code=404, detail="Despesa não encontrada")
    
    # Users can only edit their own, admins can edit all
    if current_user['role'] != UserRole.ADMIN and expense['created_by'] != current_user['username']:
        raise HTTPException(status_code=403, detail="Sem autorização para editar esta despesa")
    
    update_data = {k: v for k, v in expense_data.model_dump().items() if v is not None}
    if update_data:
        await db.operational_expenses.update_one({"id": expense_id}, {"$set": update_data})
    
    updated = await db.operational_expenses.find_one({"id": expense_id}, {"_id": 0})
    return OperationalExpense(**parse_from_mongo(updated))

@api_router.delete("/expenses/operational/{expense_id}")
async def delete_operational_expense(
    expense_id: str,
    current_user: dict = Depends(get_current_user)
):
    expense = await db.operational_expenses.find_one({"id": expense_id}, {"_id": 0})
    if not expense:
        raise HTTPException(status_code=404, detail="Despesa não encontrada")
    
    # Users can only delete their own, admins can delete all
    if current_user['role'] != UserRole.ADMIN and expense['created_by'] != current_user['username']:
        raise HTTPException(status_code=403, detail="Sem autorização para excluir esta despesa")
    
    await db.operational_expenses.delete_one({"id": expense_id})
    return {"message": "Despesa excluída com sucesso"}

# Tools Routes
@api_router.post("/tools", response_model=Tool)
async def create_tool(
    tool_data: ToolCreate,
    current_user: dict = Depends(get_admin_user)
):
    tool = Tool(**tool_data.model_dump(), created_by=current_user['username'])
    doc = prepare_for_mongo(tool.model_dump())
    await db.tools.insert_one(doc)
    return tool

@api_router.get("/tools", response_model=List[Tool])
async def get_tools(
    status: Optional[ToolStatus] = None,
    search: Optional[str] = None,
    current_user: dict = Depends(get_current_user)
):
    query = {}
    
    if status:
        query['status'] = status
    
    if search:
        query['$or'] = [
            {'name': {'$regex': search, '$options': 'i'}},
            {'serial_number': {'$regex': search, '$options': 'i'}}
        ]
    
    tools = await db.tools.find(query, {"_id": 0}).to_list(1000)
    return [Tool(**parse_from_mongo(tool)) for tool in tools]

@api_router.put("/tools/{tool_id}", response_model=Tool)
async def update_tool(
    tool_id: str,
    tool_data: ToolUpdate,
    current_user: dict = Depends(get_admin_user)
):
    tool = await db.tools.find_one({"id": tool_id}, {"_id": 0})
    if not tool:
        raise HTTPException(status_code=404, detail="Ferramenta não encontrada")
    
    update_data = {k: v for k, v in tool_data.model_dump().items() if v is not None}
    if update_data:
        await db.tools.update_one({"id": tool_id}, {"$set": update_data})
    
    updated = await db.tools.find_one({"id": tool_id}, {"_id": 0})
    return Tool(**parse_from_mongo(updated))

@api_router.delete("/tools/{tool_id}")
async def delete_tool(
    tool_id: str,
    current_user: dict = Depends(get_admin_user)
):
    result = await db.tools.delete_one({"id": tool_id})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Ferramenta não encontrada")
    return {"message": "Ferramenta excluída com sucesso"}

# Additional Expenses Routes
@api_router.post("/expenses/additional", response_model=AdditionalExpense)
async def create_additional_expense(
    expense_data: AdditionalExpenseCreate,
    current_user: dict = Depends(get_current_user)
):
    expense = AdditionalExpense(**expense_data.model_dump(), created_by=current_user['username'])
    doc = prepare_for_mongo(expense.model_dump())
    await db.additional_expenses.insert_one(doc)
    
    # Check monthly limit
    await check_monthly_additional_expense_limit()
    
    return expense

@api_router.get("/expenses/additional", response_model=List[AdditionalExpense])
async def get_additional_expenses(
    month: Optional[str] = None,
    current_user: dict = Depends(get_current_user)
):
    query = {}
    
    if month:
        # Month format: YYYY-MM
        query['date'] = {'$regex': f'^{month}'}
    
    expenses = await db.additional_expenses.find(query, {"_id": 0}).to_list(1000)
    return [AdditionalExpense(**parse_from_mongo(exp)) for exp in expenses]

@api_router.put("/expenses/additional/{expense_id}", response_model=AdditionalExpense)
async def update_additional_expense(
    expense_id: str,
    expense_data: AdditionalExpenseUpdate,
    current_user: dict = Depends(get_current_user)
):
    expense = await db.additional_expenses.find_one({"id": expense_id}, {"_id": 0})
    if not expense:
        raise HTTPException(status_code=404, detail="Despesa não encontrada")
    
    if current_user['role'] != UserRole.ADMIN and expense['created_by'] != current_user['username']:
        raise HTTPException(status_code=403, detail="Sem autorização para editar esta despesa")
    
    update_data = {k: v for k, v in expense_data.model_dump().items() if v is not None}
    if update_data:
        await db.additional_expenses.update_one({"id": expense_id}, {"$set": update_data})
    
    updated = await db.additional_expenses.find_one({"id": expense_id}, {"_id": 0})
    return AdditionalExpense(**parse_from_mongo(updated))

@api_router.delete("/expenses/additional/{expense_id}")
async def delete_additional_expense(
    expense_id: str,
    current_user: dict = Depends(get_current_user)
):
    expense = await db.additional_expenses.find_one({"id": expense_id}, {"_id": 0})
    if not expense:
        raise HTTPException(status_code=404, detail="Despesa não encontrada")
    
    if current_user['role'] != UserRole.ADMIN and expense['created_by'] != current_user['username']:
        raise HTTPException(status_code=403, detail="Sem autorização para excluir esta despesa")
    
    await db.additional_expenses.delete_one({"id": expense_id})
    return {"message": "Despesa excluída com sucesso"}

# Settings Routes
@api_router.get("/settings", response_model=Settings)
async def get_settings(current_user: dict = Depends(get_current_user)):
    settings = await db.settings.find_one({"id": "settings"}, {"_id": 0})
    if not settings:
        # Create default settings
        default_settings = Settings()
        await db.settings.insert_one(default_settings.model_dump())
        return default_settings
    return Settings(**settings)

@api_router.put("/settings", response_model=Settings)
async def update_settings(
    settings_data: SettingsUpdate,
    current_user: dict = Depends(get_admin_user)
):
    update_data = {k: v for k, v in settings_data.model_dump().items() if v is not None}
    if update_data:
        await db.settings.update_one(
            {"id": "settings"},
            {"$set": update_data},
            upsert=True
        )
    
    settings = await db.settings.find_one({"id": "settings"}, {"_id": 0})
    return Settings(**settings)

# Notifications Routes
@api_router.get("/notifications", response_model=List[Notification])
async def get_notifications(
    unread_only: bool = False,
    current_user: dict = Depends(get_current_user)
):
    query = {}
    if unread_only:
        query['read'] = False
    
    notifications = await db.notifications.find(query, {"_id": 0}).sort('created_at', -1).to_list(100)
    return [Notification(**parse_from_mongo(notif)) for notif in notifications]

@api_router.put("/notifications/{notification_id}/read")
async def mark_notification_read(
    notification_id: str,
    current_user: dict = Depends(get_current_user)
):
    await db.notifications.update_one({"id": notification_id}, {"$set": {"read": True}})
    return {"message": "Notificação marcada como lida"}

@api_router.delete("/notifications/{notification_id}")
async def delete_notification(
    notification_id: str,
    current_user: dict = Depends(get_current_user)
):
    await db.notifications.delete_one({"id": notification_id})
    return {"message": "Notificação excluída"}

# Dashboard Stats
@api_router.get("/dashboard/stats")
async def get_dashboard_stats(current_user: dict = Depends(get_current_user)):
    # Get current date info
    today = datetime.now(timezone.utc).date()
    week_ago = today - timedelta(days=7)
    month_start = today.replace(day=1)
    
    # Operational expenses this week
    weekly_expenses = await db.operational_expenses.find({}, {"_id": 0}).to_list(1000)
    weekly_total = sum(
        exp['amount'] for exp in weekly_expenses
        if datetime.fromisoformat(exp['date']).date() >= week_ago
    )
    
    # Additional expenses this month
    additional_expenses = await db.additional_expenses.find({}, {"_id": 0}).to_list(1000)
    monthly_additional_total = sum(
        exp['amount'] for exp in additional_expenses
        if datetime.fromisoformat(exp['date']).date() >= month_start
    )
    
    # Tools stats
    all_tools = await db.tools.find({}, {"_id": 0}).to_list(1000)
    tools_in_use = sum(1 for tool in all_tools if tool['status'] == 'em_uso')
    tools_maintenance = sum(1 for tool in all_tools if tool['status'] == 'manutencao')
    tools_available = sum(1 for tool in all_tools if tool['status'] == 'disponivel')
    
    # Weekly expense by category
    category_totals = {}
    for exp in weekly_expenses:
        if datetime.fromisoformat(exp['date']).date() >= week_ago:
            cat = exp['category']
            category_totals[cat] = category_totals.get(cat, 0) + exp['amount']
    
    # Get settings for limits
    settings = await db.settings.find_one({"id": "settings"}, {"_id": 0})
    if not settings:
        settings = Settings().model_dump()
    
    return {
        "weekly_operational_total": weekly_total,
        "weekly_operational_average": weekly_total / 7 if weekly_total > 0 else 0,
        "monthly_additional_total": monthly_additional_total,
        "tools_in_use": tools_in_use,
        "tools_maintenance": tools_maintenance,
        "tools_available": tools_available,
        "total_tools": len(all_tools),
        "category_breakdown": category_totals,
        "weekly_expense_limit": settings['weekly_expense_limit'],
        "monthly_additional_expense_limit": settings['monthly_additional_expense_limit'],
        "weekly_limit_exceeded": weekly_total > settings['weekly_expense_limit'],
        "monthly_limit_exceeded": monthly_additional_total > settings['monthly_additional_expense_limit']
    }

# Helper functions for notifications
async def check_weekly_expense_limit():
    today = datetime.now(timezone.utc).date()
    week_ago = today - timedelta(days=7)
    
    expenses = await db.operational_expenses.find({}, {"_id": 0}).to_list(1000)
    weekly_total = sum(
        exp['amount'] for exp in expenses
        if datetime.fromisoformat(exp['date']).date() >= week_ago
    )
    
    settings = await db.settings.find_one({"id": "settings"}, {"_id": 0})
    if not settings:
        settings = Settings().model_dump()
    
    if weekly_total > settings['weekly_expense_limit']:
        # Create notification
        notification = Notification(
            message=f"Despesas operacionais semanais (R$ {weekly_total:.2f}) excederam o limite (R$ {settings['weekly_expense_limit']:.2f})",
            type="warning"
        )
        doc = prepare_for_mongo(notification.model_dump())
        await db.notifications.insert_one(doc)

async def check_monthly_additional_expense_limit():
    today = datetime.now(timezone.utc).date()
    month_start = today.replace(day=1)
    
    expenses = await db.additional_expenses.find({}, {"_id": 0}).to_list(1000)
    monthly_total = sum(
        exp['amount'] for exp in expenses
        if datetime.fromisoformat(exp['date']).date() >= month_start
    )
    
    settings = await db.settings.find_one({"id": "settings"}, {"_id": 0})
    if not settings:
        settings = Settings().model_dump()
    
    if monthly_total > settings['monthly_additional_expense_limit']:
        # Create notification
        notification = Notification(
            message=f"Despesas adicionais mensais (R$ {monthly_total:.2f}) excederam o limite (R$ {settings['monthly_additional_expense_limit']:.2f})",
            type="warning"
        )
        doc = prepare_for_mongo(notification.model_dump())
        await db.notifications.insert_one(doc)

# Include the router in the main app
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()
