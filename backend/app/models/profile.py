"""
Profile and data source models.
"""
from sqlalchemy import Column, String, DateTime, Float, ForeignKey, Text, Boolean, ARRAY
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.core.database import Base
import uuid


class Profile(Base):
    """Professional profile model."""
    
    __tablename__ = "profiles"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    
    # Basic info
    name = Column(String, nullable=False, index=True)
    title = Column(String, nullable=True)
    company = Column(String, nullable=True, index=True)
    location = Column(String, nullable=True)
    
    # Expertise (array of strings)
    expertise = Column(ARRAY(String), default=[])
    
    # Contact info (only public/consented)
    contact_info = Column(JSONB, default={
        "email": None,
        "website": "",
        "linkedin": "",
        "github": "",
        "twitter": ""
    })
    
    # Networking opportunities
    networking_opportunities = Column(JSONB, default={
        "warm_intro": False,
        "opt_in_profile": False,
        "event_match": False
    })
    
    # Data quality
    confidence_score = Column(Float, default=0.0, index=True)
    last_verified_at = Column(DateTime(timezone=True), nullable=True)
    
    # Metadata
    metadata = Column(JSONB, default={})
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    sources = relationship("ProfileSource", back_populates="profile", cascade="all, delete-orphan")
    
    # Opt-out support
    opt_out_requested = Column(Boolean, default=False)
    opt_out_processed_at = Column(DateTime(timezone=True), nullable=True)


class ProfileSource(Base):
    """Source of profile data (for verification and compliance)."""
    
    __tablename__ = "profile_sources"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    profile_id = Column(String, ForeignKey("profiles.id", ondelete="CASCADE"), nullable=False)
    
    # Source information
    source_type = Column(String, nullable=False)  # github, blog, conference, user_upload, etc.
    source_url = Column(String, nullable=False)  # MUST have URL
    source_data = Column(JSONB, default={})  # Raw data from source
    
    # Verification
    verified = Column(Boolean, default=False)
    verification_date = Column(DateTime(timezone=True), nullable=True)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    profile = relationship("Profile", back_populates="sources")

