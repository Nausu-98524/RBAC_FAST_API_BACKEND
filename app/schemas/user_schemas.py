from typing import Optional, List
from datetime import datetime, date
from pydantic import BaseModel, EmailStr, ConfigDict

# ==========================================
# USER SCHEMAS
# ==========================================

class UserBase(BaseModel):
    user_code: str
    username: str
    email: EmailStr
    group_id: int
    date_of_joining: Optional[date] = None
    mobile_no: Optional[str] = None
    address: Optional[str] = None
    pin_code: Optional[str] = None
    city: Optional[str] = None
    is_active: bool = True

class UserCreate(UserBase):
    password : str


class UserUpdate(BaseModel):
    username: Optional[str] = None
    email: Optional[EmailStr] = None
    group_id: Optional[int] = None
    date_of_joining: Optional[date] = None
    mobile_no: Optional[str] = None
    address: Optional[str] = None
    pin_code: Optional[str] = None
    city: Optional[str] = None
    is_active: Optional[bool] = None
    password: Optional[str] = None

class UserResponse(UserBase):
    model_config = ConfigDict(from_attributes=True)
    id: int
    group_name: Optional[str] = None
    created_at: datetime
    updated_at: datetime


class UserListResponse(BaseModel):
    total: int
    page: int
    limit: int
    items: List[UserResponse]



# ==========================================
# USER LOG SCHEMAS
# ==========================================

class UserLogResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    user_id: Optional[int] = None
    user_name: Optional[str] = None
    user_code: Optional[str] = None
    action: str
    details: Optional[str] = None
    ip_address: Optional[str] = None
    created_at: datetime

class UserLogListResponse(BaseModel):
    total: int
    page: int
    limit: int
    items: List[UserLogResponse]



