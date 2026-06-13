"""
AI-Matched Networking Events - Module 5.
"""
from typing import List, Dict, Any, Optional
from sqlalchemy.orm import Session
from app.models.event import Event, EventMatch
from app.models.user import User
from app.services.openai_service import OpenAIService
from app.schemas.event import EventMatchResponse, EventResponse
import logging
from datetime import datetime

logger = logging.getLogger(__name__)


class EventMatchingService:
    """Service for matching users to networking events."""
    
    def __init__(self, db: Session, openai_service: OpenAIService):
        self.db = db
        self.openai_service = openai_service
    
    def find_event_matches(
        self,
        user_id: str,
        limit: int = 10
    ) -> List[EventMatchResponse]:
        """Find matching events for a user."""
        
        user = self.db.query(User).filter(User.id == user_id).first()
        if not user:
            return []
        
        # Get user profile/preferences
        user_expertise = []
        user_goals = []
        if user.opt_in_profile_data:
            user_expertise = user.opt_in_profile_data.get("expertise", [])
            user_goals = user.opt_in_profile_data.get("goals", [])
        
        # Get upcoming events
        upcoming_events = self.db.query(Event).filter(
            Event.status == "scheduled",
            Event.start_time > datetime.utcnow()
        ).order_by(Event.start_time).limit(50).all()
        
        matches = []
        
        for event in upcoming_events:
            match_score = self._calculate_match_score(
                user_expertise=user_expertise,
                user_goals=user_goals,
                event=event
            )
            
            if match_score > 30:  # Minimum threshold
                # Check if match already exists
                existing_match = self.db.query(EventMatch).filter(
                    EventMatch.event_id == event.id,
                    EventMatch.user_id == user_id
                ).first()
                
                if not existing_match:
                    # Create match
                    match = EventMatch(
                        event_id=event.id,
                        user_id=user_id,
                        match_score=match_score,
                        match_reason=self._generate_match_reason(user_expertise, user_goals, event),
                        status="pending"
                    )
                    self.db.add(match)
                else:
                    match = existing_match
                    match.match_score = match_score
                
                matches.append(match)
        
        self.db.commit()
        
        # Generate icebreakers for top matches
        top_matches = sorted(matches, key=lambda x: x.match_score, reverse=True)[:limit]
        
        results = []
        for match in top_matches:
            # Get other matched users for group sessions
            other_matches = self.db.query(EventMatch).filter(
                EventMatch.event_id == match.event_id,
                EventMatch.user_id != user_id,
                EventMatch.status == "accepted"
            ).limit(5).all()
            
            matched_profiles = []
            for other_match in other_matches:
                other_user = self.db.query(User).filter(User.id == other_match.user_id).first()
                if other_user and other_user.opt_in_profile_data:
                    matched_profiles.append({
                        "name": other_user.full_name or other_user.email.split("@")[0],
                        "title": other_user.opt_in_profile_data.get("title"),
                        "expertise": other_user.opt_in_profile_data.get("expertise", [])
                    })
            
            # Generate icebreaker
            icebreaker = None
            if matched_profiles:
                try:
                    user_profile = {
                        "name": user.full_name or user.email.split("@")[0],
                        "title": user.opt_in_profile_data.get("title") if user.opt_in_profile_data else None
                    }
                    icebreaker = self.openai_service.generate_icebreaker(
                        user_profile=user_profile,
                        matched_profiles=matched_profiles,
                        event_context=match.event.description
                    )
                except Exception as e:
                    logger.error(f"Error generating icebreaker: {e}")
            
            results.append(EventMatchResponse(
                event=EventResponse(
                    id=match.event.id,
                    name=match.event.name,
                    description=match.event.description,
                    event_type=match.event.event_type,
                    start_time=match.event.start_time,
                    end_time=match.event.end_time,
                    status=match.event.status,
                    match_score=match.match_score
                ),
                match_score=match.match_score,
                match_reason=match.match_reason,
                matched_group=match.matched_group,
                icebreaker=icebreaker
            ))
        
        return results
    
    def _calculate_match_score(
        self,
        user_expertise: List[str],
        user_goals: List[str],
        event: Event
    ) -> int:
        """Calculate match score (0-100)."""
        
        score = 0
        
        # Check expertise alignment
        event_criteria = event.matching_criteria or {}
        event_expertise = event_criteria.get("expertise", [])
        
        if event_expertise and user_expertise:
            matching_expertise = set(e.lower() for e in event_expertise) & set(e.lower() for e in user_expertise)
            if matching_expertise:
                score += min(len(matching_expertise) * 20, 50)
        
        # Check goals alignment
        event_goals = event_criteria.get("goals", [])
        if event_goals and user_goals:
            matching_goals = set(g.lower() for g in event_goals) & set(g.lower() for g in user_goals)
            if matching_goals:
                score += min(len(matching_goals) * 15, 30)
        
        # Base score for any upcoming event
        score += 20
        
        return min(score, 100)
    
    def _generate_match_reason(
        self,
        user_expertise: List[str],
        user_goals: List[str],
        event: Event
    ) -> str:
        """Generate human-readable match reason."""
        
        reasons = []
        
        event_criteria = event.matching_criteria or {}
        event_expertise = event_criteria.get("expertise", [])
        
        if event_expertise and user_expertise:
            matching = set(e.lower() for e in event_expertise) & set(e.lower() for e in user_expertise)
            if matching:
                reasons.append(f"Shared expertise in {', '.join(list(matching)[:2])}")
        
        event_goals = event_criteria.get("goals", [])
        if event_goals and user_goals:
            matching = set(g.lower() for g in event_goals) & set(g.lower() for g in user_goals)
            if matching:
                reasons.append(f"Aligned goals: {', '.join(list(matching)[:2])}")
        
        if not reasons:
            reasons.append("Networking opportunity")
        
        return ". ".join(reasons)

