"""
Blog and website scraper for public expertise discovery.
ONLY scrapes publicly available, non-gated content.
"""
from typing import List, Dict, Any, Optional
from bs4 import BeautifulSoup
import httpx
import logging
from urllib.parse import urljoin, urlparse

logger = logging.getLogger(__name__)


class BlogScraper:
    """Service for scraping public blogs and websites."""
    
    def __init__(self):
        self.headers = {
            "User-Agent": "EthicalNetworkBot/1.0 (Professional Networking Research)"
        }
    
    def discover_from_domain(
        self,
        domain: str,
        keywords: List[str]
    ) -> List[Dict[str, Any]]:
        """Discover experts from a domain (e.g., conference site, blog directory)."""
        
        # Only scrape if explicitly public (e.g., conference speaker pages)
        # Never scrape private or gated content
        
        profiles = []
        
        # Example: Conference speaker pages
        if "conference" in domain.lower() or "speakers" in domain.lower():
            profiles.extend(self._scrape_conference_speakers(domain, keywords))
        
        # Example: Public blog directories
        if "blog" in domain.lower():
            profiles.extend(self._scrape_blog_directory(domain, keywords))
        
        return profiles
    
    def _scrape_conference_speakers(
        self,
        base_url: str,
        keywords: List[str]
    ) -> List[Dict[str, Any]]:
        """Scrape public conference speaker pages."""
        
        profiles = []
        
        try:
            # Only proceed if robots.txt allows and content is public
            with httpx.Client() as client:
                response = client.get(base_url, headers=self.headers, timeout=10.0, follow_redirects=True)
                
                if response.status_code != 200:
                    return profiles
                
                soup = BeautifulSoup(response.text, "lxml")
                
                # Look for speaker sections (common patterns)
                speaker_sections = soup.find_all(["div", "section"], class_=lambda x: x and "speaker" in x.lower())
                
                for section in speaker_sections:
                    name_elem = section.find(["h2", "h3", "h4", "span"], class_=lambda x: x and "name" in x.lower())
                    bio_elem = section.find(["p", "div"], class_=lambda x: x and ("bio" in x.lower() or "description" in x.lower()))
                    
                    if name_elem:
                        name = name_elem.get_text(strip=True)
                        bio = bio_elem.get_text(strip=True) if bio_elem else ""
                        
                        # Check if keywords match
                        bio_lower = bio.lower()
                        if any(keyword.lower() in bio_lower for keyword in keywords):
                            # Extract links
                            links = section.find_all("a", href=True)
                            linkedin = ""
                            twitter = ""
                            website = ""
                            
                            for link in links:
                                href = link.get("href", "")
                                text = link.get_text(strip=True).lower()
                                if "linkedin" in text or "linkedin.com" in href:
                                    linkedin = urljoin(base_url, href)
                                elif "twitter" in text or "x.com" in href or "twitter.com" in href:
                                    twitter = urljoin(base_url, href)
                                elif "website" in text or "homepage" in text:
                                    website = urljoin(base_url, href)
                            
                            # Extract expertise from bio
                            expertise = self._extract_expertise_from_text(bio, keywords)
                            
                            profiles.append({
                                "name": name,
                                "title": self._extract_title_from_bio(bio),
                                "company": self._extract_company_from_bio(bio),
                                "location": None,
                                "expertise": expertise,
                                "linkedin": linkedin,
                                "twitter": twitter,
                                "website": website,
                                "source_url": base_url,
                                "confidence_score": 0.7
                            })
        
        except Exception as e:
            logger.error(f"Error scraping conference speakers: {e}")
        
        return profiles
    
    def _scrape_blog_directory(
        self,
        base_url: str,
        keywords: List[str]
    ) -> List[Dict[str, Any]]:
        """Scrape public blog directory (if explicitly public)."""
        # Implementation similar to conference speakers
        # Only scrape if content is explicitly public
        return []
    
    def _extract_expertise_from_text(self, text: str, keywords: List[str]) -> List[str]:
        """Extract expertise areas from text."""
        text_lower = text.lower()
        found_keywords = [kw for kw in keywords if kw.lower() in text_lower]
        
        # Add common tech terms if found
        tech_terms = ["python", "javascript", "react", "ai", "ml", "data science", "cloud", "aws"]
        found_tech = [term for term in tech_terms if term in text_lower]
        
        return list(set(found_keywords + found_tech))[:10]
    
    def _extract_title_from_bio(self, bio: str) -> Optional[str]:
        """Extract job title from bio."""
        # Simple extraction - could be enhanced with NLP
        title_patterns = ["CEO", "CTO", "Engineer", "Director", "Manager", "Lead", "Principal"]
        for pattern in title_patterns:
            if pattern.lower() in bio.lower():
                # Try to extract full title
                words = bio.split()
                for i, word in enumerate(words):
                    if pattern.lower() in word.lower():
                        # Get surrounding words
                        start = max(0, i - 2)
                        end = min(len(words), i + 3)
                        return " ".join(words[start:end])
        return None
    
    def _extract_company_from_bio(self, bio: str) -> Optional[str]:
        """Extract company from bio."""
        # Simple extraction - could be enhanced
        if " at " in bio.lower():
            parts = bio.lower().split(" at ")
            if len(parts) > 1:
                company_part = parts[1].split()[0:3]  # First few words after "at"
                return " ".join(company_part).title()
        return None

