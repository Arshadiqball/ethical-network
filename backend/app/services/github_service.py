"""
GitHub API service for public data discovery.
"""
from typing import List, Dict, Any, Optional
import httpx
from app.core.config import settings
import logging

logger = logging.getLogger(__name__)


class GitHubService:
    """Service for accessing GitHub public API."""
    
    def __init__(self):
        self.base_url = "https://api.github.com"
        self.token = settings.GITHUB_API_TOKEN
        self.headers = {}
        if self.token:
            self.headers["Authorization"] = f"token {self.token}"
    
    def search_users_by_expertise(
        self,
        keywords: List[str],
        language: Optional[str] = None,
        min_repos: int = 5
    ) -> List[Dict[str, Any]]:
        """Search GitHub users by expertise keywords."""
        
        # Build search query
        query_parts = []
        for keyword in keywords:
            query_parts.append(f'"{keyword}"')
        
        query = " OR ".join(query_parts)
        if language:
            query += f" language:{language}"
        
        query += f" repos:>={min_repos}"
        
        try:
            with httpx.Client() as client:
                response = client.get(
                    f"{self.base_url}/search/users",
                    params={"q": query, "per_page": 30, "sort": "repositories"},
                    headers=self.headers,
                    timeout=10.0
                )
                response.raise_for_status()
                data = response.json()
                
                users = []
                for user in data.get("items", [])[:20]:  # Limit to 20
                    user_detail = self._get_user_details(user["login"])
                    if user_detail:
                        users.append(user_detail)
                
                return users
                
        except Exception as e:
            logger.error(f"Error searching GitHub users: {e}")
            return []
    
    def search_by_expertise(
        self,
        keywords: List[str],
        domain: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """Search for experts by expertise."""
        return self.search_users_by_expertise(keywords=keywords)
    
    def _get_user_details(self, username: str) -> Optional[Dict[str, Any]]:
        """Get detailed user information."""
        try:
            with httpx.Client() as client:
                response = client.get(
                    f"{self.base_url}/users/{username}",
                    headers=self.headers,
                    timeout=10.0
                )
                response.raise_for_status()
                user_data = response.json()
                
                # Extract expertise from repos
                repos = self._get_user_repos(username)
                expertise = self._extract_expertise_from_repos(repos)
                
                return {
                    "login": user_data.get("login"),
                    "name": user_data.get("name"),
                    "html_url": user_data.get("html_url"),
                    "blog": user_data.get("blog"),
                    "location": user_data.get("location"),
                    "bio": user_data.get("bio"),
                    "twitter_username": user_data.get("twitter_username"),
                    "public_repos": user_data.get("public_repos", 0),
                    "expertise": expertise,
                    "confidence_score": min(0.7 + (len(expertise) * 0.05), 0.95)
                }
        except Exception as e:
            logger.error(f"Error getting user details: {e}")
            return None
    
    def _get_user_repos(self, username: str, limit: int = 10) -> List[Dict[str, Any]]:
        """Get user's public repositories."""
        try:
            with httpx.Client() as client:
                response = client.get(
                    f"{self.base_url}/users/{username}/repos",
                    params={"sort": "updated", "per_page": limit},
                    headers=self.headers,
                    timeout=10.0
                )
                response.raise_for_status()
                return response.json()
        except Exception as e:
            logger.error(f"Error getting repos: {e}")
            return []
    
    def _extract_expertise_from_repos(self, repos: List[Dict[str, Any]]) -> List[str]:
        """Extract expertise areas from repository data."""
        languages = set()
        topics = set()
        
        for repo in repos:
            # Languages
            lang = repo.get("language")
            if lang:
                languages.add(lang)
            
            # Topics
            repo_topics = repo.get("topics", [])
            topics.update(repo_topics)
        
        expertise = list(languages) + list(topics)
        return expertise[:10]  # Limit to top 10

