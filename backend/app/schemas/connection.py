"""
Connection and warm introduction schemas.
"""
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


class ConnectionResponse(BaseModel):
    """Connection response schema."""
    id: str
    name: str
    email: Optional[str] = None
    title: Optional[str] = None
    company: Optional[str] = None
    relationship_type: str
    relationship_strength: float = Field(ge=0.0, le=1.0)
    
    class Config:
        from_attributes = True


class ConnectionCreate(BaseModel):
    """Connection creation schema."""
    name: str
    email: Optional[str] = None
    title: Optional[str] = None
    company: Optional[str] = None
    relationship_type: str = "KNOWS"
    relationship_strength: float = Field(default=1.0, ge=0.0, le=1.0)
    notes: Optional[str] = None


class MutualConnector(BaseModel):
    """Mutual connector schema."""
    id: str
    name: str
    title: Optional[str] = None
    company: Optional[str] = None
    user_relationship_strength: float
    target_relationship_strength: float
    combined_strength: float


class WarmIntroRequest(BaseModel):
    """Warm introduction request schema."""
    target_name: Optional[str] = None
    target_company: Optional[str] = None
    target_role: Optional[str] = None
    target_profile_id: Optional[str] = None
    introduction_purpose: str  # hire, partner, mentor, invest, etc.


class WarmIntroResponse(BaseModel):
    """Warm introduction response schema."""
    target_profile_id: Optional[str] = None
    target_name: str
    mutual_connectors: List[MutualConnector] = []
    recommended_connector: Optional[MutualConnector] = None
    intro_path: List[str] = []  # Path of IDs
    suggested_message: str
    confidence_score: float = Field(ge=0.0, le=1.0)

