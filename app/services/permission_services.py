
from app.models.group_menu_access_model import GroupMenuAccess
from app.models.user_menu_access_model import UserMenuAccess
from app.models.menus_model import MenuPage
from app.models.user_model import User
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession


async def check_user_permission(
    db : AsyncSession,
    user : User,
    route_path : str,
    permission_type : str   # 'view', 'add', 'edit', 'delete',
) -> bool :

    """
    Checks if a user has a specific permission type on a given page route.
    """

    # Find page by route_path
    page_ressult = await db.execute(select(MenuPage).where(MenuPage.route_path == route_path))
    page = page_ressult.scalars().first()

    if not page:
        return False
    
    # Check user overrides first
    user_override_result = await db.execute(
        select(UserMenuAccess).where(
            UserMenuAccess.user_id == user.id,
            UserMenuAccess.page_id == page.id,
        )
    )
    user_override = user_override_result.scalars().first()

    if user_override:
        return getattr(user_override, f"can_{permission_type}", False)

    # Otherwise, fall back to Group permissions
    group_access_result = await db.execute(
        select(GroupMenuAccess).where(
            GroupMenuAccess.group_id  == user.group_id,
            GroupMenuAccess.page_id == page.id
        )
    )
    group_access = group_access_result.scalars().first()

    if group_access:
        return getattr(group_access, f"can_{permission_type}", False)

    return False
