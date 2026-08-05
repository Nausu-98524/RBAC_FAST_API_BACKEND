from datetime import datetime, date, timezone
from sqlalchemy import (
    Integer, String, Boolean, DateTime, Date, Text, ForeignKey, UniqueConstraint
)
from sqlalchemy.orm import  relationship, Mapped, mapped_column
from  typing import List, Optional, TYPE_CHECKING
from app.db.base_class import Base
from app.utils.date import utcnow

if TYPE_CHECKING:
    from app.models.menus_model import MenuPage
    from app.models.group_model import Group


class GroupMenuAccess(Base):
    __tablename__ = "group_menu_access"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)

    group_id: Mapped[int] = mapped_column(ForeignKey("groups.id", ondelete="CASCADE"), nullable=False)

    page_id: Mapped[int] = mapped_column(ForeignKey("menu_pages.id", ondelete="CASCADE"), nullable=False)

    can_view: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    
    can_add: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    
    can_edit: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    
    can_delete: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    
    # Relationships
    group: Mapped["Group"] = relationship("Group", back_populates="menu_access")
    page: Mapped["MenuPage"] = relationship("MenuPage", back_populates="group_access")
    
    __table_args__ = (
        UniqueConstraint("group_id", "page_id", name="uq_group_page_access"),
    )

    









    