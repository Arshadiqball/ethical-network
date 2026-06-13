"""
AI-Matched Networking Events endpoints - Module 5.
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models.user import User
from app.services.event_matching_service import EventMatchingService
from app.services.openai_service import OpenAIService
from app.schemas.event import EventMatchResponse, EventCreate, EventResponse
from app.models.event import Event
from typing import List

router = APIRouter()


def get_current_user(db: Session = Depends(get_db)) -> User:
    """Get current user."""
    user = db.query(User).first()
    if not user:
        raise HTTPException(status_code=401, detail="Authentication required")
    return user


def get_openai_service(user: User = Depends(get_current_user)) -> OpenAIService:
    """Get OpenAI service with user's API key."""
    if not user.openai_api_key_encrypted:
        raise HTTPException(
            status_code=400,
            detail="OpenAI API key not configured"
        )
    return OpenAIService(api_key=user.openai_api_key_encrypted)


@router.get("/matches", response_model=List[EventMatchResponse])
async def get_event_matches(
    limit: int = 10,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
    openai_service: OpenAIService = Depends(get_openai_service)
):
    """Get AI-matched networking events for user."""
    
    service = EventMatchingService(db=db, openai_service=openai_service)
    
    try:
        matches = service.find_event_matches(user_id=user.id, limit=limit)
        return matches
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/", response_model=EventResponse)
async def create_event(
    event_data: EventCreate,
    db: Session = Depends(get_db)
):
    """Create a new networking event."""
    
    event = Event(
        name=event_data.name,
        description=event_data.description,
        event_type=event_data.event_type,
        start_time=event_data.start_time,
        end_time=event_data.end_time,
        matching_criteria=event_data.matching_criteria or {}
    )
    
    db.add(event)
    db.commit()
    db.refresh(event)
    
    return EventResponse(
        id=event.id,
        name=event.name,
        description=event.description,
        event_type=event.event_type,
        start_time=event.start_time,
        end_time=event.end_time,
        status=event.status
    )

