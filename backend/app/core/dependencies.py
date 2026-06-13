"""
Common dependencies for API endpoints.
"""
from fastapi import Depends, HTTPException
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models.user import User

# TODO: Implement proper JWT authentication
# For now, using simplified user lookup

def get_current_user(db: Session = Depends(get_db)) -> User:
    """Get current authenticated user."""
    # In production, decode JWT token and get user
    user = db.query(User).first()
    if not user:
        raise HTTPException(status_code=401, detail="Authentication required")
    return user

