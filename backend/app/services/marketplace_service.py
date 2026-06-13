"""
Opt-In Network Marketplace - Module 4.
"""
from typing import List, Dict, Any, Optional
from sqlalchemy.orm import Session
from app.models.user import User
from app.models.profile import Profile
from app.schemas.profile import ProfileResponse, ProfileSourceResponse
import logging

logger = logging.getLogger(__name__)


class MarketplaceService:
    """Service for opt-in network marketplace."""
    
    def __init__(self, db: Session):
        self.db = db
    
    def get_opt_in_profiles(
        self,
        expertise_keywords: Optional[List[str]] = None,
        interests: Optional[List[str]] = None,
        availability_types: Optional[List[str]] = None,
        limit: int = 20
    ) -> List[ProfileResponse]:
        """Get opt-in profiles matching criteria."""
        
        # Only get users who explicitly opted in
        query = self.db.query(User).filter(
            User.opt_in_to_marketplace == True,
            User.is_active == True
        )
        
        user_ids = [user.id for user in query.all()]
        
        if not user_ids:
            return []
        
        # Get profiles for opted-in users
        # In a real implementation, you'd link User to Profile
        # For now, we'll search profiles and match by user preferences
        
        profiles = []
        for user_id in user_ids:
            user = self.db.query(User).filter(User.id == user_id).first()
            if not user or not user.opt_in_profile_data:
                continue
            
            profile_data = user.opt_in_profile_data
            
            # Check if matches criteria
            if expertise_keywords:
                user_expertise = profile_data.get("expertise", [])
                if not any(kw.lower() in [e.lower() for e in user_expertise] for kw in expertise_keywords):
                    continue
            
            if interests:
                user_interests = profile_data.get("interests", [])
                if not any(interest.lower() in [i.lower() for i in user_interests] for interest in interests):
                    continue
            
            if availability_types:
                user_availability = profile_data.get("availability", [])
                if not any(avail in user_availability for avail in availability_types):
                    continue
            
            # Create profile response
            profile = Profile(
                id=user.id,
                name=user.full_name or user.email.split("@")[0],
                title=profile_data.get("title"),
                company=profile_data.get("company"),
                location=profile_data.get("location"),
                expertise=profile_data.get("expertise", []),
                contact_info={
                    "email": None,  # Never expose email unless explicitly public
                    "website": profile_data.get("website", ""),
                    "linkedin": profile_data.get("linkedin", ""),
                    "github": profile_data.get("github", ""),
                    "twitter": profile_data.get("twitter", "")
                },
                networking_opportunities={
                    "warm_intro": False,
                    "opt_in_profile": True,
                    "event_match": True
                },
                confidence_score=1.0,  # High confidence for opt-in data
                metadata={
                    "availability": profile_data.get("availability", []),
                    "interests": profile_data.get("interests", []),
                    "goals": profile_data.get("goals", []),
                    "preferred_contact": profile_data.get("preferred_contact", "linkedin")
                }
            )
            
            profiles.append(self._profile_to_response(profile))
        
        # Sort by relevance (could be enhanced with ML)
        profiles.sort(key=lambda x: x.confidence_score, reverse=True)
        
        return profiles[:limit]
    
    def update_user_opt_in_profile(
        self,
        user_id: str,
        profile_data: Dict[str, Any]
    ) -> bool:
        """Update user's opt-in profile."""
        
        user = self.db.query(User).filter(User.id == user_id).first()
        if not user:
            return False
        
        # Validate profile data
        validated_data = {
            "title": profile_data.get("title"),
            "company": profile_data.get("company"),
            "location": profile_data.get("location"),
            "expertise": profile_data.get("expertise", []),
            "interests": profile_data.get("interests", []),
            "availability": profile_data.get("availability", []),  # mentorship, hiring, consulting
            "goals": profile_data.get("goals", []),
            "website": profile_data.get("website", ""),
            "linkedin": profile_data.get("linkedin", ""),
            "github": profile_data.get("github", ""),
            "twitter": profile_data.get("twitter", ""),
            "preferred_contact": profile_data.get("preferred_contact", "linkedin")
        }
        
        user.opt_in_profile_data = validated_data
        user.opt_in_to_marketplace = True
        
        try:
            self.db.commit()
            return True
        except Exception as e:
            logger.error(f"Error updating opt-in profile: {e}")
            self.db.rollback()
            return False
    
    def opt_out_user(self, user_id: str) -> bool:
        """Opt user out of marketplace."""
        
        user = self.db.query(User).filter(User.id == user_id).first()
        if not user:
            return False
        
        user.opt_in_to_marketplace = False
        user.opt_in_profile_data = {}
        
        try:
            self.db.commit()
            return True
        except Exception as e:
            logger.error(f"Error opting out user: {e}")
            self.db.rollback()
            return False
    
    def _profile_to_response(self, profile: Profile) -> ProfileResponse:
        """Convert profile to response format."""
        sources = [ProfileSourceResponse(
            id=s.id,
            source_type=s.source_type,
            source_url=s.source_url,
            verified=s.verified,
            verification_date=s.verification_date
        ) for s in profile.sources]
        
        from app.schemas.profile import ContactInfo, NetworkingOpportunities
        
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

