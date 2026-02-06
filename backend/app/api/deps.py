"""
SAFARNAMA - API Dependencies
"""
from fastapi import Depends, HTTPException, status
from typing import Optional

from app.core.security import get_current_user, get_optional_user, UserContext
from app.db.supabase_client import get_supabase


# Re-export dependencies for convenient imports
__all__ = [
    "get_current_user",
    "get_optional_user",
    "UserContext",
    "get_supabase",
]
