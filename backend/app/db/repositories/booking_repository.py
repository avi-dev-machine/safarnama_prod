"""
SAFARNAMA - Booking Repository
"""
from typing import Optional, List, Dict, Any
from app.db.repositories.base import BaseRepository


class BookingRepository(BaseRepository):
    """
    Repository for booking data access.
    
    LLM RULE: Payment confirmation is source of truth.
    """
    
    table_name = "bookings"
    
    async def get_by_trip(self, trip_id: str, user_id: str) -> List[Dict[str, Any]]:
        """Get all bookings for a trip."""
        response = self._get_table()\
            .select("*")\
            .eq("trip_id", trip_id)\
            .eq("user_id", user_id)\
            .is_("deleted_at", "null")\
            .order("created_at", desc=True)\
            .execute()
        return response.data or []
    
    async def get_pending(self, user_id: str) -> List[Dict[str, Any]]:
        """Get pending bookings."""
        response = self._get_table()\
            .select("*")\
            .eq("user_id", user_id)\
            .eq("status", "pending")\
            .is_("deleted_at", "null")\
            .execute()
        return response.data or []
    
    async def update_status(
        self,
        booking_id: str,
        user_id: str,
        status: str,
        payment_id: Optional[str] = None
    ) -> Optional[Dict[str, Any]]:
        """Update booking status after payment."""
        data = {"status": status}
        if payment_id:
            data["payment_id"] = payment_id
        return await self.update(booking_id, user_id, data)
    
    async def get_by_payment_id(self, payment_id: str) -> Optional[Dict[str, Any]]:
        """Get booking by payment ID (for webhooks)."""
        response = self._get_table()\
            .select("*")\
            .eq("payment_id", payment_id)\
            .single()\
            .execute()
        return response.data if response.data else None
