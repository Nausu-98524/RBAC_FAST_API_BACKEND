

from sqlalchemy import func
from sqlalchemy.orm import selectinload
from app.models.user_logs_model import UserLog
from app.models.user_model import User

from sqlalchemy import select
from fastapi import HTTPException
from app.services.permission_services import check_user_permission
from app.db.session import get_db
from sqlalchemy.ext.asyncio import AsyncSession
from app.api.deps import get_current_user
from fastapi import Depends
from typing import Optional
from fastapi import Query
from fastapi import status
from datetime import date, datetime, time
from app.core.responses import APIResponse
from fastapi import APIRouter
from app.schemas import UserLogResponse


router = APIRouter()

@router.get('/get-log-reports', response_model=APIResponse, status_code=status.HTTP_200_OK)
async def get_log_reports(
    page: int = Query(1, ge=1),
    limit : int = Query(10, ge=1),
    user_code : Optional[str] = Query(None),
    action: Optional[str] = Query(None),
    start_date : Optional[date] = Query(None),
    end_date : Optional[date] = Query(None),
    current_user = Depends(get_current_user),
    db : AsyncSession = Depends(get_db)
):
    """
    Get audit logs list. Requires view permission on '/user-log-report'.
    """

    #Check Permissions
    if not await check_user_permission(db, current_user, '/user-log-report', "view"):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have view permissions for User Log Report."
        )
    
    query = select(UserLog).options(selectinload(UserLog.user))

    #Filter by user_code
    if user_code:
        query = query.join(UserLog.user).where(User.user_code == user_code)
    
    # Filter by action
    if action:
        query = query.where(UserLog.action == action)

    # Filter by date range (start_date <= created_at <= end_date)
    if start_date:
        start_datetime = datetime.combine(start_date, time.min)
        query = query.where(UserLog.created_at >= start_datetime)
    
    if end_date:
        end_datetime = datetime.combine(end_date, time.max)
        query = query.where(UserLog.created_at <= end_datetime) 
    
    #Count total
    count_query = select(func.count()).select_from(query.subquery())
    count_result = await db.execute(count_query)
    total = count_result.scalar() or 0

    # Paginate and order by newest first
    offset = (page - 1) * limit
    query = query.order_by(UserLog.created_at.desc()).offset(offset).limit(limit)

    result = await db.execute(query)
    logs = result.scalars().all()

    # Map to schema response using list comprehension
    response_items = [
        UserLogResponse(
            id=log.id,
            user_id=log.user_id,
            user_name=log.user.username if log.user else "System/Seeder",
            user_code=log.user.user_code if log.user else None,
            action=log.action,
            details=log.details,
            ip_address=log.ip_address,
            created_at=log.created_at
        )
        for log in logs
    ]
        
    return APIResponse(
        success=True,
        message="Log reports retrieved successfully",
        data={
            "total": total,
            "page": page,
            "limit": limit,
            "items": response_items
        }
    )