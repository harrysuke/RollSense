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
import secrets
import time
from typing import Any, Callable

from fastapi import Depends, HTTPException, Request, status
from google.auth import exceptions as google_auth_exceptions
from google.auth.transport.requests import Request as GoogleAuthRequest
from google.oauth2 import id_token as google_id_token

from database import db

from config import AUTH_SECRET, GOOGLE_CLIENT_ID

COOKIE_NAME = "rollsense_session"
SECRET = AUTH_SECRET.encode()
SESSION_TTL = 7 * 24 * 60 * 60

# The transport is stateless; one instance is enough for every verification.
_GOOGLE_TRANSPORT = GoogleAuthRequest()


def verify_google_id_token(token: str) -> dict[str, Any]:
    """Verify a Google ID token and return its claims.

    Client-supplied audience is never trusted: the token must be issued for the
    configured web client ID, which is also the `serverClientId` used by the
    Android Credential Manager request.
    """
    if not GOOGLE_CLIENT_ID:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Google sign-in is not configured on this server",
        )
    try:
        claims = google_id_token.verify_oauth2_token(
            token, _GOOGLE_TRANSPORT, GOOGLE_CLIENT_ID
        )
    except ValueError as exc:
        # Raised for a malformed token, a wrong audience, a wrong issuer or an
        # expired one — all of them are the client's problem, not the server's.
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid Google ID token",
        ) from exc
    except google_auth_exceptions.TransportError as exc:
        # Google could not be reached to fetch the signing certificates. That
        # is our outage, not a bad credential, so it is not a 401.
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Could not reach Google to verify the ID token",
        ) from exc
    if not claims.get("email") or not claims.get("email_verified"):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Google account email is not verified",
        )
    return claims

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
        "jti": secrets.token_urlsafe(16),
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


def revoke_session(token: str | None) -> None:
    """Deny-list a session so sign-out takes effect immediately.

    Tokens are stateless, so without this a copied bearer token would keep
    working for its full TTL after the user signed out.
    """
    payload = decode_session(token)
    if not payload or not payload.get("jti"):
        return
    now = int(time.time())
    with db() as conn:
        conn.execute(
            "INSERT OR REPLACE INTO revoked_sessions(jti, expires_at) VALUES (?, ?)",
            (payload["jti"], payload["exp"]),
        )
        conn.execute("DELETE FROM revoked_sessions WHERE expires_at < ?", (now,))


def _is_revoked(jti: str | None) -> bool:
    if not jti:
        return False
    with db() as conn:
        row = conn.execute(
            "SELECT 1 FROM revoked_sessions WHERE jti = ?", (jti,)
        ).fetchone()
    return row is not None


async def optional_user(request: Request) -> dict[str, Any] | None:
    # Both paths carry the same signed session payload. Cookies keep the web
    # app working; Bearer lets the Android client avoid a persistent cookie jar.
    authorization = request.headers.get("Authorization", "")
    token = authorization[7:].strip() if authorization.lower().startswith("bearer ") else None
    token = token or request.cookies.get(COOKIE_NAME)
    payload = decode_session(token)
    if not payload:
        return None
    if _is_revoked(payload.get("jti")):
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
