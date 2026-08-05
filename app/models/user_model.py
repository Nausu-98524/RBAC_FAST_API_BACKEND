from datetime import datetime, date
from sqlalchemy import (
    Integer, String, Boolean, DateTime, Date, Text, ForeignKey
)
from sqlalchemy.orm import  relationship, Mapped, mapped_column
from  typing import List, Optional, TYPE_CHECKING
from app.db.base_class import Base
from app.utils.date import utcnow

if TYPE_CHECKING:
    from app.models.user_logs_model import UserLog
    from app.models.user_menu_access_model import UserMenuAccess
    from app.models.group_model import Group


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key = True, autoincrement=True)

    user_code : Mapped[str] = mapped_column(String(50), unique = True, nullable = False)

    username: Mapped[str] = mapped_column(String(100), nullable = False)

    email: Mapped[str] = mapped_column(String(255),
    unique = True, nullable = False)

    password_hash: Mapped[str] = mapped_column(String(255), nullable = False)

    group_id : Mapped[int] = mapped_column(ForeignKey("groups.id", ondelete="RESTRICT"), nullable = False)

    date_of_joining : Mapped[Optional[date]] = mapped_column(
        Date, nullable = True
    )

    mobile_no : Mapped[Optional[str]] = mapped_column(
        String(20), nullable = True
    )

    address : Mapped[Optional[str]] = mapped_column(Text, nullable = True)

    pin_code : Mapped[Optional[str]] = mapped_column(String(20), nullable = True)

    city : Mapped[Optional[str]] = mapped_column(String(100), nullable = True)

    is_active : Mapped[bool] = mapped_column(Boolean, default=True, nullable = True)

    created_at : Mapped[datetime] = mapped_column(DateTime, default=utcnow, nullable=False)

    updated_at : Mapped[datetime] = mapped_column(
        DateTime,
        default=utcnow,
        onupdate=utcnow,
        nullable=False
    )

    # Relationships
    group: Mapped["Group"] = relationship(
        "Group", 
        back_populates="users", 
        foreign_keys=[group_id]
    )
    menu_access_overrides: Mapped[List["UserMenuAccess"]] = relationship(
        "UserMenuAccess", 
        back_populates="user", 
        cascade="all, delete-orphan"
    )
    logs: Mapped[List["UserLog"]] = relationship(
        "UserLog", 
        back_populates="user", 
        cascade="all, delete-orphan"
    )









    