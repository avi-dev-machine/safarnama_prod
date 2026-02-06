"""
SAFARNAMA - Alerts Endpoints
"""
from fastapi import APIRouter, Depends, HTTPException
from typing import List

from app.core.security import get_current_user, UserContext
from app.domain.alerts.models import Alert, AlertCreate
from app.domain.alerts.service import get_alert_service

router = APIRouter()


@router.get("", response_model=List[Alert])
async def get_alerts(
    user: UserContext = Depends(get_current_user)
):
    """Get all active alerts for user."""
    service = get_alert_service()
    return await service.get_alerts(user.user_id)


@router.get("/trip/{trip_id}", response_model=List[Alert])
async def get_trip_alerts(
    trip_id: str,
    user: UserContext = Depends(get_current_user)
):
    """Get alerts for a specific trip."""
    service = get_alert_service()
    return await service.get_trip_alerts(trip_id, user.user_id)


@router.post("", response_model=Alert)
async def create_alert(
    data: AlertCreate,
    user: UserContext = Depends(get_current_user)
):
    """Create a new alert."""
    service = get_alert_service()
    return await service.create_alert(user.user_id, data)


@router.post("/{alert_id}/read")
async def mark_as_read(
    alert_id: str,
    user: UserContext = Depends(get_current_user)
):
    """Mark alert as read."""
    service = get_alert_service()
    success = await service.mark_as_read(alert_id, user.user_id)
    if not success:
        raise HTTPException(status_code=404, detail="Alert not found")
    return {"success": True}


@router.post("/check-weather/{trip_id}", response_model=List[Alert])
async def check_weather_alerts(
    trip_id: str,
    lat: float,
    lon: float,
    user: UserContext = Depends(get_current_user)
):
    """Check for weather alerts at location."""
    service = get_alert_service()
    return await service.check_weather_alerts(user.user_id, trip_id, lat, lon)
