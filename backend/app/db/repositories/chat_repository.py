"""
SAFARNAMA - Chat Repository
"""
from typing import List, Dict, Any
from app.db.repositories.base import BaseRepository


class ChatRepository(BaseRepository):
    """Repository for chat conversation persistence."""
    
    table_name = "chat_messages"
    
    async def get_conversation(self, user_id: str, limit: int = 50) -> List[Dict[str, Any]]:
        """Get conversation history for user."""
        response = self._get_table()\
            .select("*")\
            .eq("user_id", user_id)\
            .order("created_at", desc=True)\
            .limit(limit)\
            .execute()
        # Return in chronological order
        return list(reversed(response.data)) if response.data else []
    
    async def save_message(
        self,
        user_id: str,
        role: str,
        content: str,
        metadata: Dict[str, Any] = None
    ) -> Dict[str, Any]:
        """Save a chat message."""
        data = {
            "user_id": user_id,
            "role": role,
            "content": content,
            "metadata": metadata or {},
        }
        return await self.create(data)
    
    async def get_context_messages(self, user_id: str, limit: int = 10) -> List[Dict[str, Any]]:
        """Get recent messages for LLM context."""
        return await self.get_conversation(user_id, limit)
    
    async def clear_conversation(self, user_id: str) -> bool:
        """Clear all messages for user (soft delete)."""
        response = self._get_table()\
            .update({"deleted_at": "now()"})\
            .eq("user_id", user_id)\
            .is_("deleted_at", "null")\
            .execute()
        return bool(response.data)
