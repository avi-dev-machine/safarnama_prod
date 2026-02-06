"""
SAFARNAMA - Wallet Service
"""
from typing import List, Optional
from app.domain.wallet.models import WalletDocument, DocumentType, DocumentUpload
from app.db.supabase_client import get_supabase_client


class WalletService:
    """
    Document wallet service.
    
    Stores tickets and travel documents.
    """
    
    TABLE_NAME = "wallet_documents"
    BUCKET_NAME = "documents"
    
    def __init__(self):
        self.client = get_supabase_client()
    
    async def upload_document(
        self,
        user_id: str,
        data: DocumentUpload,
        file_content: bytes,
        file_name: str,
        mime_type: str
    ) -> Optional[WalletDocument]:
        """
        Upload a document to wallet.
        
        Stores file in Supabase Storage and creates record.
        """
        # Upload to Supabase Storage
        file_path = f"{user_id}/{file_name}"
        
        try:
            self.client.storage.from_(self.BUCKET_NAME).upload(
                file_path,
                file_content,
                {"content-type": mime_type}
            )
            
            # Get public URL
            file_url = self.client.storage.from_(self.BUCKET_NAME).get_public_url(file_path)
            
            # Create document record
            doc_data = {
                "user_id": user_id,
                "trip_id": data.trip_id,
                "booking_id": data.booking_id,
                "type": data.type.value,
                "title": data.title,
                "file_url": file_url,
                "file_name": file_name,
                "file_size": len(file_content),
                "mime_type": mime_type,
                "metadata": {},
            }
            
            response = self.client.table(self.TABLE_NAME).insert(doc_data).execute()
            return WalletDocument(**response.data[0]) if response.data else None
            
        except Exception as e:
            print(f"Document upload error: {e}")
            return None
    
    async def get_documents(self, user_id: str) -> List[WalletDocument]:
        """Get all documents for user."""
        response = self.client.table(self.TABLE_NAME)\
            .select("*")\
            .eq("user_id", user_id)\
            .order("created_at", desc=True)\
            .execute()
        
        return [WalletDocument(**r) for r in response.data] if response.data else []
    
    async def get_trip_documents(
        self,
        user_id: str,
        trip_id: str
    ) -> List[WalletDocument]:
        """Get documents for a specific trip."""
        response = self.client.table(self.TABLE_NAME)\
            .select("*")\
            .eq("user_id", user_id)\
            .eq("trip_id", trip_id)\
            .order("created_at", desc=True)\
            .execute()
        
        return [WalletDocument(**r) for r in response.data] if response.data else []
    
    async def get_document(
        self,
        doc_id: str,
        user_id: str
    ) -> Optional[WalletDocument]:
        """Get a specific document."""
        response = self.client.table(self.TABLE_NAME)\
            .select("*")\
            .eq("id", doc_id)\
            .eq("user_id", user_id)\
            .single()\
            .execute()
        
        return WalletDocument(**response.data) if response.data else None
    
    async def delete_document(
        self,
        doc_id: str,
        user_id: str
    ) -> bool:
        """Delete a document."""
        # Get document to find file path
        doc = await self.get_document(doc_id, user_id)
        if not doc:
            return False
        
        try:
            # Delete from storage
            file_path = f"{user_id}/{doc.file_name}"
            self.client.storage.from_(self.BUCKET_NAME).remove([file_path])
            
            # Delete record
            self.client.table(self.TABLE_NAME)\
                .delete()\
                .eq("id", doc_id)\
                .eq("user_id", user_id)\
                .execute()
            
            return True
            
        except Exception as e:
            print(f"Document delete error: {e}")
            return False


# Singleton
_wallet_service = None


def get_wallet_service() -> WalletService:
    """Get singleton wallet service."""
    global _wallet_service
    if _wallet_service is None:
        _wallet_service = WalletService()
    return _wallet_service
