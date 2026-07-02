from pydantic import BaseModel


class LocationUpdateSchema(BaseModel):
    request_id: str
    latitude: float
    longitude: float
