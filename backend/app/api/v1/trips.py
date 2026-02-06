"""
SAFARNAMA - Trip Endpoints
"""
from fastapi import APIRouter, Depends, HTTPException
from typing import List

from app.core.security import get_current_user, UserContext
from app.domain.trips.models import Trip, TripCreate, TripUpdate, TripSummary
from app.domain.trips.service import get_trip_service

router = APIRouter()


@router.get("", response_model=List[TripSummary])
async def list_trips(
    user: UserContext = Depends(get_current_user)
):
    """Get all trips for user."""
    service = get_trip_service()
    return await service.get_trips(user.user_id)


@router.post("", response_model=Trip)
async def create_trip(
    data: TripCreate,
    user: UserContext = Depends(get_current_user)
):
    """Create a new trip."""
    service = get_trip_service()
    return await service.create_trip(user.user_id, data)


@router.get("/current", response_model=Trip)
async def get_current_trip(
    user: UserContext = Depends(get_current_user)
):
    """Get the current active trip."""
    service = get_trip_service()
    trip = await service.get_current_trip(user.user_id)
    if not trip:
        raise HTTPException(status_code=404, detail="No active trip found")
    return trip


@router.get("/{trip_id}", response_model=Trip)
async def get_trip(
    trip_id: str,
    user: UserContext = Depends(get_current_user)
):
    """Get trip by ID."""
    service = get_trip_service()
    trip = await service.get_trip(trip_id, user.user_id)
    if not trip:
        raise HTTPException(status_code=404, detail="Trip not found")
    return trip


@router.put("/{trip_id}", response_model=Trip)
async def update_trip(
    trip_id: str,
    data: TripUpdate,
    user: UserContext = Depends(get_current_user)
):
    """Update trip details."""
    service = get_trip_service()
    trip = await service.update_trip(trip_id, user.user_id, data)
    if not trip:
        raise HTTPException(status_code=404, detail="Trip not found")
    return trip


@router.post("/{trip_id}/start", response_model=Trip)
async def start_trip(
    trip_id: str,
    user: UserContext = Depends(get_current_user)
):
    """Start a trip (change status to active)."""
    service = get_trip_service()
    trip = await service.start_trip(trip_id, user.user_id)
    if not trip:
        raise HTTPException(status_code=404, detail="Trip not found")
    return trip


@router.post("/{trip_id}/complete", response_model=Trip)
async def complete_trip(
    trip_id: str,
    user: UserContext = Depends(get_current_user)
):
    """Complete a trip."""
    service = get_trip_service()
    trip = await service.complete_trip(trip_id, user.user_id)
    if not trip:
        raise HTTPException(status_code=404, detail="Trip not found")
    return trip


@router.delete("/{trip_id}")
async def delete_trip(
    trip_id: str,
    user: UserContext = Depends(get_current_user)
):
    """Delete a trip (soft delete)."""
    service = get_trip_service()
    success = await service.delete_trip(trip_id, user.user_id)
    if not success:
        raise HTTPException(status_code=404, detail="Trip not found")
    return {"success": True}
