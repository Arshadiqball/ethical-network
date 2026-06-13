"""
Neo4j client for connection graph operations.
"""
from neo4j import GraphDatabase
from app.core.config import settings
from typing import Optional
import logging

logger = logging.getLogger(__name__)


class Neo4jClient:
    """Neo4j client for managing connection graphs."""
    
    def __init__(self):
        self.driver = None
        self._connect()
    
    def _connect(self):
        """Establish connection to Neo4j."""
        try:
            self.driver = GraphDatabase.driver(
                settings.NEO4J_URI,
                auth=(settings.NEO4J_USER, settings.NEO4J_PASSWORD)
            )
            # Verify connection
            with self.driver.session() as session:
                session.run("RETURN 1")
            logger.info("Connected to Neo4j")
        except Exception as e:
            logger.warning(f"Neo4j connection failed: {e}. Connection graph features will be limited.")
            self.driver = None
    
    def close(self):
        """Close Neo4j connection."""
        if self.driver:
            self.driver.close()
    
    def get_session(self):
        """Get a Neo4j session."""
        if not self.driver:
            return None
        return self.driver.session()
    
    def create_connection(self, user_id: str, contact_id: str, relationship_type: str = "KNOWS", strength: float = 1.0):
        """Create a connection between two people."""
        if not self.driver:
            return False
        
        query = """
        MERGE (u:Person {id: $user_id})
        MERGE (c:Person {id: $contact_id})
        MERGE (u)-[r:KNOWS {type: $relationship_type, strength: $strength}]->(c)
        RETURN r
        """
        
        try:
            with self.driver.session() as session:
                session.run(query, user_id=user_id, contact_id=contact_id, 
                          relationship_type=relationship_type, strength=strength)
            return True
        except Exception as e:
            logger.error(f"Error creating connection: {e}")
            return False
    
    def find_shortest_path(self, user_id: str, target_id: str, max_depth: int = 3):
        """Find shortest path between two people."""
        if not self.driver:
            return None
        
        query = """
        MATCH path = shortestPath(
            (u:Person {id: $user_id})-[*1..$max_depth]-(t:Person {id: $target_id})
        )
        RETURN path, 
               [r in relationships(path) | r.strength] as strengths,
               length(path) as path_length
        LIMIT 1
        """
        
        try:
            with self.driver.session() as session:
                result = session.run(query, user_id=user_id, target_id=target_id, max_depth=max_depth)
                record = result.single()
                if record:
                    return {
                        "path": record["path"],
                        "strengths": record["strengths"],
                        "path_length": record["path_length"]
                    }
        except Exception as e:
            logger.error(f"Error finding path: {e}")
        
        return None
    
    def get_mutual_connections(self, user_id: str, target_id: str):
        """Find mutual connections between two people."""
        if not self.driver:
            return []
        
        query = """
        MATCH (u:Person {id: $user_id})-[:KNOWS]->(mutual:Person)<-[:KNOWS]-(t:Person {id: $target_id})
        RETURN mutual.id as id, 
               mutual.name as name,
               [r in [(u)-[r1:KNOWS]->(mutual) | r1.strength] | r[0]] as user_strength,
               [r in [(t)-[r2:KNOWS]->(mutual) | r2.strength] | r[0]] as target_strength
        ORDER BY (user_strength[0] + target_strength[0]) DESC
        """
        
        try:
            with self.driver.session() as session:
                result = session.run(query, user_id=user_id, target_id=target_id)
                return [dict(record) for record in result]
        except Exception as e:
            logger.error(f"Error finding mutual connections: {e}")
        
        return []


# Global instance
neo4j_client = Neo4jClient()

