"""SQLite system of record for RollSense.

The DDL in `schema.sql` is the source of truth. This module only applies it,
seeds a curated core syllabus on first run, and hands out short-lived
connections. SQLite is the single canonical writer boundary (ADR-0001).
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import sqlite3
import unicodedata
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterator

ROOT = Path(__file__).resolve().parents[2]
SCHEMA_PATH = ROOT / "schema.sql"
DB_PATH = Path(os.getenv("ROLLSENSE_DB", str(ROOT / "data" / "rollsense.db")))


def utcnow() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def fold(text: str) -> str:
    """NFKC + lowercase + accent-folded text used for alias/search keys."""
    decomposed = unicodedata.normalize("NFKD", unicodedata.normalize("NFKC", text or ""))
    without_marks = "".join(c for c in decomposed if not unicodedata.combining(c))
    return without_marks.casefold()


def alias_key(text: str) -> str:
    """Compact key: 'Juji-gatame' -> 'jujigatame'.

    Non-Latin scripts are kept: Japanese aliases such as '小手返し' must survive
    so the alias is searchable, not silently folded away to an empty key.
    """
    return "".join(ch for ch in fold(text) if ch.isalnum())


def search_key(text: str) -> str:
    """Tokenised key: 'Juji-gatame' -> 'juji gatame'.

    Characters of any script count as word characters, so CJK queries tokenise
    into text that can be matched against CJK aliases.
    """
    return " ".join("".join(ch if ch.isalnum() else " " for ch in fold(text)).split())


def connect() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH, timeout=5, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    conn.execute("PRAGMA journal_mode = WAL")
    conn.execute("PRAGMA busy_timeout = 5000")
    return conn


@contextmanager
def db() -> Iterator[sqlite3.Connection]:
    conn = connect()
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def _load_seed_module():
    try:
        from . import seed_data  # type: ignore
    except ImportError:
        import seed_data  # type: ignore
    return seed_data


def initialize() -> None:
    """Apply schema and seed once. Safe to call on every process start."""
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    fresh = not DB_PATH.exists()
    with db() as conn:
        conn.executescript(SCHEMA_PATH.read_text(encoding="utf-8"))
        if fresh:
            seed(conn)
        else:
            # Keep FTS in sync if a prior run was interrupted.
            _rebuild_fts(conn)


def _lookup(conn: sqlite3.Connection, table: str, code_col: str = "code") -> dict[str, str]:
    return {row[code_col]: row["id"] for row in conn.execute(f"SELECT id, {code_col} FROM {table}")}


def seed(conn: sqlite3.Connection) -> None:
    seed_data = _load_seed_module()
    ts = utcnow()
    styles = _lookup(conn, "styles")
    rule_sets = _lookup(conn, "rule_sets")
    mechanics = _lookup(conn, "mechanics")
    belts = _lookup(conn, "belts")

    # Sources give every external claim an attributable origin.
    source_ids: dict[str, str] = {}
    sources = [
        ("wiki", "WIKI", "Wikipedia technique list", "https://en.wikipedia.org/wiki/Brazilian_jiu-jitsu_techniques", "Wikimedia contributors", "CC BY-SA", 1),
        ("bjj-heroes", "COMMUNITY", "BJJ Heroes technique archive", "https://www.bjjheroes.com/bjj-techniques-guide", "BJJ Heroes", "Editorial archive", 1),
        ("github", "GITHUB", "Open BJJ dataset", "https://github.com/topics/bjj-techniques", "Community datasets", "Varies by repository", 1),
        ("youtube", "YOUTUBE", "YouTube Data API v3", "https://developers.google.com/youtube/v3", "Various channels", "Platform ToS", 1),
        ("llm", "LLM", "Structured normalisation run", None, "RollSense pipeline", "Internal", 1),
        ("human", "HUMAN", "Editorial review", None, "RollSense curators", "Internal", 1),
        ("community", "COMMUNITY", "Community notes and glossary threads", None, "Community contributors", "Attributed outline", 1),
        ("rulebook", "RULEBOOK", "Competition rules checklist", None, "IBJJF", "Reference only — not redistributed", 1),
        ("acbjj-battle", "RULEBOOK", "ACBJJ Battle Jiu-Jitsu reported rules", "https://bjj.tv/fifteen-years-after-their-adcc-final-andre-galvao-and-rousimar-palhares-meet-again-in-rio-with-body-strikes-allowed-at-acbjj-23", "Combate / BJJ TV", "Reported rules summary, not an official rulebook", 1),
    ]
    for key, kind, title, url, publisher, license, robots_ok in sources:
        sid = f"src-{key}"
        source_ids[key] = sid
        conn.execute(
            "INSERT OR IGNORE INTO sources(id, kind, url, title, publisher, retrieved_at, license, robots_ok, notes) "
            "VALUES (?,?,?,?,?,?,?,?,?)",
            (sid, kind, url, title, publisher, ts, license, robots_ok, "Seeded for the local encyclopedia demo"),
        )

    # Demo identities. Real deployments use magic links/OAuth (ADR-0003).
    demo_users = [
        ("reader@rollsense.dev", "Guest Reader", "READER"),
        ("contributor@rollsense.dev", "Community Contributor", "CONTRIBUTOR"),
        ("editor@rollsense.dev", "Curating Editor", "EDITOR"),
        ("moderator@rollsense.dev", "Review Moderator", "MODERATOR"),
        ("admin@rollsense.dev", "Platform Admin", "ADMIN"),
    ]
    for email, name, role in demo_users:
        conn.execute(
            "INSERT OR IGNORE INTO users(id, email, display_name, password_hash, role, created_at) VALUES (?,?,?,?,?,?)",
            (f"user-{role.lower()}", email, name, None, role, ts),
        )

    positions: list[dict[str, Any]] = seed_data.POSITIONS
    techniques: list[dict[str, Any]] = seed_data.TECHNIQUES
    position_slugs = {p["slug"] for p in positions}
    technique_slugs = {t["slug"] for t in techniques}

    for p in positions:
        conn.execute(
            "INSERT OR IGNORE INTO positions(id, slug, canonical_name, category, description, default_context, created_at, updated_at) "
            "VALUES (?,?,?,?,?,?,?,?)",
            (p["id"], p["slug"], p["name"], p["category"], p.get("description", ""), p.get("context", "BOTH"), ts, ts),
        )
        seen: set[str] = set()
        for alias in p.get("aliases", []):
            key = alias_key(alias["text"])
            marker = (key, alias["language"], alias["style"])
            if not key or marker in seen:
                continue
            seen.add(marker)
            conn.execute(
                "INSERT OR IGNORE INTO position_aliases(id, position_id, alias, alias_norm, language, style_id, source_id, created_at) "
                "VALUES (?,?,?,?,?,?,?,?)",
                (
                    f"palias-{p['slug']}-{len(seen)}",
                    p["id"], alias["text"], key, alias["language"],
                    styles.get(alias["style"], styles["ANY"]),
                    source_ids["wiki"], ts,
                ),
            )

    # Insert every technique first: technique_links may reference rows that
    # appear later in the seed list, so all FK targets must exist up front.
    for t in techniques:
        conn.execute(
            "INSERT OR IGNORE INTO techniques(id, slug, canonical_name, summary, description_md, difficulty, risk_level, status, created_at, updated_at) "
            "VALUES (?,?,?,?,?,?,?,?,?,?)",
            (
                t["id"], t["slug"], t["name"], t.get("summary", ""), t.get("description_md", ""),
                t.get("difficulty", "BEGINNER"), t.get("risk_level", "MEDIUM"), "CANONICAL", ts, ts,
            ),
        )

    outbox_version = 0
    for t in techniques:
        tid = t["id"]
        seen = set()
        for alias in t.get("aliases", []):
            key = alias_key(alias["text"])
            marker = (key, alias["language"], alias["style"])
            if not key or marker in seen:
                continue
            seen.add(marker)
            conn.execute(
                "INSERT OR IGNORE INTO technique_aliases(id, technique_id, alias, alias_norm, language, style_id, is_primary, source_id, created_at) "
                "VALUES (?,?,?,?,?,?,?,?,?)",
                (
                    f"talias-{t['slug']}-{len(seen)}", tid, alias["text"], key, alias["language"],
                    styles.get(alias["style"], styles["ANY"]), 1 if len(seen) == 1 else 0,
                    source_ids["wiki"], ts,
                ),
            )
        for ordinal, step in enumerate(t.get("steps", []), start=1):
            conn.execute(
                "INSERT OR IGNORE INTO steps(id, technique_id, ordinal, text_md, source_id) VALUES (?,?,?,?,?)",
                (f"step-{t['slug']}-{ordinal}", tid, ordinal, step, source_ids["human"]),
            )
        for code in t.get("styles", ["BJJ"]):
            if code in styles:
                conn.execute(
                    "INSERT OR IGNORE INTO technique_styles(technique_id, style_id, is_primary) VALUES (?,?,?)",
                    (tid, styles[code], 1 if code == t.get("styles", ["BJJ"])[0] else 0),
                )
        for rs in t.get("rule_sets", [{"code": "GENERAL", "legality": "LEGAL", "min_belt": "WHITE"}]):
            code = rs.get("code", "GENERAL")
            if code not in rule_sets:
                continue
            conn.execute(
                "INSERT OR IGNORE INTO technique_rule_sets(technique_id, rule_set_id, legality, min_belt_id, notes) VALUES (?,?,?,?,?)",
                (tid, rule_sets[code], rs.get("legality", "LEGAL"), belts.get(rs.get("min_belt", "WHITE")), rs.get("notes")),
            )
        for code in t.get("mechanics", []):
            if code in mechanics:
                conn.execute(
                    "INSERT OR IGNORE INTO technique_mechanics(technique_id, mechanic_id) VALUES (?,?)",
                    (tid, mechanics[code]),
                )
        for tr in t.get("transitions", []):
            if tr["from"] not in position_slugs or tr["to"] not in position_slugs:
                continue
            conn.execute(
                "INSERT OR IGNORE INTO transitions(id, technique_id, from_position_id, to_position_id, type, is_primary, created_at, updated_at) "
                "VALUES (?,?,?,?,?,?,?,?)",
                (
                    f"tr-{t['slug']}-{tr['from']}-{tr['to']}-{tr['type']}",
                    tid, f"pos-{tr['from']}", f"pos-{tr['to']}", tr["type"],
                    1 if tr is t.get("transitions", [None])[0] else 0, ts, ts,
                ),
            )
        for index, video in enumerate(t.get("videos", [])):
            conn.execute(
                "INSERT OR IGNORE INTO video_references(id, technique_id, provider, external_id, title, channel_name, start_seconds, duration_seconds, language, thumbnail_url, is_primary, verified_at, source_id) "
                "VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)",
                (
                    f"vid-{t['slug']}-{index + 1}", tid, "YOUTUBE", video["external_id"],
                    video.get("title", ""), video.get("channel", ""), video.get("start_seconds", 0),
                    video.get("duration_seconds"), video.get("language", "en"),
                    f"https://i.ytimg.com/vi/{video['external_id']}/hqdefault.jpg",
                    1 if video.get("is_primary") or index == 0 else 0, ts, source_ids["youtube"],
                ),
            )
        for link in t.get("links", []):
            target = link.get("to")
            if target not in technique_slugs or target == t["slug"]:
                continue
            conn.execute(
                "INSERT OR IGNORE INTO technique_links(id, from_technique_id, to_technique_id, relation, weight) VALUES (?,?,?,?,?)",
                (f"link-{t['slug']}-{target}-{link['relation']}", tid, f"tech-{target}", link["relation"], 1.0),
            )
        outbox_version += 1
        conn.execute(
            "INSERT INTO search_outbox(id, entity_type, entity_id, op, version, processed_at, created_at) VALUES (?,?,?,?,?,?,?)",
            (f"outbox-init-{tid}", "TECHNIQUE", tid, "UPSERT", outbox_version, ts, ts),
        )

    source_kind_map = {
        "WIKI": "wiki", "GITHUB": "github", "RULEBOOK": "rulebook", "COMMUNITY": "community",
        "YOUTUBE": "youtube", "LLM": "llm", "HUMAN": "human",
    }
    for claim in getattr(seed_data, "SOURCE_CLAIMS", []):
        kind = claim.get("source_kind", "LLM").upper()
        sid = f"src-{claim['id']}"
        conn.execute(
            "INSERT OR IGNORE INTO sources(id, kind, url, title, publisher, retrieved_at, license, robots_ok, notes) "
            "VALUES (?,?,?,?,?,?,?,?,?)",
            (
                sid, kind if kind in {"WIKI", "GITHUB", "RULEBOOK", "COMMUNITY", "YOUTUBE", "LLM", "HUMAN"} else "LLM",
                claim.get("source_url"), claim.get("source_title", "Seeded claim source"),
                "RollSense pipeline", ts, "Source attribution retained", 1,
                f"Claim {claim['id']} — original source summary only",
            ),
        )
        payload = claim.get("value_json")
        if isinstance(payload, (dict, list)):
            payload = json.dumps(payload, ensure_ascii=False)
        digest = hashlib.sha256(f"{claim['id']}|{payload}".encode("utf-8")).hexdigest()
        conn.execute(
            "INSERT OR IGNORE INTO source_claims(id, claim_hash, entity_type, entity_id, field, value_json, source_id, extracted_by, confidence, status, created_at) "
            "VALUES (?,?,?,?,?,?,?,?,?,?,?)",
            (
                claim["id"], digest, claim["entity_type"], claim.get("entity_id"), claim["field"],
                payload or "{}", sid, claim.get("extracted_by", "LLM"),
                float(claim.get("confidence", 0.5)), claim.get("status", "NEEDS_REVIEW"), ts,
            ),
        )

    for contribution in getattr(seed_data, "CONTRIBUTIONS", []):
        cid = contribution["id"]
        email = contribution["user_email"].lower()
        uid = f"user-contributor-{email.split('@')[0]}"
        conn.execute(
            "INSERT OR IGNORE INTO users(id, email, display_name, password_hash, role, created_at) VALUES (?,?,?,?,?,?)",
            (uid, email, email.split("@")[0].title(), None, "CONTRIBUTOR", ts),
        )
        payload = contribution.get("payload_json", contribution.get("payload", {}))
        if isinstance(payload, (dict, list)):
            payload = json.dumps(payload, ensure_ascii=False)
        conn.execute(
            "INSERT OR IGNORE INTO contributions(id, user_id, kind, payload_json, idempotency_key, status, note, reviewer_id, reviewed_at, created_at) "
            "VALUES (?,?,?,?,?,?,?,?,?,?)",
            (
                cid, uid, contribution["kind"], payload or "{}",
                f"seed-{cid}", contribution.get("status", "PENDING"), contribution.get("note", ""),
                None if contribution.get("status") == "PENDING" else "user-moderator", ts, ts,
            ),
        )

    _rebuild_fts(conn)


def _role_for_email(email: str) -> str:
    mapping = {
        "reader@rollsense.dev": "reader",
        "contributor@rollsense.dev": "contributor",
        "editor@rollsense.dev": "editor",
        "moderator@rollsense.dev": "moderator",
        "admin@rollsense.dev": "admin",
    }
    return mapping.get(email, "reader")


def _rebuild_fts(conn: sqlite3.Connection) -> None:
    conn.execute("DELETE FROM technique_fts")
    rows = conn.execute(
        "SELECT t.id, t.canonical_name, t.summary, COALESCE(GROUP_CONCAT(a.alias, ' | '), '') AS aliases "
        "FROM techniques t LEFT JOIN technique_aliases a ON a.technique_id = t.id "
        "WHERE t.deleted_at IS NULL GROUP BY t.id"
    ).fetchall()
    for row in rows:
        conn.execute(
            "INSERT INTO technique_fts(technique_id, canonical_name, aliases, summary) VALUES (?,?,?,?)",
            (row["id"], row["canonical_name"], row["aliases"], row["summary"]),
        )


def enqueue_outbox(conn: sqlite3.Connection, entity_type: str, entity_id: str, op: str = "UPSERT") -> None:
    version = conn.execute("SELECT COALESCE(MAX(version), 0) + 1 FROM search_outbox").fetchone()[0]
    conn.execute(
        "INSERT INTO search_outbox(id, entity_type, entity_id, op, version, created_at) VALUES (?,?,?,?,?,?)",
        (f"outbox-{entity_id}-{version}", entity_type, entity_id, op, version, utcnow()),
    )


def audit(conn: sqlite3.Connection, actor_id: str | None, actor_type: str, action: str,
          entity_type: str, entity_id: str, before: Any = None, after: Any = None) -> None:
    conn.execute(
        "INSERT INTO audit_log(id, actor_id, actor_type, action, entity_type, entity_id, before_json, after_json, created_at) "
        "VALUES (?,?,?,?,?,?,?,?,?)",
        (
            f"audit-{entity_id}-{action}-{utcnow()}", actor_id, actor_type, action, entity_type, entity_id,
            json.dumps(before, ensure_ascii=False) if before is not None else None,
            json.dumps(after, ensure_ascii=False) if after is not None else None,
            utcnow(),
        ),
    )
