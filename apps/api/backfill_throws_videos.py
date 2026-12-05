"""Metadata-only YouTube backfill for the Judo/Sambo/wrestling syllabus.

No video or audio bytes are downloaded: yt-dlp is used purely as a search
metadata provider (`ytsearchN` + `--flat-playlist` + `--dump-json`). Every
candidate is written to `data/throws_youtube.json` so the final two references
per technique can be reviewed and curated into `throws_videos.py`.
"""

from __future__ import annotations

import json
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List, Tuple

import youtube_backfill as yb
from database import connect, utcnow

ROOT = Path(__file__).resolve().parents[2]
AUDIT_PATH = ROOT / "data" / "throws_youtube.json"

RESULTS_PER_QUERY = 4
MAX_INSERT = 2
DELAY_SECONDS = 3.0

PREFIXES = ("judo-", "sambo-", "wrestling-")


def build_query(slug: str, name: str) -> str:
    """Turn a stored display name into a focused search query."""
    if slug.startswith("judo-"):
        japanese = name.split(" (")[0]
        english = name.split("(")[1].rstrip(")") if "(" in name else ""
        return f"Judo {japanese} {english} technique".replace("  ", " ").strip()
    if slug.startswith("sambo-"):
        core = name[len("Sambo "):] if name.startswith("Sambo ") else name
        if core.lower().endswith("throw"):
            return f"Sambo {core} technique"
        return f"Sambo {core} throw technique"
    core = name[len("Wrestling "):] if name.startswith("Wrestling ") else name
    if core.lower().endswith("takedown"):
        return f"Wrestling {core} technique"
    return f"Wrestling {core} takedown technique"


def score(candidate: Dict, tokens: List[str]) -> int:
    title = candidate["title"].lower()
    channel = candidate["channel"].lower()
    points = sum(1 for token in tokens if token in title)
    points += sum(1 for token in tokens if token in channel) // 2
    if any(word in title for word in ("tutorial", "technique", "how to", "breakdown")):
        points += 1
    if any(word in title for word in ("compilation", "highlights", "fight", "vs ", "podcast")):
        points -= 2
    if candidate.get("duration") and candidate["duration"] < 45:
        points -= 1
    return points


def load_targets(conn) -> List[Tuple[str, str, str]]:
    rows = conn.execute(
        "SELECT id, slug, canonical_name FROM techniques ORDER BY slug"
    ).fetchall()
    return [
        (row["id"], row["slug"], row["canonical_name"])
        for row in rows
        if row["slug"].startswith(PREFIXES)
    ]


def main() -> None:
    yb.RESULTS_PER_QUERY = RESULTS_PER_QUERY
    conn = connect()
    targets = load_targets(conn)

    audit: Dict = {
        "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "mode": "metadata-only",
        "download": False,
        "results_per_query": RESULTS_PER_QUERY,
        "max_inserted_per_technique": MAX_INSERT,
        "delay_seconds": DELAY_SECONDS,
        "searches": [],
    }

    total_inserted = 0
    failures = 0

    for index, (tid, slug, name) in enumerate(targets, start=1):
        query = build_query(slug, name)
        print(f"[{index}/{len(targets)}] {name} -> {query}", flush=True)
        candidates, error = yb.search(query)
        tokens = yb.significant_tokens(query)
        ranked = sorted(
            candidates, key=lambda item: (-score(item, tokens), candidates.index(item))
        )
        chosen = ranked[:MAX_INSERT]
        entry = {
            "slug": slug,
            "query": query,
            "candidates": candidates,
            "ranked_ids": [item["id"] for item in ranked],
            "error": error,
            "inserted": [],
        }
        if error:
            failures += 1
            print(f"  error={error}", flush=True)
        elif not chosen:
            failures += 1
            print("  no candidates", flush=True)
        else:
            for position, item in enumerate(chosen):
                conn.execute(
                    "INSERT OR REPLACE INTO video_references("
                    "id, technique_id, provider, external_id, title, channel_name, "
                    "start_seconds, duration_seconds, language, thumbnail_url, "
                    "is_primary, verified_at, source_id) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)",
                    (
                        f"vid-yt-{slug}-{item['id']}", tid, "YOUTUBE", item["id"],
                        item["title"][:240], item["channel"][:160], 0, item["duration"], "en",
                        f"https://i.ytimg.com/vi/{item['id']}/hqdefault.jpg",
                        1 if position == 0 else 0, utcnow(), "src-youtube",
                    ),
                )
                entry["inserted"].append(item["id"])
            conn.commit()
            total_inserted += len(entry["inserted"])
            print(f"  inserted {len(entry['inserted'])}", flush=True)

        audit["searches"].append(entry)
        if index % 10 == 0 or index == len(targets):
            audit["summary"] = {
                "techniques": len(audit["searches"]),
                "inserted_references": total_inserted,
                "failed_searches": failures,
            }
            AUDIT_PATH.write_text(
                json.dumps(audit, ensure_ascii=False, indent=2), encoding="utf-8"
            )
        if index < len(targets):
            time.sleep(DELAY_SECONDS)

    conn.commit()
    audit["summary"] = {
        "techniques": len(targets),
        "inserted_references": total_inserted,
        "failed_searches": failures,
    }
    AUDIT_PATH.write_text(json.dumps(audit, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Done: {audit['summary']}", flush=True)
    conn.close()


if __name__ == "__main__":
    main()
