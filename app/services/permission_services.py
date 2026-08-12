
from typing import List
from typing import Any
from app.schemas.permission_schemas import PermissionItem
from app.models.menus_model import MenuFolder
from app.models.group_menu_access_model import GroupMenuAccess
from app.models.user_menu_access_model import UserMenuAccess
from app.models.menus_model import MenuPage
from app.models.user_model import User
from app.models.group_model import Group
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

    # Check if user's group is Admin
    group_result = await db.execute(select(Group).where(Group.id == user.group_id))
    group = group_result.scalars().first()
    if group and group.name.lower() == "admin":
        return True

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


async def get_group_permissions_matrix(db:AsyncSession, group_id:int):
    """
    Retrieves the permissions matrix for a User Group.
    Returns list of items containing details for every page.
    """
    # Fetch all folders, pages and group menu access
    folders_result = await db.execute(select(MenuFolder))
    folders_dict = {f.id: f.name for f in folders_result.scalars().all()}
    
    pages_result = await db.execute(select(MenuPage).order_by(MenuPage.folder_id, MenuPage.sequence))
    pages = pages_result.scalars().all()
    
    access_result = await db.execute(
        select(GroupMenuAccess).where(GroupMenuAccess.group_id == group_id)
    )
    access_dict = {a.page_id: a for a in access_result.scalars().all()}
    
    # Check if this group is the Admin group
    group_result = await db.execute(select(Group).where(Group.id == group_id))
    group = group_result.scalars().first()
    is_admin = group and group.name.lower() == "admin"
    
    matrix = []
    for page in pages:
        acc = access_dict.get(page.id)
        matrix.append(
            PermissionItem(
                page_id=page.id,
                page_name=page.name,
                folder_name=folders_dict.get(page.folder_id, "Unknown"),
                can_view=True if is_admin else (acc.can_view if acc else False),
                can_add=True if is_admin else (acc.can_add if acc else False),
                can_edit=True if is_admin else (acc.can_edit if acc else False),
                can_delete=True if is_admin else (acc.can_delete if acc else False)
            )
        )
    return matrix

async def update_group_permissions_matrix(
    db: AsyncSession,
    group_id: int,
    permissions: List[Any]
):
    """
    Saves/updates the group permission matrix.
    """
    # Delete existing entries for safety or update them
    for perm in permissions:
        # Check if row exists
        result = await db.execute(
            select(GroupMenuAccess).where(
                GroupMenuAccess.group_id == group_id,
                GroupMenuAccess.page_id == perm.page_id
            )
        )
        row = result.scalars().first()
        if not row:
            row = GroupMenuAccess(
                group_id=group_id,
                page_id=perm.page_id
            )
            db.add(row)
            
        row.can_view = perm.can_view
        row.can_add = perm.can_add
        row.can_edit = perm.can_edit
        row.can_delete = perm.can_delete
        
    await db.commit()

async def get_user_permissions_matrix(db: AsyncSession, user_id: int) -> List[PermissionItem]:
    """
    Retrieves the permissions matrix for a specific User, showing effective overrides.
    """
    # Find user to get group_id
    user_result = await db.execute(select(User).where(User.id == user_id))
    user = user_result.scalars().first()
    if not user:
        return []
        
    # Get group matrix
    group_matrix = await get_group_permissions_matrix(db, user.group_id)
    group_matrix_dict = {item.page_id: item for item in group_matrix}
    
    # Get user overrides
    user_access_result = await db.execute(
        select(UserMenuAccess).where(UserMenuAccess.user_id == user_id)
    )
    user_access_dict = {a.page_id: a for a in user_access_result.scalars().all()}
    
    folders_result = await db.execute(select(MenuFolder))
    folders_dict = {f.id: f.name for f in folders_result.scalars().all()}
    
    pages_result = await db.execute(select(MenuPage).order_by(MenuPage.folder_id, MenuPage.sequence))
    pages = pages_result.scalars().all()
    
    # Check if user's group is Admin
    group_result = await db.execute(select(Group).where(Group.id == user.group_id))
    group = group_result.scalars().first()
    is_admin = group and group.name.lower() == "admin"

    matrix = []
    for page in pages:
        override = user_access_dict.get(page.id)
        group_item = group_matrix_dict.get(page.id)
        
        # If user override exists, use it. Otherwise, default to group level
        matrix.append(
            PermissionItem(
                page_id=page.id,
                page_name=page.name,
                folder_name=folders_dict.get(page.folder_id, "Unknown"),
                can_view=True if is_admin else (override.can_view if override else (group_item.can_view if group_item else False)),
                can_add=True if is_admin else (override.can_add if override else (group_item.can_add if group_item else False)),
                can_edit=True if is_admin else (override.can_edit if override else (group_item.can_edit if group_item else False)),
                can_delete=True if is_admin else (override.can_delete if override else (group_item.can_delete if group_item else False))
            )
        )
    return matrix

async def update_user_permissions_matrix(
    db: AsyncSession,
    user_id: int,
    permissions: List[Any]
):
    """
    Saves/updates the user override permissions matrix.
    """
    for perm in permissions:
        result = await db.execute(
            select(UserMenuAccess).where(
                UserMenuAccess.user_id == user_id,
                UserMenuAccess.page_id == perm.page_id
            )
        )
        row = result.scalars().first()
        if not row:
            row = UserMenuAccess(
                user_id=user_id,
                page_id=perm.page_id
            )
            db.add(row)
            
        row.can_view = perm.can_view
        row.can_add = perm.can_add
        row.can_edit = perm.can_edit
        row.can_delete = perm.can_delete
        
    await db.commit()