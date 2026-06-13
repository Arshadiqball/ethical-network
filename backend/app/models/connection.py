"""
Connection and relationship models.
"""
from sqlalchemy import Column, String, DateTime, Float, ForeignKey, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.core.database import Base
import uuid


class Connection(Base):
    """User-uploaded contact/connection."""
    
    __tablename__ = "connections"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    
    # Contact info
    name = Column(String, nullable=False)
    email = Column(String, nullable=True)
    title = Column(String, nullable=True)
    company = Column(String, nullable=True)
    
    # Relationship metadata
    relationship_type = Column(String, default="KNOWS")  # KNOWS, COLLEAGUE, FRIEND, etc.
    relationship_strength = Column(Float, default=1.0)  # 0.0-1.0
    notes = Column(Text, nullable=True)
    
    # Source
    source = Column(String, default="user_upload")  # user_upload, csv_import, oauth
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

