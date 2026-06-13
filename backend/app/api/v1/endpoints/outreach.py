"""
Contextual Outreach Assistant endpoints - Module 3.
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models.user import User
from app.services.outreach_service import OutreachService
from app.services.openai_service import OpenAIService
from app.schemas.outreach import OutreachRequest, OutreachResponse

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


@router.post("/generate", response_model=OutreachResponse)
async def generate_outreach(
    request: OutreachRequest,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
    openai_service: OpenAIService = Depends(get_openai_service)
):
    """Generate personalized outreach message."""
    
    service = OutreachService(db=db, openai_service=openai_service)
    
    try:
        result = service.generate_outreach(
            target_profile_id=request.target_profile_id,
            user_intent=request.user_intent,
            user_context=request.user_context,
            tone=request.message_tone
        )
        return result
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

