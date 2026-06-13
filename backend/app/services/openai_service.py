"""
OpenAI service for AI-powered features.
"""
from openai import OpenAI
from typing import Optional, Dict, Any
import logging

logger = logging.getLogger(__name__)


class OpenAIService:
    """Service for OpenAI API interactions."""
    
    def __init__(self, api_key: str):
        """Initialize with user's API key."""
        if not api_key:
            raise ValueError("OpenAI API key is required")
        self.client = OpenAI(api_key=api_key)
    
    def generate_warm_intro_message(
        self,
        user_name: str,
        connector_name: str,
        target_name: str,
        purpose: str,
        context: Optional[Dict[str, Any]] = None
    ) -> str:
        """Generate a warm introduction message."""
        
        context_str = ""
        if context:
            context_str = f"\nAdditional context: {context}"
        
        prompt = f"""You are helping {user_name} request a warm introduction to {target_name} through {connector_name}.

Purpose: {purpose}
{context_str}

Generate a professional, respectful, and concise message that:
1. Clearly states the purpose
2. Shows value alignment
3. Respects everyone's time
4. Is warm but not overly casual

Keep it under 150 words. Return only the message text, no explanations."""

        try:
            response = self.client.chat.completions.create(
                model="gpt-4",
                messages=[
                    {"role": "system", "content": "You are a professional networking assistant that helps create warm, respectful introduction requests."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7,
                max_tokens=300
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            logger.error(f"Error generating warm intro: {e}")
            raise
    
    def generate_outreach_message(
        self,
        target_profile: Dict[str, Any],
        user_intent: str,
        user_context: Optional[str],
        recent_activity: Optional[Dict[str, Any]] = None,
        tone: str = "professional"
    ) -> Dict[str, Any]:
        """Generate personalized outreach message."""
        
        # Build context about target
        target_context = f"""
Target: {target_profile.get('name', 'Unknown')}
Title: {target_profile.get('title', 'N/A')}
Company: {target_profile.get('company', 'N/A')}
Expertise: {', '.join(target_profile.get('expertise', []))}
"""
        
        if recent_activity:
            target_context += f"\nRecent Activity:\n{recent_activity.get('summary', 'N/A')}"
        
        user_context_str = f"\nYour context: {user_context}" if user_context else ""
        
        prompt = f"""Generate a personalized outreach message for professional networking.

{target_context}
{user_context_str}

Intent: {user_intent}
Tone: {tone}

Requirements:
1. Reference specific, recent work or achievements (if available)
2. Show genuine interest and value alignment
3. Be concise (under 200 words)
4. Include a clear, respectful ask
5. Never guess or assume private information

Return a JSON object with:
- personalized_message: The main message
- subject_line: Email subject (if applicable)
- talking_points: Array of 3-5 key points to mention
- follow_up_suggestion: When and how to follow up
- contact_method: Recommended contact method (email, linkedin, etc.)"""

        try:
            response = self.client.chat.completions.create(
                model="gpt-4",
                messages=[
                    {"role": "system", "content": "You are a professional networking assistant that creates ethical, personalized outreach messages. Never guess emails or private information."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7,
                max_tokens=500,
                response_format={"type": "json_object"}
            )
            
            import json
            result = json.loads(response.choices[0].message.content)
            result["confidence_score"] = 0.85  # Base confidence for AI-generated content
            return result
            
        except Exception as e:
            logger.error(f"Error generating outreach: {e}")
            raise
    
    def generate_icebreaker(
        self,
        user_profile: Dict[str, Any],
        matched_profiles: list[Dict[str, Any]],
        event_context: Optional[str] = None
    ) -> str:
        """Generate icebreaker for networking events."""
        
        matched_names = ", ".join([p.get("name", "Unknown") for p in matched_profiles[:3]])
        
        prompt = f"""Generate a friendly, engaging icebreaker for a networking event.

User: {user_profile.get('name', 'Unknown')} - {user_profile.get('title', 'N/A')}
Matched with: {matched_names}
Event context: {event_context or 'Professional networking event'}

Create a brief (2-3 sentences) icebreaker that:
1. Introduces common ground
2. Is natural and conversational
3. Opens the door for meaningful discussion
4. Avoids being too salesy or transactional

Return only the icebreaker text."""

        try:
            response = self.client.chat.completions.create(
                model="gpt-4",
                messages=[
                    {"role": "system", "content": "You are a networking event facilitator that creates natural, engaging conversation starters."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.8,
                max_tokens=150
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            logger.error(f"Error generating icebreaker: {e}")
            raise

