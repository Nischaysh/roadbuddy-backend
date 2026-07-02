from pydantic import BaseModel
from typing import Optional, List


class UpdateHelperRequest(BaseModel):
    full_name: Optional[str] = None
    phone: Optional[str] = None
    profile_image: Optional[str] = None
    vehicle_type: Optional[str] = None
    expertise: Optional[List[str]] = None


class LocationUpdate(BaseModel):
    latitude: float
    longitude: float
