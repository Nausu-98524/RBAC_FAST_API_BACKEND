from app.models.group_model import Group
from sqlalchemy import select
from app.services.user_services import update_user_by_id, delete_user
from app.schemas.user_schemas import UserUpdate
import math
from fastapi import APIRouter, Depends, HTTPException, Query, Request, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.api.deps import get_current_user
from app.core.responses import APIResponse
from app.models.user_model import User
from app.db.session import get_db
from app.schemas.user_schemas import UserCreate, UserResponse
from app.services.logger import log_action
from app.services.permission_services import check_user_permission
from app.services import user_services

router = APIRouter()


# For Create Users
@router.post("/create-user", response_model=APIResponse, status_code=status.HTTP_201_CREATED)
async def create_user(
    request: Request,
    user_in: UserCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Create a new user. Requires 'add' permission.
    """
    if not await check_user_permission(db, current_user, "/user-master", "add"):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have add permissions for User Master."
        )

    try:
        new_user, group_name = await user_services.create_new_user(db, user_in)

        await log_action(
            db,
            user_id=current_user.id,
            action="USER_CREATED",
            details=f"Created user {new_user.username} (Code: {new_user.user_code}, Group: {group_name})",
            ip_address=request.client.host if request.client else None
        )

        await db.commit()

        return APIResponse(
            success=True,
            message="User created successfully",
            data=UserResponse(
                id=new_user.id,
                user_code=new_user.user_code,
                username=new_user.username,
                email=new_user.email,
                group_id=new_user.group_id,
                group_name=group_name,
                date_of_joining=new_user.date_of_joining,
                mobile_no=new_user.mobile_no,
                address=new_user.address,
                pin_code=new_user.pin_code,
                city=new_user.city,
                is_active=new_user.is_active,
                created_at=new_user.created_at,
                updated_at=new_user.updated_at
            )
        )

    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


# For Get Users
@router.get("/get-users", response_model=APIResponse, status_code=status.HTTP_200_OK)
async def get_users_list(
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    search_field: str | None = None,
    search_match: str | None = None,
    search_value: str | None = None,
    active: bool | None = None,
    sort_by: str = Query("created_at"),
    sort_order: str = Query("desc"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get users list with support for pagination, sorting, active status filter, 
    and dynamic search filters. Requires 'view' permission.
    """
    if not await check_user_permission(db, current_user, "/user-master", "view"):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have view permissions for User Master."
        )

    users_list, total = await user_services.get_users_page(
        db=db,
        page=page,
        limit=limit,
        search_field=search_field,
        search_match=search_match,
        search_value=search_value,
        active=active,
        sort_by=sort_by,
        sort_order=sort_order
    )

    response_users = []
    for user in users_list:
        group_name = user.group.name if user.group else "None"
        response_users.append(
            UserResponse(
                id=user.id,
                user_code=user.user_code,
                username=user.username,
                email=user.email,
                group_id=user.group_id,
                group_name=group_name,
                date_of_joining=user.date_of_joining,
                mobile_no=user.mobile_no,
                address=user.address,
                pin_code=user.pin_code,
                city=user.city,
                is_active=user.is_active,
                created_at=user.created_at,
                updated_at=user.updated_at
            )
        )

    total_pages = math.ceil(total / limit) if limit > 0 else 0

    return APIResponse(
        success=True,
        message="Users list retrieved successfully.",
        data=response_users,
        meta={
            "total": total,
            "page": page,
            "limit": limit,
            "total_pages": total_pages
        }
    )


# For Get Single User
@router.get("/get-user/{user_id}", response_model=APIResponse, status_code=status.HTTP_200_OK)
async def get_user_by_id(
    user_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Fetch a single user by ID. Requires 'view' permission.
    """
    if not await check_user_permission(db, current_user, "/user-master", "view"):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have view permissions for User Master."
        )

    user = await user_services.get_user_by_id(db, user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found."
        )

    group_name = user.group.name if user.group else "None"
    return APIResponse(
        success=True,
        message="User details retrieved successfully.",
        data=UserResponse(
            id=user.id,
            user_code=user.user_code,
            username=user.username,
            email=user.email,
            group_id=user.group_id,
            group_name=group_name,
            date_of_joining=user.date_of_joining,
            mobile_no=user.mobile_no,
            address=user.address,
            pin_code=user.pin_code,
            city=user.city,
            is_active=user.is_active,
            created_at=user.created_at,
            updated_at=user.updated_at
        )
    )

# For Update User
@router.put("/update-user/{user_id}", response_model=APIResponse, status_code=status.HTTP_200_OK)
async def update_user(
    request : Request,
    user_id : int,
    user_in: UserUpdate,
    current_user : User = Depends(get_current_user),
    db : AsyncSession = Depends(get_db)
):
    """
    Update user fields. Requires 'edit' permission.
    """
    if not await check_user_permission(db, current_user, "/user-master", "edit"):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have view permissions for User Master."
        )
    
    try:
        updated_user = await update_user_by_id(db, user_id, user_in)
        #Fetch group name
        group_res  = await db.execute(select(Group).where(Group.id == updated_user.group_id))
        group = group_res.scalar_one_or_none()

        group_name = group.name if group else "None"

        await log_action(
            db,
            user_id=current_user.id,
            action="USER_MODIFIED",
            details=f"Updated user {updated_user.username} (Code: {updated_user.user_code})",
            ip_address=request.client.host if request.client else None
        )

        await db.commit()

        return APIResponse(
            success=True,
            message="User updated successfully",
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )

#For Delete User
@router.delete("/delete-user/{user_id}", response_model=APIResponse, status_code=status.HTTP_200_OK)
async def delete_existing_user(
    request : Request,
    user_id : int,
    current_user : User = Depends(get_current_user),
    db : AsyncSession = Depends(get_db)
):
    """
    Delete a user. Requires 'delete' permission.
    """
    if not await check_user_permission(db, current_user, "/user-master", "delete"):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have delete permissions for User Master."
        )

    # Prevent self-deletion
    if user_id == current_user.id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="You cannot delete your own user account."
        )

    result = await db.execute(select(User).where(User.id == user_id))
    u = result.scalars().first()
    if not u:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found."
        )

    username = u.username
    user_code = u.user_code

    try:
        deleted = await delete_user(db, user_id)
        
        if not deleted:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found or some error  occured while deleteing..."
            )
        await log_action(
        db,
        user_id=current_user.id,
        action="USER_DELETED",
        details=f"Deleted user {username} (Code: {user_code})",
        ip_address=request.client.host if request.client else None
    )
        await db.commit()
        return APIResponse(
            success=True,
            message=f"User {username} deleted successfully."
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )