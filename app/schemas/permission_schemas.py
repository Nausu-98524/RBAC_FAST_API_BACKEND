from typing import Optional, List
from datetime import datetime, date
from pydantic import BaseModel, EmailStr, ConfigDict

# ==========================================
# PERMISSION SCHEMAS
# ==========================================

class PersmissionItem(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    page_id: int
    page_name:str
    folder_name : str
    can_view : bool
    can_add : bool
    can_edit : bool
    can_delete : bool

class PermissionUpdateRequest(BaseModel):
    page_id: int
    can_view: bool
    can_add: bool
    can_edit: bool
    can_delete: bool
    can_export: bool
    
class GroupPermissionsUpdate(BaseModel):
    permissions: List[PermissionUpdateRequest]

class UserPermissionsUpdate(BaseModel):
    permissions: List[PermissionUpdateRequest]