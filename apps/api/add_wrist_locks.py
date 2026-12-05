"""Apply wrist-lock additions to an existing RollSense database.

Idempotent: skips techniques that are already present. Rebuilds the FTS
projection and queues a search outbox entry for each new technique.
"""

from __future__ import annotations

from database import _lookup, _rebuild_fts, alias_key, connect, enqueue_outbox, utcnow
from wrist_lock_data import WRIST_LOCK_TECHNIQUES


def main() -> None:
    conn = connect()
    ts = utcnow()
    styles = _lookup(conn, "styles")
    rule_sets = _lookup(conn, "rule_sets")
    mechanics = _lookup(conn, "mechanics")
    belts = _lookup(conn, "belts")
    position_slugs = {row[0] for row in conn.execute("SELECT slug FROM positions")}
    technique_slugs = {row[0] for row in conn.execute("SELECT slug FROM techniques")}

    # Insert every technique first so links between new records have FK targets.
    new_slugs: set[str] = set()
    for technique in WRIST_LOCK_TECHNIQUES:
        if technique["slug"] in technique_slugs:
            continue
        new_slugs.add(technique["slug"])
        conn.execute(
            "INSERT OR IGNORE INTO techniques("
            "id, slug, canonical_name, summary, description_md, difficulty, risk_level, "
            "status, created_at, updated_at) VALUES (?,?,?,?,?,?,?,?,?,?)",
            (
                technique["id"], technique["slug"], technique["name"],
                technique.get("summary", ""), technique.get("description_md", ""),
                technique.get("difficulty", "BEGINNER"), technique.get("risk_level", "MEDIUM"),
                "CANONICAL", ts, ts,
            ),
        )
        technique_slugs.add(technique["slug"])

    added = 0
    for technique in WRIST_LOCK_TECHNIQUES:
        if technique["slug"] not in new_slugs:
            print(f"skip existing {technique['slug']}")
            continue
        tid = technique["id"]

        seen = set()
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
                    1 if len(seen) == 1 else 0, "src-wiki", ts,
                ),
            )

        for ordinal, step in enumerate(technique.get("steps", []), start=1):
            conn.execute(
                "INSERT OR IGNORE INTO steps(id, technique_id, ordinal, text_md, source_id) "
                "VALUES (?,?,?,?,?)",
                (f"step-{technique['slug']}-{ordinal}", tid, ordinal, step, "src-human"),
            )

        style_codes = technique.get("styles", ["BJJ"])
        for code in style_codes:
            if code in styles:
                conn.execute(
                    "INSERT OR IGNORE INTO technique_styles(technique_id, style_id, is_primary) "
                    "VALUES (?,?,?)",
                    (tid, styles[code], 1 if code == style_codes[0] else 0),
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
            if target not in technique_slugs and target not in {
                item["slug"] for item in WRIST_LOCK_TECHNIQUES
            }:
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

    _rebuild_fts(conn)
    conn.commit()
    print(f"Done: {added} techniques added. Total techniques: "
          f"{conn.execute('SELECT COUNT(*) FROM techniques').fetchone()[0]}")
    conn.close()


if __name__ == "__main__":
    main()
