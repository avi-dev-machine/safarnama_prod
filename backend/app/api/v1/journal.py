"""
SAFARNAMA - Journal Endpoints
"""
from fastapi import APIRouter, Depends, HTTPException
from typing import List

from app.core.security import get_current_user, UserContext
from app.domain.journal.models import JournalEntry, JournalEntryCreate, JournalSummary
from app.domain.journal.service import get_journal_service

router = APIRouter()


@router.get("/trip/{trip_id}", response_model=List[JournalEntry])
async def get_journal_entries(
    trip_id: str,
    user: UserContext = Depends(get_current_user)
):
    """Get all journal entries for a trip."""
    service = get_journal_service()
    return await service.get_entries(user.user_id, trip_id)


@router.post("", response_model=JournalEntry)
async def create_entry(
    data: JournalEntryCreate,
    user: UserContext = Depends(get_current_user)
):
    """Create a new journal entry."""
    service = get_journal_service()
    entry = await service.create_entry(user.user_id, data)
    if not entry:
        raise HTTPException(status_code=500, detail="Failed to create entry")
    return entry


@router.get("/{entry_id}", response_model=JournalEntry)
async def get_entry(
    entry_id: str,
    user: UserContext = Depends(get_current_user)
):
    """Get a specific journal entry."""
    service = get_journal_service()
    entry = await service.get_entry(entry_id, user.user_id)
    if not entry:
        raise HTTPException(status_code=404, detail="Entry not found")
    return entry


@router.delete("/{entry_id}")
async def delete_entry(
    entry_id: str,
    user: UserContext = Depends(get_current_user)
):
    """Delete a journal entry."""
    service = get_journal_service()
    success = await service.delete_entry(entry_id, user.user_id)
    if not success:
        raise HTTPException(status_code=404, detail="Entry not found")
    return {"success": True}


@router.get("/trip/{trip_id}/summary", response_model=JournalSummary)
async def get_trip_summary(
    trip_id: str,
    user: UserContext = Depends(get_current_user)
):
    """Get AI-generated trip summary."""
    service = get_journal_service()
    return await service.generate_trip_summary(user.user_id, trip_id)
