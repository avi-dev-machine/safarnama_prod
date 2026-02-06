"""
SAFARNAMA - Payment Adapter (Stripe)

LLM RULE: All booking/payment flows must be idempotent.
"""
from typing import Dict, Any, Optional
from app.core.config import settings


class PaymentAdapter:
    """
    Adapter for Stripe payment processing.
    
    Note: Requires Stripe keys to be configured for actual payments.
    Phase 1 provides stub implementation.
    """
    
    def __init__(self):
        self.public_key = settings.STRIPE_PUBLIC_KEY
        self.secret_key = settings.STRIPE_SECRET_KEY
        self.webhook_secret = settings.STRIPE_WEBHOOK_SECRET
        self._stripe_initialized = False
        
        if self.secret_key:
            try:
                import stripe
                stripe.api_key = self.secret_key
                self._stripe_initialized = True
            except ImportError:
                print("Stripe not installed. Payment features disabled.")
    
    async def create_payment_intent(
        self,
        amount: int,  # In smallest currency unit (paise/cents)
        currency: str = "inr",
        metadata: Dict[str, Any] = None
    ) -> Optional[Dict[str, Any]]:
        """
        Create a payment intent for checkout.
        
        Returns:
            {
                "payment_intent_id": str,
                "client_secret": str,
                "amount": int,
                "currency": str,
                "status": str
            }
        """
        if not self._stripe_initialized:
            # Stub for Phase 1
            return {
                "payment_intent_id": f"pi_stub_{amount}",
                "client_secret": "stub_secret",
                "amount": amount,
                "currency": currency,
                "status": "requires_payment_method",
                "stub": True,
            }
        
        try:
            import stripe
            intent = stripe.PaymentIntent.create(
                amount=amount,
                currency=currency,
                metadata=metadata or {},
                automatic_payment_methods={"enabled": True},
            )
            
            return {
                "payment_intent_id": intent.id,
                "client_secret": intent.client_secret,
                "amount": intent.amount,
                "currency": intent.currency,
                "status": intent.status,
            }
            
        except Exception as e:
            print(f"Stripe error: {e}")
            return None
    
    async def confirm_payment(self, payment_intent_id: str) -> Optional[Dict[str, Any]]:
        """
        Get payment intent status (for webhook verification).
        
        Returns payment status and details.
        """
        if not self._stripe_initialized:
            return {
                "payment_intent_id": payment_intent_id,
                "status": "succeeded",
                "stub": True,
            }
        
        try:
            import stripe
            intent = stripe.PaymentIntent.retrieve(payment_intent_id)
            
            return {
                "payment_intent_id": intent.id,
                "status": intent.status,
                "amount": intent.amount,
                "currency": intent.currency,
                "metadata": intent.metadata,
            }
            
        except Exception as e:
            print(f"Stripe retrieval error: {e}")
            return None
    
    def verify_webhook_signature(self, payload: bytes, signature: str) -> Optional[Dict[str, Any]]:
        """
        Verify Stripe webhook signature.
        
        Returns parsed event if valid, None otherwise.
        """
        if not self._stripe_initialized or not self.webhook_secret:
            return None
        
        try:
            import stripe
            event = stripe.Webhook.construct_event(
                payload,
                signature,
                self.webhook_secret
            )
            return {
                "type": event.type,
                "data": event.data.object,
            }
            
        except Exception as e:
            print(f"Webhook verification error: {e}")
            return None
    
    async def refund_payment(
        self,
        payment_intent_id: str,
        amount: Optional[int] = None  # Partial refund if specified
    ) -> Optional[Dict[str, Any]]:
        """
        Refund a payment.
        
        Returns refund details.
        """
        if not self._stripe_initialized:
            return {
                "refund_id": f"rf_stub_{payment_intent_id}",
                "status": "succeeded",
                "stub": True,
            }
        
        try:
            import stripe
            params = {"payment_intent": payment_intent_id}
            if amount:
                params["amount"] = amount
            
            refund = stripe.Refund.create(**params)
            
            return {
                "refund_id": refund.id,
                "amount": refund.amount,
                "status": refund.status,
            }
            
        except Exception as e:
            print(f"Refund error: {e}")
            return None


# Singleton instance
_payment_adapter: Optional[PaymentAdapter] = None


def get_payment_adapter() -> PaymentAdapter:
    """Get singleton Payment adapter instance."""
    global _payment_adapter
    if _payment_adapter is None:
        _payment_adapter = PaymentAdapter()
    return _payment_adapter
