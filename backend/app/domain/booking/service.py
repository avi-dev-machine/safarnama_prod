"""
SAFARNAMA - Booking Service

LLM RULES:
- All booking flows must be idempotent
- Payment confirmation is source of truth
"""
from typing import List, Optional, Dict, Any
from app.domain.booking.models import (
    Booking, BookingOffer, BookingSearchRequest, PaymentRequest,
    BookingType, BookingStatus
)
from app.db.repositories.booking_repository import BookingRepository
from app.integrations.payment_adapter import get_payment_adapter, PaymentAdapter


class BookingService:
    """
    Booking and payment service.
    
    Handles search, booking, and payment flows.
    """
    
    def __init__(self):
        self.repo = BookingRepository()
        self.payment: PaymentAdapter = get_payment_adapter()
    
    async def search_offers(
        self,
        request: BookingSearchRequest
    ) -> List[BookingOffer]:
        """
        Search for booking offers.
        
        Note: In Phase 1, returns mock offers.
        Phase 2 will integrate with actual booking providers.
        """
        # Mock offers for Phase 1
        offers = []
        
        if request.type == BookingType.HOTEL:
            offers = [
                BookingOffer(
                    id="offer_hotel_1",
                    provider="mock",
                    type=BookingType.HOTEL,
                    title=f"Budget Stay in {request.destination}",
                    description="Clean, comfortable budget accommodation",
                    price=1500.0 * request.travelers,
                    currency="INR",
                    details={"stars": 3, "breakfast": True},
                ),
                BookingOffer(
                    id="offer_hotel_2",
                    provider="mock",
                    type=BookingType.HOTEL,
                    title=f"Premium Hotel in {request.destination}",
                    description="Luxury accommodation with amenities",
                    price=4500.0 * request.travelers,
                    currency="INR",
                    details={"stars": 5, "breakfast": True, "pool": True},
                ),
            ]
        elif request.type == BookingType.FLIGHT:
            offers = [
                BookingOffer(
                    id="offer_flight_1",
                    provider="mock",
                    type=BookingType.FLIGHT,
                    title=f"Flight to {request.destination}",
                    description="Economy class",
                    price=3500.0 * request.travelers,
                    currency="INR",
                    departure=request.date,
                    duration_minutes=120,
                    details={"class": "economy", "stops": 0},
                ),
            ]
        elif request.type == BookingType.TRAIN:
            offers = [
                BookingOffer(
                    id="offer_train_1",
                    provider="mock",
                    type=BookingType.TRAIN,
                    title=f"Train to {request.destination}",
                    description="AC 3-Tier",
                    price=800.0 * request.travelers,
                    currency="INR",
                    departure=request.date,
                    duration_minutes=360,
                    details={"class": "3A"},
                ),
            ]
        
        return offers
    
    async def create_booking(
        self,
        user_id: str,
        trip_id: str,
        offer: BookingOffer
    ) -> Booking:
        """Create a booking from an offer."""
        booking_data = {
            "user_id": user_id,
            "trip_id": trip_id,
            "offer_id": offer.id,
            "type": offer.type.value,
            "status": BookingStatus.PENDING.value,
            "provider": offer.provider,
            "title": offer.title,
            "price": offer.price,
            "currency": offer.currency,
            "details": offer.details,
        }
        
        result = await self.repo.create(booking_data)
        return Booking(**result)
    
    async def initiate_payment(
        self,
        booking_id: str,
        user_id: str
    ) -> Optional[Dict[str, Any]]:
        """
        Initiate payment for a booking.
        
        Returns payment intent details for frontend.
        """
        booking_data = await self.repo.get_by_id(booking_id, user_id)
        if not booking_data:
            return None
        
        # Convert to paise/cents
        amount = int(booking_data["price"] * 100)
        currency = booking_data.get("currency", "inr").lower()
        
        # Create payment intent
        payment = await self.payment.create_payment_intent(
            amount=amount,
            currency=currency,
            metadata={"booking_id": booking_id, "user_id": user_id}
        )
        
        if payment:
            # Update booking with payment ID
            await self.repo.update(
                booking_id, user_id,
                {"payment_id": payment["payment_intent_id"]}
            )
        
        return payment
    
    async def confirm_booking(
        self,
        booking_id: str,
        user_id: str,
        payment_id: str
    ) -> Optional[Booking]:
        """
        Confirm booking after successful payment.
        
        Payment confirmation is source of truth.
        """
        # Verify payment
        payment_status = await self.payment.confirm_payment(payment_id)
        
        if not payment_status or payment_status.get("status") != "succeeded":
            return None
        
        # Update booking status
        result = await self.repo.update_status(
            booking_id, user_id,
            BookingStatus.CONFIRMED.value,
            payment_id
        )
        
        if result:
            # Generate confirmation code
            confirmation_code = f"SAF{booking_id[:8].upper()}"
            await self.repo.update(
                booking_id, user_id,
                {"confirmation_code": confirmation_code}
            )
            result["confirmation_code"] = confirmation_code
            return Booking(**result)
        
        return None
    
    async def get_bookings(self, user_id: str, trip_id: str) -> List[Booking]:
        """Get all bookings for a trip."""
        results = await self.repo.get_by_trip(trip_id, user_id)
        return [Booking(**r) for r in results]
    
    async def cancel_booking(
        self,
        booking_id: str,
        user_id: str
    ) -> Optional[Booking]:
        """Cancel a booking and initiate refund."""
        booking_data = await self.repo.get_by_id(booking_id, user_id)
        if not booking_data:
            return None
        
        # Initiate refund if payment was made
        if booking_data.get("payment_id"):
            await self.payment.refund_payment(booking_data["payment_id"])
        
        # Update status
        result = await self.repo.update_status(
            booking_id, user_id,
            BookingStatus.CANCELLED.value
        )
        
        return Booking(**result) if result else None


# Singleton
_booking_service = None


def get_booking_service() -> BookingService:
    """Get singleton booking service."""
    global _booking_service
    if _booking_service is None:
        _booking_service = BookingService()
    return _booking_service
