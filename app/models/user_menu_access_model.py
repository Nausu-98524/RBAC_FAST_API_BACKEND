from datetime import datetime, date, timezone
from sqlalchemy import (
    Integer, String, Boolean, DateTime, Date, Text, ForeignKey, UniqueConstraint
)
from sqlalchemy.orm import  relationship, Mapped, mapped_column
from  typing import List, Optional, TYPE_CHECKING
from app.db.base_class import Base
from app.utils.date import utcnow

if TYPE_CHECKING:
    from app.models.user_model import User
    from app.models.menus_model import MenuPage


class UserMenuAccess(Base):
    __tablename__ = "user_menu_access"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)

    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False)


    page_id: Mapped[int] = mapped_column(ForeignKey("menu_pages.id", ondelete="CASCADE"), nullable=False)
    
    can_view: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    
    can_add: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    
    can_edit: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    
    can_delete: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    
    # Relationships
    user: Mapped["User"] = relationship("User", back_populates="menu_access_overrides")
    page: Mapped["MenuPage"] = relationship("MenuPage", back_populates="user_access_overrides")
    
    __table_args__ = (
        UniqueConstraint("user_id", "page_id", name="uq_user_page_access"),
    )


    









    