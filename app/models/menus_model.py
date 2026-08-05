from datetime import datetime, date, timezone
from sqlalchemy import (
    Integer, String, Boolean, DateTime, Date, Text, ForeignKey, UniqueConstraint
)
from sqlalchemy.orm import  relationship, Mapped, mapped_column
from  typing import List, Optional, TYPE_CHECKING
from app.db.base_class import Base
from app.utils.date import utcnow

if TYPE_CHECKING:
    from app.models.user_menu_access_model import UserMenuAccess
    from app.models.group_menu_access_model import GroupMenuAccess


class MenuFolder(Base):
    __tablename__ = "menu_folders"
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)

    name : Mapped[str] = mapped_column(String(100), unique=True, nullable = False)

    icon : Mapped[Optional[str]] = mapped_column(String(100),  nullable = True)

    sequence : Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    # Relationships
    pages: Mapped[List["MenuPage"]] = relationship(
        "MenuPage", 
        back_populates="folder", 
        cascade="all, delete-orphan",
        order_by="MenuPage.sequence"
    )

class MenuPage(Base):
    __tablename__ = "menu_pages"
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)

    folder_id : Mapped[int] = mapped_column(ForeignKey("menu_folders.id", ondelete="CASCADE"), nullable = False )

    name: Mapped[str] = mapped_column(String(100), nullable = False)

    route_path: Mapped[str] = mapped_column(String(255), nullable = False)

    sequence: Mapped[int] = mapped_column(Integer, default = 0, nullable = False)

    # Relationships
    folder: Mapped["MenuFolder"] = relationship("MenuFolder", back_populates="pages")
    group_access: Mapped[List["GroupMenuAccess"]] = relationship(
        "GroupMenuAccess", 
        back_populates="page", 
        cascade="all, delete-orphan"
    )
    user_access_overrides: Mapped[List["UserMenuAccess"]] = relationship(
        "UserMenuAccess", 
        back_populates="page", 
        cascade="all, delete-orphan"
    )


    









    