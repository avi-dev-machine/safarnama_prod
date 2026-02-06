"""
SAFARNAMA - Groq LLM Adapter

LLM RULE: Every integration adapter must implement timeout, retry, fallback.
"""
import httpx
from typing import List, Dict, Any, Optional
from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage
from app.core.config import settings


# Fallback responses when API is unavailable
FALLBACK_RESPONSES = {
    "default": "I'm currently experiencing connectivity issues. Please try again in a moment.",
    "greeting": "Hello! I'm SAFARNAMA, your AI travel companion. How can I help you plan your journey today?",
    "error": "I apologize, but I'm unable to process your request right now. Please try again shortly.",
}


class GroqAdapter:
    """
    Adapter for Groq LLM API.
    
    Uses llama-3.3-70b-versatile model for chat and intent classification.
    """
    
    def __init__(self):
        self.model_name = settings.LLM_MODEL
        self.temperature = settings.LLM_TEMPERATURE
        self.max_tokens = settings.LLM_MAX_TOKENS
        self.timeout = 30  # seconds
        self.max_retries = 3
        
        if settings.GROQ_API_KEY:
            self.client = ChatGroq(
                api_key=settings.GROQ_API_KEY,
                model_name=self.model_name,
                temperature=self.temperature,
                max_tokens=self.max_tokens,
                timeout=self.timeout,
                max_retries=self.max_retries,
            )
        else:
            self.client = None
    
    async def chat_completion(
        self,
        messages: List[Dict[str, str]],
        system_prompt: str = None
    ) -> str:
        """
        Generate chat completion with retry and fallback.
        
        Args:
            messages: List of {"role": "user"|"assistant", "content": "..."}
            system_prompt: Optional system prompt
        """
        if not self.client:
            return FALLBACK_RESPONSES["error"]
        
        try:
            # Build message list
            langchain_messages = []
            
            if system_prompt:
                langchain_messages.append(SystemMessage(content=system_prompt))
            
            for msg in messages:
                if msg["role"] == "user":
                    langchain_messages.append(HumanMessage(content=msg["content"]))
                elif msg["role"] == "assistant":
                    langchain_messages.append(AIMessage(content=msg["content"]))
            
            # Call Groq API
            response = await self.client.ainvoke(langchain_messages)
            return response.content
            
        except httpx.TimeoutException:
            return FALLBACK_RESPONSES["default"]
        except Exception as e:
            print(f"Groq API error: {e}")
            return FALLBACK_RESPONSES["error"]
    
    async def classify_intent(self, message: str) -> Dict[str, Any]:
        """
        Classify user intent for routing.
        
        Returns:
            {
                "intent": "PLAN_TRIP"|"UPDATE_ITINERARY"|"SEARCH_BOOKING"|...,
                "confidence": 0.0-1.0,
                "entities": {}
            }
        """
        if not self.client:
            return {"intent": "SUPPORT", "confidence": 0.5, "entities": {}}
        
        try:
            system_prompt = """You are an intent classifier for a travel app. Classify the user's message into one of these intents:
- PLAN_TRIP: User wants to plan a new trip or travel
- UPDATE_ITINERARY: User wants to modify existing travel plans
- SEARCH_BOOKING: User wants to search for flights, hotels, transport
- CONFIRM_BOOKING: User wants to confirm/book something
- SAFETY_QUERY: User asks about safety, weather, alerts
- JOURNAL_ACTION: User wants to log or view travel journal
- SUPPORT: General questions or support

Respond with JSON only: {"intent": "INTENT_NAME", "confidence": 0.9, "entities": {}}"""
            
            messages = [HumanMessage(content=message)]
            response = await self.client.ainvoke([SystemMessage(content=system_prompt)] + messages)
            
            # Parse JSON response
            import json
            try:
                return json.loads(response.content)
            except json.JSONDecodeError:
                return {"intent": "SUPPORT", "confidence": 0.5, "entities": {}}
                
        except Exception as e:
            print(f"Intent classification error: {e}")
            return {"intent": "SUPPORT", "confidence": 0.5, "entities": {}}
    
    async def generate_itinerary(
        self,
        destination: str,
        duration_days: int,
        preferences: Dict[str, Any] = None
    ) -> str:
        """Generate AI-powered travel itinerary."""
        if not self.client:
            return FALLBACK_RESPONSES["error"]
        
        system_prompt = """You are SAFARNAMA, an expert travel planner specializing in India.
Create detailed, day-by-day itineraries with:
- Morning, afternoon, evening activities
- Estimated timings and durations
- Local food recommendations
- Transportation suggestions
- Cultural tips and safety notes

Be specific and practical. Format clearly with headers and bullet points."""

        user_message = f"Plan a {duration_days}-day trip to {destination}."
        if preferences:
            user_message += f" Preferences: {preferences}"
        
        return await self.chat_completion(
            messages=[{"role": "user", "content": user_message}],
            system_prompt=system_prompt
        )


# Singleton instance
_groq_adapter: Optional[GroqAdapter] = None


def get_groq_adapter() -> GroqAdapter:
    """Get singleton Groq adapter instance."""
    global _groq_adapter
    if _groq_adapter is None:
        _groq_adapter = GroqAdapter()
    return _groq_adapter
