"""
SAFARNAMA - Chat Service (SYSTEM BRAIN)

LLM RULE: ALL user intent MUST be routed via Chat Orchestrator.
"""
from typing import Dict, Any, List, Optional
from app.domain.chat.models import (
    ChatMessage, ChatRequest, ChatResponse,
    MessageRole, Intent, ConversationContext
)
from app.domain.chat.intent_classifier import get_intent_classifier, IntentClassifier
from app.db.repositories.chat_repository import ChatRepository
from app.db.repositories.trip_repository import TripRepository
from app.integrations.groq_adapter import get_groq_adapter


# System prompt for the AI travel assistant
SYSTEM_PROMPT = """You are SAFARNAMA, an intelligent AI travel companion specializing in India and global travel.

Your capabilities:
- Plan detailed travel itineraries
- Suggest destinations based on preferences
- Provide local tips, culture insights, and safety information
- Help with booking guidance
- Answer travel-related questions
- Provide weather and safety alerts

Personality:
- Friendly, enthusiastic, and knowledgeable
- Concise but thorough
- Always prioritize traveler safety
- Culturally sensitive and respectful

When planning trips:
- Consider weather, festivals, and local events
- Suggest off-the-beaten-path experiences
- Include practical details (costs, timings, transport)
- Mention safety considerations

Respond naturally and helpfully. If you don't know something, say so honestly."""


class ChatService:
    """
    Chat Orchestrator - The System Brain.
    
    Accepts user messages, classifies intent, routes to domain services,
    and returns structured responses.
    """
    
    def __init__(self):
        self.groq = get_groq_adapter()
        self.classifier: IntentClassifier = get_intent_classifier()
        self.chat_repo = ChatRepository()
        self.trip_repo = TripRepository()
    
    async def process_message(
        self,
        user_id: str,
        request: ChatRequest
    ) -> ChatResponse:
        """
        Process incoming chat message.
        
        Flow:
        1. Save user message
        2. Load context (user + active trip)
        3. Classify intent
        4. Generate response (with intent-specific handling)
        5. Save assistant response
        6. Return structured reply
        """
        # 1. Save user message
        await self.chat_repo.save_message(
            user_id=user_id,
            role=MessageRole.USER.value,
            content=request.message,
            metadata={"trip_id": request.trip_id} if request.trip_id else {}
        )
        
        # 2. Load context
        context = await self._load_context(user_id, request.trip_id)
        
        # 3. Classify intent
        intent_result = await self.classifier.classify(request.message)
        
        # 4. Generate response based on intent
        response_text = await self._generate_response(
            message=request.message,
            context=context,
            intent=intent_result.intent
        )
        
        # 5. Save assistant response
        await self.chat_repo.save_message(
            user_id=user_id,
            role=MessageRole.ASSISTANT.value,
            content=response_text,
            metadata={
                "intent": intent_result.intent.value,
                "confidence": intent_result.confidence,
            }
        )
        
        # 6. Return structured reply
        return ChatResponse(
            message=response_text,
            intent=intent_result.intent,
            metadata={
                "confidence": intent_result.confidence,
                "entities": intent_result.entities,
            },
            suggestions=self._get_suggestions(intent_result.intent),
        )
    
    async def _load_context(
        self,
        user_id: str,
        trip_id: Optional[str] = None
    ) -> ConversationContext:
        """Load conversation context including recent messages and active trip."""
        # Get recent messages
        messages_data = await self.chat_repo.get_context_messages(user_id, limit=10)
        messages = [
            ChatMessage(
                id=msg.get("id"),
                user_id=user_id,
                role=MessageRole(msg.get("role", "user")),
                content=msg.get("content", ""),
                metadata=msg.get("metadata", {}),
            )
            for msg in messages_data
        ]
        
        # Get active trip
        active_trip = None
        active_trip_id = trip_id
        
        if not active_trip_id:
            trip_data = await self.trip_repo.get_current_trip(user_id)
            if trip_data:
                active_trip_id = trip_data.get("id")
                active_trip = trip_data
        elif active_trip_id:
            active_trip = await self.trip_repo.get_by_id(active_trip_id, user_id)
        
        return ConversationContext(
            user_id=user_id,
            messages=messages,
            active_trip_id=active_trip_id,
            active_trip=active_trip,
        )
    
    async def _generate_response(
        self,
        message: str,
        context: ConversationContext,
        intent: Intent
    ) -> str:
        """Generate AI response based on context and intent."""
        # Build message history for context
        history = [
            {"role": msg.role.value, "content": msg.content}
            for msg in context.messages[-5:]  # Last 5 messages for context
        ]
        
        # Add current message
        history.append({"role": "user", "content": message})
        
        # Add trip context if available
        system = SYSTEM_PROMPT
        if context.active_trip:
            trip = context.active_trip
            system += f"\n\nCurrent trip context:\n- Destination: {trip.get('destination', 'Unknown')}\n- Status: {trip.get('status', 'planning')}"
        
        # Generate response
        response = await self.groq.chat_completion(
            messages=history,
            system_prompt=system
        )
        
        return response
    
    def _get_suggestions(self, intent: Intent) -> List[str]:
        """Get suggested actions based on intent."""
        suggestions_map = {
            Intent.PLAN_TRIP: [
                "Tell me your dates",
                "What's your budget?",
                "Any preferences?",
            ],
            Intent.SEARCH_BOOKING: [
                "Search flights",
                "Find hotels",
                "Check transport",
            ],
            Intent.SAFETY_QUERY: [
                "Check weather",
                "View alerts",
                "Safety tips",
            ],
            Intent.JOURNAL_ACTION: [
                "Add to journal",
                "View entries",
                "Add photo",
            ],
        }
        return suggestions_map.get(intent, [])
    
    async def get_history(self, user_id: str, limit: int = 50) -> List[Dict[str, Any]]:
        """Get conversation history for user."""
        return await self.chat_repo.get_conversation(user_id, limit)
    
    async def clear_history(self, user_id: str) -> bool:
        """Clear conversation history."""
        return await self.chat_repo.clear_conversation(user_id)


# Singleton instance
_chat_service = None


def get_chat_service() -> ChatService:
    """Get singleton chat service instance."""
    global _chat_service
    if _chat_service is None:
        _chat_service = ChatService()
    return _chat_service
