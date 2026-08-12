from typing import List
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.user_model import User
from app.models.menus_model import MenuFolder, MenuPage
from app.models.group_menu_access_model import GroupMenuAccess
from app.models.user_menu_access_model import UserMenuAccess
from app.models.group_model import Group
from app.schemas.common_schemas import FolderResponse, PageResponse

async def get_user_navigation(db: AsyncSession, user: User) -> List[FolderResponse]:
    """
    Constructs the navigation folder/pages list where the user has 'can_view = True'.
    Folders without viewable pages are omitted.
    """
    # Check if user's group is Admin
    group_result = await db.execute(select(Group).where(Group.id == user.group_id))
    group = group_result.scalars().first()
    is_admin = group and group.name.lower() == "admin"
    # Fetch user override permissions for view mapping
    user_overrides_res = await db.execute(
        select(UserMenuAccess).where(UserMenuAccess.user_id == user.id)
    )
    user_overrides = {uo.page_id: uo.can_view for uo in user_overrides_res.scalars().all()}

    # Fetch group access permissions for view mapping
    group_access_res = await db.execute(
        select(GroupMenuAccess).where(GroupMenuAccess.group_id == user.group_id)
    )
    group_access = {ga.page_id: ga.can_view for ga in group_access_res.scalars().all()}

    # Fetch all menu folders
    folders_result = await db.execute(
        select(MenuFolder).order_by(MenuFolder.sequence)
    )
    folders = folders_result.scalars().all()
    
    navigation = []
    for folder in folders:
        # Load pages under this folder ordered by sequence
        pages_result = await db.execute(
            select(MenuPage)
            .where(MenuPage.folder_id == folder.id)
            .order_by(MenuPage.sequence)
        )
        pages = pages_result.scalars().all()
        
        viewable_pages = []
        for page in pages:
            # Check if user can view this page: user override takes priority, then fallback to group
            can_view = user_overrides.get(page.id)
            if can_view is None:
                can_view = group_access.get(page.id, False)
                
            if is_admin or can_view:
                viewable_pages.append(
                    PageResponse(
                        id=page.id,
                        name=page.name,
                        route_path=page.route_path,
                        sequence=page.sequence
                    )
                )
                
        # Only add folder if it has viewable pages, or if it is Dashboard
        if viewable_pages or folder.name == "Dashboard":
            navigation.append(
                FolderResponse(
                    id=folder.id,
                    name=folder.name,
                    icon=folder.icon,
                    sequence=folder.sequence,
                    pages=viewable_pages
                )
            )
            
    return navigation
