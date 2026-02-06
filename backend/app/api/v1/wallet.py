"""
SAFARNAMA - Wallet Endpoints
"""
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from typing import List

from app.core.security import get_current_user, UserContext
from app.domain.wallet.models import WalletDocument, DocumentType, DocumentUpload
from app.domain.wallet.service import get_wallet_service

router = APIRouter()


@router.get("", response_model=List[WalletDocument])
async def get_documents(
    user: UserContext = Depends(get_current_user)
):
    """Get all documents in wallet."""
    service = get_wallet_service()
    return await service.get_documents(user.user_id)


@router.get("/trip/{trip_id}", response_model=List[WalletDocument])
async def get_trip_documents(
    trip_id: str,
    user: UserContext = Depends(get_current_user)
):
    """Get documents for a specific trip."""
    service = get_wallet_service()
    return await service.get_trip_documents(user.user_id, trip_id)


@router.post("", response_model=WalletDocument)
async def upload_document(
    file: UploadFile = File(...),
    trip_id: str = Form(None),
    booking_id: str = Form(None),
    doc_type: DocumentType = Form(...),
    title: str = Form(...),
    user: UserContext = Depends(get_current_user)
):
    """Upload a document to wallet."""
    service = get_wallet_service()
    
    # Read file content
    content = await file.read()
    
    data = DocumentUpload(
        trip_id=trip_id,
        booking_id=booking_id,
        type=doc_type,
        title=title,
    )
    
    doc = await service.upload_document(
        user_id=user.user_id,
        data=data,
        file_content=content,
        file_name=file.filename,
        mime_type=file.content_type or "application/octet-stream",
    )
    
    if not doc:
        raise HTTPException(status_code=500, detail="Failed to upload document")
    return doc


@router.get("/{doc_id}", response_model=WalletDocument)
async def get_document(
    doc_id: str,
    user: UserContext = Depends(get_current_user)
):
    """Get a specific document."""
    service = get_wallet_service()
    doc = await service.get_document(doc_id, user.user_id)
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    return doc


@router.delete("/{doc_id}")
async def delete_document(
    doc_id: str,
    user: UserContext = Depends(get_current_user)
):
    """Delete a document."""
    service = get_wallet_service()
    success = await service.delete_document(doc_id, user.user_id)
    if not success:
        raise HTTPException(status_code=404, detail="Document not found")
    return {"success": True}
