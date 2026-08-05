import math
from fastapi import APIRouter, Depends, HTTPException, Query, Request, status
from sqlalchemy.ext.asyncio.session import AsyncSession

from app.api.deps import get_current_user
from app.core.responses import APIResponse
from app.models.user_model import User
from app.db.session import get_db
from app.schemas.group_schemas import GroupCreate, GroupUpdate, GroupResponse
from app.services.logger import log_action
from app.services.permission_services import check_user_permission
from app.services.group_services import (
    create_group,
    get_group_list,
    get_single_group_by_id,
    update_group_by_id,
    delete_group_by_id
)

router = APIRouter()


@router.get("/get-all-groups", response_model=APIResponse, status_code=status.HTTP_200_OK)
async def get_all_groups(
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    search_field: str | None = None,
    search_match: str | None = None,
    search_value: str | None = None,
    active: bool | None = None,
    sort_by: str = Query("created_at"),
    sort_order: str = Query("desc"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Get groups list with support for pagination, sorting, active status filter, 
    and dynamic search filters. Requires 'view' permission.
    """
    if not await check_user_permission(db, current_user, "/group-master", "view"):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have view permissions for Group Master."
        )

    # Get all groups
    groups, total = await get_group_list(
        db, page, limit, search_field, search_match, search_value, active, sort_by, sort_order
    )

    total_pages = math.ceil(total / limit) if limit > 0 else 0

    return APIResponse(
        success=True,
        message="Groups fetched successfully.",
        data=[GroupResponse.model_validate(g) for g in groups],
        meta={
            "total": total,
            "page": page,
            "limit": limit,
            "total_pages": total_pages
        }
    )


@router.post("/create-group", response_model=APIResponse, status_code=status.HTTP_201_CREATED)
async def create_new_group(
    request: Request,
    group_in: GroupCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Create a new group. Requires 'add' permission.
    """
    if not await check_user_permission(db, current_user, "/group-master", "add"):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have add permissions for Group Master."
        )
    try:
        # Create the group 
        new_group = await create_group(db, group_in, current_user.id)
        # Log the action
        await log_action(
            db,
            user_id=current_user.id,
            action="GROUP_CREATED",
            details=f"Created group '{new_group.name}'",
            ip_address=request.client.host if request.client else None
        )
        await db.commit()
        return APIResponse(
            success=True,
            message="Group created successfully.",
            data=GroupResponse.model_validate(new_group)
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.get("/get-single-group/{id}", response_model=APIResponse, status_code=status.HTTP_200_OK)
async def get_single_group(
    id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Get single group. Requires 'view' permission.
    """
    if not await check_user_permission(db, current_user, "/group-master", "view"):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have view permissions for Group Master."
        )

    # Get single group
    group = await get_single_group_by_id(db, id)

    if not group:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Group not found."
        )

    return APIResponse(
        success=True,
        message="Group fetched successfully.",
        data=GroupResponse.model_validate(group)
    )


# For Update Group
@router.put("/update-group/{id}", response_model=APIResponse, status_code=status.HTTP_200_OK)
async def update_group(
    request: Request,
    id: int,
    group_in: GroupUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Update a group. Requires 'edit' permission.
    """
    if not await check_user_permission(db, current_user, "/group-master", "edit"):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have edit permissions for Group Master."
        )
    try:
        # Update the group 
        updated_group = await update_group_by_id(db, id, group_in, current_user.id)

        await db.commit()
        return APIResponse(
            success=True,
            message="Group updated successfully.",
            data=GroupResponse.model_validate(updated_group)
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


# For Delete Group
@router.delete("/delete-group/{id}", response_model=APIResponse, status_code=status.HTTP_200_OK)
async def delete_group(
    request: Request,
    id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Delete a group. Requires 'delete' permission.
    """
    if not await check_user_permission(db, current_user, "/group-master", "delete"):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have delete permissions for Group Master."
        )
    try:
        # Delete the group 
        deleted_group = await delete_group_by_id(db, id)

        await db.commit()
        return APIResponse(
            success=True,
            message="Group deleted successfully.",
            data=deleted_group
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )