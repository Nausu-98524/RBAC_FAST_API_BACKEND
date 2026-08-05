from app.utils.date import utcnow
from sqlalchemy import and_
from fastapi import HTTPException
from app.schemas.user_schemas import UserUpdate
import math
from sqlalchemy import select, func
from sqlalchemy.orm import selectinload
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.user_model import User
from app.models.group_model import Group
from app.schemas.user_schemas import UserCreate
from app.services.auth_services import get_password_hash


async def create_new_user(db: AsyncSession, user_in: UserCreate) -> tuple[User, str]:
    """
    Creates a new user in the database.
    Validates user_code and email uniqueness, hashes the password,
    adds the user to the session, and flushes to generate IDs.
    Returns a tuple of the created User model and their group name.
    """
    # Validate user_code uniqueness
    existing_code = await db.execute(select(User).where(User.user_code == user_in.user_code))
    if existing_code.scalars().first():
        raise ValueError("User Code already exists.")

    # Validate email uniqueness
    existing_user = await db.execute(select(User).where(User.email == user_in.email))
    if existing_user.scalars().first():
        raise ValueError("Email already exists.")

    new_user = User(
        user_code=user_in.user_code,
        username=user_in.username,
        email=user_in.email,
        password_hash=get_password_hash(user_in.password),
        group_id=user_in.group_id,
        date_of_joining=user_in.date_of_joining,
        mobile_no=user_in.mobile_no,
        address=user_in.address,
        pin_code=user_in.pin_code,
        city=user_in.city,
        is_active=user_in.is_active
    )
    db.add(new_user)
    await db.flush()

    # Load group name
    group_res = await db.execute(select(Group).where(Group.id == new_user.group_id))
    group = group_res.scalars().first()
    group_name = group.name if group else "None"

    return new_user, group_name


async def get_users_page(
    db: AsyncSession,
    page: int = 1,
    limit: int = 20,
    search_field: str | None = None,
    search_match: str | None = None,
    search_value: str | None = None,
    active: bool | None = None,
    sort_by: str = "created_at",
    sort_order: str = "desc"
) -> tuple[list[User], int]:
    """
    Fetches a paginated, sorted, and filtered list of users.
    Prevents SQL injection by enforcing allowed search and sort fields.
    Returns a tuple of (users_list, total_count).
    """
    ALLOWED_SEARCH_FIELDS = {"username", "email", "user_code", "mobile_no", "city"}
    ALLOWED_SORT_FIELDS = {"id", "username", "email", "user_code", "created_at", "updated_at"}

    # Base queries
    query = select(User).options(selectinload(User.group))
    count_query = select(func.count(User.id))

    filters = []

    if active is not None:
        filters.append(User.is_active == active)

    if search_field and search_value:
        if search_field in ALLOWED_SEARCH_FIELDS:
            column = getattr(User, search_field)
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
        sort_column = getattr(User, sort_by)
        if sort_order == "desc":
            query = query.order_by(sort_column.desc())
        else:
            query = query.order_by(sort_column.asc())
    else:
        query = query.order_by(User.created_at.desc())

    # Apply pagination
    offset = (page - 1) * limit
    query = query.offset(offset).limit(limit)

    # Execute fetch
    result = await db.execute(query)
    users_list = result.scalars().all()

    return list(users_list), total


async def get_user_by_id(
    db: AsyncSession,
    user_id: int
) -> User | None:
    """
    Get a single user by ID with group eager loaded.
    """
    result = await db.execute(
        select(User)
        .options(selectinload(User.group))
        .where(User.id == user_id)
    )
    return result.scalars().first()

    
async def update_user_by_id(
    db : AsyncSession,
    user_id : int,
    user_in:UserUpdate
    ) -> User :

    """
    Updates user fields, handles password updates.
    """

    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalars().first()

    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    # Check unique constraints if values changed
    if user_in.username and user.username != user_in.username:
        existing = await db.execute(
            select(User).where(and_(User.username == user_in.username, User.id != user_id))
        )
        if existing.scalars().first():
            raise ValueError(f"Username '{user_in.username}' is already taken.")
    
    if user_in.email and user.email != user_in.email:
        existing = await db.execute(
            select(User).where(and_(User.email == user_in.email, User.id != user_id))
        )
        if existing.scalars().first():
            raise ValueError(f"Email '{user_in.email}' is already registered.")

    if user_in.group_id and user.group_id != user_in.group_id:
        group_result = await db.execute(select(Group).where(Group.id == user_in.group_id))
        if not group_result.scalars().first():
            raise ValueError(f"Group ID '{user_in.group_id}' does not exist.")
        
    # Apply standard attributes update
    for field, value in user_in.model_dump(exclude_unset=True, exclude_none=True).items():
        if field == "password":
            user.password_hash = get_password_hash(value)
        else:
            setattr(user, field, value)

    user.updated_at = utcnow()

    await db.commit()
    await db.refresh(user)
    return user

async def delete_user(
    db: AsyncSession,
    user_id : int
) -> bool:
    """
    Deletes user from database.
    """

    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalars().first()

    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    await db.delete(user)
    await db.commit()
    return True
    