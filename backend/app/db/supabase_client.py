"""
SAFARNAMA - Supabase Client
"""
from supabase import create_client, Client
from functools import lru_cache
from app.core.config import settings


@lru_cache()
def get_supabase_client() -> Client:
    """
    Get singleton Supabase client instance.
    
    Supabase is the DATA PLANE - source of truth for all data.
    """
    if not settings.SUPABASE_URL or not settings.SUPABASE_KEY:
        raise ValueError("Supabase credentials not configured")
    
    return create_client(
        settings.SUPABASE_URL,
        settings.SUPABASE_KEY
    )


def get_supabase() -> Client:
    """Dependency injection helper."""
    return get_supabase_client()
