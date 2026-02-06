"""
SAFARNAMA - Chat Endpoints

LLM RULE: ALL user intent MUST be routed via Chat Orchestrator.
"""
from fastapi import APIRouter, Depends, HTTPException
from typing import List, Dict, Any

from app.core.security import get_current_user, UserContext
from app.domain.chat.models import ChatRequest, ChatResponse
from app.domain.chat.service import get_chat_service

router = APIRouter()


@router.post("/message", response_model=ChatResponse)
async def send_message(
    request: ChatRequest,
    user: UserContext = Depends(get_current_user)
):
    """
    Send a message to the AI assistant.
    
    This is the PRIMARY ENTRY POINT for most user actions.
    """
    service = get_chat_service()
    return await service.process_message(user.user_id, request)


@router.get("/history")
async def get_history(
    limit: int = 50,
    user: UserContext = Depends(get_current_user)
) -> List[Dict[str, Any]]:
    """Get conversation history."""
    service = get_chat_service()
    return await service.get_history(user.user_id, limit)


@router.delete("/history")
async def clear_history(
    user: UserContext = Depends(get_current_user)
) -> Dict[str, bool]:
    """Clear conversation history."""
    service = get_chat_service()
    success = await service.clear_history(user.user_id)
    return {"success": success}
