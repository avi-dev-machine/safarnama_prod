"""
SAFARNAMA - Alerts Service

LLM RULE: Alerts are ALWAYS async via workers.
"""
from typing import List, Optional
from app.domain.alerts.models import Alert, AlertCreate, AlertType, AlertSeverity
from app.db.repositories.alert_repository import AlertRepository
from app.integrations.weather_adapter import get_weather_adapter, WeatherAdapter
from app.integrations.notification_adapter import get_notification_adapter


class AlertService:
    """
    Safety alerts service.
    
    Handles alert creation, retrieval, and weather-based alerts.
    """
    
    def __init__(self):
        self.repo = AlertRepository()
        self.weather: WeatherAdapter = get_weather_adapter()
        self.notifications = get_notification_adapter()
    
    async def get_alerts(self, user_id: str) -> List[Alert]:
        """Get all active alerts for user."""
        results = await self.repo.get_active_alerts(user_id)
        return [Alert(**r) for r in results]
    
    async def get_trip_alerts(self, trip_id: str, user_id: str) -> List[Alert]:
        """Get alerts for a specific trip."""
        results = await self.repo.get_by_trip(trip_id, user_id)
        return [Alert(**r) for r in results]
    
    async def create_alert(
        self,
        user_id: str,
        data: AlertCreate
    ) -> Alert:
        """Create a new alert."""
        result = await self.repo.create_alert(
            user_id=user_id,
            trip_id=data.trip_id,
            alert_type=data.type.value,
            title=data.title,
            message=data.message,
            severity=data.severity.value,
            metadata=data.metadata,
        )
        return Alert(**result)
    
    async def mark_as_read(self, alert_id: str, user_id: str) -> bool:
        """Mark alert as read."""
        return await self.repo.mark_as_read(alert_id, user_id)
    
    async def check_weather_alerts(
        self,
        user_id: str,
        trip_id: str,
        lat: float,
        lon: float
    ) -> List[Alert]:
        """
        Check for weather alerts at location.
        
        Creates alerts if severe weather detected.
        """
        weather = await self.weather.get_current_weather(lat, lon)
        if not weather:
            return []
        
        # Check for severe conditions
        severe_conditions = self.weather.check_severe_weather(weather)
        
        alerts = []
        for condition in severe_conditions:
            alert_data = AlertCreate(
                trip_id=trip_id,
                type=AlertType.WEATHER,
                severity=AlertSeverity(condition["severity"]),
                title=f"Weather Alert: {condition['type'].title()}",
                message=condition["message"],
                metadata={
                    "weather": weather,
                    "location": {"lat": lat, "lon": lon},
                },
            )
            alert = await self.create_alert(user_id, alert_data)
            alerts.append(alert)
        
        return alerts
    
    async def send_push_alert(
        self,
        device_token: str,
        alert: Alert
    ) -> bool:
        """Send push notification for alert."""
        result = await self.notifications.send_notification(
            token=device_token,
            title=alert.title,
            body=alert.message,
            data={
                "alert_id": alert.id or "",
                "type": alert.type.value,
                "severity": alert.severity.value,
            }
        )
        return result is not None and result.get("success", False)


# Singleton
_alert_service = None


def get_alert_service() -> AlertService:
    """Get singleton alert service."""
    global _alert_service
    if _alert_service is None:
        _alert_service = AlertService()
    return _alert_service
