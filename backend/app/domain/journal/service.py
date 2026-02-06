"""
SAFARNAMA - Journal Service
"""
from typing import List, Optional
from app.domain.journal.models import JournalEntry, JournalEntryCreate, JournalSummary
from app.db.supabase_client import get_supabase_client
from app.integrations.groq_adapter import get_groq_adapter


class JournalService:
    """
    Travel journal service.
    
    Handles journal entries and AI summaries.
    """
    
    TABLE_NAME = "journal_entries"
    
    def __init__(self):
        self.client = get_supabase_client()
        self.groq = get_groq_adapter()
    
    async def create_entry(
        self,
        user_id: str,
        data: JournalEntryCreate
    ) -> JournalEntry:
        """Create a new journal entry."""
        entry_data = {
            "user_id": user_id,
            "trip_id": data.trip_id,
            "title": data.title,
            "content": data.content,
            "location": data.location,
            "lat": data.lat,
            "lon": data.lon,
            "mood": data.mood,
            "media_urls": [],
            "metadata": {},
        }
        
        response = self.client.table(self.TABLE_NAME).insert(entry_data).execute()
        return JournalEntry(**response.data[0]) if response.data else None
    
    async def get_entries(
        self,
        user_id: str,
        trip_id: str
    ) -> List[JournalEntry]:
        """Get all journal entries for a trip."""
        response = self.client.table(self.TABLE_NAME)\
            .select("*")\
            .eq("user_id", user_id)\
            .eq("trip_id", trip_id)\
            .order("created_at", desc=True)\
            .execute()
        
        return [JournalEntry(**r) for r in response.data] if response.data else []
    
    async def get_entry(
        self,
        entry_id: str,
        user_id: str
    ) -> Optional[JournalEntry]:
        """Get a specific journal entry."""
        response = self.client.table(self.TABLE_NAME)\
            .select("*")\
            .eq("id", entry_id)\
            .eq("user_id", user_id)\
            .single()\
            .execute()
        
        return JournalEntry(**response.data) if response.data else None
    
    async def update_entry(
        self,
        entry_id: str,
        user_id: str,
        data: dict
    ) -> Optional[JournalEntry]:
        """Update a journal entry."""
        response = self.client.table(self.TABLE_NAME)\
            .update(data)\
            .eq("id", entry_id)\
            .eq("user_id", user_id)\
            .execute()
        
        return JournalEntry(**response.data[0]) if response.data else None
    
    async def delete_entry(
        self,
        entry_id: str,
        user_id: str
    ) -> bool:
        """Delete a journal entry."""
        response = self.client.table(self.TABLE_NAME)\
            .delete()\
            .eq("id", entry_id)\
            .eq("user_id", user_id)\
            .execute()
        
        return bool(response.data)
    
    async def generate_trip_summary(
        self,
        user_id: str,
        trip_id: str
    ) -> JournalSummary:
        """Generate AI summary of trip journal."""
        entries = await self.get_entries(user_id, trip_id)
        
        if not entries:
            return JournalSummary(
                trip_id=trip_id,
                summary="No journal entries yet.",
                highlights=[],
                total_entries=0,
            )
        
        # Compile entries for AI
        entries_text = "\n\n".join([
            f"**{e.title}** ({e.location or 'Unknown location'})\n{e.content}"
            for e in entries
        ])
        
        # Generate summary with AI
        prompt = f"Summarize this travel journal in 2-3 sentences and list 3 highlights:\n\n{entries_text}"
        
        summary = await self.groq.chat_completion(
            messages=[{"role": "user", "content": prompt}],
            system_prompt="You are a travel writer. Create concise, engaging summaries."
        )
        
        return JournalSummary(
            trip_id=trip_id,
            summary=summary,
            highlights=[],  # Could parse from AI response
            total_entries=len(entries),
        )


# Singleton
_journal_service = None


def get_journal_service() -> JournalService:
    """Get singleton journal service."""
    global _journal_service
    if _journal_service is None:
        _journal_service = JournalService()
    return _journal_service
