"""
SAFARNAMA - Wallet Domain Models
"""
from pydantic import BaseModel, Field
from typing import Optional, Dict, Any
from enum import Enum
from datetime import datetime


class DocumentType(str, Enum):
    """Types of wallet documents."""
    TICKET = "ticket"
    BOOKING_CONFIRMATION = "booking_confirmation"
    PASSPORT = "passport"
    VISA = "visa"
    INSURANCE = "insurance"
    OTHER = "other"


class WalletDocument(BaseModel):
    """Document stored in wallet."""
    id: Optional[str] = None
    user_id: str
    booking_id: Optional[str] = None
    trip_id: Optional[str] = None
    type: DocumentType
    title: str
    file_url: str
    file_name: str
    file_size: Optional[int] = None
    mime_type: Optional[str] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)
    created_at: Optional[datetime] = None


class DocumentUpload(BaseModel):
    """Request to upload a document."""
    trip_id: Optional[str] = None
    booking_id: Optional[str] = None
    type: DocumentType
    title: str
