"""Data models matching the EventReceived.v1 schema."""
from datetime import datetime
from typing import Any, Dict
from pydantic import BaseModel, Field


class EventReceived(BaseModel):
    """Event received model - matches interfaces/events/EventReceived.v1.schema.json"""
    event_id: str = Field(..., description="Unique identifier for the event")
    timestamp: datetime = Field(..., description="ISO 8601 timestamp when event was received")
    payload: Dict[str, Any] = Field(..., description="Event payload data")
