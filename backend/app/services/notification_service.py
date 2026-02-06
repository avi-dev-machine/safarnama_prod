"""
SAFARNAMA - Notification Service

LLM RULE: All push logic must go via NotificationService.
"""
from typing import Optional, List
from app.integrations.notification_adapter import get_notification_adapter


class NotificationService:
    """
    Notification service abstraction.
    
    Handles realtime + websocket delivery.
    """
    
    def __init__(self):
        self.adapter = get_notification_adapter()
    
    async def send_push(
        self,
        user_token: str,
        title: str,
        body: str,
        data: dict = None
    ) -> bool:
        """Send push notification to user."""
        result = await self.adapter.send_notification(
            token=user_token,
            title=title,
            body=body,
            data=data or {}
        )
        return result is not None and result.get("success", False)
    
    async def broadcast_to_topic(
        self,
        topic: str,
        title: str,
        body: str,
        data: dict = None
    ) -> bool:
        """Broadcast to all subscribers of a topic."""
        result = await self.adapter.send_to_topic(
            topic=topic,
            title=title,
            body=body,
            data=data or {}
        )
        return result is not None and result.get("success", False)
    
    async def send_to_many(
        self,
        tokens: List[str],
        title: str,
        body: str,
        data: dict = None
    ) -> dict:
        """Send to multiple devices."""
        return await self.adapter.send_multicast(
            tokens=tokens,
            title=title,
            body=body,
            data=data or {}
        )


# Singleton
_notification_service = None


def get_notification_service() -> NotificationService:
    """Get singleton notification service."""
    global _notification_service
    if _notification_service is None:
        _notification_service = NotificationService()
    return _notification_service
