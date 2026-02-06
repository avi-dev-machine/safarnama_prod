"""
SAFARNAMA - Trip Service

LLM RULE: Most downstream logic requires active trip_id.
"""
from typing import List, Optional, Dict, Any
from datetime import date
from app.domain.trips.models import Trip, TripCreate, TripUpdate, TripStatus, TripSummary
from app.db.repositories.trip_repository import TripRepository


class TripService:
    """
    Trip management service.
    
    Trip = ROOT AGGREGATE for most actions.
    """
    
    def __init__(self):
        self.repo = TripRepository()
    
    async def create_trip(self, user_id: str, data: TripCreate) -> Trip:
        """Create a new trip."""
        trip_data = {
            "user_id": user_id,
            "title": data.title,
            "destination": data.destination,
            "start_date": data.start_date.isoformat() if data.start_date else None,
            "end_date": data.end_date.isoformat() if data.end_date else None,
            "status": TripStatus.PLANNING.value,
            "budget": data.budget,
            "currency": data.currency,
            "travelers": data.travelers,
            "preferences": data.preferences,
            "metadata": {},
        }
        
        result = await self.repo.create(trip_data)
        return self._to_trip(result)
    
    async def get_trip(self, trip_id: str, user_id: str) -> Optional[Trip]:
        """Get trip by ID."""
        result = await self.repo.get_by_id(trip_id, user_id)
        return self._to_trip(result) if result else None
    
    async def get_trips(self, user_id: str) -> List[TripSummary]:
        """Get all trips for user."""
        results = await self.repo.get_active_trips(user_id)
        return [self._to_summary(r) for r in results]
    
    async def get_current_trip(self, user_id: str) -> Optional[Trip]:
        """Get the current active trip."""
        result = await self.repo.get_current_trip(user_id)
        return self._to_trip(result) if result else None
    
    async def update_trip(
        self,
        trip_id: str,
        user_id: str,
        data: TripUpdate
    ) -> Optional[Trip]:
        """Update trip details."""
        update_data = {}
        
        if data.title is not None:
            update_data["title"] = data.title
        if data.destination is not None:
            update_data["destination"] = data.destination
        if data.start_date is not None:
            update_data["start_date"] = data.start_date.isoformat()
        if data.end_date is not None:
            update_data["end_date"] = data.end_date.isoformat()
        if data.status is not None:
            update_data["status"] = data.status.value
        if data.budget is not None:
            update_data["budget"] = data.budget
        if data.travelers is not None:
            update_data["travelers"] = data.travelers
        if data.preferences is not None:
            update_data["preferences"] = data.preferences
        
        if not update_data:
            return await self.get_trip(trip_id, user_id)
        
        result = await self.repo.update(trip_id, user_id, update_data)
        return self._to_trip(result) if result else None
    
    async def start_trip(self, trip_id: str, user_id: str) -> Optional[Trip]:
        """Start a trip (change status to active)."""
        result = await self.repo.update_status(trip_id, user_id, TripStatus.ACTIVE.value)
        return self._to_trip(result) if result else None
    
    async def complete_trip(self, trip_id: str, user_id: str) -> Optional[Trip]:
        """Complete a trip."""
        result = await self.repo.update_status(trip_id, user_id, TripStatus.COMPLETED.value)
        return self._to_trip(result) if result else None
    
    async def cancel_trip(self, trip_id: str, user_id: str) -> Optional[Trip]:
        """Cancel a trip."""
        result = await self.repo.update_status(trip_id, user_id, TripStatus.CANCELLED.value)
        return self._to_trip(result) if result else None
    
    async def delete_trip(self, trip_id: str, user_id: str) -> bool:
        """Soft delete a trip."""
        return await self.repo.delete(trip_id, user_id)
    
    def _to_trip(self, data: Dict[str, Any]) -> Trip:
        """Convert database record to Trip model."""
        return Trip(
            id=data.get("id"),
            user_id=data.get("user_id"),
            title=data.get("title", ""),
            destination=data.get("destination", ""),
            start_date=date.fromisoformat(data["start_date"]) if data.get("start_date") else None,
            end_date=date.fromisoformat(data["end_date"]) if data.get("end_date") else None,
            status=TripStatus(data.get("status", "planning")),
            budget=data.get("budget"),
            currency=data.get("currency", "INR"),
            travelers=data.get("travelers", 1),
            preferences=data.get("preferences", {}),
            metadata=data.get("metadata", {}),
        )
    
    def _to_summary(self, data: Dict[str, Any]) -> TripSummary:
        """Convert database record to TripSummary."""
        start_date = date.fromisoformat(data["start_date"]) if data.get("start_date") else None
        end_date = date.fromisoformat(data["end_date"]) if data.get("end_date") else None
        
        duration = None
        if start_date and end_date:
            duration = (end_date - start_date).days + 1
        
        return TripSummary(
            id=data.get("id"),
            title=data.get("title", ""),
            destination=data.get("destination", ""),
            status=TripStatus(data.get("status", "planning")),
            start_date=start_date,
            duration_days=duration,
        )


# Singleton
_trip_service = None


def get_trip_service() -> TripService:
    """Get singleton trip service."""
    global _trip_service
    if _trip_service is None:
        _trip_service = TripService()
    return _trip_service
