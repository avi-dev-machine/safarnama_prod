"""
SAFARNAMA - Notification Adapter (Firebase Cloud Messaging)
"""
from typing import Dict, Any, Optional, List
from app.core.config import settings


class NotificationAdapter:
    """
    Adapter for Firebase Cloud Messaging.
    
    Handles push notification dispatch.
    """
    
    def __init__(self):
        self.project_id = settings.FIREBASE_PROJECT_ID
        self._firebase_initialized = False
        
        # Firebase initialization would require service account credentials
        # For Phase 1, we provide stub implementation
        if self.project_id:
            try:
                # Note: Full Firebase setup requires service account JSON
                # import firebase_admin
                # from firebase_admin import credentials, messaging
                self._firebase_initialized = False  # Set to True when configured
            except ImportError:
                print("Firebase not installed. Push notifications disabled.")
    
    async def send_notification(
        self,
        token: str,
        title: str,
        body: str,
        data: Dict[str, str] = None
    ) -> Optional[Dict[str, Any]]:
        """
        Send push notification to a device.
        
        Args:
            token: FCM device token
            title: Notification title
            body: Notification body
            data: Optional data payload
        """
        if not self._firebase_initialized:
            # Stub for Phase 1
            print(f"[NOTIFICATION STUB] To: {token[:20]}... | {title}: {body}")
            return {
                "message_id": f"stub_{token[:10]}",
                "success": True,
                "stub": True,
            }
        
        try:
            from firebase_admin import messaging
            
            message = messaging.Message(
                notification=messaging.Notification(
                    title=title,
                    body=body,
                ),
                data=data or {},
                token=token,
            )
            
            response = messaging.send(message)
            return {
                "message_id": response,
                "success": True,
            }
            
        except Exception as e:
            print(f"FCM send error: {e}")
            return None
    
    async def send_to_topic(
        self,
        topic: str,
        title: str,
        body: str,
        data: Dict[str, str] = None
    ) -> Optional[Dict[str, Any]]:
        """
        Send notification to a topic.
        
        All subscribers to the topic will receive the notification.
        """
        if not self._firebase_initialized:
            print(f"[TOPIC NOTIFICATION STUB] Topic: {topic} | {title}: {body}")
            return {
                "message_id": f"stub_topic_{topic}",
                "success": True,
                "stub": True,
            }
        
        try:
            from firebase_admin import messaging
            
            message = messaging.Message(
                notification=messaging.Notification(
                    title=title,
                    body=body,
                ),
                data=data or {},
                topic=topic,
            )
            
            response = messaging.send(message)
            return {
                "message_id": response,
                "success": True,
            }
            
        except Exception as e:
            print(f"FCM topic send error: {e}")
            return None
    
    async def send_multicast(
        self,
        tokens: List[str],
        title: str,
        body: str,
        data: Dict[str, str] = None
    ) -> Dict[str, Any]:
        """
        Send notification to multiple devices.
        
        Returns success/failure counts.
        """
        if not self._firebase_initialized:
            print(f"[MULTICAST STUB] To: {len(tokens)} devices | {title}: {body}")
            return {
                "success_count": len(tokens),
                "failure_count": 0,
                "stub": True,
            }
        
        try:
            from firebase_admin import messaging
            
            message = messaging.MulticastMessage(
                notification=messaging.Notification(
                    title=title,
                    body=body,
                ),
                data=data or {},
                tokens=tokens,
            )
            
            response = messaging.send_multicast(message)
            return {
                "success_count": response.success_count,
                "failure_count": response.failure_count,
            }
            
        except Exception as e:
            print(f"FCM multicast error: {e}")
            return {
                "success_count": 0,
                "failure_count": len(tokens),
                "error": str(e),
            }


# Singleton instance
_notification_adapter: Optional[NotificationAdapter] = None


def get_notification_adapter() -> NotificationAdapter:
    """Get singleton Notification adapter instance."""
    global _notification_adapter
    if _notification_adapter is None:
        _notification_adapter = NotificationAdapter()
    return _notification_adapter
