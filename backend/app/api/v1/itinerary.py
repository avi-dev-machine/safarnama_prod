"""
SAFARNAMA - Itinerary Endpoints
"""
from fastapi import APIRouter, Depends, HTTPException
from typing import Dict, Any, Optional, List

from app.core.security import get_current_user, UserContext
from app.domain.itinerary.models import Itinerary, ItineraryRequest, Route, RouteRequest
from app.domain.itinerary.service import get_itinerary_service

router = APIRouter()


@router.post("/generate/{trip_id}", response_model=Itinerary)
async def generate_itinerary(
    trip_id: str,
    request: ItineraryRequest,
    user: UserContext = Depends(get_current_user)
):
    """Generate AI-powered itinerary for a trip."""
    service = get_itinerary_service()
    return await service.generate_itinerary(user.user_id, trip_id, request)


@router.post("/route", response_model=Route)
async def get_route(
    request: RouteRequest,
    user: UserContext = Depends(get_current_user)
):
    """Calculate route between two locations."""
    service = get_itinerary_service()
    route = await service.get_route(request.origin, request.destination, request.mode)
    if not route:
        raise HTTPException(status_code=404, detail="Route not found")
    return route


@router.get("/geocode")
async def geocode(
    address: str,
    user: UserContext = Depends(get_current_user)
) -> Optional[Dict[str, Any]]:
    """Geocode an address to coordinates."""
    service = get_itinerary_service()
    result = await service.geocode(address)
    if not result:
        raise HTTPException(status_code=404, detail="Location not found")
    return result


@router.get("/places")
async def search_places(
    query: str,
    lat: Optional[float] = None,
    lon: Optional[float] = None,
    user: UserContext = Depends(get_current_user)
) -> List[Dict[str, Any]]:
    """Search for places."""
    service = get_itinerary_service()
    near = (lat, lon) if lat and lon else None
    return await service.search_places(query, near)
