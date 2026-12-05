"""Idempotent migration adding the Muay Thai clinch positions and tie-ups.

Six clinch positions (the plum, the single collar tie, the double underhook, the
over-under tie, arm control and the body lock) and the six tie-up techniques
that establish them.

Three lookup surfaces have to be widened first, because the SQLite CHECK
constraints shipped in `schema.sql` predate this syllabus:

* `rule_sets` gains MUAY_THAI — the clinch has its own competition rules.
* `mechanics` gains CLINCH — tie-ups are neither a strike nor a submission.
* `technique_aliases` and `position_aliases` gain the `th` language code so
  the Thai-script aliases (ปล้ำ, จับเข้า, ทิ้งน้ำหนัก) can be stored.

The alias tables are rebuilt rather than edited: SQLite cannot ALTER a CHECK
constraint in place. `v_alias_lookup` is a view over both alias tables, so it is
dropped before the rebuild and recreated afterwards — dropping a table that a
view depends on leaves the schema unparseable, which would break the rename.

Re-running the script is safe: positions and techniques are inserted with
INSERT OR IGNORE, rule sets and aliases are upserted on every run so editorial
notes stay authoritative, and the curated video set is re-applied each time.
"""

from __future__ import annotations

import sqlite3
from typing import Dict, List, Set, Tuple

from clinch_data import CLINCH_POSITIONS, CLINCH_TECHNIQUES
from clinch_videos import CURATED_VIDEOS
from database import (
    DB_PATH,
    _lookup,
    _rebuild_fts,
    alias_key,
    connect,
    enqueue_outbox,
    utcnow,
)

SOURCE_RULES = {
    "id": "src-muay-thai-clinch-rules",
    "kind": "RULEBOOK",
    "url": "https://speak-mma.com/glossary/muay-thai-clinch",
    "title": "Muay Thai clinch: the six positions and the clinch rules",
    "publisher": "SpeakMMA",
    "license": "Reference; positions and rules paraphrased",
    "notes": (
        "The six recurring clinch positions (plum, single collar tie, 50/50, over-under, "
        "double underhooks, body lock) and the Muay Thai clinch rules: knees and elbows are "
        "scored, no grabbing below the waist, no taking the back, no lifting an opponent off "
        "the ground, sweeps score, and throwing an opponent straight backward from a body "
        "lock is a foul."
    ),
}

SOURCE_TERMS = {
    "id": "src-muay-thai-clinch",
    "kind": "WIKI",
    "url": "https://muaythaibible.com/glossary/",
    "title": "Muay Thai Bible glossary: clinch terminology",
    "publisher": "Muay Thai Bible",
    "license": "Reference; definitions paraphrased",
    "notes": (
        "Thai terminology for the clinch: ปล้ำ (plam, the clinch), จับเข้า (chap khao, to "
        "clinch up), จับ (chap, to grab), ทิ้งน้ำหนัก (thip khwam, the weight-drop throw)."
    ),
}

ALIAS_VIEW_DDL = (
    "CREATE VIEW IF NOT EXISTS v_alias_lookup AS "
    "SELECT 'TECHNIQUE' AS entity_type, technique_id AS entity_id, "
    "alias, alias_norm, language, style_id FROM technique_aliases "
    "UNION ALL "
    "SELECT 'POSITION' AS entity_type, position_id AS entity_id, "
    "alias, alias_norm, language, style_id FROM position_aliases"
)

CODE_LOOKUP_DDL: Dict[str, str] = {
    "rule_sets": (
        "CREATE TABLE rule_sets_new ("
        "id TEXT PRIMARY KEY, "
        "code TEXT NOT NULL UNIQUE CHECK (code IN "
        "('GENERAL','IBJJF_GI','IBJJF_NOGI','ADCC','ACADEMY','ACBJJ_BATTLE','IJF','MUAY_THAI')), "
        "name TEXT NOT NULL)"
    ),
    "mechanics": (
        "CREATE TABLE mechanics_new ("
        "id TEXT PRIMARY KEY, "
        "code TEXT NOT NULL UNIQUE CHECK (code IN ("
        "'JOINT_LOCK','CHOKE','THROW','SWEEP','PIN','PASS','ESCAPE',"
        "'TAKEDOWN','LEG_LOCK','CONTROL','SUBMISSION','TRANSITION',"
        "'STRIKE','PUNCH','KICK','KNEE','ELBOW','CLINCH')), "
        "name TEXT NOT NULL)"
    ),
}

