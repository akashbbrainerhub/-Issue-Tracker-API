from sqlalchemy import Column, String, Enum as SqlEnum, DateTime
from uuid import uuid4
from enum import Enum
from datetime import datetime
from app.core.database import Base

class UserRole(str, Enum):
    admin = "admin"
    user = "user"
    
class User(Base):
    __tablename__ = "users"
    id = Column(String, primary_key=True, default=lambda: str(uuid4()))
    username = Column(String, unique=True, index=True, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    password = Column(String, nullable=False)
    role = Column(SqlEnum(UserRole), default=UserRole.user)
    created_at = Column(DateTime, default=datetime.utcnow)
    