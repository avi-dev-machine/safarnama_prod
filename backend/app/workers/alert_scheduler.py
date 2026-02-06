"""
SAFARNAMA - Alert Scheduler Worker

LLM RULE: Alerts are ALWAYS async via workers.
"""
import asyncio
from typing import List
from datetime import datetime, timedelta

from app.db.repositories.trip_repository import TripRepository
from app.domain.alerts.service import get_alert_service
from app.integrations.weather_adapter import get_weather_adapter


class AlertScheduler:
    """
    Background worker for polling alerts.
    
    WORKER FLOW:
    1. Fetch active trips
    2. Query Weather/Transport APIs
    3. Match geo + time
    4. Create alert
    5. Push notification
    6. Persist alert
    """
    
    def __init__(self):
        self.trip_repo = TripRepository()
        self.alert_service = get_alert_service()
        self.weather = get_weather_adapter()
        self.poll_interval = 300  # 5 minutes
    
    async def check_trip_alerts(self, trip: dict, user_id: str):
        """Check alerts for a single trip."""
        # Get trip destination coordinates
        destination = trip.get("destination", "")
        if not destination:
            return
        
        # In production, would use maps adapter to geocode
        # For now, skip if no coordinates in metadata
        metadata = trip.get("metadata", {})
        lat = metadata.get("lat")
        lon = metadata.get("lon")
        
        if lat and lon:
            await self.alert_service.check_weather_alerts(
                user_id=user_id,
                trip_id=trip["id"],
                lat=lat,
                lon=lon
            )
    
    async def run_once(self):
        """Run single check cycle."""
        print(f"[AlertScheduler] Running check at {datetime.now()}")
        
        # In production, would iterate over all users with active trips
        # For Phase 1, this is a stub that would be called by Celery/RQ
        pass
    
    async def run(self):
        """Run continuous polling loop."""
        while True:
            try:
                await self.run_once()
            except Exception as e:
                print(f"[AlertScheduler] Error: {e}")
            
            await asyncio.sleep(self.poll_interval)


# Background task function for Celery/RQ
async def check_alerts_task():
    """Celery/RQ task entry point."""
    scheduler = AlertScheduler()
    await scheduler.run_once()
