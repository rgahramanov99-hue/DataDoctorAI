"""API authentication middleware and utilities."""
from fastapi import HTTPException, Security, status
from fastapi.security import APIKeyHeader
from datadoctor.api.config import settings
import secrets
from typing import Optional
import hashlib
import time

api_key_header = APIKeyHeader(name=settings.api_key_header, auto_error=False)

# In-memory API key store (replace with database in production)
API_KEYS = {}


def generate_api_key() -> str:
    """Generate a secure API key."""
    return f"dd_{secrets.token_urlsafe(32)}"


def hash_api_key(api_key: str) -> str:
    """Hash an API key for secure storage."""
    return hashlib.sha256(api_key.encode()).hexdigest()


def add_api_key(api_key: str, user_id: str, name: str = "") -> None:
    """Add an API key to the store."""
    hashed = hash_api_key(api_key)
    API_KEYS[hashed] = {
        "user_id": user_id,
        "name": name,
        "created_at": time.time(),
        "active": True
    }


def verify_api_key(api_key: str) -> Optional[dict]:
    """Verify an API key and return associated metadata."""
    # Check master key first
    if settings.master_api_key and api_key == settings.master_api_key:
        return {
            "user_id": "master",
            "name": "Master Key",
            "created_at": 0,
            "active": True
        }

    hashed = hash_api_key(api_key)
    return API_KEYS.get(hashed)


async def get_api_key(api_key_header: str = Security(api_key_header)) -> str:
    """Dependency to validate API key from request header."""
    if not settings.require_api_key:
        # API key not required, return dummy value
        return "no-auth-required"

    if not api_key_header:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing API Key",
            headers={"WWW-Authenticate": "ApiKey"},
        )

    key_info = verify_api_key(api_key_header)

    if not key_info or not key_info.get("active"):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or inactive API Key",
            headers={"WWW-Authenticate": "ApiKey"},
        )

    return api_key_header


# Initialize with master key if provided
if settings.master_api_key:
    add_api_key(
        settings.master_api_key,
        user_id="master",
        name="Master API Key"
    )
