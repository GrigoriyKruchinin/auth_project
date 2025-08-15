from typing import Optional
from datetime import datetime
from pydantic import BaseModel, ConfigDict, EmailStr


class UserBase(BaseModel):
    first_name: str
    last_name: str
    patronymic: Optional[str] = None
    email: EmailStr


class UserCreate(UserBase):
    password: str
    password_confirm: str


class UserUpdate(UserBase):
    password: Optional[str] = None


class UserUpdateRole(BaseModel):
    role_id: int


class UserInDB(BaseModel):
    id: int
    first_name: str
    last_name: str
    patronymic: Optional[str] = None
    email: EmailStr
    is_active: bool
    role_id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
