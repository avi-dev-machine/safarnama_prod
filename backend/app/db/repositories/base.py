"""
SAFARNAMA - Base Repository
"""
from typing import TypeVar, Generic, Optional, List, Dict, Any
from supabase import Client
from app.db.supabase_client import get_supabase_client

T = TypeVar("T")


class BaseRepository(Generic[T]):
    """
    Base repository with common CRUD operations.
    
    LLM RULE: All tables scoped by user_id for RLS compliance.
    """
    
    table_name: str = ""
    
    def __init__(self):
        self.client: Client = get_supabase_client()
    
    def _get_table(self):
        """Get table reference."""
        return self.client.table(self.table_name)
    
    async def get_by_id(self, id: str, user_id: str) -> Optional[Dict[str, Any]]:
        """Get single record by ID, scoped to user."""
        response = self._get_table()\
            .select("*")\
            .eq("id", id)\
            .eq("user_id", user_id)\
            .single()\
            .execute()
        return response.data if response.data else None
    
    async def get_all(self, user_id: str, limit: int = 100) -> List[Dict[str, Any]]:
        """Get all records for user."""
        response = self._get_table()\
            .select("*")\
            .eq("user_id", user_id)\
            .limit(limit)\
            .execute()
        return response.data or []
    
    async def create(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Create new record."""
        response = self._get_table()\
            .insert(data)\
            .execute()
        return response.data[0] if response.data else {}
    
    async def update(self, id: str, user_id: str, data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Update record by ID, scoped to user."""
        response = self._get_table()\
            .update(data)\
            .eq("id", id)\
            .eq("user_id", user_id)\
            .execute()
        return response.data[0] if response.data else None
    
    async def delete(self, id: str, user_id: str) -> bool:
        """Soft delete record by ID, scoped to user."""
        response = self._get_table()\
            .update({"deleted_at": "now()"})\
            .eq("id", id)\
            .eq("user_id", user_id)\
            .execute()
        return bool(response.data)
    
    async def hard_delete(self, id: str, user_id: str) -> bool:
        """Hard delete record by ID (for compliance)."""
        response = self._get_table()\
            .delete()\
            .eq("id", id)\
            .eq("user_id", user_id)\
            .execute()
        return bool(response.data)
