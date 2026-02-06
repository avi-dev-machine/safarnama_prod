"""
SAFARNAMA - API v1 Router
"""
from fastapi import APIRouter

from app.api.v1 import chat, trips, itinerary, booking, alerts, journal, wallet, health

api_router = APIRouter()

# Include all routers
api_router.include_router(health.router, tags=["Health"])
api_router.include_router(chat.router, prefix="/chat", tags=["Chat"])
api_router.include_router(trips.router, prefix="/trips", tags=["Trips"])
api_router.include_router(itinerary.router, prefix="/itinerary", tags=["Itinerary"])
api_router.include_router(booking.router, prefix="/booking", tags=["Booking"])
api_router.include_router(alerts.router, prefix="/alerts", tags=["Alerts"])
api_router.include_router(journal.router, prefix="/journal", tags=["Journal"])
api_router.include_router(wallet.router, prefix="/wallet", tags=["Wallet"])
