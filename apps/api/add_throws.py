"""Idempotent migration for the Judo, Sambo and wrestling throwing syllabus.

Existing SQLite files were created before the `styles` lookup allowed the
`WRESTLING` code, so this script rebuilds that lookup table with a widened
CHECK constraint before inserting the syllabus. Everything else is inserted
with INSERT OR IGNORE, and existing slugs (notably `osoto-gari`, which already
ships with the core seed) are skipped rather than overwritten.
"""

from __future__ import annotations

import sqlite3
from typing import Dict, List, Set, Tuple

from database import (
    DB_PATH,
    _lookup,
    _rebuild_fts,
    alias_key,
    connect,
    enqueue_outbox,
    utcnow,
)
from throws_data import THROWING_SYLLABUS
from throws_videos import CURATED_VIDEOS

STYLE_CODE = "WRESTLING"
RULE_SET_CODE = "IJF"

STYLES_DDL = (
    "CREATE TABLE styles_new ("
    "id TEXT PRIMARY KEY, "
    "code TEXT NOT NULL UNIQUE CHECK (code IN "
    "('ANY','BJJ','JUDO','SAMBO','CATCH','LUTA_LIVRE','KYOKUSHIN','MUAY_THAI','WRESTLING')), "
    "name TEXT NOT NULL)"
)

RULE_SETS_DDL = (
    "CREATE TABLE rule_sets_new ("
    "id TEXT PRIMARY KEY, "
    "code TEXT NOT NULL UNIQUE CHECK (code IN "
    "('GENERAL','IBJJF_GI','IBJJF_NOGI','ADCC','ACADEMY','ACBJJ_BATTLE','IJF')), "
    "name TEXT NOT NULL)"
)

STYLE_ROW = ("style-wrestling", STYLE_CODE, "Wrestling")
RULE_SET_ROW = ("rules-ijf", RULE_SET_CODE, "International Judo Federation")

SOURCES: List[Dict[str, str]] = [
    {
        "id": "src-kodokan",
        "kind": "WIKI",
        "url": "https://kodokanjudoinstitute.org/en/waza/list/",
        "title": "Kodokan Judo Institute: list of techniques",
        "publisher": "Kodokan Judo Institute",
        "license": "Reference list, descriptions paraphrased",
        "notes": "Names and classification follow the Kodokan 67-throw list.",
    },
    {
        "id": "src-sambo-syllabus",
        "kind": "WIKI",
        "url": "https://en.wikipedia.org/wiki/Sambo_(martial_art)",
        "title": "Sport Sambo throwing curriculum reference",
        "publisher": "Wikipedia",
        "license": "CC BY-SA, descriptions paraphrased",
        "notes": "Russian terms are transliterations and vary between schools.",
    },
    {
        "id": "src-wrestling-syllabus",
        "kind": "WIKI",
        "url": "https://en.wikipedia.org/wiki/Wrestling",
        "title": "Folkstyle and freestyle takedown reference",
        "publisher": "Wikipedia",
        "license": "CC BY-SA, descriptions paraphrased",
        "notes": "Takedown names vary between folkstyle, freestyle and collegiate programmes.",
    },
]


def _needs_lookup_rebuild(table: str, code: str) -> bool:
    conn = sqlite3.connect(str(DB_PATH))
    try:
        present = {row[0] for row in conn.execute(f"SELECT code FROM {table}")}
        return code not in present
    finally:
        conn.close()


def _rebuild_lookup(table: str, ddl: str, row: Tuple[str, str, str], code: str) -> None:
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = OFF")
    try:
        conn.execute("BEGIN")
        conn.execute(ddl)
        conn.execute(f"INSERT OR IGNORE INTO {table}_new SELECT id, code, name FROM {table}")
        conn.execute(f"INSERT OR IGNORE INTO {table}_new(id, code, name) VALUES (?,?,?)", row)
        conn.execute(f"DROP TABLE {table}")
        conn.execute(f"ALTER TABLE {table}_new RENAME TO {table}")
        conn.commit()
        conn.execute("PRAGMA foreign_keys = ON")
        violations = conn.execute("PRAGMA foreign_key_check").fetchall()
        if violations:
            raise RuntimeError(f"Foreign key violations after {table} rebuild: {violations[:5]}")
        present = {r[0] for r in conn.execute(f"SELECT code FROM {table}")}
        if code not in present:
            raise RuntimeError(f"{table} rebuild did not add the {code} code")
    finally:
        conn.close()


