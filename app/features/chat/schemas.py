from pydantic import BaseModel
from typing import Optional
from enum import Enum


class MessageType(str, Enum):
    TEXT = "TEXT"
    IMAGE = "IMAGE"
    LOCATION = "LOCATION"


class SendMessageSchema(BaseModel):
    chat_id: str
    receiver_id: str
    message: str
    message_type: MessageType = MessageType.TEXT
