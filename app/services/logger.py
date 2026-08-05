from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.user_logs_model import UserLog
from app.utils.date import utcnow

async def log_action(
    db: AsyncSession,
    user_id : Optional[int],
    action : str,
    details : Optional[str] = None,
    ip_address : Optional[str] = None
) -> UserLog:
    log = UserLog(
        user_id=user_id,
        action = action,
        details = details,
        ip_address=ip_address,
        created_at = utcnow()
    )

    db.add(log)
    await db.flush()
    return log

