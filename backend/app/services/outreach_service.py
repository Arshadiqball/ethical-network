"""
Contextual Outreach Assistant - Module 3.
"""
from typing import Dict, Any, Optional
from sqlalchemy.orm import Session
from app.models.profile import Profile, ProfileSource
from app.services.openai_service import OpenAIService
from app.services.github_service import GitHubService
from app.schemas.outreach import OutreachResponse
import logging

logger = logging.getLogger(__name__)


class OutreachService:
    """Service for generating contextual outreach messages."""
    
    def __init__(self, db: Session, openai_service: OpenAIService):
        self.db = db
        self.openai_service = openai_service
        self.github_service = GitHubService()
    
    def generate_outreach(
        self,
        target_profile_id: str,
        user_intent: str,
        user_context: Optional[str],
        tone: str = "professional"
    ) -> OutreachResponse:
        """Generate personalized outreach message."""
        
        # Get target profile
        profile = self.db.query(Profile).filter(Profile.id == target_profile_id).first()
        if not profile:
            raise ValueError(f"Profile {target_profile_id} not found")
        
        # Get recent activity from public sources
        recent_activity = self._get_recent_public_activity(profile)
        
        # Build profile dict
        profile_dict = {
            "name": profile.name,
            "title": profile.title,
            "company": profile.company,
            "location": profile.location,
            "expertise": profile.expertise or [],
            "contacts": profile.contact_info or {}
        }
        
        # Generate message using OpenAI
        result = self.openai_service.generate_outreach_message(
            target_profile=profile_dict,
            user_intent=user_intent,
            user_context=user_context,
            recent_activity=recent_activity,
            tone=tone
        )
        
        # Determine best contact method
        contacts = profile.contact_info or {}
        contact_method = "linkedin"
        if contacts.get("email"):
            contact_method = "email"
        elif contacts.get("website"):
            contact_method = "website"
        elif contacts.get("linkedin"):
            contact_method = "linkedin"
        
        return OutreachResponse(
            personalized_message=result.get("personalized_message", ""),
            subject_line=result.get("subject_line"),
            talking_points=result.get("talking_points", []),
            follow_up_suggestion=result.get("follow_up_suggestion"),
            contact_method=contact_method,
            confidence_score=result.get("confidence_score", 0.7)
        )
    
    def _get_recent_public_activity(self, profile: Profile) -> Optional[Dict[str, Any]]:
        """Get recent public activity from sources."""
        
        activity_summary = []
        
        # Check GitHub activity
        github_url = None
        if profile.contact_info and profile.contact_info.get("github"):
            github_url = profile.contact_info["github"]
            github_username = github_url.split("/")[-1] if "/" in github_url else None
            
            if github_username:
                repos = self.github_service._get_user_repos(github_username, limit=5)
                if repos:
                    recent_repos = sorted(repos, key=lambda x: x.get("updated_at", ""), reverse=True)[:3]
                    for repo in recent_repos:
                        activity_summary.append(
                            f"Recently updated: {repo.get('name')} - {repo.get('description', '')}"
                        )
        
        # Check blog sources
        blog_sources = [s for s in profile.sources if s.source_type == "blog"]
        if blog_sources:
            activity_summary.append(f"Active blogger with {len(blog_sources)} published articles")
        
        if activity_summary:
            return {
                "summary": "\n".join(activity_summary[:5]),  # Limit to 5 items
                "source_count": len(activity_summary)
            }
        
        return None

