from fastapi import FastAPI, APIRouter, HTTPException, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.staticfiles import StaticFiles
from starlette.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field, ConfigDict
from typing import List, Optional
import uuid
from datetime import datetime, timezone, timedelta
import bcrypt
import jwt

# Import database and models
from database import engine, get_db, Base
from models import (
    UserDB, OperationalExpenseDB, ToolDB, AdditionalExpenseDB,
    SettingsDB, NotificationDB, UserRole, ToolStatus, ExpenseCategory
)

# Create tables
Base.metadata.create_all(bind=engine)

# JWT Secret
JWT_SECRET = os.environ.get('JWT_SECRET', 'budget-master-secret-key-2024')
JWT_ALGORITHM = 'HS256'

# Create the main app
app = FastAPI(title="Budget Master API", version="1.0.0")

# Create API router with /api prefix
api_router = APIRouter(prefix="/api")

security = HTTPBearer()

# Pydantic Models for API
class User(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    username: str
    role: UserRole
    created_at: datetime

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
    model_config = ConfigDict(from_attributes=True)
    id: str
    date: str
    description: str
    category: ExpenseCategory
    amount: float
    responsible_person: str
    created_by: str
    created_at: datetime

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
    model_config = ConfigDict(from_attributes=True)
    id: str
    name: str
    serial_number: str
    responsible_person: str
    status: ToolStatus
    acquisition_date: str
    created_by: str
    created_at: datetime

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
    model_config = ConfigDict(from_attributes=True)
    id: str
    date: str
    reason: str
    amount: float
    created_by: str
    created_at: datetime

class AdditionalExpenseCreate(BaseModel):
    date: str
    reason: str
    amount: float

class AdditionalExpenseUpdate(BaseModel):
    date: Optional[str] = None
    reason: Optional[str] = None
    amount: Optional[float] = None

class Settings(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str = "settings"
    weekly_expense_limit: float = 10000.0
    monthly_additional_expense_limit: float = 5000.0

class SettingsUpdate(BaseModel):
    weekly_expense_limit: Optional[float] = None
    monthly_additional_expense_limit: Optional[float] = None

class Notification(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    message: str
    type: str
    read: bool = False
    created_at: datetime

# Helper functions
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

def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    token = credentials.credentials
    payload = verify_token(token)
    user = db.query(UserDB).filter(UserDB.id == payload['user_id']).first()
    if not user:
        raise HTTPException(status_code=401, detail="Usuário não encontrado")
    return user

def get_admin_user(current_user: UserDB = Depends(get_current_user)):
    if current_user.role != UserRole.ADMIN:
        raise HTTPException(status_code=403, detail="Acesso restrito a administradores")
    return current_user

# Authentication Routes
@api_router.post("/auth/register", response_model=Token)
def register(user_data: UserCreate, db: Session = Depends(get_db)):
    existing = db.query(UserDB).filter(UserDB.username == user_data.username).first()
    if existing:
        raise HTTPException(status_code=400, detail="Nome de usuário já existe")
    
    user = UserDB(
        id=str(uuid.uuid4()),
        username=user_data.username,
        password=hash_password(user_data.password),
        role=user_data.role,
        created_at=datetime.now(timezone.utc)
    )
    
    db.add(user)
    db.commit()
    db.refresh(user)
    
    token = create_token(user.id, user.username, user.role.value)
    return Token(token=token, user=User.model_validate(user))

@api_router.post("/auth/login", response_model=Token)
def login(credentials: UserLogin, db: Session = Depends(get_db)):
    user = db.query(UserDB).filter(UserDB.username == credentials.username).first()
    if not user or not verify_password(credentials.password, user.password):
        raise HTTPException(status_code=401, detail="Credenciais inválidas")
    
    token = create_token(user.id, user.username, user.role.value)
    return Token(token=token, user=User.model_validate(user))

@api_router.get("/auth/me", response_model=User)
def get_me(current_user: UserDB = Depends(get_current_user)):
    return User.model_validate(current_user)

# Operational Expenses Routes
@api_router.post("/expenses/operational", response_model=OperationalExpense)
def create_operational_expense(
    expense_data: OperationalExpenseCreate,
    current_user: UserDB = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    expense = OperationalExpenseDB(
        id=str(uuid.uuid4()),
        date=expense_data.date,
        description=expense_data.description,
        category=expense_data.category,
        amount=expense_data.amount,
        responsible_person=expense_data.responsible_person,
        created_by=current_user.username,
        created_at=datetime.now(timezone.utc)
    )
    
    db.add(expense)
    db.commit()
    db.refresh(expense)
    
    check_weekly_expense_limit(db)
    
    return OperationalExpense.model_validate(expense)

@api_router.get("/expenses/operational", response_model=List[OperationalExpense])
def get_operational_expenses(
    week: Optional[str] = None,
    category: Optional[ExpenseCategory] = None,
    current_user: UserDB = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    query = db.query(OperationalExpenseDB)
    
    if week:
        query = query.filter(OperationalExpenseDB.date.like(f'{week}%'))
    
    if category:
        query = query.filter(OperationalExpenseDB.category == category)
    
    expenses = query.all()
    return [OperationalExpense.model_validate(exp) for exp in expenses]

@api_router.put("/expenses/operational/{expense_id}", response_model=OperationalExpense)
def update_operational_expense(
    expense_id: str,
    expense_data: OperationalExpenseUpdate,
    current_user: UserDB = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    expense = db.query(OperationalExpenseDB).filter(OperationalExpenseDB.id == expense_id).first()
    if not expense:
        raise HTTPException(status_code=404, detail="Despesa não encontrada")
    
    if current_user.role != UserRole.ADMIN and expense.created_by != current_user.username:
        raise HTTPException(status_code=403, detail="Sem autorização para editar esta despesa")
    
    for field, value in expense_data.model_dump(exclude_unset=True).items():
        setattr(expense, field, value)
    
    db.commit()
    db.refresh(expense)
    
    return OperationalExpense.model_validate(expense)

@api_router.delete("/expenses/operational/{expense_id}")
def delete_operational_expense(
    expense_id: str,
    current_user: UserDB = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    expense = db.query(OperationalExpenseDB).filter(OperationalExpenseDB.id == expense_id).first()
    if not expense:
        raise HTTPException(status_code=404, detail="Despesa não encontrada")
    
    if current_user.role != UserRole.ADMIN and expense.created_by != current_user.username:
        raise HTTPException(status_code=403, detail="Sem autorização para excluir esta despesa")
    
    db.delete(expense)
    db.commit()
    return {"message": "Despesa excluída com sucesso"}

# Tools Routes
@api_router.post("/tools", response_model=Tool)
def create_tool(
    tool_data: ToolCreate,
    current_user: UserDB = Depends(get_admin_user),
    db: Session = Depends(get_db)
):
    tool = ToolDB(
        id=str(uuid.uuid4()),
        name=tool_data.name,
        serial_number=tool_data.serial_number,
        responsible_person=tool_data.responsible_person,
        status=tool_data.status,
        acquisition_date=tool_data.acquisition_date,
        created_by=current_user.username,
        created_at=datetime.now(timezone.utc)
    )
    
    db.add(tool)
    db.commit()
    db.refresh(tool)
    
    return Tool.model_validate(tool)

@api_router.get("/tools", response_model=List[Tool])
def get_tools(
    status: Optional[ToolStatus] = None,
    search: Optional[str] = None,
    current_user: UserDB = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    query = db.query(ToolDB)
    
    if status:
        query = query.filter(ToolDB.status == status)
    
    if search:
        search_pattern = f'%{search}%'
        query = query.filter(
            (ToolDB.name.like(search_pattern)) | 
            (ToolDB.serial_number.like(search_pattern))
        )
    
    tools = query.all()
    return [Tool.model_validate(tool) for tool in tools]

@api_router.put("/tools/{tool_id}", response_model=Tool)
def update_tool(
    tool_id: str,
    tool_data: ToolUpdate,
    current_user: UserDB = Depends(get_admin_user),
    db: Session = Depends(get_db)
):
    tool = db.query(ToolDB).filter(ToolDB.id == tool_id).first()
    if not tool:
        raise HTTPException(status_code=404, detail="Ferramenta não encontrada")
    
    for field, value in tool_data.model_dump(exclude_unset=True).items():
        setattr(tool, field, value)
    
    db.commit()
    db.refresh(tool)
    
    return Tool.model_validate(tool)

@api_router.delete("/tools/{tool_id}")
def delete_tool(
    tool_id: str,
    current_user: UserDB = Depends(get_admin_user),
    db: Session = Depends(get_db)
):
    tool = db.query(ToolDB).filter(ToolDB.id == tool_id).first()
    if not tool:
        raise HTTPException(status_code=404, detail="Ferramenta não encontrada")
    
    db.delete(tool)
    db.commit()
    return {"message": "Ferramenta excluída com sucesso"}

# Additional Expenses Routes
@api_router.post("/expenses/additional", response_model=AdditionalExpense)
def create_additional_expense(
    expense_data: AdditionalExpenseCreate,
    current_user: UserDB = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    expense = AdditionalExpenseDB(
        id=str(uuid.uuid4()),
        date=expense_data.date,
        reason=expense_data.reason,
        amount=expense_data.amount,
        created_by=current_user.username,
        created_at=datetime.now(timezone.utc)
    )
    
    db.add(expense)
    db.commit()
    db.refresh(expense)
    
    check_monthly_additional_expense_limit(db)
    
    return AdditionalExpense.model_validate(expense)

@api_router.get("/expenses/additional", response_model=List[AdditionalExpense])
def get_additional_expenses(
    month: Optional[str] = None,
    current_user: UserDB = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    query = db.query(AdditionalExpenseDB)
    
    if month:
        query = query.filter(AdditionalExpenseDB.date.like(f'{month}%'))
    
    expenses = query.all()
    return [AdditionalExpense.model_validate(exp) for exp in expenses]

@api_router.put("/expenses/additional/{expense_id}", response_model=AdditionalExpense)
def update_additional_expense(
    expense_id: str,
    expense_data: AdditionalExpenseUpdate,
    current_user: UserDB = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    expense = db.query(AdditionalExpenseDB).filter(AdditionalExpenseDB.id == expense_id).first()
    if not expense:
        raise HTTPException(status_code=404, detail="Despesa não encontrada")
    
    if current_user.role != UserRole.ADMIN and expense.created_by != current_user.username:
        raise HTTPException(status_code=403, detail="Sem autorização para editar esta despesa")
    
    for field, value in expense_data.model_dump(exclude_unset=True).items():
        setattr(expense, field, value)
    
    db.commit()
    db.refresh(expense)
    
    return AdditionalExpense.model_validate(expense)

@api_router.delete("/expenses/additional/{expense_id}")
def delete_additional_expense(
    expense_id: str,
    current_user: UserDB = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    expense = db.query(AdditionalExpenseDB).filter(AdditionalExpenseDB.id == expense_id).first()
    if not expense:
        raise HTTPException(status_code=404, detail="Despesa não encontrada")
    
    if current_user.role != UserRole.ADMIN and expense.created_by != current_user.username:
        raise HTTPException(status_code=403, detail="Sem autorização para excluir esta despesa")
    
    db.delete(expense)
    db.commit()
    return {"message": "Despesa excluída com sucesso"}

# Settings Routes
@api_router.get("/settings", response_model=Settings)
def get_settings(
    current_user: UserDB = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    settings = db.query(SettingsDB).filter(SettingsDB.id == "settings").first()
    if not settings:
        settings = SettingsDB(
            id="settings",
            weekly_expense_limit=10000.0,
            monthly_additional_expense_limit=5000.0
        )
        db.add(settings)
        db.commit()
        db.refresh(settings)
    
    return Settings.model_validate(settings)

@api_router.put("/settings", response_model=Settings)
def update_settings(
    settings_data: SettingsUpdate,
    current_user: UserDB = Depends(get_admin_user),
    db: Session = Depends(get_db)
):
    settings = db.query(SettingsDB).filter(SettingsDB.id == "settings").first()
    if not settings:
        settings = SettingsDB(id="settings")
        db.add(settings)
    
    for field, value in settings_data.model_dump(exclude_unset=True).items():
        setattr(settings, field, value)
    
    db.commit()
    db.refresh(settings)
    
    return Settings.model_validate(settings)

# Notifications Routes
@api_router.get("/notifications", response_model=List[Notification])
def get_notifications(
    unread_only: bool = False,
    current_user: UserDB = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    query = db.query(NotificationDB)
    if unread_only:
        query = query.filter(NotificationDB.read == False)
    
    notifications = query.order_by(NotificationDB.created_at.desc()).limit(100).all()
    return [Notification.model_validate(notif) for notif in notifications]

@api_router.put("/notifications/{notification_id}/read")
def mark_notification_read(
    notification_id: str,
    current_user: UserDB = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    notification = db.query(NotificationDB).filter(NotificationDB.id == notification_id).first()
    if notification:
        notification.read = True
        db.commit()
    return {"message": "Notificação marcada como lida"}

@api_router.delete("/notifications/{notification_id}")
def delete_notification(
    notification_id: str,
    current_user: UserDB = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    notification = db.query(NotificationDB).filter(NotificationDB.id == notification_id).first()
    if notification:
        db.delete(notification)
        db.commit()
    return {"message": "Notificação excluída"}

# Dashboard Stats
@api_router.get("/dashboard/stats")
def get_dashboard_stats(
    current_user: UserDB = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    today = datetime.now(timezone.utc).date()
    week_ago = today - timedelta(days=7)
    month_start = today.replace(day=1)
    
    # Operational expenses this week
    weekly_expenses = db.query(OperationalExpenseDB).all()
    weekly_total = sum(
        exp.amount for exp in weekly_expenses
        if datetime.fromisoformat(exp.date).date() >= week_ago
    )
    
    # Additional expenses this month
    additional_expenses = db.query(AdditionalExpenseDB).all()
    monthly_additional_total = sum(
        exp.amount for exp in additional_expenses
        if datetime.fromisoformat(exp.date).date() >= month_start
    )
    
    # Tools stats
    all_tools = db.query(ToolDB).all()
    tools_in_use = sum(1 for tool in all_tools if tool.status == ToolStatus.IN_USE)
    tools_maintenance = sum(1 for tool in all_tools if tool.status == ToolStatus.MAINTENANCE)
    tools_available = sum(1 for tool in all_tools if tool.status == ToolStatus.AVAILABLE)
    
    # Weekly expense by category
    category_totals = {}
    for exp in weekly_expenses:
        if datetime.fromisoformat(exp.date).date() >= week_ago:
            cat = exp.category.value
            category_totals[cat] = category_totals.get(cat, 0) + exp.amount
    
    # Get settings for limits
    settings = db.query(SettingsDB).filter(SettingsDB.id == "settings").first()
    if not settings:
        settings = SettingsDB(id="settings")
    
    return {
        "weekly_operational_total": weekly_total,
        "weekly_operational_average": weekly_total / 7 if weekly_total > 0 else 0,
        "monthly_additional_total": monthly_additional_total,
        "tools_in_use": tools_in_use,
        "tools_maintenance": tools_maintenance,
        "tools_available": tools_available,
        "total_tools": len(all_tools),
        "category_breakdown": category_totals,
        "weekly_expense_limit": settings.weekly_expense_limit,
        "monthly_additional_expense_limit": settings.monthly_additional_expense_limit,
        "weekly_limit_exceeded": weekly_total > settings.weekly_expense_limit,
        "monthly_limit_exceeded": monthly_additional_total > settings.monthly_additional_expense_limit
    }

# Helper functions for notifications
def check_weekly_expense_limit(db: Session):
    today = datetime.now(timezone.utc).date()
    week_ago = today - timedelta(days=7)
    
    expenses = db.query(OperationalExpenseDB).all()
    weekly_total = sum(
        exp.amount for exp in expenses
        if datetime.fromisoformat(exp.date).date() >= week_ago
    )
    
    settings = db.query(SettingsDB).filter(SettingsDB.id == "settings").first()
    if not settings:
        settings = SettingsDB(id="settings")
    
    if weekly_total > settings.weekly_expense_limit:
        notification = NotificationDB(
            id=str(uuid.uuid4()),
            message=f"Despesas operacionais semanais (R$ {weekly_total:.2f}) excederam o limite (R$ {settings.weekly_expense_limit:.2f})",
            type="warning",
            read=False,
            created_at=datetime.now(timezone.utc)
        )
        db.add(notification)
        db.commit()

def check_monthly_additional_expense_limit(db: Session):
    today = datetime.now(timezone.utc).date()
    month_start = today.replace(day=1)
    
    expenses = db.query(AdditionalExpenseDB).all()
    monthly_total = sum(
        exp.amount for exp in expenses
        if datetime.fromisoformat(exp.date).date() >= month_start
    )
    
    settings = db.query(SettingsDB).filter(SettingsDB.id == "settings").first()
    if not settings:
        settings = SettingsDB(id="settings")
    
    if monthly_total > settings.monthly_additional_expense_limit:
        notification = NotificationDB(
            id=str(uuid.uuid4()),
            message=f"Despesas adicionais mensais (R$ {monthly_total:.2f}) excederam o limite (R$ {settings.monthly_additional_expense_limit:.2f})",
            type="warning",
            read=False,
            created_at=datetime.now(timezone.utc)
        )
        db.add(notification)
        db.commit()

# Include the router in the main app
app.include_router(api_router)

# CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@app.get("/")
def read_root():
    return {"message": "Budget Master API - Sistema rodando com SQLite!", "version": "1.0.0"}
