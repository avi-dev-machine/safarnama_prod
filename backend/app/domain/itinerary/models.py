"""
SAFARNAMA - Itinerary Domain Models
"""
from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List
from datetime import datetime, date, time


class Activity(BaseModel):
    """Single activity in an itinerary."""
    id: Optional[str] = None
    title: str
    description: Optional[str] = None
    location: Optional[str] = None
    lat: Optional[float] = None
    lon: Optional[float] = None
    start_time: Optional[time] = None
    end_time: Optional[time] = None
    duration_minutes: Optional[int] = None
    cost_estimate: Optional[float] = None
    category: str = "activity"  # activity, food, transport, stay
    notes: Optional[str] = None


class DayPlan(BaseModel):
    """Plan for a single day."""
    day_number: int
    date: Optional[date] = None
    title: Optional[str] = None
    activities: List[Activity] = Field(default_factory=list)
    notes: Optional[str] = None


class Route(BaseModel):
    """Route between two points."""
    origin: str
    destination: str
    distance_km: float
    duration_minutes: float
    mode: str = "driving"
    geometry: Optional[str] = None
    cost_estimate: Optional[float] = None


class Itinerary(BaseModel):
    """Complete trip itinerary."""
    id: Optional[str] = None
    trip_id: str
    user_id: str
    days: List[DayPlan] = Field(default_factory=list)
    routes: List[Route] = Field(default_factory=list)
    total_cost_estimate: Optional[float] = None
    ai_summary: Optional[str] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None


class ItineraryRequest(BaseModel):
    """Request to generate itinerary."""
    destination: str
    duration_days: int = Field(ge=1, le=30)
    preferences: Dict[str, Any] = Field(default_factory=dict)
    budget: Optional[float] = None


class RouteRequest(BaseModel):
    """Request for route calculation."""
    origin: str
    destination: str
    mode: str = "driving"
