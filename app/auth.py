
import secrets

from typing import Optional

from fastapi import Depends, HTTPException, status
from fastapi.security import APIKeyHeader

from app.config import settings


# --------------------------------------------------
# API KEY HEADER
# --------------------------------------------------

api_key_header = APIKeyHeader(
    name="X-API-Key",
    auto_error=False,
    scheme_name="SalesAnalyticsAPIKey"
)


# --------------------------------------------------
# VERIFY API KEY
# --------------------------------------------------

def verify_api_key(
    api_key: Optional[str] = Depends(api_key_header)
):
    """
    Verify the API key received through the
    X-API-Key HTTP request header.
    """

    # Check whether authentication is configured
    if not settings.app_api_key:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="API authentication is not configured."
        )

    # Check whether an API key was provided
    if not api_key:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="API key is required."
        )

    # Securely compare the supplied API key
    if not secrets.compare_digest(
        api_key,
        settings.app_api_key
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid API key."
        )

    return True


# --------------------------------------------------
# OPTIONAL AUTHENTICATION DEPENDENCY
# --------------------------------------------------

def get_authenticated_user(
    verified: bool = Depends(verify_api_key)
):
    """
    Reusable authentication dependency.

    Returns an authenticated API client
    after successful API-key verification.
    """

    if not verified:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication failed."
        )

    return {
        "authenticated": True,
        "user": "Sales Analytics API Client"
    }
