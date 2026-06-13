"""
Warm Introduction Engine - Module 1.
"""
from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session
from app.models.connection import Connection
from app.models.profile import Profile
from app.core.neo4j_client import neo4j_client
from app.services.openai_service import OpenAIService
from app.schemas.connection import WarmIntroResponse, MutualConnector
import logging

logger = logging.getLogger(__name__)


class WarmIntroService:
    """Service for warm introduction recommendations."""
    
    def __init__(self, db: Session, openai_service: OpenAIService, user_id: str):
        self.db = db
        self.openai_service = openai_service
        self.user_id = user_id
    
    def find_warm_intro_path(
        self,
        target_profile_id: Optional[str] = None,
        target_name: Optional[str] = None,
        target_company: Optional[str] = None,
        purpose: str = "networking"
    ) -> WarmIntroResponse:
        """Find the best warm introduction path to a target."""
        
        # Find or create target profile
        target_profile = None
        if target_profile_id:
            target_profile = self.db.query(Profile).filter(Profile.id == target_profile_id).first()
        
        if not target_profile and target_name:
            # Try to find by name/company
            query = self.db.query(Profile).filter(Profile.name.ilike(f"%{target_name}%"))
            if target_company:
                query = query.filter(Profile.company.ilike(f"%{target_company}%"))
            target_profile = query.first()
        
        if not target_profile:
            # Create a placeholder profile for pathfinding
            target_profile = Profile(
                name=target_name or "Unknown",
                company=target_company,
                confidence_score=0.3  # Low confidence for unknown
            )
            self.db.add(target_profile)
            self.db.commit()
        
        # Get user's connections
        user_connections = self.db.query(Connection).filter(
            Connection.user_id == self.user_id
        ).all()
        
        # Build connection graph in Neo4j
        for conn in user_connections:
            # Create connection node
            neo4j_client.create_connection(
                user_id=self.user_id,
                contact_id=conn.id,
                relationship_type=conn.relationship_type,
                strength=conn.relationship_strength
            )
        
        # Find mutual connections
        mutual_connectors_data = neo4j_client.get_mutual_connections(
            user_id=self.user_id,
            target_id=target_profile.id
        )
        
        # Find shortest path
        path_data = neo4j_client.find_shortest_path(
            user_id=self.user_id,
            target_id=target_profile.id,
            max_depth=3
        )
        
        # Build mutual connectors list
        mutual_connectors = []
        for mc_data in mutual_connectors_data:
            # Get full connection details
            conn = self.db.query(Connection).filter(Connection.id == mc_data.get("id")).first()
            if conn:
                mutual_connectors.append(MutualConnector(
                    id=mc_data.get("id"),
                    name=mc_data.get("name") or conn.name,
                    title=conn.title,
                    company=conn.company,
                    user_relationship_strength=mc_data.get("user_strength", [1.0])[0],
                    target_relationship_strength=mc_data.get("target_strength", [1.0])[0],
                    combined_strength=(mc_data.get("user_strength", [1.0])[0] + 
                                      mc_data.get("target_strength", [1.0])[0]) / 2
                ))
        
        # Sort by combined strength
        mutual_connectors.sort(key=lambda x: x.combined_strength, reverse=True)
        
        # Select best connector
        recommended_connector = mutual_connectors[0] if mutual_connectors else None
        
        # Build intro path
        intro_path = []
        if path_data and path_data.get("path"):
            # Extract node IDs from path
            intro_path = [self.user_id]
            if recommended_connector:
                intro_path.append(recommended_connector.id)
            intro_path.append(target_profile.id)
        
        # Generate intro message
        user = self.db.query(Profile).filter(Profile.id == self.user_id).first()
        user_name = user.name if user else "You"
        
        suggested_message = ""
        if recommended_connector:
            try:
                suggested_message = self.openai_service.generate_warm_intro_message(
                    user_name=user_name,
                    connector_name=recommended_connector.name,
                    target_name=target_profile.name,
                    purpose=purpose,
                    context={
                        "connector_title": recommended_connector.title,
                        "target_title": target_profile.title,
                        "target_company": target_profile.company
                    }
                )
            except Exception as e:
                logger.error(f"Error generating intro message: {e}")
                suggested_message = f"Hi {recommended_connector.name}, I'd like to connect with {target_profile.name} regarding {purpose}. Would you be open to making an introduction?"
        
        # Calculate confidence score
        confidence_score = 0.0
        if recommended_connector:
            confidence_score = recommended_connector.combined_strength
        if target_profile.confidence_score:
            confidence_score = (confidence_score + target_profile.confidence_score) / 2
        
        return WarmIntroResponse(
            target_profile_id=target_profile.id,
            target_name=target_profile.name,
            mutual_connectors=mutual_connectors,
            recommended_connector=recommended_connector,
            intro_path=intro_path,
            suggested_message=suggested_message,
            confidence_score=min(confidence_score, 1.0)
        )

