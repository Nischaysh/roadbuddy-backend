from pydantic import BaseModel, Field
from typing import Optional


class CreateRatingSchema(BaseModel):
    request_id: str
    helper_id: str
    rating: int = Field(..., ge=1, le=5)
    review: Optional[str] = None
