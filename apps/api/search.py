"""Alias-aware search over the local SQLite projection.

Typesense is the production index (ADR-0004). This module implements the
documented degraded-mode fallback with curated synonyms, alias matching and
bounded typo tolerance so the encyclopedia remains fully usable offline.
"""

from __future__ import annotations

import json
import re
import time
from collections import Counter
from pathlib import Path
from typing import Any

from belts import derive_belt_categories
from database import ROOT, alias_key, fold, search_key

SYNONYMS_PATH = ROOT / "config" / "typesense" / "synonyms.json"


def _load_synonyms() -> tuple[list[list[str]], dict[str, str]]:
    try:
        data = json.loads(SYNONYMS_PATH.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return [], {}
    groups: list[list[str]] = []
    one_way: dict[str, str] = {}
    for item in data.get("synonyms", []):
        words = [search_key(w) for w in item.get("synonyms", []) if search_key(w)]
        if item.get("root"):
            root = search_key(item["root"])
            if root:
                for word in words:
                    one_way[word] = root
        elif words:
            groups.append(words)
    return groups, one_way


SYNONYM_GROUPS, ONE_WAY_SYNONYMS = _load_synonyms()


def _levenshtein(a: str, b: str, limit: int = 3) -> int:
    if a == b:
        return 0
    if abs(len(a) - len(b)) > limit:
        return limit + 1
    previous = list(range(len(b) + 1))
    for i, ca in enumerate(a, start=1):
        current = [i]
        row_min = i
        for j, cb in enumerate(b, start=1):
            value = min(
                previous[j] + 1,
                current[j - 1] + 1,
                previous[j - 1] + (ca != cb),
            )
            current.append(value)
            row_min = min(row_min, value)
        if row_min > limit:
            return limit + 1
        previous = current
    return previous[-1]


def _typo_limit(token: str) -> int:
    if len(token) >= 7:
        return 2
    if len(token) >= 4:
        return 1
    return 0


def expand_query(query: str) -> list[str]:
    """Return the original query plus curated equivalent phrasings."""
    key = search_key(query)
    if not key:
        return []
    variants = {key}
    for group in SYNONYM_GROUPS:
        if any(term == key or term in key or key in term for term in group):
            variants.update(group)
    for source, root in ONE_WAY_SYNONYMS.items():
        if source == key or source in key:
            variants.add(root)
    return sorted(variants, key=lambda value: (value != key, len(value)))


def _tokens(text: str) -> list[str]:
    return [token for token in search_key(text).split() if token]


def _phrase_score(query: str, candidate: str) -> tuple[int, str | None]:
    """Score a single query variant against one canonical string or alias."""
    q = search_key(query)
    c = search_key(candidate)
    if not q or not c:
        return 0, None
    if q == c:
        return 100, candidate
    if c.startswith(q):
        return 86, candidate
    if q in c:
        return 74, candidate
    q_tokens, c_tokens = _tokens(q), _tokens(c)
    if not q_tokens or not c_tokens:
        return 0, None
    if all(token in c_tokens for token in q_tokens):
        return 68, candidate
    if " ".join(q_tokens) in c:
        return 66, candidate

    matched = 0
    penalties = 0
    for qt in q_tokens:
        best = 0
        for ct in c_tokens:
            limit = _typo_limit(qt)
            if limit == 0:
                continue
            distance = _levenshtein(qt, ct, limit)
            if distance <= limit:
                best = max(best, 44 - distance * 12)
        if best:
            matched += 1
            penalties += best
        elif qt[:4] in " ".join(c_tokens):
            matched += 1
            penalties += 18
    if matched == len(q_tokens) and penalties:
        return max(24, penalties // len(q_tokens)), candidate
    if matched and matched >= max(1, len(q_tokens) - 1):
        return max(18, penalties // len(q_tokens)), candidate
    return 0, None


def _split_csv(value: str | None) -> list[str]:
    if not value:
        return []
    return [item.strip().upper() for item in value.split(",") if item.strip()]


def _load_documents(conn: Any) -> list[dict[str, Any]]:
    rows = conn.execute(
        "SELECT id, slug, canonical_name, summary, updated_at FROM techniques "
        "WHERE status = 'CANONICAL' AND deleted_at IS NULL"
    ).fetchall()
    docs: list[dict[str, Any]] = []
    belt_categories = derive_belt_categories(conn)
    for row in rows:
        tid = row["id"]
        aliases = [
            r["alias"] for r in conn.execute(
                "SELECT alias FROM technique_aliases WHERE technique_id = ? ORDER BY is_primary DESC", (tid,)
            )
        ]
        styles = [r["code"] for r in conn.execute(
            "SELECT s.code FROM technique_styles ts JOIN styles s ON s.id = ts.style_id "
            "WHERE ts.technique_id = ? ORDER BY ts.is_primary DESC", (tid,)
        )]
        rule_rows = conn.execute(
            "SELECT r.code, rs.legality, b.code AS min_belt FROM technique_rule_sets rs "
            "JOIN rule_sets r ON r.id = rs.rule_set_id LEFT JOIN belts b ON b.id = rs.min_belt_id "
            "WHERE rs.technique_id = ?", (tid,)
        ).fetchall()
        rule_codes = [r["code"] for r in rule_rows]
        mechanics = [r["code"] for r in conn.execute(
            "SELECT m.code FROM technique_mechanics tm JOIN mechanics m ON m.id = tm.mechanic_id "
            "WHERE tm.technique_id = ?", (tid,)
        )]
        endpoint_rows = conn.execute(
            "SELECT DISTINCT p.slug, p.canonical_name, tr.type FROM transitions tr "
            "JOIN positions p ON p.id = tr.from_position_id WHERE tr.technique_id = ?", (tid,)
        ).fetchall()
        if "IBJJF_GI" in rule_codes and "IBJJF_NOGI" in rule_codes:
            gi_or_nogi = "BOTH"
        elif "IBJJF_GI" in rule_codes:
            gi_or_nogi = "GI"
        elif "IBJJF_NOGI" in rule_codes:
            gi_or_nogi = "NOGI"
        else:
            gi_or_nogi = "BOTH"
        video_count = conn.execute(
            "SELECT COUNT(*) FROM video_references WHERE technique_id = ?", (tid,)
        ).fetchone()[0]
        docs.append({
            "id": tid,
            "slug": row["slug"],
            "name": row["canonical_name"],
            "summary": row["summary"] or "",
            "aliases": aliases,
            "styles": styles or ["BJJ"],
            "rule_sets": rule_codes,
            "gi_or_nogi": gi_or_nogi,
            "mechanics": mechanics,
            "min_belt": belt_categories.get(tid, "WHITE"),
            "belt_category": belt_categories.get(tid, "WHITE"),
            "from_positions": [r["slug"].replace("-", "_").upper() for r in endpoint_rows],
            "from_slugs": [r["slug"] for r in endpoint_rows],
            "video_count": video_count,
            "updated_at": row["updated_at"],
        })
    return docs


def _matches_filters(doc: dict[str, Any], filters: dict[str, list[str]]) -> bool:
    if filters["styles"] and not set(filters["styles"]).intersection(doc["styles"]):
        return False
    if filters["rule_sets"] and not set(filters["rule_sets"]).intersection(doc["rule_sets"]):
        return False
    if filters["gi_or_nogi"] and doc["gi_or_nogi"] not in filters["gi_or_nogi"]:
        return False
    if filters["mechanics"] and not set(filters["mechanics"]).intersection(doc["mechanics"]):
        return False
    if filters["belt"] and doc["min_belt"] not in filters["belt"]:
        return False
    if filters["from"]:
        wanted = {v.lower().replace("_", "-") for v in filters["from"]}
        if not wanted.intersection(set(doc["from_slugs"]) | {v.lower() for v in doc["from_positions"]}):
            return False
    return True


def search_documents(conn: Any, params: dict[str, Any]) -> dict[str, Any]:
    started = time.perf_counter()
    query = params.get("q", "") or ""
    variants = expand_query(query)
    filters = {
        "styles": _split_csv(params.get("styles")),
        "rule_sets": _split_csv(params.get("rule_sets")),
        "gi_or_nogi": _split_csv(params.get("gi_or_nogi")),
        "mechanics": _split_csv(params.get("mechanics")),
        "belt": _split_csv(params.get("belt")),
        "from": _split_csv(params.get("from")),
    }
    docs = _load_documents(conn)
    scored: list[tuple[int, dict[str, Any], str | None]] = []
    # An empty query is a browse request: every technique that passes the
    # filters is returned, alphabetically, instead of nothing at all.
    browsing = not variants
    for doc in docs:
        if not _matches_filters(doc, filters):
            continue
        if browsing:
            scored.append((0, doc, None))
            continue
        best = 0
        matched_alias: str | None = None
        for variant in variants:
            for field, weight in (("name", 1.0), ("aliases", 0.92), ("summary", 0.45)):
                values = doc[field] if isinstance(doc[field], list) else [doc[field]]
                for value in values:
                    score, match = _phrase_score(variant, value)
                    adjusted = int(score * weight)
                    if adjusted > best:
                        best = adjusted
                        matched_alias = match if field == "aliases" and match != doc["name"] else None
        if best > 0:
            scored.append((best, doc, matched_alias))

    scored.sort(key=lambda item: (-item[0], item[1]["name"]))
    page = max(1, int(params.get("page", 1) or 1))
    # Public callers are capped so no client can pull the whole index in one
    # response. Internal callers that need every match — /v1/techniques filters
    # the catalogue from this result set — may lift the cap explicitly.
    # Without the override the cap silently truncated the match list: a query
    # like "body lock" reported 100 matches on /v1/techniques but 115 on
    # /v1/search, because only the first page of hits survived the filter.
    cap = max(100, int(params.get("per_page_cap") or 100))
    per_page = min(cap, max(1, int(params.get("per_page", 20) or 20)))
    start = (page - 1) * per_page
    chunk = scored[start:start + per_page]
    results = [
        {
            "id": doc["id"],
            "name": doc["name"],
            "slug": doc["slug"],
            "summary": doc["summary"],
            "matched_alias": matched,
            "styles": doc["styles"],
            "mechanics": doc["mechanics"],
            "gi_or_nogi": doc["gi_or_nogi"],
            "min_belt": doc["min_belt"],
            "belt_category": doc["belt_category"],
            "video_count": doc["video_count"],
            "score": score,
        }
        for score, doc, matched in chunk
    ]

    facets: dict[str, dict[str, int]] = {}
    for field in ("styles", "gi_or_nogi", "mechanics", "from_positions", "min_belt"):
        counter: Counter[str] = Counter()
        for _, doc, _ in scored:
            value = doc[field]
            for item in (value if isinstance(value, list) else [value]):
                if item:
                    counter[str(item)] += 1
        facets[field] = dict(counter.most_common(12))

    return {
        "results": results,
        "facets": facets,
        "total": len(scored),
        "page": page,
        "per_page": per_page,
        "has_more": start + per_page < len(scored),
        "took_ms": round((time.perf_counter() - started) * 1000, 1),
        "degraded": True,
        "mode": "sqlite-fts-compatibility",
        "query_variants": variants if query else [],
    }


def suggest_documents(conn: Any, query: str, limit: int = 8) -> list[dict[str, Any]]:
    result = search_documents(conn, {"q": query, "page": 1, "per_page": limit})
    return [
        {
            "id": item["id"],
            "name": item["name"],
            "slug": item["slug"],
            "matched_alias": item["matched_alias"],
        }
        for item in result["results"][:limit]
    ]
