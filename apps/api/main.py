"""RollSense FastAPI application — the single canonical writer."""

from __future__ import annotations

import base64
import json
import os
import re
import uuid
from contextlib import asynccontextmanager
from typing import Any

from fastapi import Body, Depends, FastAPI, Header, HTTPException, Query, Request, Response
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, PlainTextResponse
from pydantic import BaseModel, Field

from auth import (
    COOKIE_NAME,
    SESSION_TTL,
    create_session,
    optional_user,
    require_role,
    revoke_session,
    verify_google_id_token,
)
from belts import BELT_METHOD, belt_definitions, derive_belt_categories
from dashboard import compute_dashboard
from database import alias_key, audit, db, enqueue_outbox, initialize, utcnow
from search import search_documents, suggest_documents


@asynccontextmanager
async def lifespan(_: FastAPI):
    initialize()
    yield


app = FastAPI(
    title="RollSense API",
    version="0.1.0",
    description="Read-optimised, write-gated submission-grappling knowledge graph.",
    lifespan=lifespan,
)

# A technique page shows at most this many curated videos. The clinch syllabus
# curates up to four per technique, so the cap has to match the data or the
# extra references are stored but never reachable from the UI.
MAX_VIDEOS_PER_TECHNIQUE = 4

app.add_middleware(
    CORSMiddleware,
    allow_origins=os.getenv("ROLLSENSE_CORS_ORIGINS", "http://localhost:3000,http://127.0.0.1:3000").split(","),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def cache_policy(request: Request, call_next):
    response = await call_next(request)
    if request.method == "GET" and request.url.path.startswith("/v1/"):
        response.headers["Cache-Control"] = "public, s-maxage=60, stale-while-revalidate=300"
    elif request.method != "GET":
        response.headers["Cache-Control"] = "no-store"
    return response


@app.exception_handler(HTTPException)
async def http_error_handler(_: Request, exc: HTTPException):
    codes = {400: "BAD_REQUEST", 401: "UNAUTHENTICATED", 403: "FORBIDDEN", 404: "NOT_FOUND", 409: "CONFLICT", 422: "VALIDATION_ERROR"}
    return JSONResponse(
        status_code=exc.status_code,
        content={"error": {"code": codes.get(exc.status_code, "API_ERROR"), "message": str(exc.detail), "retryable": exc.status_code >= 500}},
    )


@app.exception_handler(RequestValidationError)
async def validation_error_handler(_: Request, exc: RequestValidationError):
    return JSONResponse(
        status_code=422,
        content={"error": {"code": "VALIDATION_ERROR", "message": "Request validation failed", "retryable": False, "details": exc.errors()}},
    )


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _encode_cursor(offset: int) -> str:
    return base64.urlsafe_b64encode(f"offset:{offset}".encode()).decode().rstrip("=")


def _decode_cursor(cursor: str | None) -> int:
    if not cursor:
        return 0
    try:
        padding = "=" * (-len(cursor) % 4)
        raw = base64.urlsafe_b64decode(cursor + padding).decode()
        return max(0, int(raw.split(":", 1)[1]))
    except (ValueError, IndexError, UnicodeDecodeError):
        raise HTTPException(400, "Invalid cursor")


def _page(items: list[dict[str, Any]], cursor: str | None, limit: int, key: str) -> dict[str, Any]:
    offset = _decode_cursor(cursor)
    size = min(100, max(1, limit))
    chunk = items[offset:offset + size]
    next_offset = offset + size
    return {
        key: chunk,
        "next_cursor": _encode_cursor(next_offset) if next_offset < len(items) else None,
        "has_more": next_offset < len(items),
        "total": len(items),
    }


def _resolve_position(conn, value: str | None):
    if not value:
        return None
    return conn.execute(
        "SELECT * FROM positions WHERE slug = ? OR id = ? OR lower(canonical_name) = lower(?) AND deleted_at IS NULL",
        (value, value, value),
    ).fetchone()


def _resolve_technique(conn, value: str | None):
    if not value:
        return None
    return conn.execute(
        "SELECT * FROM techniques WHERE slug = ? OR id = ? AND deleted_at IS NULL", (value, value)
    ).fetchone()


def _alias_rows(conn, entity_type: str, entity_id: str) -> list[dict[str, Any]]:
    table = "technique_aliases" if entity_type == "TECHNIQUE" else "position_aliases"
    id_col = "technique_id" if entity_type == "TECHNIQUE" else "position_id"
    order = "ORDER BY a.is_primary DESC, a.alias" if table == "technique_aliases" else "ORDER BY a.alias"
    return [
        {"text": row["alias"], "language": row["language"], "style": row["code"]}
        for row in conn.execute(
            f"SELECT a.alias, a.language, s.code FROM {table} a JOIN styles s ON s.id = a.style_id "
            f"WHERE a.{id_col} = ? {order}", (entity_id,)
        )
    ]


def _position_summary(conn, pid: str) -> dict[str, Any] | None:
    row = conn.execute("SELECT id, slug, canonical_name, category FROM positions WHERE id = ?", (pid,)).fetchone()
    if not row:
        return None
    return {"id": row["id"], "slug": row["slug"], "name": row["canonical_name"], "category": row["category"]}


def _technique_detail(conn, row) -> dict[str, Any]:
    tid = row["id"]
    styles = [r["code"] for r in conn.execute(
        "SELECT s.code FROM technique_styles ts JOIN styles s ON s.id = ts.style_id "
        "WHERE ts.technique_id = ? ORDER BY ts.is_primary DESC", (tid,)
    )]
    rule_sets = [
        {"code": r["code"], "legality": r["legality"], "min_belt": r["min_belt"], "notes": r["notes"]}
        for r in conn.execute(
            "SELECT rs.code, trs.legality, b.code AS min_belt, trs.notes FROM technique_rule_sets trs "
            "JOIN rule_sets rs ON rs.id = trs.rule_set_id LEFT JOIN belts b ON b.id = trs.min_belt_id "
            "WHERE trs.technique_id = ?", (tid,)
        )
    ]
    mechanics = [r["code"] for r in conn.execute(
        "SELECT m.code FROM technique_mechanics tm JOIN mechanics m ON m.id = tm.mechanic_id "
        "WHERE tm.technique_id = ? ORDER BY m.code", (tid,)
    )]
    steps = [
        {"ordinal": r["ordinal"], "text_md": r["text_md"]}
        for r in conn.execute("SELECT ordinal, text_md FROM steps WHERE technique_id = ? ORDER BY ordinal", (tid,))
    ]
    transitions = []
    for r in conn.execute(
        "SELECT tr.id, tr.type, tr.notes, pf.slug AS from_slug, pt.slug AS to_slug, "
        "pf.canonical_name AS from_name, pt.canonical_name AS to_name "
        "FROM transitions tr JOIN positions pf ON pf.id = tr.from_position_id "
        "JOIN positions pt ON pt.id = tr.to_position_id WHERE tr.technique_id = ?", (tid,)
    ):
        transitions.append({
            "id": r["id"], "from": r["from_slug"], "to": r["to_slug"],
            "from_name": r["from_name"], "to_name": r["to_name"], "type": r["type"], "notes": r["notes"],
        })
    videos = [
        {
            "provider": r["provider"], "external_id": r["external_id"], "title": r["title"],
            "channel_name": r["channel_name"], "start_seconds": r["start_seconds"],
            "duration_seconds": r["duration_seconds"], "language": r["language"],
            "thumbnail_url": r["thumbnail_url"], "is_primary": bool(r["is_primary"]),
        }
        for r in conn.execute(
            "SELECT * FROM video_references WHERE technique_id = ? ORDER BY is_primary DESC, id", (tid,)
        )
    ]
    links = [
        {"slug": r["slug"], "name": r["canonical_name"], "relation": r["relation"], "weight": r["weight"]}
        for r in conn.execute(
            "SELECT t.slug, t.canonical_name, l.relation, l.weight FROM technique_links l "
            "JOIN techniques t ON t.id = l.to_technique_id WHERE l.from_technique_id = ? ORDER BY l.weight DESC", (tid,)
        )
    ]
    return {
        "id": tid,
        "slug": row["slug"],
        "name": row["canonical_name"],
        "summary": row["summary"],
        "description_md": row["description_md"],
        "difficulty": row["difficulty"],
        "belt_category": derive_belt_categories(conn).get(tid),
        "risk_level": row["risk_level"],
        "status": row["status"],
        "aliases": _alias_rows(conn, "TECHNIQUE", tid),
        "difficulty_label": row["difficulty"].title(),
        "styles": styles or ["BJJ"],
        "rule_sets": rule_sets,
        "mechanics": mechanics,
        "steps": steps,
        "transitions": transitions,
        "videos": videos[:MAX_VIDEOS_PER_TECHNIQUE],
        "links": links,
        "updated_at": row["updated_at"],
    }


# ---------------------------------------------------------------------------
# System
# ---------------------------------------------------------------------------

@app.get("/health")
def health():
    return {"status": "ok", "service": "rollsense-api"}


@app.get("/ready")
def ready():
    with db() as conn:
        count = conn.execute("SELECT COUNT(*) FROM techniques").fetchone()[0]
    return {"status": "ready", "techniques": count, "database": "sqlite", "search": "sqlite-compatibility"}


@app.get("/metrics", response_class=PlainTextResponse)
def metrics():
    with db() as conn:
        outbox = conn.execute("SELECT COUNT(*) FROM search_outbox WHERE processed_at IS NULL").fetchone()[0]
        claims = conn.execute("SELECT COUNT(*) FROM source_claims WHERE status = 'NEEDS_REVIEW'").fetchone()[0]
        contributions = conn.execute("SELECT COUNT(*) FROM contributions WHERE status = 'PENDING'").fetchone()[0]
    return "\n".join([
        "# TYPE outbox_depth gauge",
        f"outbox_depth {outbox}",
        "# TYPE claims_pending gauge",
        f"claims_pending {claims}",
        "# TYPE contributions_pending gauge",
        f"contributions_pending {contributions}",
    ])


@app.get("/v1/stats")
def stats():
    with db() as conn:
        def scalar(sql: str) -> int:
            return conn.execute(sql).fetchone()[0]
        return {
            "techniques": scalar("SELECT COUNT(*) FROM techniques WHERE status='CANONICAL' AND deleted_at IS NULL"),
            "positions": scalar("SELECT COUNT(*) FROM positions WHERE deleted_at IS NULL"),
            "transitions": scalar("SELECT COUNT(*) FROM transitions"),
            "aliases": scalar("SELECT COUNT(*) FROM technique_aliases") + scalar("SELECT COUNT(*) FROM position_aliases"),
            "videos": scalar("SELECT COUNT(*) FROM video_references"),
            "pending_review": scalar("SELECT COUNT(*) FROM source_claims WHERE status='NEEDS_REVIEW'") + scalar("SELECT COUNT(*) FROM contributions WHERE status='PENDING'"),
        }


@app.get("/v1/dashboard")
def dashboard():
    """Competition KPI dashboard.

    Every figure is computed from the canonical SQLite tables at read time —
    the endpoint holds no state of its own. The payload carries the raw
    components behind every derived index so the numbers can be re-derived.
    """
    with db() as conn:
        return compute_dashboard(conn)


# ---------------------------------------------------------------------------
# Auth
# ---------------------------------------------------------------------------

class DemoLogin(BaseModel):
    email: str


@app.post("/v1/auth/demo-login")
def demo_login(payload: DemoLogin, response: Response):
    with db() as conn:
        user = conn.execute("SELECT id, email, display_name, role FROM users WHERE email = ? AND banned_at IS NULL", (payload.email.strip().lower(),)).fetchone()
    if not user:
        raise HTTPException(404, "Unknown demo account")
    result = dict(user)
    response.set_cookie(
        COOKIE_NAME, create_session(result["email"], result["role"]),
        max_age=SESSION_TTL, httponly=True, samesite="lax", secure=False, path="/",
    )
    return result


class GoogleLogin(BaseModel):
    id_token: str = Field(..., min_length=10)


@app.post("/v1/auth/google")
def google_login(payload: GoogleLogin, response: Response):
    """Exchange a verified Google ID token for a RollSense session.

    The Android app gets the token from Credential Manager. Verification is
    server-side: audience, issuer, expiry and signature all come from the
    signed token, not from anything the client asserts about itself.
    """
    claims = verify_google_id_token(payload.id_token)
    email = claims["email"].strip().lower()

    with db() as conn:
        user = conn.execute(
            "SELECT id, email, display_name, role FROM users "
            "WHERE email = ? AND banned_at IS NULL",
            (email,),
        ).fetchone()
        if not user:
            # First Google sign-in becomes a READER. Elevated roles still come
            # from the existing moderation flow, never from the IdP claims.
            uid = f"user-google-{uuid.uuid4().hex[:16]}"
            name = str(claims.get("name") or email.split("@")[0]).strip()[:80]
            conn.execute(
                "INSERT INTO users(id, email, display_name, password_hash, role, created_at) "
                "VALUES (?,?,?,?,?,?)",
                (uid, email, name, None, "READER", utcnow()),
            )
            user = conn.execute(
                "SELECT id, email, display_name, role FROM users WHERE id = ?",
                (uid,),
            ).fetchone()
        result = dict(user)

    token = create_session(result["email"], result["role"])
    response.set_cookie(
        COOKIE_NAME, token,
        max_age=SESSION_TTL, httponly=True, samesite="lax", secure=False, path="/",
    )
    return {
        "access_token": token,
        "token_type": "Bearer",
        "expires_in": SESSION_TTL,
        "user": result,
    }


@app.post("/v1/auth/logout")
def logout(request: Request, response: Response):
    # Revoke the credential the caller presents, so sign-out kills the bearer
    # token the Android client copied off the login response. The cookie wins
    # when present: the Android interceptor attaches a bearer to every request,
    # and a stale token must not be able to revoke an unrelated live session.
    cookie = request.cookies.get(COOKIE_NAME)
    authorization = request.headers.get("Authorization", "")
    bearer = authorization[7:].strip() if authorization.lower().startswith("bearer ") else None
    revoke_session(cookie or bearer)
    response.delete_cookie(COOKIE_NAME, path="/")
    return {"ok": True}


@app.get("/v1/auth/me")
def me(user: dict[str, Any] | None = Depends(optional_user)):
    return {"user": user}


# ---------------------------------------------------------------------------
# Positions
# ---------------------------------------------------------------------------

@app.get("/v1/positions")
def list_positions(category: str | None = None, context: str | None = None, q: str | None = None,
                   cursor: str | None = None, limit: int = 20):
    with db() as conn:
        rows = conn.execute(
            "SELECT * FROM positions WHERE deleted_at IS NULL ORDER BY canonical_name"
        ).fetchall()
        items = []
        for row in rows:
            if category and row["category"] != category:
                continue
            if context and row["default_context"] != context and row["default_context"] != "BOTH":
                continue
            if q and q.lower() not in row["canonical_name"].lower():
                continue
            counts = {
                "in": conn.execute("SELECT COUNT(*) FROM transitions WHERE to_position_id = ?", (row["id"],)).fetchone()[0],
                "out": conn.execute("SELECT COUNT(*) FROM transitions WHERE from_position_id = ?", (row["id"],)).fetchone()[0],
            }
            items.append({
                "id": row["id"], "slug": row["slug"], "name": row["canonical_name"],
                "aliases": _alias_rows(conn, "POSITION", row["id"]),
                "category": row["category"], "context": row["default_context"],
                "description": row["description"], "transition_counts": counts,
            })
    return _page(items, cursor, limit, "positions")


@app.get("/v1/positions/{slug}")
def get_position(slug: str):
    with db() as conn:
        row = _resolve_position(conn, slug)
        if not row:
            raise HTTPException(404, "Position not found")
        incoming = conn.execute("SELECT COUNT(*) FROM transitions WHERE to_position_id = ?", (row["id"],)).fetchone()[0]
        outgoing = conn.execute("SELECT COUNT(*) FROM transitions WHERE from_position_id = ?", (row["id"],)).fetchone()[0]
        return {
            "id": row["id"], "slug": row["slug"], "name": row["canonical_name"],
            "aliases": _alias_rows(conn, "POSITION", row["id"]),
            "category": row["category"], "context": row["default_context"],
            "description": row["description"],
            "transition_counts": {"in": incoming, "out": outgoing},
            "updated_at": row["updated_at"],
        }


@app.get("/v1/positions/{slug}/transitions")
def position_transitions(slug: str, direction: str = "out", types: str | None = None,
                         cursor: str | None = None, limit: int = 20):
    with db() as conn:
        position = _resolve_position(conn, slug)
        if not position:
            raise HTTPException(404, "Position not found")
        column = "from_position_id" if direction == "out" else "to_position_id"
        rows = conn.execute(
            f"SELECT tr.*, t.slug AS technique_slug, t.canonical_name AS technique_name, "
            f"pf.slug AS from_slug, pt.slug AS to_slug FROM transitions tr "
            f"JOIN techniques t ON t.id = tr.technique_id "
            f"JOIN positions pf ON pf.id = tr.from_position_id JOIN positions pt ON pt.id = tr.to_position_id "
            f"WHERE tr.{column} = ? ORDER BY t.canonical_name", (position["id"],)
        ).fetchall()
        wanted = {t.strip().upper() for t in types.split(",")} if types else set()
        items = [
            {
                "id": r["id"], "type": r["type"], "technique": r["technique_name"],
                "technique_slug": r["technique_slug"], "from": r["from_slug"], "to": r["to_slug"],
            }
            for r in rows if not wanted or r["type"] in wanted
        ]
    return _page(items, cursor, limit, "transitions")


# ---------------------------------------------------------------------------
# Techniques
# ---------------------------------------------------------------------------

@app.get("/v1/techniques")
def list_techniques(style: str | None = None, mechanic: str | None = None, belt: str | None = None,
                    gi_or_nogi: str | None = None, status: str = "CANONICAL", q: str | None = None,
                    cursor: str | None = None, limit: int = 20):
    # Free-text filtering goes through the same alias-aware engine as /v1/search:
    # matching canonical_name alone hid every technique reached by an alias,
    # romaji spelling or Japanese name (e.g. "juji gatame", "keylock", "小手返し").
    matched_ids: list[str] | None = None
    if q and q.strip():
        with db() as conn:
            hits = search_documents(conn, {
                "q": q.strip(), "page": 1, "per_page": 10_000,
                # Lift search_documents' public per-page cap: this call filters
                # the whole catalogue, so it needs every match, not page one.
                "per_page_cap": 10_000,
                "styles": style, "mechanics": mechanic, "belt": belt,
                "gi_or_nogi": gi_or_nogi,
            })
        matched_ids = [hit["id"] for hit in hits["results"]]
        if not matched_ids:
            return _page([], cursor, limit, "techniques")
    matched_set = set(matched_ids or ())

    with db() as conn:
        rows = conn.execute(
            "SELECT * FROM techniques WHERE status = ? AND deleted_at IS NULL ORDER BY canonical_name", (status,)
        ).fetchall()
        belt_categories = derive_belt_categories(conn)
        items = []
        for row in rows:
            tid = row["id"]
            if matched_ids is not None and tid not in matched_set:
                continue
            if style and not conn.execute(
                "SELECT 1 FROM technique_styles ts JOIN styles s ON s.id = ts.style_id WHERE ts.technique_id=? AND s.code=?",
                (tid, style.upper()),
            ).fetchone():
                continue
            if mechanic and not conn.execute(
                "SELECT 1 FROM technique_mechanics tm JOIN mechanics m ON m.id = tm.mechanic_id WHERE tm.technique_id=? AND m.code=?",
                (tid, mechanic.upper()),
            ).fetchone():
                continue
            if belt and belt_categories.get(tid) != belt.upper():
                continue
            if gi_or_nogi:
                rule_codes = [
                    r[0] for r in conn.execute(
                        "SELECT rs.code FROM technique_rule_sets trs JOIN rule_sets rs ON rs.id = trs.rule_set_id "
                        "WHERE trs.technique_id = ?", (tid,)
                    )
                ]
                derived = "BOTH" if ({"IBJJF_GI", "IBJJF_NOGI"}.issubset(rule_codes) or not rule_codes) else (
                    "GI" if "IBJJF_GI" in rule_codes else "NOGI" if "IBJJF_NOGI" in rule_codes else "BOTH"
                )
                if derived != gi_or_nogi.upper():
                    continue
            items.append({
                "id": tid, "slug": row["slug"], "name": row["canonical_name"],
                "summary": row["summary"], "difficulty": row["difficulty"],
                "belt_category": belt_categories.get(tid), "status": row["status"],
                "updated_at": row["updated_at"],
            })
    return _page(items, cursor, limit, "techniques")


@app.get("/v1/belts")
def list_belts(preview: int = 0):
    """Belt categories with canonical technique counts and optional previews."""
    with db() as conn:
        categories = derive_belt_categories(conn)
        definitions = belt_definitions(conn)
        counts = {definition["code"]: 0 for definition in definitions}
        grouped: dict[str, list[dict[str, Any]]] = {definition["code"]: [] for definition in definitions}
        rows = conn.execute(
            "SELECT * FROM techniques WHERE status = 'CANONICAL' AND deleted_at IS NULL ORDER BY canonical_name"
        ).fetchall()
        for row in rows:
            code = categories.get(row["id"])
            if not code:
                continue
            counts[code] = counts.get(code, 0) + 1
            grouped.setdefault(code, []).append({
                "id": row["id"], "slug": row["slug"], "name": row["canonical_name"],
                "summary": row["summary"], "difficulty": row["difficulty"],
                "belt_category": code, "status": row["status"], "updated_at": row["updated_at"],
            })
        size = min(100, max(0, preview))
        return {
            "belts": [
                {
                    **definition,
                    "count": counts.get(definition["code"], 0),
                    "techniques": grouped.get(definition["code"], [])[:size],
                }
                for definition in definitions
            ],
            "total": len(categories),
            "method": BELT_METHOD,
        }


@app.get("/v1/belts/{code}/techniques")
def belt_techniques(code: str, cursor: str | None = None, limit: int = 20):
    """Canonical techniques assigned to one belt category."""
    code = code.upper()
    with db() as conn:
        if code not in {definition["code"] for definition in belt_definitions(conn)}:
            raise HTTPException(404, "Belt not found")
        categories = derive_belt_categories(conn)
        rows = conn.execute(
            "SELECT * FROM techniques WHERE status = 'CANONICAL' AND deleted_at IS NULL ORDER BY canonical_name"
        ).fetchall()
        items = [
            {
                "id": row["id"], "slug": row["slug"], "name": row["canonical_name"],
                "summary": row["summary"], "difficulty": row["difficulty"],
                "belt_category": categories.get(row["id"]), "status": row["status"],
                "updated_at": row["updated_at"],
            }
            for row in rows if categories.get(row["id"]) == code
        ]
    page = _page(items, cursor, limit, "techniques")
    page["belt"] = code
    page["method"] = BELT_METHOD
    return page


@app.get("/v1/techniques/{slug}")
def get_technique(slug: str):
    with db() as conn:
        row = _resolve_technique(conn, slug)
        if not row or row["status"] != "CANONICAL":
            raise HTTPException(404, "Technique not found")
        return _technique_detail(conn, row)


@app.get("/v1/techniques/{slug}/chains")
def technique_chains(slug: str, relation: str | None = None, depth: int = 2, cursor: str | None = None, limit: int = 20):
    depth = min(5, max(1, depth))
    with db() as conn:
        root = _resolve_technique(conn, slug)
        if not root:
            raise HTTPException(404, "Technique not found")
        items: list[dict[str, Any]] = []
        seen = {root["id"]}
        frontier = [(root["id"], 1, [])]
        while frontier:
            current, hop, trail = frontier.pop(0)
            query = (
                "SELECT l.relation, t.id, t.slug, t.canonical_name FROM technique_links l "
                "JOIN techniques t ON t.id = l.to_technique_id WHERE l.from_technique_id = ?"
            )
            params: list[Any] = [current]
            if relation:
                query += " AND l.relation = ?"
                params.append(relation.upper())
            for r in conn.execute(query, params):
                path = trail + [{"slug": r["slug"], "name": r["canonical_name"], "relation": r["relation"]}]
                items.append({"depth": hop, "path": path, "slug": r["slug"], "name": r["canonical_name"], "relation": r["relation"]})
                if r["id"] not in seen and hop < depth:
                    seen.add(r["id"])
                    frontier.append((r["id"], hop + 1, path))
    return _page(items, cursor, limit, "chains")


# ---------------------------------------------------------------------------
# Graph and paths
# ---------------------------------------------------------------------------

@app.get("/v1/graph")
def graph(from_: str | None = Query(None, alias="from"), to: str | None = None, depth: int = 2,
          types: str | None = None, styles: str | None = None, mechanics: str | None = None):
    depth = min(5, max(1, depth))
    wanted_types = {v.strip().upper() for v in types.split(",")} if types else set()
    wanted_styles = {v.strip().upper() for v in styles.split(",")} if styles else set()
    wanted_mechanics = {v.strip().upper() for v in mechanics.split(",")} if mechanics else set()
    with db() as conn:
        seed = _resolve_position(conn, from_) or _resolve_position(conn, "closed-guard")
        target = _resolve_position(conn, to) if to else None
        if not seed:
            raise HTTPException(404, "Seed position not found")
        nodes: dict[str, dict[str, Any]] = {}
        edges: dict[str, dict[str, Any]] = {}
        frontier = [(seed["id"], 0)]
        visited = {seed["id"]}
        truncated = depth > 3
        while frontier:
            current, hop = frontier.pop(0)
            if hop >= depth:
                continue
            rows = conn.execute(
                "SELECT tr.*, t.slug AS tech_slug, t.canonical_name AS tech_name "
                "FROM transitions tr JOIN techniques t ON t.id = tr.technique_id "
                "WHERE tr.from_position_id = ? ORDER BY tr.type, t.canonical_name", (current,)
            ).fetchall()
            for r in rows:
                if wanted_types and r["type"] not in wanted_types:
                    continue
                if wanted_styles:
                    style_codes = {s[0] for s in conn.execute(
                        "SELECT s.code FROM technique_styles ts JOIN styles s ON s.id=ts.style_id WHERE ts.technique_id=?",
                        (r["technique_id"],)
                    )}
                    if not style_codes.intersection(wanted_styles):
                        continue
                if wanted_mechanics:
                    mech_codes = {m[0] for m in conn.execute(
                        "SELECT m.code FROM technique_mechanics tm JOIN mechanics m ON m.id=tm.mechanic_id WHERE tm.technique_id=?",
                        (r["technique_id"],)
                    )}
                    if not mech_codes.intersection(wanted_mechanics):
                        continue
                if r["to_position_id"] not in nodes and r["to_position_id"] not in visited:
                    if len(visited) + len(nodes) >= 200 or len(edges) >= 400:
                        truncated = True
                        break
                edge = {
                    "id": r["id"], "source": r["from_position_id"], "target": r["to_position_id"],
                    "type": r["type"], "technique_id": r["technique_id"], "technique_slug": r["tech_slug"],
                    "label": r["tech_name"],
                }
                edges[r["id"]] = edge
                for pid in (r["from_position_id"], r["to_position_id"]):
                    if pid not in nodes:
                        pos = _position_summary(conn, pid)
                        if pos:
                            nodes[pid] = pos
                if r["to_position_id"] not in visited and hop + 1 < depth:
                    visited.add(r["to_position_id"])
                    frontier.append((r["to_position_id"], hop + 1))
                if target and r["to_position_id"] == target["id"]:
                    continue
        if target and target["id"] not in nodes:
            pos = _position_summary(conn, target["id"])
            if pos:
                nodes[target["id"]] = pos
        return {
            "nodes": list(nodes.values()), "edges": list(edges.values()), "truncated": truncated,
            "applied_filters": {"from": seed["slug"], "to": to, "depth": depth, "types": sorted(wanted_types), "styles": sorted(wanted_styles), "mechanics": sorted(wanted_mechanics)},
        }


@app.get("/v1/paths")
def paths(from_: str = Query(..., alias="from"), to: str = Query(...), max_hops: int = 3):
    if max_hops > 5 or max_hops < 1:
        raise HTTPException(422, "max_hops must be between 1 and 5")
    with db() as conn:
        start = _resolve_position(conn, from_)
        end = _resolve_position(conn, to)
        if not start or not end:
            raise HTTPException(404, "Position not found")
        rows = conn.execute(
            "WITH RECURSIVE paths(start_pos, end_pos, depth, path, technique_path) AS ("
            "  SELECT from_position_id, to_position_id, 1, from_position_id || '>' || to_position_id, technique_id "
            "  FROM transitions WHERE from_position_id = ?"
            "  UNION ALL"
            "  SELECT p.start_pos, tr.to_position_id, p.depth + 1, p.path || '>' || tr.to_position_id, "
            "         p.technique_path || '>' || tr.technique_id "
            "  FROM paths p JOIN transitions tr ON tr.from_position_id = p.end_pos "
            "  WHERE p.depth < ? AND instr(p.path, tr.to_position_id) = 0"
            ") SELECT * FROM paths WHERE end_pos = ? ORDER BY depth LIMIT 20",
            (start["id"], max_hops, end["id"]),
        ).fetchall()
        results = []
        for row in rows:
            position_ids = row["path"].split(">")
            technique_ids = row["technique_path"].split(">")
            steps = []
            for index, technique_id in enumerate(technique_ids):
                tech = conn.execute("SELECT slug, canonical_name FROM techniques WHERE id = ?", (technique_id,)).fetchone()
                src = _position_summary(conn, position_ids[index])
                dst = _position_summary(conn, position_ids[index + 1])
                transition = conn.execute(
                    "SELECT type FROM transitions WHERE technique_id=? AND from_position_id=? AND to_position_id=? LIMIT 1",
                    (technique_id, position_ids[index], position_ids[index + 1]),
                ).fetchone()
                if tech and src and dst:
                    steps.append({
                        "technique": tech["canonical_name"], "technique_slug": tech["slug"],
                        "from": src["slug"], "to": dst["slug"], "type": transition["type"] if transition else "TRANSITION",
                    })
            results.append({"depth": row["depth"], "steps": steps})
        return {"from": start["slug"], "to": end["slug"], "max_hops": max_hops, "paths": results, "steps": results[0]["steps"] if results else []}


# ---------------------------------------------------------------------------
# Search
# ---------------------------------------------------------------------------

@app.get("/v1/search")
def search(q: str = "", styles: str | None = None, rule_sets: str | None = None, gi_or_nogi: str | None = None,
           mechanics: str | None = None, from_: str | None = Query(None, alias="from"), belt: str | None = None,
           page: int = 1, per_page: int = 20, sort: str | None = None):
    with db() as conn:
        return search_documents(conn, {
            "q": q, "styles": styles, "rule_sets": rule_sets, "gi_or_nogi": gi_or_nogi,
            "mechanics": mechanics, "from": from_, "belt": belt, "page": page, "per_page": per_page, "sort": sort,
        })


@app.get("/v1/search/suggest")
def suggest(q: str = "", limit: int = 8):
    with db() as conn:
        return {"results": suggest_documents(conn, q, limit)}


# ---------------------------------------------------------------------------
# Contributions and moderation
# ---------------------------------------------------------------------------

class ContributionIn(BaseModel):
    kind: str
    payload: dict[str, Any] = Field(default_factory=dict)
    note: str = ""


@app.post("/v1/contributions", status_code=201)
def create_contribution(body: ContributionIn, request: Request,
                        user: dict[str, Any] = Depends(require_role("CONTRIBUTOR", "EDITOR", "MODERATOR", "ADMIN")),
                        idempotency_key: str | None = Header(None, alias="Idempotency-Key")):
    allowed = {"NEW_TRANSITION", "NEW_VIDEO", "NEW_ALIAS", "CORRECTION", "NEW_TECHNIQUE"}
    if body.kind not in allowed:
        raise HTTPException(422, "Unsupported contribution kind")
    key = idempotency_key or request.headers.get("x-idempotency-key") or f"local-{utcnow()}-{user['id']}"
    with db() as conn:
        existing = conn.execute("SELECT * FROM contributions WHERE idempotency_key = ?", (key,)).fetchone()
        if existing:
            return dict(existing)
        if body.kind == "NEW_TRANSITION":
            payload = body.payload
            tech = _resolve_technique(conn, payload.get("technique_slug"))
            src = _resolve_position(conn, payload.get("from_position_slug"))
            dst = _resolve_position(conn, payload.get("to_position_slug"))
            if not tech or not src or not dst:
                raise HTTPException(422, "Unknown technique or position slug")
            transition_type = payload.get("type", "TRANSITION").upper()
            duplicate = conn.execute(
                "SELECT * FROM transitions WHERE technique_id=? AND from_position_id=? AND to_position_id=? AND type=?",
                (tech["id"], src["id"], dst["id"], transition_type),
            ).fetchone()
            if duplicate:
                raise HTTPException(409, "This transition already exists")
        recent = conn.execute(
            "SELECT COUNT(*) FROM contributions WHERE user_id=? AND created_at > datetime('now','-1 hour')",
            (user["id"],),
        ).fetchone()[0]
        if recent >= 10:
            raise HTTPException(429, "Contribution rate limit reached (10/hour)")
        cid = f"contrib-{utcnow()}-{user['id'][-6:]}"
        conn.execute(
            "INSERT INTO contributions(id, user_id, kind, payload_json, idempotency_key, status, note, created_at) "
            "VALUES (?,?,?,?,?,?,?,?)",
            (cid, user["id"], body.kind, json.dumps(body.payload, ensure_ascii=False), key, "PENDING", body.note, utcnow()),
        )
        audit(conn, user["id"], "USER", "SUBMIT_CONTRIBUTION", "CONTRIBUTION", cid, after=body.payload)
        return dict(conn.execute("SELECT * FROM contributions WHERE id = ?", (cid,)).fetchone())


@app.get("/v1/contributions/mine")
def my_contributions(user: dict[str, Any] = Depends(require_role("CONTRIBUTOR", "EDITOR", "MODERATOR", "ADMIN"))):
    with db() as conn:
        rows = conn.execute(
            "SELECT id, kind, payload_json, status, note, reviewer_id, reviewed_at, created_at "
            "FROM contributions WHERE user_id = ? ORDER BY created_at DESC", (user["id"],)
        ).fetchall()
        return {"contributions": [dict(r) for r in rows]}


@app.get("/v1/moderation/queue")
def moderation_queue(user: dict[str, Any] = Depends(require_role("MODERATOR", "ADMIN"))):
    items: list[dict[str, Any]] = []
    with db() as conn:
        for row in conn.execute(
            "SELECT c.*, s.title AS source_title, s.url AS source_url, s.kind AS source_kind "
            "FROM source_claims c LEFT JOIN sources s ON s.id = c.source_id "
            "WHERE c.status = 'NEEDS_REVIEW' ORDER BY c.confidence DESC, c.created_at DESC"
        ):
            items.append({
                "id": row["id"], "type": "CLAIM", "entity_type": row["entity_type"],
                "entity_id": row["entity_id"], "field": row["field"], "value_json": row["value_json"],
                "source": {"title": row["source_title"], "url": row["source_url"], "kind": row["source_kind"]},
                "extracted_by": row["extracted_by"], "confidence": row["confidence"],
                "status": row["status"], "created_at": row["created_at"],
            })
        for row in conn.execute(
            "SELECT c.*, u.email AS submitter, u.display_name FROM contributions c "
            "JOIN users u ON u.id = c.user_id WHERE c.status = 'PENDING' ORDER BY c.created_at DESC"
        ):
            items.append({
                "id": row["id"], "type": "CONTRIBUTION", "kind": row["kind"],
                "entity_type": "CONTRIBUTION", "entity_id": None, "field": row["kind"],
                "value_json": row["payload_json"],
                "source": {"title": row["display_name"], "url": None, "kind": "COMMUNITY"},
                "extracted_by": "HUMAN", "confidence": 1.0, "status": row["status"],
                "created_at": row["created_at"], "submitter": row["submitter"], "note": row["note"],
            })
    items.sort(key=lambda item: (-item["confidence"], item["created_at"]), reverse=False)
    return {"queue": items, "total": len(items)}


class ModerationDecision(BaseModel):
    reason: str = ""


def _promote_claim(conn, row, user: dict[str, Any]) -> str | None:
    """Promote one reviewed claim to canonical tables inside the caller's transaction."""
    raw = json.loads(row["value_json"] or "{}")
    entity_type = row["entity_type"]
    entity_id = row["entity_id"]
    styles = {r["code"]: r["id"] for r in conn.execute("SELECT id, code FROM styles")}

    def as_dict(item: Any) -> dict[str, Any]:
        if isinstance(item, dict):
            return item
        if isinstance(item, list):
            return as_dict(item[0]) if item else {}
        return {"value": item}

    value = as_dict(raw)
    if entity_type == "ALIAS" and entity_id:
        aliases = raw if isinstance(raw, list) else [raw]
        table = "technique_aliases" if entity_id.startswith("tech-") else "position_aliases"
        id_col = "technique_id" if table == "technique_aliases" else "position_id"
        for index, alias in enumerate(aliases):
            alias_data = as_dict(alias)
            text = str(alias_data.get("text", alias_data.get("value", "")))
            conn.execute(
                f"INSERT OR IGNORE INTO {table}(id, {id_col}, alias, alias_norm, language, style_id, source_id, created_at) "
                "VALUES (?,?,?,?,?,?,?,?)",
                (
                    f"alias-{row['id']}-{index}", entity_id, text, alias_key(text),
                    alias_data.get("language", "en"), styles.get(alias_data.get("style", "ANY"), styles["ANY"]),
                    row["source_id"], utcnow(),
                ),
            )
        return entity_id
    if entity_type == "VIDEO" and entity_id and entity_id.startswith("tech-"):
        conn.execute(
            "INSERT OR IGNORE INTO video_references(id, technique_id, provider, external_id, title, channel_name, start_seconds, source_id) "
            "VALUES (?,?,?,?,?,?,?,?)",
            (f"vid-{row['id']}", entity_id, "YOUTUBE", str(value.get("external_id", "")), str(value.get("title", "")),
             str(value.get("channel", "")), int(value.get("start_seconds", 0)), row["source_id"]),
        )
        return entity_id
    if entity_type == "TRANSITION" and entity_id and entity_id.startswith("tech-"):
        src = _resolve_position(conn, value.get("from"))
        dst = _resolve_position(conn, value.get("to"))
        if src and dst:
            conn.execute(
                "INSERT OR IGNORE INTO transitions(id, technique_id, from_position_id, to_position_id, type, created_at, updated_at) "
                "VALUES (?,?,?,?,?,?,?)",
                (f"tr-{row['id']}", entity_id, src["id"], dst["id"], value.get("type", "TRANSITION"), utcnow(), utcnow()),
            )
        return entity_id
    if entity_type == "STEP" and entity_id and entity_id.startswith("tech-"):
        texts = raw if isinstance(raw, list) else [value.get("text", value.get("value", ""))]
        for index, text in enumerate(texts):
            text = str(as_dict(text).get("value", text)) if isinstance(text, dict) else str(text)
            ordinal = conn.execute("SELECT COALESCE(MAX(ordinal), 0) + 1 FROM steps WHERE technique_id = ?", (entity_id,)).fetchone()[0]
            conn.execute(
                "INSERT OR IGNORE INTO steps(id, technique_id, ordinal, text_md, source_id) VALUES (?,?,?,?,?)",
                (f"step-{row['id']}-{index}", entity_id, ordinal, text, row["source_id"]),
            )
        return entity_id
    if entity_type == "TECHNIQUE" and entity_id:
        if isinstance(raw, str):
            conn.execute("UPDATE techniques SET summary = ?, updated_at = ? WHERE id = ?", (raw, utcnow(), entity_id))
        else:
            conn.execute(
                "UPDATE techniques SET summary = COALESCE(?, summary), description_md = COALESCE(?, description_md), updated_at = ? WHERE id = ?",
                (value.get("summary"), value.get("description_md"), utcnow(), entity_id),
            )
        return entity_id
    if entity_type == "RULE_SET" and entity_id and entity_id.startswith("tech-"):
        rule_sets = {r["code"]: r["id"] for r in conn.execute("SELECT id, code FROM rule_sets")}
        belts = {r["code"]: r["id"] for r in conn.execute("SELECT id, code FROM belts")}
        code = value.get("code", "GENERAL")
        if code in rule_sets:
            conn.execute(
                "INSERT OR REPLACE INTO technique_rule_sets(technique_id, rule_set_id, legality, min_belt_id) VALUES (?,?,?,?)",
                (entity_id, rule_sets[code], value.get("legality", "LEGAL"), belts.get(value.get("min_belt", "WHITE"))),
            )
        return entity_id
    return entity_id


def _promote_contribution(conn, row, user: dict[str, Any]) -> str | None:
    payload = json.loads(row["payload_json"] or "{}")
    if row["kind"] == "NEW_TRANSITION":
        tech = _resolve_technique(conn, payload.get("technique_slug"))
        src = _resolve_position(conn, payload.get("from_position_slug"))
        dst = _resolve_position(conn, payload.get("to_position_slug"))
        if tech and src and dst:
            conn.execute(
                "INSERT OR IGNORE INTO transitions(id, technique_id, from_position_id, to_position_id, type, created_at, updated_at) "
                "VALUES (?,?,?,?,?,?,?)",
                (f"tr-{row['id']}", tech["id"], src["id"], dst["id"], payload.get("type", "TRANSITION"), utcnow(), utcnow()),
            )
            return tech["id"]
    if row["kind"] == "NEW_VIDEO":
        tech = _resolve_technique(conn, payload.get("technique_slug"))
        if tech:
            conn.execute(
                "INSERT OR IGNORE INTO video_references(id, technique_id, provider, external_id, title, channel_name, start_seconds) "
                "VALUES (?,?,?,?,?,?,?)",
                (f"vid-{row['id']}", tech["id"], "YOUTUBE", payload.get("external_id", ""),
                 payload.get("title", ""), payload.get("channel", ""), int(payload.get("start_seconds", 0))),
            )
            return tech["id"]
    if row["kind"] == "NEW_ALIAS":
        tech = _resolve_technique(conn, payload.get("technique_slug"))
        if tech:
            styles = {r["code"]: r["id"] for r in conn.execute("SELECT id, code FROM styles")}
            conn.execute(
                "INSERT OR IGNORE INTO technique_aliases(id, technique_id, alias, alias_norm, language, style_id, created_at) "
                "VALUES (?,?,?,?,?,?,?)",
                (f"alias-{row['id']}", tech["id"], payload.get("text", ""), alias_key(payload.get("text", "")),
                 payload.get("language", "en"), styles.get(payload.get("style", "ANY"), styles["ANY"]), utcnow()),
            )
            return tech["id"]
    if row["kind"] == "CORRECTION":
        tech = _resolve_technique(conn, payload.get("technique_slug"))
        field = payload.get("field")
        if tech and field in {"summary", "description_md", "difficulty", "risk_level", "canonical_name"}:
            conn.execute(f"UPDATE techniques SET {field} = ?, updated_at = ? WHERE id = ?", (payload.get("value"), utcnow(), tech["id"]))
            return tech["id"]
    return None


@app.post("/v1/moderation/{item_id}/approve")
def approve(item_id: str, user: dict[str, Any] = Depends(require_role("MODERATOR", "ADMIN")),
            decision: ModerationDecision = Body(default_factory=ModerationDecision)):
    with db() as conn:
        if item_id.startswith("claim-"):
            row = conn.execute("SELECT * FROM source_claims WHERE id = ?", (item_id,)).fetchone()
            if not row or row["status"] != "NEEDS_REVIEW":
                raise HTTPException(404, "Claim is not awaiting review")
            entity_id = _promote_claim(conn, row, user)
            conn.execute(
                "UPDATE source_claims SET status='APPROVED', reviewed_by=?, reviewed_at=? WHERE id=?",
                (user["id"], utcnow(), item_id),
            )
            audit(conn, user["id"], "USER", "APPROVE_CLAIM", "CLAIM", item_id, after={"entity_id": entity_id})
            if entity_id:
                enqueue_outbox(conn, "TECHNIQUE" if entity_id.startswith("tech-") else "POSITION", entity_id)
            return {"id": item_id, "status": "APPROVED", "entity_id": entity_id}
        row = conn.execute("SELECT * FROM contributions WHERE id = ?", (item_id,)).fetchone()
        if not row or row["status"] != "PENDING":
            raise HTTPException(404, "Contribution is not awaiting review")
        entity_id = _promote_contribution(conn, row, user)
        conn.execute(
            "UPDATE contributions SET status='APPROVED', reviewer_id=?, reviewed_at=?, note=? WHERE id=?",
            (user["id"], utcnow(), decision.reason or row["note"], item_id),
        )
        audit(conn, user["id"], "USER", "APPROVE_CONTRIBUTION", "CONTRIBUTION", item_id, after={"entity_id": entity_id})
        if entity_id:
            enqueue_outbox(conn, "TECHNIQUE", entity_id)
        return {"id": item_id, "status": "APPROVED", "entity_id": entity_id}


@app.post("/v1/moderation/{item_id}/reject")
def reject(item_id: str, user: dict[str, Any] = Depends(require_role("MODERATOR", "ADMIN")),
           decision: ModerationDecision = Body(default_factory=ModerationDecision)):
    with db() as conn:
        table = "source_claims" if item_id.startswith("claim-") else "contributions"
        row = conn.execute(f"SELECT id FROM {table} WHERE id = ?", (item_id,)).fetchone()
        if not row:
            raise HTTPException(404, "Item not found")
        if table == "contributions":
            conn.execute(
                "UPDATE contributions SET status='REJECTED', reviewer_id=?, reviewed_at=?, note=? WHERE id=?",
                (user["id"], utcnow(), decision.reason or "Rejected by moderator", item_id),
            )
        else:
            conn.execute(
                "UPDATE source_claims SET status='REJECTED', reviewed_by=?, reviewed_at=? WHERE id=?",
                (user["id"], utcnow(), item_id),
            )
        audit(conn, user["id"], "USER", "REJECT_ITEM", table.upper(), item_id, after={"reason": decision.reason})
        return {"id": item_id, "status": "REJECTED"}


# ---------------------------------------------------------------------------
# Editorial writes
# ---------------------------------------------------------------------------

class TechniqueCreate(BaseModel):
    slug: str
    name: str
    summary: str = ""
    description_md: str = ""
    difficulty: str = "BEGINNER"
    risk_level: str = "MEDIUM"


@app.post("/v1/techniques", status_code=201)
def create_technique(body: TechniqueCreate,
                     user: dict[str, Any] = Depends(require_role("EDITOR", "ADMIN")),
                     idempotency_key: str | None = Header(None, alias="Idempotency-Key")):
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", body.slug):
        raise HTTPException(422, "Slug must be lowercase kebab-case")
    with db() as conn:
        if conn.execute("SELECT 1 FROM techniques WHERE slug = ?", (body.slug,)).fetchone():
            raise HTTPException(409, "Slug already exists")
        tid = f"tech-{body.slug}"
        conn.execute(
            "INSERT INTO techniques(id, slug, canonical_name, summary, description_md, difficulty, risk_level, status, created_at, updated_at) "
            "VALUES (?,?,?,?,?,?,?,?,?,?)",
            (tid, body.slug, body.name, body.summary, body.description_md, body.difficulty, body.risk_level, "DRAFT", utcnow(), utcnow()),
        )
        audit(conn, user["id"], "USER", "CREATE_TECHNIQUE", "TECHNIQUE", tid, after=body.model_dump())
        return {"id": tid, "status": "DRAFT", "slug": body.slug}


class TechniquePatch(BaseModel):
    name: str | None = None
    summary: str | None = None
    description_md: str | None = None
    difficulty: str | None = None
    risk_level: str | None = None


@app.patch("/v1/techniques/{tech_id}")
def patch_technique(tech_id: str, body: TechniquePatch,
                    user: dict[str, Any] = Depends(require_role("EDITOR", "ADMIN")),
                    idempotency_key: str | None = Header(None, alias="Idempotency-Key")):
    columns = {"name": "canonical_name", "summary": "summary", "description_md": "description_md", "difficulty": "difficulty", "risk_level": "risk_level"}
    updates = {columns[k]: v for k, v in body.model_dump(exclude_none=True).items() if k in columns}
    if not updates:
        raise HTTPException(422, "No fields to update")
    with db() as conn:
        row = conn.execute("SELECT * FROM techniques WHERE id = ? OR slug = ?", (tech_id, tech_id)).fetchone()
        if not row:
            raise HTTPException(404, "Technique not found")
        before = dict(row)
        assignments = ", ".join(f"{column} = ?" for column in updates)
        conn.execute(f"UPDATE techniques SET {assignments}, updated_at = ? WHERE id = ?", (*updates.values(), utcnow(), row["id"]))
        enqueue_outbox(conn, "TECHNIQUE", row["id"])
        audit(conn, user["id"], "USER", "PATCH_TECHNIQUE", "TECHNIQUE", row["id"], before=before, after=updates)
        return _technique_detail(conn, conn.execute("SELECT * FROM techniques WHERE id = ?", (row["id"],)).fetchone())


# ---------------------------------------------------------------------------
# Internal service endpoints
# ---------------------------------------------------------------------------

def _require_service_token(x_service_token: str | None):
    expected = os.getenv("ROLLSENSE_SERVICE_TOKEN", "rollsense-local-service-token")
    if x_service_token != expected:
        raise HTTPException(403, "Invalid service token")


@app.post("/v1/internal/search-sync/ack")
def search_sync_ack(payload: dict[str, Any] = Body(default_factory=dict),
                    x_service_token: str | None = Header(None, alias="X-Service-Token")):
    _require_service_token(x_service_token)
    ids = payload.get("ids", [])
    with db() as conn:
        for item_id in ids:
            conn.execute(
                "UPDATE search_outbox SET processed_at = ?, attempts = attempts + 1 WHERE id = ?",
                (utcnow(), item_id),
            )
    return {"acked": len(ids)}


@app.post("/v1/internal/cache-invalidate")
def cache_invalidate(payload: dict[str, Any] = Body(default_factory=dict),
                     x_service_token: str | None = Header(None, alias="X-Service-Token")):
    _require_service_token(x_service_token)
    return {"invalidated": payload.get("slugs", []), "at": utcnow()}


@app.post("/v1/internal/claims", status_code=201)
def internal_claim(payload: dict[str, Any] = Body(...),
                   x_service_token: str | None = Header(None, alias="X-Service-Token")):
    _require_service_token(x_service_token)
    import hashlib
    value = json.dumps(payload.get("value", {}), ensure_ascii=False, sort_keys=True)
    digest = hashlib.sha256(f"{payload.get('entity_type')}|{payload.get('entity_id')}|{payload.get('field')}|{value}".encode()).hexdigest()
    source_id = payload.get("source_id")
    with db() as conn:
        if not source_id:
            source_id = conn.execute("SELECT id FROM sources WHERE kind = 'LLM' LIMIT 1").fetchone()[0]
        if conn.execute("SELECT 1 FROM source_claims WHERE claim_hash = ?", (digest,)).fetchone():
            return {"status": "DUPLICATE", "claim_hash": digest}
        cid = f"claim-{digest[:12]}"
        conn.execute(
            "INSERT INTO source_claims(id, claim_hash, entity_type, entity_id, field, value_json, source_id, extracted_by, confidence, status, created_at) "
            "VALUES (?,?,?,?,?,?,?,?,?,?,?)",
            (cid, digest, payload.get("entity_type", "TECHNIQUE"), payload.get("entity_id"), payload.get("field", "summary"),
             value, source_id, payload.get("extracted_by", "LLM"), float(payload.get("confidence", 0.5)), "NEEDS_REVIEW", utcnow()),
        )
        return {"id": cid, "status": "NEEDS_REVIEW"}
