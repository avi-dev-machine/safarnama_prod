"""
SAFARNAMA - Alert Repository
"""
from typing import List, Dict, Any
from app.db.repositories.base import BaseRepository


class AlertRepository(BaseRepository):
    """
    Repository for safety alerts.
    
    LLM RULE: Alerts are ALWAYS async via workers.
    """
    
    table_name = "alerts"
    
    async def get_active_alerts(self, user_id: str) -> List[Dict[str, Any]]:
        """Get all active (unread) alerts for user."""
        response = self._get_table()\
            .select("*")\
            .eq("user_id", user_id)\
            .eq("is_read", False)\
            .is_("deleted_at", "null")\
            .order("created_at", desc=True)\
            .execute()
        return response.data or []
    
    async def get_by_trip(self, trip_id: str, user_id: str) -> List[Dict[str, Any]]:
        """Get alerts for a specific trip."""
        response = self._get_table()\
            .select("*")\
            .eq("trip_id", trip_id)\
            .eq("user_id", user_id)\
            .is_("deleted_at", "null")\
            .order("created_at", desc=True)\
            .execute()
        return response.data or []
    
    async def mark_as_read(self, alert_id: str, user_id: str) -> bool:
        """Mark alert as read."""
        response = await self.update(alert_id, user_id, {"is_read": True})
        return response is not None
    
    async def create_alert(
        self,
        user_id: str,
        trip_id: str,
        alert_type: str,
        title: str,
        message: str,
        severity: str = "info",
        metadata: Dict[str, Any] = None
    ) -> Dict[str, Any]:
        """Create a new alert."""
        data = {
            "user_id": user_id,
            "trip_id": trip_id,
            "type": alert_type,
            "title": title,
            "message": message,
            "severity": severity,
            "is_read": False,
            "metadata": metadata or {},
        }
        return await self.create(data)