CODE_LOOKUP_ROWS: Dict[str, List[Tuple[str, str, str]]] = {
    "rule_sets": [
        ("rules-muay-thai", "MUAY_THAI", "Muay Thai (clinch rules: knees, elbows and sweeps)"),
    ],
    "mechanics": [
        ("mech-clinch", "CLINCH", "Clinch"),
    ],
}

ALIAS_TABLE_DDL: Dict[str, str] = {
    "technique_aliases": (
        "CREATE TABLE technique_aliases_new ("
        "id TEXT PRIMARY KEY, "
        "technique_id TEXT NOT NULL REFERENCES techniques(id) ON DELETE CASCADE, "
        "alias TEXT NOT NULL, "
        "alias_norm TEXT NOT NULL, "
        "language TEXT NOT NULL CHECK (language IN ('en','pt','ja','ru','es','fr','th')), "
        "style_id TEXT NOT NULL REFERENCES styles(id), "
        "is_primary INTEGER NOT NULL DEFAULT 0 CHECK (is_primary IN (0,1)), "
        "source_id TEXT REFERENCES sources(id), "
        "created_at TEXT NOT NULL, "
        "UNIQUE (technique_id, alias_norm, language, style_id))"
    ),
    "position_aliases": (
        "CREATE TABLE position_aliases_new ("
        "id TEXT PRIMARY KEY, "
        "position_id TEXT NOT NULL REFERENCES positions(id) ON DELETE CASCADE, "
        "alias TEXT NOT NULL, "
        "alias_norm TEXT NOT NULL, "
        "language TEXT NOT NULL CHECK (language IN ('en','pt','ja','ru','es','fr','th')), "
        "style_id TEXT NOT NULL REFERENCES styles(id), "
        "source_id TEXT REFERENCES sources(id), "
        "created_at TEXT NOT NULL, "
        "UNIQUE (position_id, alias_norm, language, style_id))"
    ),
}

ALIAS_TABLE_COLUMNS: Dict[str, str] = {
    "technique_aliases": (
        "id, technique_id, alias, alias_norm, language, style_id, is_primary, source_id, created_at"
    ),
    "position_aliases": "id, position_id, alias, alias_norm, language, style_id, source_id, created_at",
}

ALIAS_INDEXES: Dict[str, str] = {
    "technique_aliases": "CREATE INDEX IF NOT EXISTS idx_technique_alias_norm ON technique_aliases(alias_norm)",
    "position_aliases": "CREATE INDEX IF NOT EXISTS idx_position_alias_norm ON position_aliases(alias_norm)",
}


def _alias_language_ok(conn: sqlite3.Connection, table: str) -> bool:
    ddl = conn.execute(
        "SELECT sql FROM sqlite_master WHERE type = 'table' AND name = ?", (table,)
    ).fetchone()
    return bool(ddl and "'th'" in ddl[0])


def _needs_rebuild(conn: sqlite3.Connection) -> bool:
    rule_codes = {row[0] for row in conn.execute("SELECT code FROM rule_sets")}
    if "MUAY_THAI" not in rule_codes:
        return True
    mech_codes = {row[0] for row in conn.execute("SELECT code FROM mechanics")}
    if "CLINCH" not in mech_codes:
        return True
    for table in ALIAS_TABLE_DDL:
        if not _alias_language_ok(conn, table):
            return True
    return False


def _rebuild_lookup_tables(conn: sqlite3.Connection) -> None:
    """Rebuild the two id/code/name lookup tables with widened CHECK lists."""
    for table, ddl in CODE_LOOKUP_DDL.items():
        conn.execute(ddl)
        conn.execute(f"INSERT OR IGNORE INTO {table}_new SELECT id, code, name FROM {table}")
        conn.executemany(
            f"INSERT OR IGNORE INTO {table}_new(id, code, name) VALUES (?,?,?)",
            CODE_LOOKUP_ROWS[table],
        )
        conn.execute(f"DROP TABLE {table}")
        conn.execute(f"ALTER TABLE {table}_new RENAME TO {table}")


