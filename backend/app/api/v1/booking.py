"""
SAFARNAMA - Booking Endpoints
"""
from fastapi import APIRouter, Depends, HTTPException
from typing import List, Dict, Any

from app.core.security import get_current_user, UserContext
from app.domain.booking.models import (
    Booking, BookingOffer, BookingSearchRequest, BookingType
)
from app.domain.booking.service import get_booking_service

router = APIRouter()


@router.post("/search", response_model=List[BookingOffer])
async def search_offers(
    request: BookingSearchRequest,
    user: UserContext = Depends(get_current_user)
):
    """Search for booking offers."""
    service = get_booking_service()
    return await service.search_offers(request)


@router.post("/create/{trip_id}", response_model=Booking)
async def create_booking(
    trip_id: str,
    offer: BookingOffer,
    user: UserContext = Depends(get_current_user)
):
    """Create a booking from an offer."""
    service = get_booking_service()
    return await service.create_booking(user.user_id, trip_id, offer)


@router.post("/{booking_id}/pay")
async def initiate_payment(
    booking_id: str,
    user: UserContext = Depends(get_current_user)
) -> Dict[str, Any]:
    """Initiate payment for a booking."""
    service = get_booking_service()
    result = await service.initiate_payment(booking_id, user.user_id)
    if not result:
        raise HTTPException(status_code=404, detail="Booking not found")
    return result


@router.post("/{booking_id}/confirm", response_model=Booking)
async def confirm_booking(
    booking_id: str,
    payment_id: str,
    user: UserContext = Depends(get_current_user)
):
    """Confirm booking after payment."""
    service = get_booking_service()
    booking = await service.confirm_booking(booking_id, user.user_id, payment_id)
    if not booking:
        raise HTTPException(status_code=400, detail="Booking confirmation failed")
    return booking


@router.get("/trip/{trip_id}", response_model=List[Booking])
async def get_trip_bookings(
    trip_id: str,
    user: UserContext = Depends(get_current_user)
):
    """Get all bookings for a trip."""
    service = get_booking_service()
    return await service.get_bookings(user.user_id, trip_id)


@router.post("/{booking_id}/cancel", response_model=Booking)
async def cancel_booking(
    booking_id: str,
    user: UserContext = Depends(get_current_user)
):
    """Cancel a booking."""
    service = get_booking_service()
    booking = await service.cancel_booking(booking_id, user.user_id)
    if not booking:
        raise HTTPException(status_code=404, detail="Booking not found")
    return booking
