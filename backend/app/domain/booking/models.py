"""
SAFARNAMA - Booking Domain Models
"""
from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List
from enum import Enum
from datetime import datetime


class BookingType(str, Enum):
    """Types of bookings."""
    FLIGHT = "flight"
    HOTEL = "hotel"
    TRAIN = "train"
    BUS = "bus"
    CAR = "car"
    ACTIVITY = "activity"


class BookingStatus(str, Enum):
    """Booking status."""
    PENDING = "pending"
    CONFIRMED = "confirmed"
    CANCELLED = "cancelled"
    REFUNDED = "refunded"


class BookingOffer(BaseModel):
    """Booking offer from provider."""
    id: str
    provider: str
    type: BookingType
    title: str
    description: Optional[str] = None
    price: float
    currency: str = "INR"
    departure: Optional[datetime] = None
    arrival: Optional[datetime] = None
    duration_minutes: Optional[int] = None
    details: Dict[str, Any] = Field(default_factory=dict)


class Booking(BaseModel):
    """Confirmed booking."""
    id: Optional[str] = None
    user_id: str
    trip_id: str
    offer_id: str
    type: BookingType
    status: BookingStatus = BookingStatus.PENDING
    provider: str
    title: str
    price: float
    currency: str = "INR"
    payment_id: Optional[str] = None
    confirmation_code: Optional[str] = None
    details: Dict[str, Any] = Field(default_factory=dict)
    created_at: Optional[datetime] = None


class BookingSearchRequest(BaseModel):
    """Search request for bookings."""
    type: BookingType
    origin: Optional[str] = None
    destination: str
    date: datetime
    travelers: int = 1
    preferences: Dict[str, Any] = Field(default_factory=dict)


class PaymentRequest(BaseModel):
    """Request to initiate payment."""
    booking_id: str
    amount: int  # In smallest currency unit (paise)
    currency: str = "inr"
