

from app.services.permission_services import update_user_permissions_matrix
from app.services.permission_services import get_user_permissions_matrix
from app.schemas.permission_schemas import UserPermissionsUpdate
from app.services.permission_services import update_group_permissions_matrix
from app.services.logger import log_action
from app.schemas.permission_schemas import GroupPermissionsUpdate
from fastapi import Request
from app.models.group_model import Group
from sqlalchemy import select
from fastapi import HTTPException
from app.services.permission_services import check_user_permission, get_group_permissions_matrix
from sqlalchemy.ext.asyncio.session import AsyncSession
from app.api.deps import get_current_user
from app.db.session import get_db
from fastapi import Depends
from app.models.user_model import User
from fastapi import status
from app.core.responses import APIResponse
from fastapi import APIRouter


router = APIRouter()

@router.get("/get-group-permission/{group_id}", response_model=APIResponse, status_code=status.HTTP_200_OK)
async def get_group_permissions(
    group_id : int,
    current_user : User =Depends(get_current_user),
    db : AsyncSession =Depends(get_db)
):

    """
    Get the menu access permission grid for a Group. Requires 'view' permission on Group Menu Access page.
    """
    if not await check_user_permission(db,current_user,"/group-menu-access","view"):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, detail="You do not have view permissions for Group Menu Access configuration."
        )
    
    #verify group exists
    result = await db.execute(select(Group).where(Group.id == group_id))

    if not result.scalars().first():
        raise HTTPException(
            status_code = status.HTTP_404_NOT_FOUND,
            detail="Group not found"
        )

    matrix = await get_group_permissions_matrix(db, group_id)
    return APIResponse(
        success=True,
        message="Group permissions matrix retrieved successfully",
        data=matrix
    )
     


@router.post("/create-group-permission/{group_id}", response_model=APIResponse, status_code=status.HTTP_200_OK)
async def create_group_permission(
    request : Request,
    group_id : int,
    perm_update : GroupPermissionsUpdate,
    current_user : User =Depends(get_current_user),
    db : AsyncSession =Depends(get_db)
):

    """
    Save/Update permissions grid for a Group. Requires 'edit' permission.
    """
    if not await check_user_permission(db,current_user,"/group-menu-access","edit"):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, detail="You do not have edit permissions for Group Menu Access configuration."
        )

    #verify group exists
    result = await db.execute(select(Group).where(Group.id == group_id))
    group  = result.scalars().first()
    if not group:
        raise HTTPException(
            status_code = status.HTTP_404_NOT_FOUND,
            detail="Group not found"
        )
    
    await update_group_permissions_matrix(db, group_id, perm_update.permissions)

    await log_action(
        db, 
        user_id=current_user.id,
        action="GROUP_PERMISSION_UPDATED",
        details=f"Updated group permissions for Group: {group.name}",
        ip_address=request.client.host if request.client else None
    )   

    await db.commit()

    return APIResponse(
        success=True,
        message=f"Permissions updated successfully for Group: {group.name}.",
        data=None
    )


@router.get("/get-user-permission/{user_id}", response_model=APIResponse, status_code=status.HTTP_200_OK)
async def get_user_permissions(
    user_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get the menu access permission grid for a User (with overrides). Requires 'view' permission on User Menu Access page.
    """

    if current_user.id != user_id:
        if not await check_user_permission(db, current_user, "/user-menu-access", "view"):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You do not have view permissions for User Menu Access configuration."
            )
    
    # Verify user exists
    result = await db.execute(select(User).where(User.id == user_id))
    if not result.scalars().first():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found."
        )

    matrix = await get_user_permissions_matrix(db, user_id)
    return APIResponse(
        success=True,
        message="User permissions matrix retrieved successfully.",
        data=matrix
    )


@router.post("/create-user-permission/{user_id}", response_model=APIResponse, status_code=status.HTTP_200_OK)
async def create_user_permissions(
    request: Request,
    user_id: int,
    perm_update: UserPermissionsUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Save/Update permissions grid overrides for a User. Requires 'edit' permission.
    """
    if not await check_user_permission(db, current_user, "/user-menu-access", "edit"):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have edit permissions for User Menu Access configuration."
        )

    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalars().first()
    if not user:
         raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found."
        )

    await update_user_permissions_matrix(db, user_id, perm_update.permissions)
    
    await log_action(
        db,
        user_id=current_user.id,
        action="USER_PERMISSIONS_UPDATED",
        details=f"Updated menu permissions override matrix for User: {user.username} (Code: {user.user_code})",
        ip_address=request.client.host if request.client else None
    )
    await db.commit()
    
    return APIResponse(
        success=True,
        message=f"Permissions override matrix updated successfully for User: {user.username}.",
        data=None
    )