"""Idempotent migration for Kyokushin/Muay Thai ACBJJ Battle techniques.

Existing SQLite files were created before the lookup tables allowed these
styles, rule sets and mechanics, so this script rebuilds those three small
lookup tables with widened CHECK constraints before inserting the syllabus.
"""

from __future__ import annotations

import sqlite3
from typing import Dict, Set

from database import DB_PATH, _lookup, _rebuild_fts, alias_key, connect, enqueue_outbox, utcnow
from striking_data import STRIKING_TECHNIQUES
from striking_videos import CURATED_VIDEOS

EXPECTED_CODES: Dict[str, Set[str]] = {
    "styles": {"KYOKUSHIN", "MUAY_THAI"},
    "rule_sets": {"ACBJJ_BATTLE"},
    "mechanics": {"STRIKE", "PUNCH", "KICK", "KNEE", "ELBOW"},
}

LOOKUP_DDL: Dict[str, str] = {
    "styles": (
        "CREATE TABLE styles_new ("
        "id TEXT PRIMARY KEY, "
        "code TEXT NOT NULL UNIQUE CHECK (code IN "
        "('ANY','BJJ','JUDO','SAMBO','CATCH','LUTA_LIVRE','KYOKUSHIN','MUAY_THAI')), "
        "name TEXT NOT NULL)"
    ),
    "rule_sets": (
        "CREATE TABLE rule_sets_new ("
        "id TEXT PRIMARY KEY, "
        "code TEXT NOT NULL UNIQUE CHECK (code IN "
        "('GENERAL','IBJJF_GI','IBJJF_NOGI','ADCC','ACADEMY','ACBJJ_BATTLE')), "
        "name TEXT NOT NULL)"
    ),
    "mechanics": (
        "CREATE TABLE mechanics_new ("
        "id TEXT PRIMARY KEY, "
        "code TEXT NOT NULL UNIQUE CHECK (code IN "
        "('JOINT_LOCK','CHOKE','THROW','SWEEP','PIN','PASS','ESCAPE',"
        "'TAKEDOWN','LEG_LOCK','CONTROL','SUBMISSION','TRANSITION',"
        "'STRIKE','PUNCH','KICK','KNEE','ELBOW')), "
        "name TEXT NOT NULL)"
    ),
}

LOOKUP_ROWS: Dict[str, list[tuple[str, str, str]]] = {
    "styles": [
        ("style-kyokushin", "KYOKUSHIN", "Kyokushin Karate"),
        ("style-muay-thai", "MUAY_THAI", "Muay Thai"),
    ],
    "rule_sets": [
        ("rules-acbjj-battle", "ACBJJ_BATTLE", "ACBJJ Battle Jiu-Jitsu (body strikes only)"),
    ],
    "mechanics": [
        ("mech-strike", "STRIKE", "Strike"),
        ("mech-punch", "PUNCH", "Punch"),
        ("mech-kick", "KICK", "Kick"),
        ("mech-knee", "KNEE", "Knee strike"),
        ("mech-elbow", "ELBOW", "Elbow strike"),
    ],
}


def _needs_lookup_rebuild() -> bool:
    conn = sqlite3.connect(str(DB_PATH))
    try:
        for table, expected in EXPECTED_CODES.items():
            present = {row[0] for row in conn.execute(f"SELECT code FROM {table}")}
            if not expected.issubset(present):
                return True
        return False
    finally:
        conn.close()


def _rebuild_lookups() -> None:
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = OFF")
    try:
        conn.execute("BEGIN")
        for table, ddl in LOOKUP_DDL.items():
            conn.execute(ddl)
            conn.execute(f"INSERT OR IGNORE INTO {table}_new SELECT id, code, name FROM {table}")
            conn.executemany(
                f"INSERT OR IGNORE INTO {table}_new(id, code, name) VALUES (?,?,?)",
                LOOKUP_ROWS[table],
            )
            conn.execute(f"DROP TABLE {table}")
            conn.execute(f"ALTER TABLE {table}_new RENAME TO {table}")
        conn.commit()
        conn.execute("PRAGMA foreign_keys = ON")
        violations = conn.execute("PRAGMA foreign_key_check").fetchall()
        if violations:
            raise RuntimeError(f"Foreign key violations after lookup rebuild: {violations[:5]}")
        for table, expected in EXPECTED_CODES.items():
            present = {row[0] for row in conn.execute(f"SELECT code FROM {table}")}
            if not expected.issubset(present):
                raise RuntimeError(f"Lookup rebuild did not add {expected - present} to {table}")
    finally:
        conn.close()


