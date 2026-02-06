"""
SAFARNAMA - Itinerary Service

LLM RULE: ItineraryService NEVER calls Maps API directly. Must go via MapsAdapter.
"""
from typing import Optional, Dict, Any, Tuple
from app.domain.itinerary.models import (
    Itinerary, ItineraryRequest, DayPlan, Activity, Route, RouteRequest
)
from app.integrations.maps_adapter import get_maps_adapter, MapsAdapter
from app.integrations.groq_adapter import get_groq_adapter, GroqAdapter


class ItineraryService:
    """
    Itinerary and routing service.
    
    Generates AI-powered itineraries and calculates routes.
    """
    
    def __init__(self):
        self.maps: MapsAdapter = get_maps_adapter()
        self.groq: GroqAdapter = get_groq_adapter()
    
    async def generate_itinerary(
        self,
        user_id: str,
        trip_id: str,
        request: ItineraryRequest
    ) -> Itinerary:
        """
        Generate AI-powered itinerary.
        
        Flow:
        1. Get destination coordinates
        2. Generate AI itinerary
        3. Return structured itinerary
        """
        # Get destination coordinates
        geo = await self.maps.geocode(request.destination)
        
        # Generate AI itinerary content
        ai_content = await self.groq.generate_itinerary(
            destination=request.destination,
            duration_days=request.duration_days,
            preferences=request.preferences
        )
        
        # Create structured itinerary
        days = []
        for day_num in range(1, request.duration_days + 1):
            days.append(DayPlan(
                day_number=day_num,
                title=f"Day {day_num} in {request.destination}",
                activities=[],
                notes=None,
            ))
        
        return Itinerary(
            trip_id=trip_id,
            user_id=user_id,
            days=days,
            routes=[],
            total_cost_estimate=request.budget,
            ai_summary=ai_content,
        )
    
    async def get_route(
        self,
        origin: str,
        destination: str,
        mode: str = "driving"
    ) -> Optional[Route]:
        """
        Calculate route between two locations.
        
        Uses MapsAdapter (never calls API directly).
        """
        # Geocode locations
        origin_geo = await self.maps.geocode(origin)
        dest_geo = await self.maps.geocode(destination)
        
        if not origin_geo or not dest_geo:
            return None
        
        # Get route
        route_data = await self.maps.get_route(
            origin=(origin_geo["lon"], origin_geo["lat"]),
            destination=(dest_geo["lon"], dest_geo["lat"]),
            mode=mode
        )
        
        if not route_data:
            return None
        
        return Route(
            origin=origin,
            destination=destination,
            distance_km=route_data["distance_km"],
            duration_minutes=route_data["duration_minutes"],
            mode=mode,
            geometry=route_data.get("geometry"),
        )
    
    async def geocode(self, address: str) -> Optional[Dict[str, Any]]:
        """Geocode an address."""
        return await self.maps.geocode(address)
    
    async def search_places(
        self,
        query: str,
        near: Optional[Tuple[float, float]] = None
    ):
        """Search for places."""
        return await self.maps.search_places(query, near)
    
    async def score_route(self, route: Route, preferences: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Score a route based on factors.
        
        Scoring factors:
        - Time
        - Cost
        - Scenic
        - User preferences
        """
        scores = {
            "time_score": max(0, 100 - route.duration_minutes / 6),  # Lower time = higher score
            "distance_score": max(0, 100 - route.distance_km / 10),
            "overall": 0,
        }
        
        # Weight scores
        weights = {
            "time_score": 0.5,
            "distance_score": 0.5,
        }
        
        if preferences:
            if preferences.get("prefer_scenic"):
                weights["distance_score"] = 0.3
                weights["time_score"] = 0.3
            if preferences.get("prefer_fast"):
                weights["time_score"] = 0.7
                weights["distance_score"] = 0.3
        
        scores["overall"] = sum(
            scores[k] * weights.get(k, 0.5)
            for k in ["time_score", "distance_score"]
        )
        
        return scores


# Singleton
_itinerary_service = None


def get_itinerary_service() -> ItineraryService:
    """Get singleton itinerary service."""
    global _itinerary_service
    if _itinerary_service is None:
        _itinerary_service = ItineraryService()
    return _itinerary_service
