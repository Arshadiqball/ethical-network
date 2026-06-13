"""
Data validation and confidence scoring utilities.
"""
from typing import Dict, Any, List, Optional
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


class DataValidator:
    """Validates and scores profile data."""
    
    @staticmethod
    def validate_profile_data(data: Dict[str, Any]) -> tuple[bool, List[str]]:
        """Validate profile data and return (is_valid, errors)."""
        errors = []
        
        # Must have name
        if not data.get("name"):
            errors.append("Name is required")
        
        # Must have at least one source URL
        sources = data.get("sources", [])
        if not sources:
            errors.append("At least one source URL is required")
        else:
            for source in sources:
                if not source.get("source_url"):
                    errors.append("All sources must have a source_url")
        
        # Contact info validation
        contacts = data.get("contacts", {})
        if contacts.get("email"):
            # Never guess emails - only use if explicitly provided
            if not contacts.get("email").startswith("http") and "@" not in contacts.get("email", ""):
                errors.append("Invalid email format")
        
        return len(errors) == 0, errors
    
    @staticmethod
    def calculate_confidence_score(
        profile_data: Dict[str, Any],
        sources: List[Dict[str, Any]]
    ) -> float:
        """Calculate confidence score (0.0-1.0) based on data quality."""
        
        score = 0.0
        
        # Source verification (40% weight)
        verified_sources = [s for s in sources if s.get("verified", False)]
        if verified_sources:
            score += 0.4 * min(len(verified_sources) / 2.0, 1.0)  # Max 0.4 for 2+ verified sources
        
        # Data completeness (30% weight)
        completeness = 0.0
        if profile_data.get("name"):
            completeness += 0.1
        if profile_data.get("title"):
            completeness += 0.1
        if profile_data.get("company"):
            completeness += 0.05
        if profile_data.get("expertise") and len(profile_data.get("expertise", [])) > 0:
            completeness += 0.05
        score += 0.3 * completeness
        
        # Source diversity (20% weight)
        source_types = set(s.get("source_type") for s in sources)
        if len(source_types) >= 2:
            score += 0.2  # Multiple source types increases confidence
        elif len(source_types) == 1:
            score += 0.1
        
        # Recency (10% weight)
        # Check if sources are recent (within last year)
        recent_count = 0
        for source in sources:
            verified_date = source.get("verification_date")
            if verified_date:
                try:
                    if isinstance(verified_date, str):
                        verified_date = datetime.fromisoformat(verified_date.replace('Z', '+00:00'))
                    days_old = (datetime.utcnow() - verified_date.replace(tzinfo=None)).days
                    if days_old < 365:
                        recent_count += 1
                except:
                    pass
        
        if recent_count > 0:
            score += 0.1 * min(recent_count / len(sources), 1.0)
        
        return min(score, 1.0)
    
    @staticmethod
    def cross_verify_data(
        primary_data: Dict[str, Any],
        secondary_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Cross-verify data from multiple sources."""
        
        verified = {}
        conflicts = []
        
        # Verify name
        if primary_data.get("name") and secondary_data.get("name"):
            if primary_data["name"].lower() == secondary_data["name"].lower():
                verified["name"] = primary_data["name"]
            else:
                conflicts.append("name")
        
        # Verify company
        if primary_data.get("company") and secondary_data.get("company"):
            if primary_data["company"].lower() == secondary_data["company"].lower():
                verified["company"] = primary_data["company"]
            else:
                conflicts.append("company")
        
        # Merge expertise (union)
        expertise = set()
        if primary_data.get("expertise"):
            expertise.update(primary_data["expertise"])
        if secondary_data.get("expertise"):
            expertise.update(secondary_data["expertise"])
        verified["expertise"] = list(expertise)
        
        return {
            "verified": verified,
            "conflicts": conflicts,
            "confidence_increase": len(conflicts) == 0
        }
    
    @staticmethod
    def reject_uncertain_data(
        profile_data: Dict[str, Any],
        min_confidence: float = 0.6
    ) -> bool:
        """Reject data that doesn't meet confidence threshold."""
        
        confidence = profile_data.get("confidence_score", 0.0)
        
        if confidence < min_confidence:
            logger.warning(f"Rejecting profile {profile_data.get('profile_id')} - confidence {confidence} < {min_confidence}")
            return True
        
        return False

