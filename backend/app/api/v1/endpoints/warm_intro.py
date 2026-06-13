"""
Warm Introduction Engine endpoints - Module 1.
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models.user import User
from app.services.warm_intro_service import WarmIntroService
from app.services.openai_service import OpenAIService
from app.schemas.connection import WarmIntroRequest, WarmIntroResponse
from typing import Optional

router = APIRouter()


def get_current_user(db: Session = Depends(get_db)) -> User:
    """Get current user (simplified - in production, use JWT auth)."""
    # TODO: Implement proper authentication
    # For now, return first user or create a demo user
    user = db.query(User).first()
    if not user:
        raise HTTPException(status_code=401, detail="Authentication required")
    return user


def get_openai_service(user: User = Depends(get_current_user)) -> OpenAIService:
    """Get OpenAI service with user's API key."""
    if not user.openai_api_key_encrypted:
        raise HTTPException(
            status_code=400,
            detail="OpenAI API key not configured. Please add your API key in settings."
        )
    # In production, decrypt the key
    return OpenAIService(api_key=user.openai_api_key_encrypted)


@router.post("/find", response_model=WarmIntroResponse)
async def find_warm_intro(
    request: WarmIntroRequest,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
    openai_service: OpenAIService = Depends(get_openai_service)
):
    """Find warm introduction path to a target."""
    
    service = WarmIntroService(db=db, openai_service=openai_service, user_id=user.id)
    
    try:
        result = service.find_warm_intro_path(
            target_profile_id=request.target_profile_id,
            target_name=request.target_name,
            target_company=request.target_company,
            purpose=request.introduction_purpose
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

