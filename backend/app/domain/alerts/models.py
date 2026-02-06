"""
SAFARNAMA - Alerts Domain Models
"""
from pydantic import BaseModel, Field
from typing import Optional, Dict, Any
from enum import Enum
from datetime import datetime


class AlertType(str, Enum):
    """Types of alerts."""
    WEATHER = "weather"
    SAFETY = "safety"
    TRANSPORT = "transport"
    BOOKING = "booking"
    REMINDER = "reminder"


class AlertSeverity(str, Enum):
    """Alert severity levels."""
    INFO = "info"
    WARNING = "warning"
    DANGER = "danger"


class Alert(BaseModel):
    """Alert model."""
    id: Optional[str] = None
    user_id: str
    trip_id: str
    type: AlertType
    severity: AlertSeverity = AlertSeverity.INFO
    title: str
    message: str
    is_read: bool = False
    metadata: Dict[str, Any] = Field(default_factory=dict)
    created_at: Optional[datetime] = None


class AlertCreate(BaseModel):
    """Request to create an alert."""
    trip_id: str
    type: AlertType
    severity: AlertSeverity = AlertSeverity.INFO
    title: str
    message: str
    metadata: Dict[str, Any] = Field(default_factory=dict)
