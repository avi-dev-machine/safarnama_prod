"""
SAFARNAMA - Weather Adapter (OpenWeatherMap)
"""
import httpx
from typing import Dict, Any, Optional, List
from app.core.config import settings


class WeatherAdapter:
    """
    Adapter for OpenWeatherMap API.
    
    Provides weather data for safety alerts and trip planning.
    """
    
    def __init__(self):
        self.api_key = settings.OPENWEATHER_API_KEY
        self.base_url = "https://api.openweathermap.org/data/2.5"
        self.timeout = 10  # seconds
    
    async def get_current_weather(self, lat: float, lon: float) -> Optional[Dict[str, Any]]:
        """
        Get current weather for coordinates.
        
        Returns:
            {
                "temp": float (Celsius),
                "feels_like": float,
                "humidity": int,
                "description": str,
                "icon": str,
                "wind_speed": float (m/s),
                "alerts": []
            }
        """
        if not self.api_key:
            return None
        
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.get(
                    f"{self.base_url}/weather",
                    params={
                        "lat": lat,
                        "lon": lon,
                        "appid": self.api_key,
                        "units": "metric",
                    }
                )
                response.raise_for_status()
                data = response.json()
                
                return {
                    "temp": data["main"]["temp"],
                    "feels_like": data["main"]["feels_like"],
                    "humidity": data["main"]["humidity"],
                    "description": data["weather"][0]["description"] if data["weather"] else "",
                    "icon": data["weather"][0]["icon"] if data["weather"] else "",
                    "wind_speed": data["wind"]["speed"],
                    "city": data.get("name", ""),
                }
                
        except Exception as e:
            print(f"Weather API error: {e}")
            return None
    
    async def get_forecast(self, lat: float, lon: float, days: int = 5) -> Optional[List[Dict[str, Any]]]:
        """
        Get weather forecast for next N days.
        
        Returns list of daily forecasts.
        """
        if not self.api_key:
            return None
        
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.get(
                    f"{self.base_url}/forecast",
                    params={
                        "lat": lat,
                        "lon": lon,
                        "appid": self.api_key,
                        "units": "metric",
                        "cnt": days * 8,  # 3-hour intervals
                    }
                )
                response.raise_for_status()
                data = response.json()
                
                # Group by day
                forecasts = []
                seen_dates = set()
                
                for item in data.get("list", []):
                    date = item["dt_txt"].split(" ")[0]
                    if date not in seen_dates and len(forecasts) < days:
                        seen_dates.add(date)
                        forecasts.append({
                            "date": date,
                            "temp_min": item["main"]["temp_min"],
                            "temp_max": item["main"]["temp_max"],
                            "humidity": item["main"]["humidity"],
                            "description": item["weather"][0]["description"] if item["weather"] else "",
                            "icon": item["weather"][0]["icon"] if item["weather"] else "",
                            "wind_speed": item["wind"]["speed"],
                        })
                
                return forecasts
                
        except Exception as e:
            print(f"Forecast API error: {e}")
            return None
    
    async def get_weather_by_city(self, city: str) -> Optional[Dict[str, Any]]:
        """Get current weather by city name."""
        if not self.api_key:
            return None
        
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.get(
                    f"{self.base_url}/weather",
                    params={
                        "q": city,
                        "appid": self.api_key,
                        "units": "metric",
                    }
                )
                response.raise_for_status()
                data = response.json()
                
                return {
                    "temp": data["main"]["temp"],
                    "feels_like": data["main"]["feels_like"],
                    "humidity": data["main"]["humidity"],
                    "description": data["weather"][0]["description"] if data["weather"] else "",
                    "icon": data["weather"][0]["icon"] if data["weather"] else "",
                    "wind_speed": data["wind"]["speed"],
                    "city": data.get("name", city),
                    "lat": data["coord"]["lat"],
                    "lon": data["coord"]["lon"],
                }
                
        except Exception as e:
            print(f"Weather by city error: {e}")
            return None
    
    def check_severe_weather(self, weather: Dict[str, Any]) -> List[Dict[str, str]]:
        """
        Check for severe weather conditions that should trigger alerts.
        
        Returns list of alert messages.
        """
        alerts = []
        
        if weather.get("temp", 25) > 40:
            alerts.append({
                "type": "heat",
                "severity": "warning",
                "message": f"Extreme heat warning: {weather['temp']}°C. Stay hydrated and avoid outdoor activities.",
            })
        elif weather.get("temp", 25) < 0:
            alerts.append({
                "type": "cold",
                "severity": "warning",
                "message": f"Cold weather alert: {weather['temp']}°C. Dress warmly.",
            })
        
        if weather.get("wind_speed", 0) > 20:
            alerts.append({
                "type": "wind",
                "severity": "warning",
                "message": f"High wind warning: {weather['wind_speed']} m/s. Travel may be affected.",
            })
        
        description = weather.get("description", "").lower()
        if any(word in description for word in ["storm", "thunderstorm", "heavy rain", "tornado"]):
            alerts.append({
                "type": "storm",
                "severity": "danger",
                "message": f"Severe weather: {weather['description']}. Consider postponing travel.",
            })
        
        return alerts


# Singleton instance
_weather_adapter: Optional[WeatherAdapter] = None


def get_weather_adapter() -> WeatherAdapter:
    """Get singleton Weather adapter instance."""
    global _weather_adapter
    if _weather_adapter is None:
        _weather_adapter = WeatherAdapter()
    return _weather_adapter
