from app.services.permission_services import check_user_permission
from app.schemas.auth_schemas import ResetPasswordRequest
from app.services.auth_services import get_password_hash
from app.schemas.auth_schemas import ChangePasswordRequest
from app.core.responses import APIResponse
from app.services.logger import log_action
from app.services.auth_services import create_access_token
from fastapi import status
from fastapi import HTTPException
from app.services.auth_services import verify_password
from sqlalchemy.orm import selectinload
from sqlalchemy import select, or_
from app.db.session import get_db
from app.models.user_model import User
from fastapi import Request,Depends, APIRouter
from sqlalchemy.ext.asyncio import AsyncSession
from app.schemas.auth_schemas import UserLoginResponse, UserLoginRequest
from app.schemas.user_schemas import UserResponse
from app.api.deps import get_current_user




router = APIRouter()

@router.post("/login", response_model=APIResponse)
async def login(
    request : Request,
    login_in : UserLoginRequest,
    db : AsyncSession = Depends(get_db)
):
    """
    Authenticate user and returns access token and navigation permissions tree.
    """

    # Find user by code and email, eager loading their group
    result = await db.execute(
        select(User)
        .options(selectinload(User.group))
        .where(
            or_(
                User.user_code == login_in.email_or_code,
                User.email == login_in.email_or_code
            )
        )
    )
    user = result.scalars().first()

    if not user or not verify_password(login_in.password, user.password_hash):
        raise HTTPException(
            status_code= status.HTTP_400_BAD_REQUEST,
            detail="Invalid credentials"
        )
    
    if not user.is_active:
        raise HTTPException(
            status_code = status.HTTP_400_BAD_REQUEST,
            detail="User account is inactive. Contact Administrator."
        )

    # Generate Access Token
    access_token = create_access_token(subject=user.id)

    # Get group name to pass
    group_name = user.group.name if user.group else "None"

    user_response = UserResponse(
        id = user.id,
        user_code = user.user_code,
        username = user.username,
        email = user.email,
        group_id = user.group_id,
        date_of_joining = user.date_of_joining,
        mobile_no = user.mobile_no,
        address = user.address,
        pin_code = user.pin_code,
        city = user.city,
        is_active = user.is_active,
        group_name = group_name,
        created_at = user.created_at,
        updated_at = user.updated_at
    )

    # Audit log
    await log_action(
        db,
        user_id=user.id,
        action="USER_LOGIN",
        details= f"User {user.username} logged in successfully.",
        ip_address=request.client.host if request.client else None
    )

    await db.commit()

    return APIResponse(
        success = True,
        message = "User logged in successfully",
        data = UserLoginResponse(
            access_token = access_token,
            token_type = "bearer",
            user = user_response
        )
    )

@router.post("/change-password")
async def chnage_password(
    request : Request,
    req_body : ChangePasswordRequest,
    current_user : User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Change password for currently authenticated user.
    """

    if not verify_password(req_body.old_password, current_user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Incorrect current password"
        )
    
    current_user.password_hash = get_password_hash(req_body.new_password)

    db.add(current_user)

    await log_action(
        db, 
        user_id=current_user.id,
        action="CHANGE_PASSWORD",
        details= f"User {current_user.username} changed their password successfully.",
        ip_address = request.client.host if request.client else None
    )
    
    await db.commit()
    
    return APIResponse(
        success=True,
        message="Password changed successfully"
    )

@router.post("/reset-password")
async def reset_password(
    request : Request,
    req_body : ResetPasswordRequest, 
    current_user : User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Forcibly reset password of a specific user. Requester must have permission for Reset Password page.
    """

    # Check if current user has permission on Reset Password page
    has_permission = await check_user_permission(db, current_user, "/reset-password", "edit")

    if not has_permission:
        raise HTTPException(
            status_code=status.HTTP_403_BAD_REQUEST,
            detail="You do not have permission to reset user passwords."
        )

    result = await db.execute(
        select(User)
        .where(
            or_(
                User.user_code == req_body.email_or_code,
                User.email == req_body.email_or_code
            )
        )
    )
    target_user = result.scalars().first()

    if not target_user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    target_user.password_hash = get_password_hash(req_body.new_password)

    db.add(target_user)

    await log_action(
        db,
        user_id=current_user.id,
        action="RESET_PASSWORD",
        details=f"Admin reset password for user {target_user.username} (Code: {target_user.user_code}).",
        ip_address=request.client.host if request.client else None
    )

    await db.commit()
    
    return APIResponse(
        success=True,
        message=f"Password reset successfully for user {target_user.username}."
    )