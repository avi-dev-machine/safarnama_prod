"""
SAFARNAMA - Intent Classifier
"""
from typing import Dict, Any
from app.domain.chat.models import Intent, IntentResult
from app.integrations.groq_adapter import get_groq_adapter


class IntentClassifier:
    """
    Classify user intent for routing to domain services.
    
    Uses Groq LLM for classification with fallback logic.
    """
    
    def __init__(self):
        self.groq = get_groq_adapter()
        
        # Keyword-based fallback patterns
        self.keyword_patterns = {
            Intent.PLAN_TRIP: ["plan", "trip", "travel", "visit", "want to go", "vacation"],
            Intent.UPDATE_ITINERARY: ["change", "update", "modify", "reschedule", "adjust"],
            Intent.SEARCH_BOOKING: ["book", "flight", "hotel", "stay", "transport", "train", "bus"],
            Intent.CONFIRM_BOOKING: ["confirm", "pay", "checkout", "finalize"],
            Intent.SAFETY_QUERY: ["safe", "weather", "alert", "warning", "danger", "risk"],
            Intent.JOURNAL_ACTION: ["journal", "log", "diary", "note", "remember", "photo"],
            Intent.SUPPORT: ["help", "support", "how", "what", "explain"],
        }
    
    async def classify(self, message: str) -> IntentResult:
        """
        Classify user message intent.
        
        Uses LLM classification with keyword fallback.
        """
        # Try LLM classification first
        try:
            result = await self.groq.classify_intent(message)
            
            intent_str = result.get("intent", "SUPPORT")
            try:
                intent = Intent(intent_str)
            except ValueError:
                intent = Intent.SUPPORT
            
            return IntentResult(
                intent=intent,
                confidence=result.get("confidence", 0.5),
                entities=result.get("entities", {}),
            )
            
        except Exception:
            # Fallback to keyword matching
            return self._keyword_classify(message)
    
    def _keyword_classify(self, message: str) -> IntentResult:
        """Fallback keyword-based classification."""
        message_lower = message.lower()
        
        for intent, keywords in self.keyword_patterns.items():
            for keyword in keywords:
                if keyword in message_lower:
                    return IntentResult(
                        intent=intent,
                        confidence=0.6,
                        entities={},
                    )
        
        return IntentResult(
            intent=Intent.SUPPORT,
            confidence=0.5,
            entities={},
        )


# Singleton instance
_classifier = None


def get_intent_classifier() -> IntentClassifier:
    """Get singleton classifier instance."""
    global _classifier
    if _classifier is None:
        _classifier = IntentClassifier()
    return _classifier
