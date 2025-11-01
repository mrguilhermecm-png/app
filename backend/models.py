from sqlalchemy import Column, String, Float, DateTime, Boolean, Enum as SQLEnum
from datetime import datetime, timezone
import uuid
import enum
from database import Base

# Enums
class UserRole(str, enum.Enum):
    ADMIN = "admin"
    USER = "user"

class ToolStatus(str, enum.Enum):
    IN_USE = "em_uso"
    MAINTENANCE = "manutencao"
    AVAILABLE = "disponivel"

class ExpenseCategory(str, enum.Enum):
    SUPPLIES = "suprimentos"
    EQUIPMENT = "equipamentos"
    UTILITIES = "utilidades"
    MAINTENANCE = "manutencao"
    LABOR = "mao_de_obra"
    OTHER = "outros"

# SQLAlchemy Models
class UserDB(Base):
    __tablename__ = "users"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    username = Column(String, unique=True, nullable=False, index=True)
    password = Column(String, nullable=False)
    role = Column(SQLEnum(UserRole), nullable=False)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

class OperationalExpenseDB(Base):
    __tablename__ = "operational_expenses"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    date = Column(String, nullable=False, index=True)
    description = Column(String, nullable=False)
    category = Column(SQLEnum(ExpenseCategory), nullable=False)
    amount = Column(Float, nullable=False)
    responsible_person = Column(String, nullable=False)
    created_by = Column(String, nullable=False)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

class ToolDB(Base):
    __tablename__ = "tools"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String, nullable=False)
    serial_number = Column(String, nullable=False)
    responsible_person = Column(String, nullable=False)
    status = Column(SQLEnum(ToolStatus), nullable=False)
    acquisition_date = Column(String, nullable=False)
    created_by = Column(String, nullable=False)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

class AdditionalExpenseDB(Base):
    __tablename__ = "additional_expenses"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    date = Column(String, nullable=False, index=True)
    reason = Column(String, nullable=False)
    amount = Column(Float, nullable=False)
    created_by = Column(String, nullable=False)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

class SettingsDB(Base):
    __tablename__ = "settings"
    
    id = Column(String, primary_key=True, default="settings")
    weekly_expense_limit = Column(Float, default=10000.0)
    monthly_additional_expense_limit = Column(Float, default=5000.0)

class NotificationDB(Base):
    __tablename__ = "notifications"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    message = Column(String, nullable=False)
    type = Column(String, nullable=False)
    read = Column(Boolean, default=False)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
