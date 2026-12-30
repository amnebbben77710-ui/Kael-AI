"""Server-side owner authentication helpers."""
from __future__ import annotations
import hmac
import os
import secrets

def verify_owner_code(candidate: str) -> bool:
    expected = os.getenv("ADMIN_SECRET_CODE", "")
    return bool(expected) and hmac.compare_digest(str(candidate), expected)

def session_secret() -> str:
    configured = os.getenv("SESSION_SECRET", "")
    return configured or secrets.token_urlsafe(32)