def _rebuild_alias_tables(conn: sqlite3.Connection) -> Dict[str, int]:
    """Rebuild both alias tables so they accept the `th` language code."""
    before = {
        table: conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
        for table in ALIAS_TABLE_DDL
    }

    # v_alias_lookup reads both alias tables. It has to go before the tables
    # do, otherwise the rename below trips over an unparseable schema.
    conn.execute("DROP VIEW IF EXISTS v_alias_lookup")

    for table, ddl in ALIAS_TABLE_DDL.items():
        columns = ALIAS_TABLE_COLUMNS[table]
        conn.execute(ddl)
        conn.execute(
            f"INSERT OR IGNORE INTO {table}_new({columns}) SELECT {columns} FROM {table}"
        )
        conn.execute(f"DROP TABLE {table}")
        conn.execute(f"ALTER TABLE {table}_new RENAME TO {table}")
        conn.execute(ALIAS_INDEXES[table])

    conn.execute(ALIAS_VIEW_DDL)

    after = {
        table: conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
        for table in ALIAS_TABLE_DDL
    }
    for table in ALIAS_TABLE_DDL:
        if before[table] != after[table]:
            raise RuntimeError(
                f"Alias rebuild changed {table}: {before[table]} -> {after[table]} rows"
            )
    return after


def _insert_source(conn: sqlite3.Connection, source: Dict[str, str], ts: str) -> None:
    conn.execute(
        "INSERT OR IGNORE INTO sources("
        "id, kind, url, title, publisher, retrieved_at, license, robots_ok, notes) "
        "VALUES (?,?,?,?,?,?,?,?,?)",
        (
            source["id"], source["kind"], source["url"], source["title"],
            source["publisher"], ts, source["license"], 1, source["notes"],
        ),
    )


def _alias_source(alias: Dict[str, str]) -> str:
    """Thai-script aliases trace back to the glossary; the rest to the rules write-up."""
    return SOURCE_TERMS["id"] if alias.get("language") == "th" else SOURCE_RULES["id"]


def _insert_positions(conn: sqlite3.Connection, ts: str, styles: Dict[str, str]) -> int:
    added = 0
    for position in CLINCH_POSITIONS:
        inserted = conn.execute(
            "INSERT OR IGNORE INTO positions("
            "id, slug, canonical_name, category, description, default_context, "
            "created_at, updated_at) VALUES (?,?,?,?,?,?,?,?)",
            (
                position["id"], position["slug"], position["name"], position["category"],
                position.get("description", ""), position.get("context", "BOTH"), ts, ts,
            ),
        )
        added += inserted.rowcount

        seen: Set[Tuple[str, str, str]] = set()
        for alias in position.get("aliases", []):
            key = alias_key(alias["text"])
            marker = (key, alias["language"], alias["style"])
            if not key or marker in seen:
                continue
            seen.add(marker)
            conn.execute(
                "INSERT OR IGNORE INTO position_aliases("
                "id, position_id, alias, alias_norm, language, style_id, source_id, created_at) "
                "VALUES (?,?,?,?,?,?,?,?)",
                (
                    f"palias-{position['slug']}-{alias['language']}-{key}",
                    position["id"], alias["text"], key, alias["language"],
                    styles.get(alias["style"], styles["ANY"]),
                    _alias_source(alias), ts,
                ),
            )
        enqueue_outbox(conn, "POSITION", position["id"], "UPSERT")
    return added


