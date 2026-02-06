"""
SAFARNAMA - User Repository
"""
from typing import Optional, Dict, Any
from app.db.repositories.base import BaseRepository


class UserRepository(BaseRepository):
    """Repository for user data access."""
    
    table_name = "users"
    
    async def get_by_email(self, email: str) -> Optional[Dict[str, Any]]:
        """Get user by email."""
        response = self._get_table()\
            .select("*")\
            .eq("email", email)\
            .single()\
            .execute()
        return response.data if response.data else None
    
    async def update_preferences(self, user_id: str, preferences: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Update user preferences."""
        response = self._get_table()\
            .update({"preferences": preferences})\
            .eq("id", user_id)\
            .execute()
        return response.data[0] if response.data else None