def _insert_technique_rows(conn: sqlite3.Connection, ts: str) -> Set[str]:
    """Insert every new technique row first so later foreign keys resolve."""
    existing = {row[0] for row in conn.execute("SELECT slug FROM techniques")}
    new_slugs: Set[str] = set()
    for technique in THROWING_SYLLABUS:
        if technique["slug"] in existing:
            continue
        conn.execute(
            "INSERT OR IGNORE INTO techniques("
            "id, slug, canonical_name, summary, description_md, difficulty, risk_level, "
            "status, created_at, updated_at) VALUES (?,?,?,?,?,?,?,?,?,?)",
            (
                technique["id"], technique["slug"], technique["name"],
                technique["summary"], technique["description_md"],
                technique["difficulty"], technique["risk_level"],
                "CANONICAL", ts, ts,
            ),
        )
        new_slugs.add(technique["slug"])
        existing.add(technique["slug"])
    return new_slugs


def main() -> None:
    if _needs_lookup_rebuild("styles", STYLE_CODE):
        print("Rebuilding styles lookup with the WRESTLING code")
        _rebuild_lookup("styles", STYLES_DDL, STYLE_ROW, STYLE_CODE)
    else:
        print("Styles lookup already contains WRESTLING")

    if _needs_lookup_rebuild("rule_sets", RULE_SET_CODE):
        print("Rebuilding rule_sets lookup with the IJF code")
        _rebuild_lookup("rule_sets", RULE_SETS_DDL, RULE_SET_ROW, RULE_SET_CODE)
    else:
        print("Rule set lookup already contains IJF")

    conn = connect()
    ts = utcnow()
    styles = _lookup(conn, "styles")
    rule_sets = _lookup(conn, "rule_sets")
    mechanics = _lookup(conn, "mechanics")
    belts = _lookup(conn, "belts")
    position_slugs = {row[0] for row in conn.execute("SELECT slug FROM positions")}

    for source in SOURCES:
        inserted = conn.execute(
            "INSERT OR IGNORE INTO sources("
            "id, kind, url, title, publisher, retrieved_at, license, robots_ok, notes) "
            "VALUES (?,?,?,?,?,?,?,?,?)",
            (
                source["id"], source["kind"], source["url"], source["title"],
                source["publisher"], ts, source["license"], 1, source["notes"],
            ),
        )
        if inserted.rowcount == 0:
            print(f"source already present: {source['id']}")

    source_for = {
        "JUDO": "src-kodokan",
        "SAMBO": "src-sambo-syllabus",
        "WRESTLING": "src-wrestling-syllabus",
    }

    new_slugs = _insert_technique_rows(conn, ts)
    technique_slugs = {row[0] for row in conn.execute("SELECT slug FROM techniques")}

    added = 0
    alias_count = 0
    step_count = 0
    transition_count = 0
    link_count = 0

    # Rule sets are upserted for every row on every run: legality notes (for
    # example the IJF restrictions) are editorial and must stay in sync even
    # when the technique rows already exist.
    rule_count = 0
    for technique in THROWING_SYLLABUS:
        tid = technique["id"]
        for rule in technique.get("rule_sets", []):
            code = rule.get("code", "GENERAL")
            if code not in rule_sets:
                continue
            updated = conn.execute(
                "INSERT OR REPLACE INTO technique_rule_sets("
                "technique_id, rule_set_id, legality, min_belt_id, notes) VALUES (?,?,?,?,?)",
                (
                    tid, rule_sets[code], rule.get("legality", "LEGAL"),
                    belts.get(rule.get("min_belt", "WHITE")), rule.get("notes"),
                ),
            )
            rule_count += updated.rowcount

    for technique in THROWING_SYLLABUS:
        if technique["slug"] not in new_slugs:
            continue
        tid = technique["id"]
        source_id = source_for.get(technique["styles"][0], "src-human")

        seen: Set[Tuple[str, str, str]] = set()
        for alias in technique.get("aliases", []):
            key = alias_key(alias["text"])
            marker = (key, alias["language"], alias["style"])
            if not key or marker in seen:
                continue
            seen.add(marker)
            inserted = conn.execute(
                "INSERT OR IGNORE INTO technique_aliases("
                "id, technique_id, alias, alias_norm, language, style_id, is_primary, "
                "source_id, created_at) VALUES (?,?,?,?,?,?,?,?,?)",
                (
                    f"talias-{technique['slug']}-{len(seen)}", tid, alias["text"], key,
                    alias["language"], styles.get(alias["style"], styles["ANY"]),
                    1 if len(seen) == 1 else 0, source_id, ts,
                ),
            )
            alias_count += inserted.rowcount

        for ordinal, step in enumerate(technique.get("steps", []), start=1):
            inserted = conn.execute(
                "INSERT OR IGNORE INTO steps(id, technique_id, ordinal, text_md, source_id) "
                "VALUES (?,?,?,?,?)",
                (f"step-{technique['slug']}-{ordinal}", tid, ordinal, step, source_id),
            )
            step_count += inserted.rowcount

        for index, code in enumerate(technique.get("styles", ["ANY"])):
            if code in styles:
                conn.execute(
                    "INSERT OR IGNORE INTO technique_styles(technique_id, style_id, is_primary) "
                    "VALUES (?,?,?)",
                    (tid, styles[code], 1 if index == 0 else 0),
                )

        for code in technique.get("mechanics", []):
            if code in mechanics:
                conn.execute(
                    "INSERT OR IGNORE INTO technique_mechanics(technique_id, mechanic_id) "
                    "VALUES (?,?)",
                    (tid, mechanics[code]),
                )

        for index, transition in enumerate(technique.get("transitions", [])):
            source = transition["from"]
            target = transition["to"]
            if source not in position_slugs or target not in position_slugs:
                continue
            inserted = conn.execute(
                "INSERT OR IGNORE INTO transitions("
                "id, technique_id, from_position_id, to_position_id, type, is_primary, "
                "created_at, updated_at) VALUES (?,?,?,?,?,?,?,?)",
                (
                    f"tr-{technique['slug']}-{index + 1}", tid, f"pos-{source}",
                    f"pos-{target}", transition["type"], 1 if index == 0 else 0, ts, ts,
                ),
            )
            transition_count += inserted.rowcount

        for link in technique.get("links", []):
            target = link.get("to")
            if target not in technique_slugs or target == technique["slug"]:
                continue
            inserted = conn.execute(
                "INSERT OR IGNORE INTO technique_links("
                "id, from_technique_id, to_technique_id, relation, weight) VALUES (?,?,?,?,?)",
                (
                    f"link-{technique['slug']}-{target}-{link['relation']}",
                    tid, f"tech-{target}", link["relation"], 1.0,
                ),
            )
            link_count += inserted.rowcount

        enqueue_outbox(conn, "TECHNIQUE", tid, "UPSERT")
        added += 1

    # Curated references are applied on every run so rerunning the migration
    # also corrects partial or earlier automated backfills.
    video_count = 0
    for slug, videos in CURATED_VIDEOS.items():
        tid = f"tech-{slug}"
        if conn.execute("SELECT 1 FROM techniques WHERE id = ?", (tid,)).fetchone() is None:
            continue
        conn.execute("DELETE FROM video_references WHERE technique_id = ?", (tid,))
        for index, video in enumerate(videos):
            external_id = video["external_id"]
            conn.execute(
                "INSERT OR REPLACE INTO video_references("
                "id, technique_id, provider, external_id, title, channel_name, "
                "start_seconds, duration_seconds, language, thumbnail_url, "
                "is_primary, verified_at, source_id) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)",
                (
                    f"vid-yt-{slug}-{external_id}", tid, "YOUTUBE", external_id,
                    video.get("title", ""), video.get("channel", ""), 0,
                    video.get("duration_seconds"), video.get("language", "en"),
                    f"https://i.ytimg.com/vi/{external_id}/hqdefault.jpg",
                    1 if video.get("is_primary") or index == 0 else 0, ts, "src-youtube",
                ),
            )
            video_count += 1

    _rebuild_fts(conn)
    conn.commit()

    totals = {
        "techniques": conn.execute("SELECT COUNT(*) FROM techniques").fetchone()[0],
        "transitions": conn.execute("SELECT COUNT(*) FROM transitions").fetchone()[0],
        "videos": conn.execute("SELECT COUNT(*) FROM video_references").fetchone()[0],
    }
    print(
        f"Added {added} throwing techniques "
        f"({alias_count} aliases, {step_count} steps, {transition_count} transitions, "
        f"{link_count} links) and applied {video_count} curated video references."
    )
    print(f"Totals: {totals}")
    conn.close()


if __name__ == "__main__":
    main()