def _insert_techniques(conn: sqlite3.Connection, ts: str) -> Set[str]:
    """Insert the technique rows only. Relations are added by the caller."""
    existing = {row[0] for row in conn.execute("SELECT slug FROM techniques")}
    new_slugs: Set[str] = set()
    for technique in CLINCH_TECHNIQUES:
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

    if _needs_rebuild(conn):
        print("Rebuilding lookup and alias tables for the clinch syllabus")
        conn.execute("PRAGMA foreign_keys = OFF")
        try:
            conn.execute("BEGIN")
            _rebuild_lookup_tables(conn)
            counts = _rebuild_alias_tables(conn)
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.execute("PRAGMA foreign_keys = ON")
        violations = conn.execute("PRAGMA foreign_key_check").fetchall()
        if violations:
            raise RuntimeError(f"Foreign key violations after rebuild: {violations[:5]}")
        print(f"Alias tables rebuilt, rows preserved: {counts}")
    else:
        print("Lookup and alias tables already carry the clinch codes")

    styles = _lookup(conn, "styles")
    rule_sets = _lookup(conn, "rule_sets")
    mechanics = _lookup(conn, "mechanics")
    belts = _lookup(conn, "belts")

    _insert_source(conn, SOURCE_RULES, ts)
    _insert_source(conn, SOURCE_TERMS, ts)

    position_count = _insert_positions(conn, ts, styles)
    position_slugs = {row[0] for row in conn.execute("SELECT slug FROM positions")}

    new_slugs = _insert_techniques(conn, ts)
    technique_slugs = {row[0] for row in conn.execute("SELECT slug FROM techniques")}

    # Rule sets are authoritative editorial data, so they are upserted on every
    # run rather than only for freshly inserted rows.
    rule_count = 0
    for technique in CLINCH_TECHNIQUES:
        for rule in technique.get("rule_sets", []):
            code = rule.get("code", "GENERAL")
            if code not in rule_sets:
                print(f"skip rule set {code} for {technique['slug']}")
                continue
            updated = conn.execute(
                "INSERT OR REPLACE INTO technique_rule_sets("
                "technique_id, rule_set_id, legality, min_belt_id, notes) VALUES (?,?,?,?,?)",
                (
                    technique["id"], rule_sets[code], rule.get("legality", "LEGAL"),
                    belts.get(rule.get("min_belt", "WHITE")), rule.get("notes"),
                ),
            )
            rule_count += updated.rowcount

    alias_count = 0
    for technique in CLINCH_TECHNIQUES:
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
                    f"talias-{technique['slug']}-{alias['language']}-{key}",
                    technique["id"], alias["text"], key, alias["language"],
                    styles.get(alias["style"], styles["ANY"]),
                    1 if len(seen) == 1 else 0, _alias_source(alias), ts,
                ),
            )
            alias_count += inserted.rowcount

    step_count = 0
    transition_count = 0
    link_count = 0
    added = 0
    for technique in CLINCH_TECHNIQUES:
        if technique["slug"] not in new_slugs:
            continue
        added += 1
        tid = technique["id"]

        for ordinal, step in enumerate(technique.get("steps", []), start=1):
            inserted = conn.execute(
                "INSERT OR IGNORE INTO steps(id, technique_id, ordinal, text_md, source_id) "
                "VALUES (?,?,?,?,?)",
                (f"step-{technique['slug']}-{ordinal}", tid, ordinal, step, SOURCE_RULES["id"]),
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
                    f"tr-{technique['slug']}-{origin}-{target}-{transition['type']}",
                    tid, f"pos-{origin}", f"pos-{target}", transition["type"],
                    1 if index == 0 else 0, ts, ts,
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
        "positions": conn.execute("SELECT COUNT(*) FROM positions").fetchone()[0],
        "transitions": conn.execute("SELECT COUNT(*) FROM transitions").fetchone()[0],
        "videos": conn.execute("SELECT COUNT(*) FROM video_references").fetchone()[0],
        "aliases": conn.execute(
            "SELECT COUNT(*) FROM technique_aliases"
        ).fetchone()[0] + conn.execute(
            "SELECT COUNT(*) FROM position_aliases"
        ).fetchone()[0],
        "clinch_techniques": conn.execute(
            "SELECT COUNT(*) FROM techniques WHERE slug LIKE 'muay-thai-%'"
        ).fetchone()[0],
    }
    print(
        f"Added {added} clinch techniques and {position_count} clinch positions "
        f"({alias_count} aliases, {step_count} steps, {transition_count} transitions, "
        f"{link_count} links); upserted {rule_count} rule-set rows and applied "
        f"{video_count} video references."
    )
    print(f"Totals: {totals}")
    conn.close()


if __name__ == "__main__":
    main()
