"""
SAFARNAMA - Chat Domain Models
"""
from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List
from enum import Enum
from datetime import datetime


class MessageRole(str, Enum):
    """Chat message roles."""
    USER = "user"
    ASSISTANT = "assistant"
    SYSTEM = "system"


class Intent(str, Enum):
    """User intent classifications."""
    PLAN_TRIP = "PLAN_TRIP"
    UPDATE_ITINERARY = "UPDATE_ITINERARY"
    SEARCH_BOOKING = "SEARCH_BOOKING"
    CONFIRM_BOOKING = "CONFIRM_BOOKING"
    SAFETY_QUERY = "SAFETY_QUERY"
    JOURNAL_ACTION = "JOURNAL_ACTION"
    SUPPORT = "SUPPORT"


class ChatMessage(BaseModel):
    """Chat message model."""
    id: Optional[str] = None
    user_id: str
    role: MessageRole
    content: str
    metadata: Dict[str, Any] = Field(default_factory=dict)
    created_at: Optional[datetime] = None


class ChatRequest(BaseModel):
    """Request to send a chat message."""
    message: str = Field(..., min_length=1, max_length=4000)
    trip_id: Optional[str] = None


class ChatResponse(BaseModel):
    """Response from chat endpoint."""
    message: str
    intent: Optional[Intent] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)
    suggestions: List[str] = Field(default_factory=list)


class IntentResult(BaseModel):
    """Result of intent classification."""
    intent: Intent
    confidence: float = Field(ge=0.0, le=1.0)
    entities: Dict[str, Any] = Field(default_factory=dict)


class ConversationContext(BaseModel):
    """Context for chat conversation."""
    user_id: str
    messages: List[ChatMessage] = Field(default_factory=list)
    active_trip_id: Optional[str] = None
    active_trip: Optional[Dict[str, Any]] = None
    preferences: Dict[str, Any] = Field(default_factory=dict)
