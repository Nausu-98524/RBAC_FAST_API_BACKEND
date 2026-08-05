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


class UserLog(Base):
    __tablename__ = "user_logs"

    id: Mapped[int] = mapped_column(Integer, primary_key = True, autoincrement=True)

    user_id : Mapped[Optional[int]] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"), nullable = True)

    action : Mapped[str] = mapped_column(String(255), nullable = False)

    details: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    
    ip_address: Mapped[Optional[str]] = mapped_column(String(45), nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow, nullable=False)


    # Relationships
    user: Mapped[Optional["User"]] = relationship("User", back_populates="logs")
    



    