"""
SAFARNAMA - Journal Summarizer Worker
"""
import asyncio
from datetime import datetime

from app.domain.journal.service import get_journal_service


class JournalSummarizer:
    """
    Background worker for generating AI journal summaries.
    
    Processes journal entries and generates summaries.
    """
    
    def __init__(self):
        self.service = get_journal_service()
    
    async def summarize_trip(self, user_id: str, trip_id: str):
        """Generate summary for a specific trip."""
        return await self.service.generate_trip_summary(user_id, trip_id)
    
    async def run_once(self):
        """Run single summarization cycle."""
        print(f"[JournalSummarizer] Running at {datetime.now()}")
        # In production, would find trips with new unsummarized entries
        pass


# Background task function for Celery/RQ
async def summarize_journal_task(user_id: str, trip_id: str):
    """Celery/RQ task entry point."""
    summarizer = JournalSummarizer()
    return await summarizer.summarize_trip(user_id, trip_id)
