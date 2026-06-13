"""
Outreach assistant schemas.
"""
from pydantic import BaseModel
from typing import Optional, List


class OutreachRequest(BaseModel):
    """Outreach request schema."""
    target_profile_id: str
    user_intent: str  # hire, partner, mentor, invest, collaborate
    user_context: Optional[str] = None  # Additional context about the user
    message_tone: str = "professional"  # professional, casual, friendly


class OutreachResponse(BaseModel):
    """Outreach response schema."""
    personalized_message: str
    subject_line: Optional[str] = None
    talking_points: List[str] = []
    follow_up_suggestion: Optional[str] = None
    contact_method: str  # email, linkedin, etc.
    confidence_score: float

