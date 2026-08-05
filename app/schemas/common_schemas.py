from typing import List
from typing import Optional
from pydantic import BaseModel, ConfigDict



# ==========================================
# NAVIGATION / MENU SCHEMAS
# ==========================================

class PageResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name : str
    route_path: str
    sequence : int

class FolderResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name : str
    icon: Optional[str] = None
    sequence: int
    pages: List[PageResponse] = []
    