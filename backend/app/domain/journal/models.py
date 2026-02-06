"""
SAFARNAMA - Journal Domain Models
"""
from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List
from datetime import datetime


class JournalEntry(BaseModel):
    """Travel journal entry."""
    id: Optional[str] = None
    user_id: str
    trip_id: str
    title: str
    content: str
    location: Optional[str] = None
    lat: Optional[float] = None
    lon: Optional[float] = None
    media_urls: List[str] = Field(default_factory=list)
    ai_summary: Optional[str] = None
    mood: Optional[str] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)
    created_at: Optional[datetime] = None


class JournalEntryCreate(BaseModel):
    """Request to create journal entry."""
    trip_id: str
    title: str = Field(..., max_length=200)
    content: str = Field(..., max_length=5000)
    location: Optional[str] = None
    lat: Optional[float] = None
    lon: Optional[float] = None
    mood: Optional[str] = None


class JournalSummary(BaseModel):
    """AI-generated trip summary."""
    trip_id: str
    summary: str
    highlights: List[str] = Field(default_factory=list)
    total_entries: int = 0
