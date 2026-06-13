"""
Event schemas.
"""
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime


class EventResponse(BaseModel):
    """Event response schema."""
    id: str
    name: str
    description: Optional[str] = None
    event_type: str
    start_time: datetime
    end_time: Optional[datetime] = None
    status: str
    match_score: Optional[int] = None
    
    class Config:
        from_attributes = True


class EventCreate(BaseModel):
    """Event creation schema."""
    name: str
    description: Optional[str] = None
    event_type: str
    start_time: datetime
    end_time: Optional[datetime] = None
    matching_criteria: Optional[dict] = None


class EventMatchResponse(BaseModel):
    """Event match response schema."""
    event: EventResponse
    match_score: int
    match_reason: Optional[str] = None
    matched_group: Optional[str] = None
    icebreaker: Optional[str] = None
    
    class Config:
        from_attributes = True

