from fastapi import APIRouter, Depends
from ...database.mongo import get_database
from ...core.dependencies import get_current_user
from .schemas import (
    RegisterUserRequest, RegisterHelperRequest, LoginRequest,
    TokenResponse, RefreshRequest, ForgotPasswordRequest,
    ChangePasswordRequest, UpdateFcmTokenRequest
)
from . import service

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/register-user", response_model=TokenResponse, status_code=201)
async def register_user(data: RegisterUserRequest, db=Depends(get_database)):
    return await service.register_user(db, data)


@router.post("/register-helper", response_model=TokenResponse, status_code=201)
async def register_helper(data: RegisterHelperRequest, db=Depends(get_database)):
    return await service.register_helper(db, data)


@router.post("/login", response_model=TokenResponse)
async def login(data: LoginRequest, db=Depends(get_database)):
    return await service.login(db, data)


@router.post("/refresh", response_model=TokenResponse)
async def refresh(data: RefreshRequest, db=Depends(get_database)):
    return await service.refresh_tokens(db, data.refresh_token)


@router.post("/forgot-password")
async def forgot_password(data: ForgotPasswordRequest, db=Depends(get_database)):
    # In production, send a real email. For now, return success.
    return {"message": "If that email exists, a reset link has been sent."}


@router.post("/change-password")
async def change_password(
    data: ChangePasswordRequest,
    payload: dict = Depends(get_current_user),
    db=Depends(get_database),
):
    await service.change_password(
        db, payload["user_id"], payload["role"],
        data.old_password, data.new_password
    )
    return {"message": "Password changed successfully"}


@router.put("/fcm-token")
async def update_fcm_token(
    data: UpdateFcmTokenRequest,
    payload: dict = Depends(get_current_user),
    db=Depends(get_database),
):
    await service.update_fcm_token(db, payload["user_id"], payload["role"], data.fcm_token)
    return {"message": "FCM token updated"}
