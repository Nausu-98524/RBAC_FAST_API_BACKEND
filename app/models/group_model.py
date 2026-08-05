from datetime import datetime, date, timezone
from sqlalchemy import (
    Integer, String, Boolean, DateTime, Date, Text, ForeignKey, UniqueConstraint
)
from sqlalchemy.orm import  relationship, Mapped, mapped_column
from  typing import List, Optional, TYPE_CHECKING
from app.db.base_class import Base
from app.utils.date import utcnow

if TYPE_CHECKING:
    from app.models.group_menu_access_model import GroupMenuAccess
    from app.models.user_logs_model import UserLog
    from app.models.user_menu_access_model import UserMenuAccess
    from app.models.user_model import User



class Group(Base):
    __tablename__ = 'groups'

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True, autoincrement=True
    )
    name : Mapped[str] = mapped_column(String(100), unique = True, nullable = False)


    is_active : Mapped[bool] = mapped_column(Boolean, default = True, nullable = False)

    created_by_id: Mapped[Optional[int]] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"), nullable = True)

    created_at : Mapped[datetime] = mapped_column(DateTime, default=utcnow(), nullable = False)

    modified_by_id: Mapped[Optional[int]] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"), nullable  =True)

    modified_at : Mapped[datetime] = mapped_column(
        DateTime,
        default = utcnow(),
        onupdate = utcnow(),
        nullable = False
    )

    #RELATIONSHIPS

    users: Mapped[List["User"]] = relationship(
        "User", 
        back_populates="group", 
        foreign_keys="[User.group_id]"
    )
    creator: Mapped[Optional["User"]] = relationship(
        "User", 
        foreign_keys=[created_by_id], 
        remote_side="User.id"
    )
    modifier: Mapped[Optional["User"]] = relationship(
        "User", 
        foreign_keys=[modified_by_id], 
        remote_side="User.id"
    )
    menu_access: Mapped[List["GroupMenuAccess"]] = relationship(
        "GroupMenuAccess", 
        back_populates="group", 
        cascade="all, delete-orphan"
    )

    





    