"""
Opt-In Network Marketplace endpoints - Module 4.
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models.user import User
from app.services.marketplace_service import MarketplaceService
from app.schemas.profile import ProfileResponse
from typing import List, Optional
from pydantic import BaseModel

router = APIRouter()


def get_current_user(db: Session = Depends(get_db)) -> User:
    """Get current user."""
    user = db.query(User).first()
    if not user:
        raise HTTPException(status_code=401, detail="Authentication required")
    return user


class OptInProfileUpdate(BaseModel):
    """Opt-in profile update schema."""
    title: Optional[str] = None
    company: Optional[str] = None
    location: Optional[str] = None
    expertise: List[str] = []
    interests: List[str] = []
    availability: List[str] = []  # mentorship, hiring, consulting
    goals: List[str] = []
    website: Optional[str] = None
    linkedin: Optional[str] = None
    github: Optional[str] = None
    twitter: Optional[str] = None
    preferred_contact: str = "linkedin"


@router.get("/profiles", response_model=List[ProfileResponse])
async def get_marketplace_profiles(
    expertise: Optional[List[str]] = Query(None, description="Filter by expertise"),
    interests: Optional[List[str]] = Query(None, description="Filter by interests"),
    availability: Optional[List[str]] = Query(None, description="Filter by availability types"),
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db)
):
    """Get opt-in marketplace profiles."""
    
    service = MarketplaceService(db=db)
    
    try:
        profiles = service.get_opt_in_profiles(
            expertise_keywords=expertise,
            interests=interests,
            availability_types=availability,
            limit=limit
        )
        return profiles
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/opt-in")
async def update_opt_in_profile(
    profile_data: OptInProfileUpdate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    """Update user's opt-in marketplace profile."""
    
    service = MarketplaceService(db=db)
    
    success = service.update_user_opt_in_profile(
        user_id=user.id,
        profile_data=profile_data.dict()
    )
    
    if not success:
        raise HTTPException(status_code=400, detail="Failed to update profile")
    
    return {"message": "Profile updated successfully", "opted_in": True}


@router.post("/opt-out")
async def opt_out(
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    """Opt out of marketplace."""
    
    service = MarketplaceService(db=db)
    
    success = service.opt_out_user(user_id=user.id)
    
    if not success:
        raise HTTPException(status_code=400, detail="Failed to opt out")
    
    return {"message": "Successfully opted out", "opted_in": False}

