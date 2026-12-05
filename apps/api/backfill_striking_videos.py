"""Metadata-only YouTube backfill for the ACBJJ Battle striking syllabus.

No video files are downloaded. yt-dlp is used only for search metadata; the
audit keeps every candidate so the final references can be curated manually.
"""

from __future__ import annotations

import json
import time
from datetime import datetime, timezone
from pathlib import Path

import youtube_backfill as yb
from database import connect, utcnow

ROOT = Path(__file__).resolve().parents[2]
AUDIT_PATH = ROOT / "data" / "striking_youtube.json"

QUERIES: dict[str, str] = {
    "gyaku-zuki": "Kyokushin gyaku zuki reverse punch technique",
    "oi-zuki": "Kyokushin oi zuki lunge punch technique",
    "kizami-zuki": "Karate kizami zuki technique",
    "mae-geri": "Kyokushin mae geri front kick technique",
    "mawashi-geri": "Kyokushin mawashi geri roundhouse kick technique",
    "yoko-geri": "Kyokushin yoko geri side kick technique",
    "ushiro-geri": "Kyokushin ushiro geri back kick technique",
    "hiza-geri": "Kyokushin hiza geri knee strike technique",
    "muay-thai-jab": "Muay Thai jab technique tutorial",
    "muay-thai-cross": "Muay Thai cross straight right technique tutorial",
    "muay-thai-hook": "Muay Thai hook punch technique tutorial",
    "muay-thai-uppercut": "Muay Thai uppercut technique tutorial",
    "teep": "Muay Thai teep push kick technique tutorial",
    "muay-thai-round-kick": "Muay Thai round kick technique tutorial",
    "muay-thai-low-kick": "Muay Thai low kick leg kick technique tutorial",
    "muay-thai-knee": "Muay Thai knee strike clinch technique tutorial",
    "muay-thai-elbow": "Muay Thai elbow strike technique tutorial",
}


def _score(candidate: dict, tokens: list[str]) -> int:
    title = candidate["title"].lower()
    channel = candidate["channel"].lower()
    score = sum(1 for token in tokens if token in title)
    score += sum(1 for token in tokens if token in channel) // 2
    if "tutorial" in title or "technique" in title or "how to" in title:
        score += 1
    if "compilation" in title or "highlights" in title or "fight" in title:
        score -= 2
    return score


def main() -> None:
    yb.RESULTS_PER_QUERY = 5
    conn = connect()
    slugs = list(QUERIES)
    placeholders = ",".join("?" for _ in slugs)
    rows = conn.execute(
        f"SELECT id, slug, canonical_name FROM techniques WHERE slug IN ({placeholders}) "
        "ORDER BY canonical_name", slugs
    ).fetchall()
    by_slug = {row["slug"]: row for row in rows}

    audit: dict = {
        "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "mode": "metadata-only",
        "download": False,
        "results_per_query": yb.RESULTS_PER_QUERY,
        "max_inserted_per_technique": 2,
        "delay_seconds": yb.DELAY_SECONDS,
        "searches": [],
    }

    for index, (slug, query) in enumerate(QUERIES.items(), start=1):
        row = by_slug[slug]
        print(f"[{index}/{len(QUERIES)}] {row['canonical_name']}", flush=True)
        candidates, error = yb.search(query)
        tokens = yb.significant_tokens(query)
        ranked = sorted(candidates, key=lambda item: (-_score(item, tokens), candidates.index(item)))
        chosen = ranked[:2]
        entry = {
            "slug": slug,
            "query": query,
            "candidates": candidates,
            "ranked_ids": [item["id"] for item in ranked],
            "error": error,
            "inserted": [],
        }
        if not error and chosen:
            for position, item in enumerate(chosen):
                conn.execute(
                    "INSERT OR REPLACE INTO video_references("
                    "id, technique_id, provider, external_id, title, channel_name, "
                    "start_seconds, duration_seconds, language, thumbnail_url, "
                    "is_primary, verified_at, source_id) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)",
                    (
                        f"vid-yt-{slug}-{item['id']}", row["id"], "YOUTUBE", item["id"],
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
        if index < len(QUERIES):
            time.sleep(yb.DELAY_SECONDS)

    conn.commit()
    audit["summary"] = {
        "techniques": len(QUERIES),
        "inserted_references": sum(len(entry["inserted"]) for entry in audit["searches"]),
        "failed_searches": sum(1 for entry in audit["searches"] if entry["error"]),
    }
    AUDIT_PATH.write_text(json.dumps(audit, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Done: {audit['summary']}", flush=True)
    conn.close()


if __name__ == "__main__":
    main()
