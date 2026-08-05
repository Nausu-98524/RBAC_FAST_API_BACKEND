


from app.schemas.group_schemas import GroupUpdate
from sqlalchemy import func
from app.utils.date import utcnow
from fastapi import status
from fastapi import HTTPException
from sqlalchemy import select
from app.schemas.group_schemas import GroupCreate
from sqlalchemy.ext.asyncio.session import AsyncSession

from app.models.group_model import Group

async def create_group(
    db : AsyncSession,
    group_in : GroupCreate,
    current_user_id : int
):
    """
    Creates a new group in the database.
    """
    # Check if group name already exists
    existing = await db.execute(select(Group).where(Group.name == group_in.name))

    if existing.scalars().first():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=(f"Group name '{group_in.name}' already exists.")
        )
    # Create the group
    new_group = Group(
        name=group_in.name,
        is_active=group_in.is_active,
        created_by_id=current_user_id,
        modified_by_id=current_user_id,
        created_at=utcnow(),
        modified_at=utcnow()
    )
    
    db.add(new_group)
    await db.commit()
    await db.refresh(new_group)

    return new_group

async def get_group_list(
    db : AsyncSession,
    page : int = 1,
    limit : int = 20,
    search_field : str | None = None,
    search_match : str | None = None,
    search_value : str | None = None,
    active : bool | None = None,
    sort_by : str = "created_at",
    sort_order : str = 'desc',
) -> tuple[list[Group], int]:

    """
    Fetches a paginated, sorted, and filtered list of groups.
    Prevents SQL injection by enforcing allowed search and sort fields.
    Returns a tuple of (groups_list, total_count).
    """

    ALLOWED_SEARCH_FIELDS = {"name", "id", "is_active"}
    ALLOWED_SORT_FIELDS = {"id", "name", "created_at", "updated_at"}

    # Base queries
    query = select(Group)
    count_query = select(func.count(Group.id))

    filters = []

    if active is not None:
        filters.append(Group.is_active == active)

    if search_field and search_value:
        if search_field in ALLOWED_SEARCH_FIELDS:
            column = getattr(Group, search_field)
            if search_match == "contains":
                filters.append(column.ilike(f"%{search_value}%"))
            elif search_match == "starts_with":
                filters.append(column.ilike(f"{search_value}%"))
            elif search_match == "ends_with":
                filters.append(column.ilike(f"%{search_value}"))
            else:  # equals or default
                filters.append(column == search_value)

    if filters:
        query = query.where(*filters)
        count_query = count_query.where(*filters)

    # Execute count
    total = await db.scalar(count_query) or 0

    # Apply sorting
    if sort_by in ALLOWED_SORT_FIELDS:
        sort_column = getattr(Group, sort_by)
        if sort_order == "desc":
            query = query.order_by(sort_column.desc())
        else:
            query = query.order_by(sort_column.asc())
    else:
        query = query.order_by(Group.created_at.desc())

    # Apply pagination
    offset = (page - 1) * limit
    query = query.offset(offset).limit(limit)

    # Execute fetch
    result = await db.execute(query)
    groups_list = result.scalars().all()

    return list(groups_list), total

async def get_single_group_by_id(
    db : AsyncSession,
    id : int
):
    """
    Get single group by id.
    """
    query = select(Group).where(Group.id == id)
    result = await db.execute(query)
    group = result.scalars().first()
    return group

async def update_group_by_id(
    db : AsyncSession,
    id : int,
    group_in : GroupUpdate,
    current_user_id : int
):
    """
    Update single group by id.
    """
    result = await db.execute(select(Group).where(Group.id == id))
    group = result.scalars().first()
    if not group:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Group not found."
        )
    group.name = group_in.name
    group.is_active = group_in.is_active
    group.created_at = utcnow()
    group.created_by_id = current_user_id
    group.modified_at = utcnow()
    group.modified_by_id = current_user_id
    await db.commit()
    await db.refresh(group)
    return group
    

async def delete_group_by_id(
    db : AsyncSession,
    id : int
):
    """
    Delete single group by id.
    """
    result = await db.execute(select(Group).where(Group.id == id)) 
    group = result.scalars().first()

    if not group:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Group not found."
        )
    
    await db.delete(group)
    await db.commit()
    return True