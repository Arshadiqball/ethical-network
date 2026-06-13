"""
Public Expertise Graph - Module 2.
Discovers experts from public sources only.
"""
from typing import List, Dict, Any, Optional
from sqlalchemy.orm import Session
from app.models.profile import Profile, ProfileSource
from app.services.github_service import GitHubService
from app.services.blog_scraper import BlogScraper
import logging
from datetime import datetime

logger = logging.getLogger(__name__)


class ExpertiseGraphService:
    """Service for discovering experts from public sources."""
    
    def __init__(self, db: Session):
        self.db = db
        self.github_service = GitHubService()
        self.blog_scraper = BlogScraper()
    
    def discover_experts(
        self,
        expertise_keywords: List[str],
        domain: Optional[str] = None,
        min_confidence: float = 0.6
    ) -> List[Dict[str, Any]]:
        """Discover experts by expertise from public sources."""
        
        all_profiles = []
        
        # Search GitHub
        github_profiles = self.github_service.search_by_expertise(
            keywords=expertise_keywords,
            domain=domain
        )
        
        for gh_profile in github_profiles:
            profile = self._create_or_update_profile_from_github(gh_profile)
            if profile and profile.confidence_score >= min_confidence:
                all_profiles.append(self._profile_to_dict(profile))
        
        # Search blogs and personal websites (if domain provided)
        if domain:
            blog_profiles = self.blog_scraper.discover_from_domain(
                domain=domain,
                keywords=expertise_keywords
            )
            
            for blog_profile in blog_profiles:
                profile = self._create_or_update_profile_from_blog(blog_profile)
                if profile and profile.confidence_score >= min_confidence:
                    all_profiles.append(self._profile_to_dict(profile))
        
        # Sort by confidence and relevance
        all_profiles.sort(key=lambda x: x.get("confidence_score", 0.0), reverse=True)
        
        return all_profiles[:50]  # Return top 50
    
    def _create_or_update_profile_from_github(self, gh_data: Dict[str, Any]) -> Optional[Profile]:
        """Create or update profile from GitHub data."""
        try:
            # Check if profile exists by GitHub URL
            github_url = gh_data.get("html_url", "")
            existing_source = self.db.query(ProfileSource).filter(
                ProfileSource.source_url == github_url
            ).first()
            
            if existing_source:
                profile = existing_source.profile
            else:
                # Create new profile
                profile = Profile(
                    name=gh_data.get("name") or gh_data.get("login", "Unknown"),
                    title=None,  # GitHub doesn't provide title
                    company=None,
                    location=gh_data.get("location"),
                    expertise=gh_data.get("expertise", []),
                    contact_info={
                        "email": None,  # Never guess emails
                        "website": gh_data.get("blog") or "",
                        "linkedin": "",
                        "github": github_url,
                        "twitter": gh_data.get("twitter_username") or ""
                    },
                    confidence_score=gh_data.get("confidence_score", 0.7),
                    last_verified_at=datetime.utcnow()
                )
                self.db.add(profile)
                self.db.flush()
            
            # Add/update source
            if not existing_source:
                source = ProfileSource(
                    profile_id=profile.id,
                    source_type="github",
                    source_url=github_url,
                    source_data=gh_data,
                    verified=True,
                    verification_date=datetime.utcnow()
                )
                self.db.add(source)
            
            self.db.commit()
            return profile
            
        except Exception as e:
            logger.error(f"Error creating profile from GitHub: {e}")
            self.db.rollback()
            return None
    
    def _create_or_update_profile_from_blog(self, blog_data: Dict[str, Any]) -> Optional[Profile]:
        """Create or update profile from blog/website data."""
        try:
            source_url = blog_data.get("source_url", "")
            if not source_url:
                return None
            
            existing_source = self.db.query(ProfileSource).filter(
                ProfileSource.source_url == source_url
            ).first()
            
            if existing_source:
                profile = existing_source.profile
            else:
                profile = Profile(
                    name=blog_data.get("name", "Unknown"),
                    title=blog_data.get("title"),
                    company=blog_data.get("company"),
                    location=blog_data.get("location"),
                    expertise=blog_data.get("expertise", []),
                    contact_info={
                        "email": None,
                        "website": source_url,
                        "linkedin": blog_data.get("linkedin", ""),
                        "github": blog_data.get("github", ""),
                        "twitter": blog_data.get("twitter", "")
                    },
                    confidence_score=blog_data.get("confidence_score", 0.6),
                    last_verified_at=datetime.utcnow()
                )
                self.db.add(profile)
                self.db.flush()
            
            if not existing_source:
                source = ProfileSource(
                    profile_id=profile.id,
                    source_type="blog",
                    source_url=source_url,
                    source_data=blog_data,
                    verified=True,
                    verification_date=datetime.utcnow()
                )
                self.db.add(source)
            
            self.db.commit()
            return profile
            
        except Exception as e:
            logger.error(f"Error creating profile from blog: {e}")
            self.db.rollback()
            return None
    
    def _profile_to_dict(self, profile: Profile) -> Dict[str, Any]:
        """Convert profile to standard format."""
        sources = [{
            "id": s.id,
            "source_type": s.source_type,
            "source_url": s.source_url,
            "verified": s.verified
        } for s in profile.sources]
        
        return {
            "profile_id": profile.id,
            "name": profile.name,
            "title": profile.title,
            "company": profile.company,
            "location": profile.location,
            "expertise": profile.expertise or [],
            "contacts": profile.contact_info or {},
            "networking_opportunities": profile.networking_opportunities or {},
            "confidence_score": profile.confidence_score,
            "sources": sources,
            "last_verified_at": profile.last_verified_at.isoformat() if profile.last_verified_at else None
        }

