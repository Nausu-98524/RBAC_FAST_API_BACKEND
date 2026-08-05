from typing import Optional
from pydantic import BaseModel
from app.schemas.user_schemas import UserResponse


# ==========================================
# AUTH SCHEMAS
# ==========================================
class Token(BaseModel):
    access_token: str
    token_type : str 

class TokenPayload(BaseModel):
    sub : Optional[str] = None

class UserLoginRequest(BaseModel):
    email_or_code:str
    password : str

class ChangePasswordRequest(BaseModel):
    old_password : str
    new_password : str

class ResetPasswordRequest(BaseModel):
    email_or_code:str
    new_password : str
    
    
# ==========================================
# LOGIN RESPONSE SCHEMAS
# ==========================================

class UserLoginResponse(BaseModel):
    access_token: str
    token_type: str
    user: UserResponse