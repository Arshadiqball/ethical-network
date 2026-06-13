"""
Profile management endpoints.
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models.profile import Profile
from app.schemas.profile import ProfileResponse, ProfileCreate
from typing import List

router = APIRouter()


@router.get("/{profile_id}", response_model=ProfileResponse)
async def get_profile(
    profile_id: str,
    db: Session = Depends(get_db)
):
    """Get a profile by ID."""
    
    profile = db.query(Profile).filter(Profile.id == profile_id).first()
    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found")
    
    # Convert to response format
    from app.schemas.profile import ProfileSourceResponse, ContactInfo, NetworkingOpportunities
    
    sources = [ProfileSourceResponse(
        id=s.id,
        source_type=s.source_type,
        source_url=s.source_url,
        verified=s.verified,
        verification_date=s.verification_date
    ) for s in profile.sources]
    
    return ProfileResponse(
        profile_id=profile.id,
        name=profile.name,
        title=profile.title,
        company=profile.company,
        location=profile.location,
        expertise=profile.expertise or [],
        contacts=ContactInfo(**profile.contact_info) if profile.contact_info else ContactInfo(),
        networking_opportunities=NetworkingOpportunities(**profile.networking_opportunities) if profile.networking_opportunities else NetworkingOpportunities(),
        confidence_score=profile.confidence_score,
        sources=sources,
        last_verified_at=profile.last_verified_at
    )


@router.post("/opt-out/{profile_id}")
async def request_profile_opt_out(
    profile_id: str,
    db: Session = Depends(get_db)
):
    """Request opt-out for a profile (GDPR compliance)."""
    
    profile = db.query(Profile).filter(Profile.id == profile_id).first()
    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found")
    
    profile.opt_out_requested = True
    
    db.commit()
    
    return {"message": "Opt-out request received. Profile will be processed for removal."}

