"""
SAFARNAMA - AI Service (Cross-domain LLM orchestration)
"""
from typing import Dict, Any
from app.integrations.groq_adapter import get_groq_adapter


class AIService:
    """
    Cross-domain AI service.
    
    Provides AI capabilities across all domains.
    """
    
    def __init__(self):
        self.groq = get_groq_adapter()
    
    async def generate_response(
        self,
        prompt: str,
        context: str = None
    ) -> str:
        """Generate AI response for any domain."""
        messages = [{"role": "user", "content": prompt}]
        return await self.groq.chat_completion(messages, system_prompt=context)
    
    async def summarize_text(self, text: str, max_words: int = 100) -> str:
        """Summarize text using AI."""
        prompt = f"Summarize the following in {max_words} words or less:\n\n{text}"
        return await self.groq.chat_completion([{"role": "user", "content": prompt}])
    
    async def extract_entities(self, text: str) -> Dict[str, Any]:
        """Extract travel-related entities from text."""
        prompt = f"""Extract travel entities from this text and return as JSON:
- destinations
- dates
- activities
- preferences

Text: {text}"""
        
        response = await self.groq.chat_completion([{"role": "user", "content": prompt}])
        
        try:
            import json
            return json.loads(response)
        except:
            return {}


# Singleton
_ai_service = None


def get_ai_service() -> AIService:
    """Get singleton AI service."""
    global _ai_service
    if _ai_service is None:
        _ai_service = AIService()
    return _ai_service
