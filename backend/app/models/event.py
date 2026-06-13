"""
Event and matching models.
"""
from sqlalchemy import Column, String, DateTime, ForeignKey, Text, Boolean, Integer
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.core.database import Base
import uuid


class Event(Base):
    """Networking event."""
    
    __tablename__ = "events"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    
    # Event details
    name = Column(String, nullable=False)
    description = Column(Text, nullable=True)
    event_type = Column(String, nullable=False)  # virtual, in_person, hybrid
    start_time = Column(DateTime(timezone=True), nullable=False)
    end_time = Column(DateTime(timezone=True), nullable=True)
    
    # Matching criteria
    matching_criteria = Column(JSONB, default={})  # expertise, goals, etc.
    
    # Status
    status = Column(String, default="scheduled")  # scheduled, active, completed, cancelled
    
    # Metadata
    metadata = Column(JSONB, default={})
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())


class EventMatch(Base):
    """User-event match."""
    
    __tablename__ = "event_matches"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    event_id = Column(String, ForeignKey("events.id", ondelete="CASCADE"), nullable=False, index=True)
    user_id = Column(String, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    
    # Match details
    match_score = Column(Integer, nullable=False)  # 0-100
    match_reason = Column(Text, nullable=True)
    matched_group = Column(String, nullable=True)  # Group ID for group sessions
    
    # Status
    status = Column(String, default="pending")  # pending, accepted, declined, attended
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    event = relationship("Event")

