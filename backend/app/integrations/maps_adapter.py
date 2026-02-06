"""
SAFARNAMA - Maps Adapter (OpenStreetMap + OSRM)

LLM RULE: ItineraryService NEVER calls Maps API directly. Must go via MapsAdapter.
"""
import httpx
from typing import List, Dict, Any, Optional, Tuple
from app.core.config import settings


class MapsAdapter:
    """
    Adapter for OpenStreetMap (Nominatim) and OSRM APIs.
    
    - Nominatim: Geocoding (address ↔ coordinates)
    - OSRM: Route planning and navigation
    
    FREE - No API keys needed!
    """
    
    def __init__(self):
        self.nominatim_url = settings.NOMINATIM_URL
        self.osrm_url = settings.OSRM_URL
        self.timeout = 10  # seconds
        self.user_agent = f"{settings.APP_NAME}/1.0"
        
        # Headers for fair use compliance
        self.headers = {
            "User-Agent": self.user_agent,
            "Accept": "application/json",
        }
    
    async def geocode(self, address: str) -> Optional[Dict[str, Any]]:
        """
        Convert address to coordinates.
        
        Args:
            address: Human-readable address
            
        Returns:
            {"lat": float, "lon": float, "display_name": str, "address": {}}
        """
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.get(
                    f"{self.nominatim_url}/search",
                    params={
                        "q": address,
                        "format": "json",
                        "limit": 1,
                        "addressdetails": 1,
                    },
                    headers=self.headers
                )
                response.raise_for_status()
                data = response.json()
                
                if data:
                    result = data[0]
                    return {
                        "lat": float(result["lat"]),
                        "lon": float(result["lon"]),
                        "display_name": result["display_name"],
                        "address": result.get("address", {}),
                    }
                return None
                
        except Exception as e:
            print(f"Geocoding error: {e}")
            return None
    
    async def reverse_geocode(self, lat: float, lon: float) -> Optional[Dict[str, Any]]:
        """
        Convert coordinates to address.
        
        Args:
            lat: Latitude
            lon: Longitude
            
        Returns:
            {"display_name": str, "address": {}}
        """
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.get(
                    f"{self.nominatim_url}/reverse",
                    params={
                        "lat": lat,
                        "lon": lon,
                        "format": "json",
                        "addressdetails": 1,
                    },
                    headers=self.headers
                )
                response.raise_for_status()
                data = response.json()
                
                return {
                    "display_name": data.get("display_name", ""),
                    "address": data.get("address", {}),
                }
                
        except Exception as e:
            print(f"Reverse geocoding error: {e}")
            return None
    
    async def get_route(
        self,
        origin: Tuple[float, float],
        destination: Tuple[float, float],
        mode: str = "driving"
    ) -> Optional[Dict[str, Any]]:
        """
        Get route between two points.
        
        Args:
            origin: (lon, lat) tuple
            destination: (lon, lat) tuple
            mode: "driving" | "walking" | "cycling"
            
        Returns:
            {
                "distance_km": float,
                "duration_minutes": float,
                "geometry": str (polyline),
                "steps": []
            }
        """
        profile_map = {
            "driving": "car",
            "walking": "foot",
            "cycling": "bike",
        }
        profile = profile_map.get(mode, "car")
        
        try:
            # OSRM expects lon,lat order
            coords = f"{origin[0]},{origin[1]};{destination[0]},{destination[1]}"
            
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.get(
                    f"{self.osrm_url}/route/v1/{profile}/{coords}",
                    params={
                        "overview": "full",
                        "geometries": "polyline",
                        "steps": "true",
                    },
                    headers=self.headers
                )
                response.raise_for_status()
                data = response.json()
                
                if data.get("code") == "Ok" and data.get("routes"):
                    route = data["routes"][0]
                    return {
                        "distance_km": route["distance"] / 1000,
                        "duration_minutes": route["duration"] / 60,
                        "geometry": route.get("geometry", ""),
                        "steps": self._parse_steps(route.get("legs", [])),
                    }
                return None
                
        except Exception as e:
            print(f"Routing error: {e}")
            return None
    
    async def get_multi_route(
        self,
        waypoints: List[Tuple[float, float]],
        mode: str = "driving"
    ) -> Optional[Dict[str, Any]]:
        """
        Get route through multiple waypoints.
        
        Args:
            waypoints: List of (lon, lat) tuples
            mode: "driving" | "walking" | "cycling"
        """
        if len(waypoints) < 2:
            return None
        
        profile_map = {
            "driving": "car",
            "walking": "foot",
            "cycling": "bike",
        }
        profile = profile_map.get(mode, "car")
        
        try:
            coords = ";".join([f"{lon},{lat}" for lon, lat in waypoints])
            
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.get(
                    f"{self.osrm_url}/route/v1/{profile}/{coords}",
                    params={
                        "overview": "full",
                        "geometries": "polyline",
                        "steps": "true",
                    },
                    headers=self.headers
                )
                response.raise_for_status()
                data = response.json()
                
                if data.get("code") == "Ok" and data.get("routes"):
                    route = data["routes"][0]
                    return {
                        "distance_km": route["distance"] / 1000,
                        "duration_minutes": route["duration"] / 60,
                        "geometry": route.get("geometry", ""),
                        "legs": self._parse_legs(route.get("legs", [])),
                    }
                return None
                
        except Exception as e:
            print(f"Multi-routing error: {e}")
            return None
    
    async def search_places(self, query: str, near: Tuple[float, float] = None) -> List[Dict[str, Any]]:
        """
        Search for places.
        
        Args:
            query: Search query
            near: Optional (lat, lon) to search near
        """
        try:
            params = {
                "q": query,
                "format": "json",
                "limit": 10,
            }
            if near:
                params["viewbox"] = f"{near[1]-0.5},{near[0]+0.5},{near[1]+0.5},{near[0]-0.5}"
                params["bounded"] = 1
            
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.get(
                    f"{self.nominatim_url}/search",
                    params=params,
                    headers=self.headers
                )
                response.raise_for_status()
                data = response.json()
                
                return [
                    {
                        "name": place.get("display_name", "").split(",")[0],
                        "display_name": place.get("display_name", ""),
                        "lat": float(place["lat"]),
                        "lon": float(place["lon"]),
                        "type": place.get("type", ""),
                    }
                    for place in data
                ]
                
        except Exception as e:
            print(f"Place search error: {e}")
            return []
    
    def _parse_steps(self, legs: List[Dict]) -> List[Dict]:
        """Parse route steps from OSRM legs."""
        steps = []
        for leg in legs:
            for step in leg.get("steps", []):
                steps.append({
                    "instruction": step.get("maneuver", {}).get("instruction", ""),
                    "distance_m": step.get("distance", 0),
                    "duration_s": step.get("duration", 0),
                    "name": step.get("name", ""),
                })
        return steps
    
    def _parse_legs(self, legs: List[Dict]) -> List[Dict]:
        """Parse individual legs for multi-point routes."""
        return [
            {
                "distance_km": leg.get("distance", 0) / 1000,
                "duration_minutes": leg.get("duration", 0) / 60,
                "steps": self._parse_steps([leg]),
            }
            for leg in legs
        ]


# Singleton instance
_maps_adapter: Optional[MapsAdapter] = None


def get_maps_adapter() -> MapsAdapter:
    """Get singleton Maps adapter instance."""
    global _maps_adapter
    if _maps_adapter is None:
        _maps_adapter = MapsAdapter()
    return _maps_adapter
