"""
SAFARNAMA - Trip Repository
"""
from typing import Optional, List, Dict, Any
from app.db.repositories.base import BaseRepository


class TripRepository(BaseRepository):
    """
    Repository for trip data access.
    
    LLM RULE: Trip = ROOT AGGREGATE for most actions.
    """
    
    table_name = "trips"
    
    async def get_active_trips(self, user_id: str) -> List[Dict[str, Any]]:
        """Get all active (non-deleted) trips for user."""
        response = self._get_table()\
            .select("*")\
            .eq("user_id", user_id)\
            .is_("deleted_at", "null")\
            .order("created_at", desc=True)\
            .execute()
        return response.data or []
    
    async def get_current_trip(self, user_id: str) -> Optional[Dict[str, Any]]:
        """Get the most recent active trip."""
        response = self._get_table()\
            .select("*")\
            .eq("user_id", user_id)\
            .eq("status", "active")\
            .is_("deleted_at", "null")\
            .order("created_at", desc=True)\
            .limit(1)\
            .execute()
        return response.data[0] if response.data else None
    
    async def update_status(self, trip_id: str, user_id: str, status: str) -> Optional[Dict[str, Any]]:
        """Update trip status."""
        return await self.update(trip_id, user_id, {"status": status})
