"""Lightweight, metadata-only YouTube backfill for RollSense video references.

Uses yt-dlp's ytsearch prefix with --flat-playlist and --dump-json. No media is
downloaded. Results are saved to JSON and written to video_references.
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

from database import connect, utcnow

ROOT = Path(__file__).resolve().parents[2]
AUDIT_PATH = ROOT / "data" / "youtube_backfill.json"
YT = [sys.executable, "-m", "yt_dlp"]
RESULTS_PER_QUERY = 3
MAX_INSERT = 2
DELAY_SECONDS = 3
REQUEST_TIMEOUT = 45

STOPWORDS = {
    "the", "and", "from", "with", "into", "over", "under", "back", "guard",
    "side", "mount", "half", "open", "closed", "bottom", "front", "rear",
}


def significant_tokens(text: str) -> list[str]:
    return [
        token for token in re.findall(r"[a-z0-9]+", text.lower())
        if len(token) >= 4 and token not in STOPWORDS
    ]


def search(query: str) -> tuple[list[dict], str | None]:
    cmd = YT + [
        "--flat-playlist",
        "--dump-json",
        "--quiet",
        "--no-warnings",
        "--socket-timeout",
        "10",
        "--retries",
        "1",
        f"ytsearch{RESULTS_PER_QUERY}:{query}",
    ]
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=REQUEST_TIMEOUT)
    except subprocess.TimeoutExpired:
        return [], "timeout"
    if result.returncode != 0:
        message = (result.stderr or "").strip().splitlines()
        return [], message[-1][:240] if message else f"exit {result.returncode}"

    candidates: list[dict] = []
    for line in result.stdout.splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            item = json.loads(line)
        except json.JSONDecodeError:
            continue
        video_id = item.get("id")
        if not video_id or not re.fullmatch(r"[A-Za-z0-9_-]{11}", video_id):
            continue
        candidates.append({
            "id": video_id,
            "title": item.get("title") or "",
            "channel": item.get("channel") or item.get("uploader") or "",
            "duration": item.get("duration"),
            "url": f"https://www.youtube.com/watch?v={video_id}",
        })
    return candidates, None


def main() -> None:
    conn = connect()
    techniques = conn.execute(
        "SELECT id, slug, canonical_name FROM techniques "
        "WHERE status = 'CANONICAL' AND deleted_at IS NULL ORDER BY canonical_name"
    ).fetchall()
    audit: dict = {
        "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "mode": "metadata-only",
        "download": False,
        "results_per_query": RESULTS_PER_QUERY,
        "max_inserted_per_technique": MAX_INSERT,
        "delay_seconds": DELAY_SECONDS,
        "searches": [],
    }

    inserted_total = 0
    failed = 0
    for index, row in enumerate(techniques, start=1):
        name = row["canonical_name"]
        print(f"[{index:02d}/{len(techniques)}] {name}", flush=True)
        candidates, error = search(name)
        entry = {"query": name, "candidates": candidates, "error": error, "inserted": []}

        if error:
            failed += 1
            print(f"  error: {error}", flush=True)
        else:
            tokens = significant_tokens(name)
            ranked = sorted(
                enumerate(candidates),
                key=lambda pair: (
                    -sum(1 for token in tokens if token in pair[1]["title"].lower()),
                    pair[0],
                ),
            )
            chosen = [item for _, item in ranked[:MAX_INSERT]]
            if tokens and chosen and not any(
                any(token in item["title"].lower() for token in tokens) for item in chosen
            ):
                chosen = candidates[:1]

            for item in chosen:
                video_id = item["id"]
                conn.execute(
                    "INSERT OR REPLACE INTO video_references("
                    "id, technique_id, provider, external_id, title, channel_name, "
                    "start_seconds, duration_seconds, language, thumbnail_url, "
                    "is_primary, verified_at, source_id) "
                    "VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)",
                    (
                        f"vid-yt-{row['slug']}-{video_id}",
                        row["id"],
                        "YOUTUBE",
                        video_id,
                        item["title"][:240],
                        item["channel"][:160],
                        0,
                        item["duration"],
                        "en",
                        f"https://i.ytimg.com/vi/{video_id}/hqdefault.jpg",
                        1 if item is chosen[0] else 0,
                        utcnow(),
                        "src-youtube",
                    ),
                )
                entry["inserted"].append(video_id)
                inserted_total += 1

            # Remove seed placeholder IDs only when a real reference replaced them.
            if entry["inserted"]:
                conn.execute(
                    "DELETE FROM video_references "
                    "WHERE technique_id = ? AND id LIKE 'vid-%' AND id NOT LIKE 'vid-yt-%'",
                    (row["id"],),
                )
            print(f"  inserted {len(entry['inserted'])} real reference(s)", flush=True)

        audit["searches"].append(entry)
        if index < len(techniques):
            time.sleep(DELAY_SECONDS)

    conn.commit()
    audit["summary"] = {
        "techniques": len(techniques),
        "inserted_references": inserted_total,
        "failed_searches": failed,
    }
    AUDIT_PATH.write_text(json.dumps(audit, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Done: {inserted_total} references, {failed} failed searches. Audit: {AUDIT_PATH}", flush=True)


if __name__ == "__main__":
    main()
