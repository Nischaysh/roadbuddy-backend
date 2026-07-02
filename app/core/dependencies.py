from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from .security import decode_token
from ..database.mongo import get_database

security = HTTPBearer()


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db=Depends(get_database),
):
    token = credentials.credentials
    payload = decode_token(token)
    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
        )
    return payload


async def get_current_user_role(payload: dict = Depends(get_current_user)) -> str:
    return payload.get("role", "")


async def require_user(payload: dict = Depends(get_current_user)):
    if payload.get("role") != "USER":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access restricted to users only",
        )
    return payload


async def require_helper(payload: dict = Depends(get_current_user)):
    if payload.get("role") != "HELPER":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access restricted to helpers only",
        )
    return payload
