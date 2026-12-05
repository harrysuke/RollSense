"""Development-safe demo authentication and default-deny RBAC.

Production uses magic links/OAuth and rotating refresh tokens (ADR-0003).
This local build signs an HttpOnly cookie with an env-driven secret so the
role-gated contribution and moderation flows can be exercised end to end.
"""

from __future__ import annotations

import base64
import hashlib
import hmac
import json
import os
import time
from typing import Any, Callable

from fastapi import Depends, HTTPException, Request, status

from database import db

COOKIE_NAME = "rollsense_session"
SECRET = os.getenv("ROLLSENSE_AUTH_SECRET", "rollsense-local-development-secret").encode()
SESSION_TTL = 7 * 24 * 60 * 60

ROLE_LEVEL = {
    "READER": 0,
    "CONTRIBUTOR": 1,
    "EDITOR": 2,
    "MODERATOR": 3,
    "ADMIN": 4,
}


def _b64encode(raw: bytes) -> str:
    return base64.urlsafe_b64encode(raw).rstrip(b"=").decode()


def _b64decode(value: str) -> bytes:
    padding = "=" * (-len(value) % 4)
    return base64.urlsafe_b64decode(value + padding)


def create_session(email: str, role: str) -> str:
    payload = {
        "email": email,
        "role": role,
        "exp": int(time.time()) + SESSION_TTL,
    }
    body = _b64encode(json.dumps(payload, separators=(",", ":")).encode())
    signature = _b64encode(hmac.new(SECRET, body.encode(), hashlib.sha256).digest())
    return f"{body}.{signature}"


def decode_session(token: str | None) -> dict[str, Any] | None:
    if not token or "." not in token:
        return None
    body, signature = token.rsplit(".", 1)
    expected = _b64encode(hmac.new(SECRET, body.encode(), hashlib.sha256).digest())
    if not hmac.compare_digest(signature, expected):
        return None
    try:
        payload = json.loads(_b64decode(body))
    except (ValueError, json.JSONDecodeError):
        return None
    if payload.get("exp", 0) < int(time.time()):
        return None
    return payload


async def optional_user(request: Request) -> dict[str, Any] | None:
    payload = decode_session(request.cookies.get(COOKIE_NAME))
    if not payload:
        return None
    with db() as conn:
        row = conn.execute(
            "SELECT id, email, display_name, role FROM users WHERE email = ? AND banned_at IS NULL",
            (payload.get("email"),),
        ).fetchone()
    if not row:
        return None
    return dict(row)


def require_role(*roles: str) -> Callable[..., Any]:
    async def dependency(user: dict[str, Any] | None = Depends(optional_user)) -> dict[str, Any]:
        if not user:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Sign in required")
        if roles and user["role"] not in roles:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Insufficient role")
        return user

    return dependency
