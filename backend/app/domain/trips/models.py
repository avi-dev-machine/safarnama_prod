"""
SAFARNAMA - Trip Domain Models
"""
from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List
from enum import Enum
from datetime import datetime, date


class TripStatus(str, Enum):
    """Trip lifecycle status."""
    PLANNING = "planning"
    ACTIVE = "active"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


class Trip(BaseModel):
    """Trip model."""
    id: Optional[str] = None
    user_id: str
    title: str
    destination: str
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    status: TripStatus = TripStatus.PLANNING
    budget: Optional[float] = None
    currency: str = "INR"
    travelers: int = 1
    preferences: Dict[str, Any] = Field(default_factory=dict)
    metadata: Dict[str, Any] = Field(default_factory=dict)
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None


class TripCreate(BaseModel):
    """Request to create a new trip."""
    title: str = Field(..., min_length=1, max_length=200)
    destination: str = Field(..., min_length=1, max_length=200)
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    budget: Optional[float] = None
    currency: str = "INR"
    travelers: int = Field(default=1, ge=1, le=50)
    preferences: Dict[str, Any] = Field(default_factory=dict)


class TripUpdate(BaseModel):
    """Request to update a trip."""
    title: Optional[str] = None
    destination: Optional[str] = None
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    status: Optional[TripStatus] = None
    budget: Optional[float] = None
    travelers: Optional[int] = None
    preferences: Optional[Dict[str, Any]] = None


class TripSummary(BaseModel):
    """Summary view of a trip."""
    id: str
    title: str
    destination: str
    status: TripStatus
    start_date: Optional[date] = None
    duration_days: Optional[int] = None
