from typing import Optional, List
from datetime import datetime, date
from pydantic import BaseModel, EmailStr, ConfigDict

# ==========================================
# GROUP SCHEMAS
# ==========================================

class GroupBase(BaseModel):
    name : str
    is_active : bool = True

class GroupCreate(GroupBase):
    pass

class GroupUpdate(GroupBase):
    pass

class GroupResponse(GroupBase):
    model_config = ConfigDict(from_attributes=True)
    id: int
    created_by_name: Optional[str] = None
    created_at: datetime
    modified_by_name: Optional[str] = None
    modified_at: datetime

class GroupListResponse(BaseModel):
    total: int
    page: int
    limit: int
    items: List[GroupResponse]