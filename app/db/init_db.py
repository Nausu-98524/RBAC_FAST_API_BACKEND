from app.services.auth_services import get_password_hash
from app.utils.date import utcnow
from datetime import datetime, date, timezone
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.db.session import engine
from app.db.base_class import Base 

from app.models.group_model import Group
from app.models.user_model import User
from app.models.menus_model import MenuFolder, MenuPage
from app.models.group_menu_access_model import GroupMenuAccess
from app.models.user_menu_access_model import UserMenuAccess
from app.models.user_logs_model import UserLog




async def create_tables():
    async with engine.begin() as conn:
         # Create tables
        await conn.run_sync(Base.metadata.create_all)

async def init_db_and_seed(db: AsyncSession):
    # 1. Check if Admin group already exists
    result = await db.execute(select(Group).where(Group.name == "Admin"))

    admin_group = result.scalars().first()

    if admin_group:
        return #Datadbase is already seeded

    # 2. Create default Admin Group
    admin_group = Group(
        name = "Admin",
        is_active = True,
        created_at = utcnow(),
        modified_at = utcnow()
    )

    db.add(admin_group)

    await db.flush() # Need the ID for the Admin user

    # 3. Create default folders and pages
    default_structure = [
        {
            "folder": "Dashboard",
            "icon": "DashboardOutlined",
            "sequence": 1,
            "pages": [
                {"name": "Dashboard", "route_path": "/dashboard", "sequence": 1}
            ]
        },
        {
            "folder": "User & Permission",
            "icon": "SafetyCertificateOutlined",
            "sequence": 2,
            "pages": [
                {"name": "User Master", "route_path": "/user-master", "sequence": 1},
                {"name": "Group Master", "route_path": "/group-master", "sequence": 2},
                {"name": "Group Menu Access", "route_path": "/group-menu-access", "sequence": 3},
                {"name": "User Menu Access", "route_path": "/user-menu-access", "sequence": 4},
                {"name": "Change Password", "route_path": "/change-password", "sequence": 5},
                {"name": "Reset Password", "route_path": "/reset-password", "sequence": 6},
                {"name": "User Log Report", "route_path": "/user-log-report", "sequence": 7}
            ]
        },     
    ]

    all_pages =[]
    for folder_data in default_structure:
        folder = MenuFolder(
            name = folder_data["folder"],
            icon = folder_data["icon"],
            sequence = folder_data["sequence"],
        )
        db.add(folder)
        await db.flush()

        for page_data in folder_data["pages"]:
            page = MenuPage(
                folder_id = folder.id,
                name = page_data["name"],
                route_path = page_data["route_path"],
                sequence = page_data["sequence"],  
            )
            db.add(page)
            all_pages.append(page)

    await db.flush()

    # 4. Create default user:
    admin_user = User(
        user_code="1001",
        username="Naushad Alam",
        email="alam.naushad@cognitensor.com",
        password_hash=get_password_hash("admin@123"), # Default password
        group_id=admin_group.id,
        date_of_joining=date(2024, 8, 20),
        mobile_no="9852445710",
        address="Delhi",
        pin_code="110092",
        city="Delhi",
        is_active=True,
        created_at=utcnow(),
        updated_at=utcnow()
    )

    db.add(admin_user)
    await db.flush()

    # Link the creators to the Admin group now that the admin user exists
    admin_group.created_by_id = admin_user.id
    admin_group.modified_by_id = admin_user.id
    db.add(admin_group)
    
    # 5. Grant Admin group full permission to all seeded pages

    for page in all_pages:
        access = GroupMenuAccess(
            group_id=admin_group.id,
            page_id=page.id,
            can_view=True,
            can_add=True,
            can_edit=True,
            can_delete=True
        )
        db.add(access)
    
    # 6. Log the seeding event
    log = UserLog(
        user_id=admin_user.id,
        action="SYSTEM_SEEDED",
        details="Initial system database schema seeded with default structure, folders, pages and Admin superuser.",
        ip_address="127.0.0.1",
        created_at=utcnow()
    )
    db.add(log)
    
    await db.commit()
    

    
        