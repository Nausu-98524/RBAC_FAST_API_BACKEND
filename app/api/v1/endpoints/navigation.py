

from fastapi import status
from app.core.responses import APIResponse
from fastapi import Depends
from fastapi import APIRouter
from app.api.deps import get_current_user
from app.db.session import get_db
from app.models.user_model import User
from sqlalchemy.ext.asyncio.session import AsyncSession
from app.services.navigation_services import get_user_navigation

router = APIRouter()

@router.get("/get-navigations", response_model=APIResponse, status_code=status.HTTP_200_OK)
async def get_navigation_menu(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    navigation_menu = await get_user_navigation(db, current_user)
    return APIResponse(
        success=True,
        message="Navigation menu retrieved successfully",
        data=navigation_menu
    )

