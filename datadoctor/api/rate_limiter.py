"""Rate limiting middleware for API endpoints."""
from fastapi import HTTPException, Request, status
from collections import defaultdict
from typing import Dict, Tuple
import time
from datadoctor.api.config import settings


class RateLimiter:
    """Simple in-memory rate limiter (use Redis in production)."""

    def __init__(self):
        # Store: {api_key: {minute: count, hour: count, last_reset_minute: timestamp, last_reset_hour: timestamp}}
        self.requests: Dict[str, Dict] = defaultdict(lambda: {
            "minute": 0,
            "hour": 0,
            "last_reset_minute": time.time(),
            "last_reset_hour": time.time()
        })

    def _reset_if_needed(self, key_data: dict) -> None:
        """Reset counters if time windows have expired."""
        now = time.time()

        # Reset minute counter if 60 seconds have passed
        if now - key_data["last_reset_minute"] >= 60:
            key_data["minute"] = 0
            key_data["last_reset_minute"] = now

        # Reset hour counter if 3600 seconds have passed
        if now - key_data["last_reset_hour"] >= 3600:
            key_data["hour"] = 0
            key_data["last_reset_hour"] = now

    def check_rate_limit(self, api_key: str) -> Tuple[bool, str]:
        """Check if request is within rate limits.

        Returns:
            Tuple of (allowed: bool, message: str)
        """
        if not settings.rate_limit_enabled:
            return True, "Rate limiting disabled"

        key_data = self.requests[api_key]
        self._reset_if_needed(key_data)

        # Check minute limit
        if key_data["minute"] >= settings.rate_limit_per_minute:
            return False, f"Rate limit exceeded: {settings.rate_limit_per_minute} requests per minute"

        # Check hour limit
        if key_data["hour"] >= settings.rate_limit_per_hour:
            return False, f"Rate limit exceeded: {settings.rate_limit_per_hour} requests per hour"

        # Increment counters
        key_data["minute"] += 1
        key_data["hour"] += 1

        return True, "OK"

    def get_usage(self, api_key: str) -> dict:
        """Get current usage statistics for an API key."""
        key_data = self.requests[api_key]
        self._reset_if_needed(key_data)

        return {
            "requests_this_minute": key_data["minute"],
            "requests_this_hour": key_data["hour"],
            "limit_per_minute": settings.rate_limit_per_minute,
            "limit_per_hour": settings.rate_limit_per_hour,
            "minute_remaining": settings.rate_limit_per_minute - key_data["minute"],
            "hour_remaining": settings.rate_limit_per_hour - key_data["hour"]
        }


# Global rate limiter instance
rate_limiter = RateLimiter()


async def check_rate_limit(request: Request, api_key: str) -> None:
    """Middleware dependency to check rate limits."""
    if not settings.rate_limit_enabled:
        return

    allowed, message = rate_limiter.check_rate_limit(api_key)

    if not allowed:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail=message,
            headers={"Retry-After": "60"}
        )
