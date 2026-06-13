"""
Profile schemas.
"""
from pydantic import BaseModel, Field, HttpUrl
from typing import Optional, List
from datetime import datetime


class ContactInfo(BaseModel):
    """Contact information schema."""
    email: Optional[str] = None
    website: Optional[str] = None
    linkedin: Optional[str] = None
    github: Optional[str] = None
    twitter: Optional[str] = None


class NetworkingOpportunities(BaseModel):
    """Networking opportunities schema."""
    warm_intro: bool = False
    opt_in_profile: bool = False
    event_match: bool = False


class ProfileSourceResponse(BaseModel):
    """Profile source response schema."""
    id: str
    source_type: str
    source_url: str
    verified: bool
    verification_date: Optional[datetime] = None
    
    class Config:
        from_attributes = True


class ProfileResponse(BaseModel):
    """Standard profile response schema."""
    profile_id: str
    name: str
    title: Optional[str] = None
    company: Optional[str] = None
    location: Optional[str] = None
    expertise: List[str] = []
    contacts: ContactInfo
    networking_opportunities: NetworkingOpportunities
    confidence_score: float = Field(ge=0.0, le=1.0)
    sources: List[ProfileSourceResponse] = []
    last_verified_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True


class ProfileCreate(BaseModel):
    """Profile creation schema."""
    name: str
    title: Optional[str] = None
    company: Optional[str] = None
    location: Optional[str] = None
    expertise: List[str] = []
    contacts: Optional[ContactInfo] = None
    source_type: str
    source_url: str

