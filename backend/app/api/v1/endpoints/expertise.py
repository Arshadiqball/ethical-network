"""
Public Expertise Graph endpoints - Module 2.
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.services.expertise_graph_service import ExpertiseGraphService
from app.schemas.profile import ProfileResponse
from typing import List, Optional

router = APIRouter()


@router.get("/discover", response_model=List[ProfileResponse])
async def discover_experts(
    expertise: List[str] = Query(..., description="Expertise keywords to search for"),
    domain: Optional[str] = Query(None, description="Optional domain to search (e.g., conference URL)"),
    min_confidence: float = Query(0.6, ge=0.0, le=1.0, description="Minimum confidence score"),
    db: Session = Depends(get_db)
):
    """Discover experts from public sources by expertise."""
    
    service = ExpertiseGraphService(db=db)
    
    try:
        profiles = service.discover_experts(
            expertise_keywords=expertise,
            domain=domain,
            min_confidence=min_confidence
        )
        return profiles
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

