from pydantic import BaseModel
from typing import Optional
from enum import Enum


class ServiceType(str, Enum):
    FLAT_TYRE = "FLAT_TYRE"
    BATTERY_ISSUE = "BATTERY_ISSUE"
    FUEL_DELIVERY = "FUEL_DELIVERY"
    TOWING = "TOWING"
    ENGINE_ISSUE = "ENGINE_ISSUE"
    OTHER = "OTHER"


class CreateRequestSchema(BaseModel):
    service_type: ServiceType
    issue_description: str
    latitude: float
    longitude: float
    address: str


class UpdateRequestStatusSchema(BaseModel):
    pass
