"""Idempotent migration adding the five named wrist-lock mechanisms.

Mirrors `add_leg_locks.py`: technique rows are inserted first so later foreign
keys resolve, rule sets are upserted on every run so editorial legality notes
stay authoritative, and curated video references are reapplied each time.
"""

from __future__ import annotations

import sqlite3
from typing import Set, Tuple

from database import (
    _lookup,
    _rebuild_fts,
    alias_key,
    connect,
    enqueue_outbox,
    utcnow,
)
from wrist_lock_more_data import WRIST_LOCK_MECHANISMS
from wrist_lock_more_videos import CURATED_VIDEOS

SOURCE = {
    "id": "src-wrist-lock-mechanics",
    "kind": "COMMUNITY",
    "url": "https://en.wikipedia.org/wiki/Wristlock",
    "title": "Wrist-lock mechanics reference",
    "publisher": "Wikipedia",
    "license": "CC BY-SA, descriptions paraphrased",
    "notes": "Classical directions of wrist manipulation (flexion, supination, "
    "pronation, rotation, extension plus adduction) with Japanese terminology.",
}


def _insert_technique_rows(conn: sqlite3.Connection, ts: str) -> Set[str]:
    existing = {row[0] for row in conn.execute("SELECT slug FROM techniques")}
    new_slugs: Set[str] = set()
    for technique in WRIST_LOCK_MECHANISMS:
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
    conn = connect()
    ts = utcnow()
    styles = _lookup(conn, "styles")
    rule_sets = _lookup(conn, "rule_sets")
    mechanics = _lookup(conn, "mechanics")
    belts = _lookup(conn, "belts")
    position_slugs = {row[0] for row in conn.execute("SELECT slug FROM positions")}

    inserted_source = conn.execute(
        "INSERT OR IGNORE INTO sources("
        "id, kind, url, title, publisher, retrieved_at, license, robots_ok, notes) "
        "VALUES (?,?,?,?,?,?,?,?,?)",
        (
            SOURCE["id"], SOURCE["kind"], SOURCE["url"], SOURCE["title"],
            SOURCE["publisher"], ts, SOURCE["license"], 1, SOURCE["notes"],
        ),
    )
    if inserted_source.rowcount == 0:
        print(f"source already present: {SOURCE['id']}")

    new_slugs = _insert_technique_rows(conn, ts)
    technique_slugs = {row[0] for row in conn.execute("SELECT slug FROM techniques")}

    # Rule sets are authoritative editorial data, so they are upserted on every
    # run rather than only for freshly inserted rows.
    rule_count = 0
    for technique in WRIST_LOCK_MECHANISMS:
        tid = technique["id"]
        for rule in technique.get("rule_sets", []):
            code = rule.get("code", "GENERAL")
            if code not in rule_sets:
                print(f"skip rule set {code} for {technique['slug']}")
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

    added = 0
    alias_count = 0
    step_count = 0
    transition_count = 0
    link_count = 0

    # Aliases are upserted on every run too: they are the search surface, and a
    # change to alias_key() must be able to repair rows already in the database.
    # Row ids are derived from the alias key, not the running count, so appending
    # a new alias can never silently collide with an existing row.
    for technique in WRIST_LOCK_MECHANISMS:
        tid = technique["id"]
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
                    f"talias-{technique['slug']}-{alias['language']}-{key}", tid,
                    alias["text"], key, alias["language"],
                    styles.get(alias["style"], styles["ANY"]),
                    1 if len(seen) == 1 else 0, SOURCE["id"], ts,
                ),
            )
            alias_count += inserted.rowcount

    for technique in WRIST_LOCK_MECHANISMS:
        if technique["slug"] not in new_slugs:
            continue
        tid = technique["id"]

        for ordinal, step in enumerate(technique.get("steps", []), start=1):
            inserted = conn.execute(
                "INSERT OR IGNORE INTO steps(id, technique_id, ordinal, text_md, source_id) "
                "VALUES (?,?,?,?,?)",
                (f"step-{technique['slug']}-{ordinal}", tid, ordinal, step, SOURCE["id"]),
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
            origin = transition["from"]
            target = transition["to"]
            if origin not in position_slugs or target not in position_slugs:
                print(f"skip transition {technique['slug']} {origin}->{target}")
                continue
            inserted = conn.execute(
                "INSERT OR IGNORE INTO transitions("
                "id, technique_id, from_position_id, to_position_id, type, is_primary, "
                "created_at, updated_at) VALUES (?,?,?,?,?,?,?,?)",
                (
                    f"tr-{technique['slug']}-{index + 1}", tid, f"pos-{origin}",
                    f"pos-{target}", transition["type"], 1 if index == 0 else 0, ts, ts,
                ),
            )
            transition_count += inserted.rowcount

        for link in technique.get("links", []):
            target = link.get("to")
            if target not in technique_slugs or target == technique["slug"]:
                print(f"skip link {technique['slug']} -> {target}")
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

    video_count = 0
    for slug, videos in CURATED_VIDEOS.items():
        tid = f"tech-{slug}"
        if conn.execute("SELECT 1 FROM techniques WHERE id = ?", (tid,)).fetchone() is None:
            print(f"skip videos for unknown technique {slug}")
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
        "aliases": conn.execute("SELECT COUNT(*) FROM technique_aliases").fetchone()[0],
        "wrist_mechanics": conn.execute(
            "SELECT COUNT(*) FROM techniques WHERE slug LIKE 'wrist-lock-%'"
        ).fetchone()[0],
    }
    print(
        f"Added {added} wrist-lock mechanisms ({alias_count} aliases, {step_count} steps, "
        f"{transition_count} transitions, {link_count} links); "
        f"upserted {rule_count} rule-set rows and applied {video_count} video references."
    )
    print(f"Totals: {totals}")
    conn.close()


if __name__ == "__main__":
    main()
