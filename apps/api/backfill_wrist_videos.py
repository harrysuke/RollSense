"""Metadata-only YouTube backfill for the newly added wrist-lock techniques."""

from __future__ import annotations

import json
import time
from datetime import datetime, timezone
from pathlib import Path

import youtube_backfill as yb
from database import connect, utcnow

ROOT = Path(__file__).resolve().parents[2]
AUDIT_PATH = ROOT / "data" / "wrist_lock_youtube.json"


def main() -> None:
    conn = connect()
    rows = conn.execute(
        "SELECT id, slug, canonical_name FROM techniques "
        "WHERE slug LIKE '%-wrist-lock' OR slug = 'wrist-lock' OR slug = 'wrist-lock-escape' "
        "ORDER BY canonical_name"
    ).fetchall()
    audit = {
        "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "mode": "metadata-only",
        "download": False,
        "searches": [],
    }

    for index, row in enumerate(rows, start=1):
        name = row["canonical_name"]
        print(f"[{index}/{len(rows)}] {name}", flush=True)
        candidates, error = yb.search(name)
        entry = {"query": name, "slug": row["slug"], "candidates": candidates, "error": error, "inserted": []}
        if not error and candidates:
            tokens = yb.significant_tokens(name)
            ranked = sorted(
                enumerate(candidates),
                key=lambda pair: (
                    -sum(1 for token in tokens if token in pair[1]["title"].lower()),
                    pair[0],
                ),
            )
            chosen = [item for _, item in ranked[:2]]
            for position, item in enumerate(chosen):
                conn.execute(
                    "INSERT OR REPLACE INTO video_references("
                    "id, technique_id, provider, external_id, title, channel_name, "
                    "start_seconds, duration_seconds, language, thumbnail_url, "
                    "is_primary, verified_at, source_id) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)",
                    (
                        f"vid-yt-{row['slug']}-{item['id']}", row["id"], "YOUTUBE", item["id"],
                        item["title"][:240], item["channel"][:160], 0, item["duration"], "en",
                        f"https://i.ytimg.com/vi/{item['id']}/hqdefault.jpg",
                        1 if position == 0 else 0, utcnow(), "src-youtube",
                    ),
                )
                entry["inserted"].append(item["id"])
            print(f"  inserted {len(entry['inserted'])}", flush=True)
        else:
            print(f"  error={error} candidates={len(candidates)}", flush=True)
        audit["searches"].append(entry)
        if index < len(rows):
            time.sleep(3)

    conn.commit()
    audit["summary"] = {
        "techniques": len(rows),
        "inserted_references": sum(len(e["inserted"]) for e in audit["searches"]),
        "failed_searches": sum(1 for e in audit["searches"] if e["error"]),
    }
    AUDIT_PATH.write_text(json.dumps(audit, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Done: {audit['summary']}", flush=True)
    conn.close()


if __name__ == "__main__":
    main()
