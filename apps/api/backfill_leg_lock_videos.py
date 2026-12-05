"""Metadata-only YouTube backfill for the leg-lock syllabus.

No video or audio bytes are downloaded: yt-dlp is used purely as a search
metadata provider. Candidates are written to `data/leg_lock_youtube.json` so the
final two references per technique can be reviewed and curated.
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
AUDIT_PATH = ROOT / "data" / "leg_lock_youtube.json"

RESULTS_PER_QUERY = 5
MAX_INSERT = 2
DELAY_SECONDS = 3.0

QUERIES: Dict[str, str] = {
    "shotgun-ankle-lock": "shotgun ankle lock straight ankle lock BJJ technique",
    "aoki-lock": "aoki lock BJJ shoulder lock technique",
    "estima-lock": "Estima lock BJJ foot lock technique",
    "cross-ankle-lock": "cross ankle lock BJJ straight foot lock technique",
    "inside-heel-hook": "inside heel hook reverse heel hook BJJ technique",
    "outside-heel-hook": "outside heel hook BJJ technique tutorial",
    "z-lock": "Z lock leg lock BJJ technique",
    "texas-cloverleaf": "Texas cloverleaf wrestling submission technique",
    "banana-split": "banana split leg lock BJJ crotch ripper technique",
    "electric-chair": "electric chair half guard sweep BJJ technique",
}


def score(candidate: Dict, tokens: List[str]) -> int:
    title = candidate["title"].lower()
    channel = candidate["channel"].lower()
    points = sum(1 for token in tokens if token in title)
    points += sum(1 for token in tokens if token in channel) // 2
    if any(word in title for word in ("tutorial", "technique", "how to", "breakdown")):
        points += 1
    if any(word in title for word in ("compilation", "highlights", "fight", "vs ", "podcast", "reaction")):
        points -= 2
    # Very long uploads are usually seminars or full instructionals.
    if candidate.get("duration") and candidate["duration"] > 1500:
        points -= 2
    if candidate.get("duration") and candidate["duration"] < 40:
        points -= 1
    return points


def load_targets(conn) -> List[Tuple[str, str, str]]:
    rows = conn.execute("SELECT id, slug, canonical_name FROM techniques ORDER BY slug").fetchall()
    want = set(QUERIES)
    return [(r["id"], r["slug"], r["canonical_name"]) for r in rows if r["slug"] in want]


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
        query = QUERIES[slug]
        print(f"[{index}/{len(targets)}] {name} -> {query}", flush=True)
        candidates, error = yb.search(query)
        tokens = yb.significant_tokens(query)
        ranked = sorted(candidates, key=lambda item: (-score(item, tokens), candidates.index(item)))
        chosen = ranked[:MAX_INSERT]
        entry = {
            "slug": slug,
            "query": query,
            "candidates": candidates,
            "ranked_ids": [item["id"] for item in ranked],
            "error": error,
            "inserted": [],
        }
        if error or not chosen:
            failures += 1
            print(f"  error={error} candidates={len(candidates)}", flush=True)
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
