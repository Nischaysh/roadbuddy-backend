from fastapi import APIRouter, Depends
from ...database.mongo import get_database
from ...core.dependencies import get_current_user, require_user
from .schemas import CreateRatingSchema
from . import service

router = APIRouter(prefix="/ratings", tags=["Ratings"])


@router.post("/create", status_code=201)
async def create_rating(
    data: CreateRatingSchema,
    payload: dict = Depends(require_user),
    db=Depends(get_database),
):
    return await service.create_rating(db, payload["user_id"], data.model_dump())


@router.get("/helper/{helper_id}")
async def get_helper_ratings(helper_id: str, payload: dict = Depends(get_current_user), db=Depends(get_database)):
    return await service.get_helper_ratings(db, helper_id)