def main() -> None:
    if _needs_lookup_rebuild():
        print("Rebuilding lookup tables with striking codes")
        _rebuild_lookups()
    else:
        print("Lookup tables already contain striking codes")

    conn = connect()
    ts = utcnow()
    styles = _lookup(conn, "styles")
    rule_sets = _lookup(conn, "rule_sets")
    mechanics = _lookup(conn, "mechanics")
    belts = _lookup(conn, "belts")
    position_slugs = {row[0] for row in conn.execute("SELECT slug FROM positions")}
    technique_slugs = {row[0] for row in conn.execute("SELECT slug FROM techniques")}

    conn.execute(
        "INSERT OR IGNORE INTO sources("
        "id, kind, url, title, publisher, retrieved_at, license, robots_ok, notes) "
        "VALUES (?,?,?,?,?,?,?,?,?)",
        (
            "src-acbjj-battle", "RULEBOOK",
            "https://bjj.tv/fifteen-years-after-their-adcc-final-andre-galvao-and-rousimar-palhares-meet-again-in-rio-with-body-strikes-allowed-at-acbjj-23",
            "ACBJJ Battle Jiu-Jitsu reported rules", "Combate / BJJ TV", ts,
            "Reported rules summary, not an official rulebook", 1,
            "Punches, kicks, knees and elbows are legal standing and on the ground; no strikes above the collarbone.",
        ),
    )

    new_slugs: set[str] = set()
    for technique in STRIKING_TECHNIQUES:
        if technique["slug"] in technique_slugs:
            continue
        new_slugs.add(technique["slug"])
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
        technique_slugs.add(technique["slug"])

    added = 0
    for technique in STRIKING_TECHNIQUES:
        if technique["slug"] not in new_slugs:
            print(f"skip existing {technique['slug']}")
            continue
        tid = technique["id"]

        seen: set[tuple[str, str, str]] = set()
        for alias in technique.get("aliases", []):
            key = alias_key(alias["text"])
            marker = (key, alias["language"], alias["style"])
            if not key or marker in seen:
                continue
            seen.add(marker)
            conn.execute(
                "INSERT OR IGNORE INTO technique_aliases("
                "id, technique_id, alias, alias_norm, language, style_id, is_primary, "
                "source_id, created_at) VALUES (?,?,?,?,?,?,?,?,?)",
                (
                    f"talias-{technique['slug']}-{len(seen)}", tid, alias["text"], key,
                    alias["language"], styles.get(alias["style"], styles["ANY"]),
                    1 if len(seen) == 1 else 0, "src-acbjj-battle", ts,
                ),
            )

        for ordinal, step in enumerate(technique.get("steps", []), start=1):
            conn.execute(
                "INSERT OR IGNORE INTO steps(id, technique_id, ordinal, text_md, source_id) "
                "VALUES (?,?,?,?,?)",
                (f"step-{technique['slug']}-{ordinal}", tid, ordinal, step, "src-acbjj-battle"),
            )

        style_codes = technique.get("styles", ["ANY"])
        for index, code in enumerate(style_codes):
            if code in styles:
                conn.execute(
                    "INSERT OR IGNORE INTO technique_styles(technique_id, style_id, is_primary) "
                    "VALUES (?,?,?)",
                    (tid, styles[code], 1 if index == 0 else 0),
                )

        for rule in technique.get("rule_sets", []):
            code = rule.get("code", "GENERAL")
            if code not in rule_sets:
                continue
            conn.execute(
                "INSERT OR IGNORE INTO technique_rule_sets("
                "technique_id, rule_set_id, legality, min_belt_id, notes) VALUES (?,?,?,?,?)",
                (
                    tid, rule_sets[code], rule.get("legality", "LEGAL"),
                    belts.get(rule.get("min_belt", "WHITE")), rule.get("notes"),
                ),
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
            conn.execute(
                "INSERT OR IGNORE INTO transitions("
                "id, technique_id, from_position_id, to_position_id, type, is_primary, "
                "created_at, updated_at) VALUES (?,?,?,?,?,?,?,?)",
                (
                    f"tr-{technique['slug']}-{index + 1}", tid, f"pos-{source}", f"pos-{target}",
                    transition["type"], 1 if index == 0 else 0, ts, ts,
                ),
            )

        for index, video in enumerate(technique.get("videos", [])):
            external_id = video["external_id"]
            conn.execute(
                "INSERT OR IGNORE INTO video_references("
                "id, technique_id, provider, external_id, title, channel_name, "
                "start_seconds, duration_seconds, language, thumbnail_url, "
                "is_primary, verified_at, source_id) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)",
                (
                    f"vid-yt-{technique['slug']}-{external_id}", tid, "YOUTUBE", external_id,
                    video.get("title", ""), video.get("channel", ""),
                    video.get("start_seconds", 0), video.get("duration_seconds"),
                    video.get("language", "en"),
                    f"https://i.ytimg.com/vi/{external_id}/hqdefault.jpg",
                    1 if video.get("is_primary") or index == 0 else 0, ts, "src-youtube",
                ),
            )

        for link in technique.get("links", []):
            target = link.get("to")
            if target not in technique_slugs:
                continue
            if target == technique["slug"]:
                continue
            conn.execute(
                "INSERT OR IGNORE INTO technique_links("
                "id, from_technique_id, to_technique_id, relation, weight) VALUES (?,?,?,?,?)",
                (
                    f"link-{technique['slug']}-{target}-{link['relation']}",
                    tid, f"tech-{target}", link["relation"], 1.0,
                ),
            )

        enqueue_outbox(conn, "TECHNIQUE", tid, "UPSERT")
        technique_slugs.add(technique["slug"])
        added += 1
        print(f"added {technique['slug']}")

    # Curated references are applied on every run so rerunning the migration
    # also corrects partial or earlier automated backfills.
    video_count = 0
    for slug, videos in CURATED_VIDEOS.items():
        tid = f"tech-{slug}"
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
                    1 if video.get("is_primary") else 0, ts, "src-youtube",
                ),
            )
            video_count += 1
    print(f"Applied {video_count} curated video references")

    # Keep the English Kyokushin display names and search aliases in sync even
    # when the technique rows already existed before this naming pass.
    name_count = 0
    alias_count = 0
    for technique in STRIKING_TECHNIQUES:
        if "KYOKUSHIN" not in technique["styles"]:
            continue
        tid = technique["id"]
        updated = conn.execute(
            "UPDATE techniques SET canonical_name = ?, updated_at = ? "
            "WHERE id = ? AND canonical_name <> ?",
            (technique["name"], ts, tid, technique["name"]),
        )
        if updated.rowcount:
            name_count += 1
            enqueue_outbox(conn, "TECHNIQUE", tid, "UPSERT")

        english_aliases = [
            alias for alias in technique.get("aliases", []) if alias["language"] == "en"
        ]
        for index, alias in enumerate(english_aliases, start=1):
            key = alias_key(alias["text"])
            if not key:
                continue
            inserted = conn.execute(
                "INSERT OR IGNORE INTO technique_aliases("
                "id, technique_id, alias, alias_norm, language, style_id, is_primary, "
                "source_id, created_at) VALUES (?,?,?,?,?,?,?,?,?)",
                (
                    f"talias-{technique['slug']}-en-{index}", tid, alias["text"], key,
                    "en", styles.get(alias["style"], styles["ANY"]), 0,
                    "src-acbjj-battle", ts,
                ),
            )
            if inserted.rowcount:
                alias_count += 1
    print(f"Synced {name_count} English Kyokushin names and added {alias_count} aliases")

    _rebuild_fts(conn)
    conn.commit()
    print(
        f"Done: {added} techniques added. Total techniques: "
        f"{conn.execute('SELECT COUNT(*) FROM techniques').fetchone()[0]}"
    )
    conn.close()


if __name__ == "__main__":
    main()
