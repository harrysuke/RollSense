"""Verify YouTube metadata for the shortlisted Muay Thai clinch videos.

yt-search results are non-deterministic between calls, so every candidate that
will be referenced is fetched by explicit ID with --dump-json and its real
metadata is recorded here. Only verified entries are promoted into
`clinch_videos.py`.
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path
from typing import Dict, List

ROOT = Path(__file__).resolve().parents[2]
OUT_PATH = ROOT / "data" / "clinch_youtube_verified.json"

YT = [sys.executable, "-m", "yt_dlp"]
REQUEST_TIMEOUT = 60

# slug -> ordered list of shortlisted video IDs
SHORTLIST: Dict[str, List[str]] = {
    "muay-thai-double-collar-tie": ["hWuOTCM5xA8", "AUGMOVZ54f0", "3W5P0zZeRoI", "79d8zUo-pcY"],
    "muay-thai-single-collar-tie": ["TrU9NVUGzFo", "M2wvqeREPfw", "AUGMOVZ54f0"],
    "muay-thai-double-underhook": ["SFf4k7UN9uw", "My_Km1DyCxU", "O3Zr-dpXG18", "xHDmNJ6xatk"],
    "muay-thai-over-under-tie": ["zypTf9b_m08", "W_zYES2K510", "My_Km1DyCxU"],
    "muay-thai-arm-control": ["Qm8wIdoYYMY", "J5QLf9yN5t8", "2BNcTPqeVAY", "kr7cgDrc69E"],
    "muay-thai-side-clinch": ["EVVdF8YPy1Y", "P4lp4teWN4w", "ZHr3cYKv-c8", "tEzPdk9Pa0o"],
}


def fetch(video_id: str) -> Dict:
    cmd = YT + [
        "--dump-json",
        "--quiet",
        "--no-warnings",
        "--skip-download",
        "--socket-timeout",
        "15",
        "--retries",
        "2",
        f"https://www.youtube.com/watch?v={video_id}",
    ]
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=REQUEST_TIMEOUT)
    except subprocess.TimeoutExpired:
        return {"id": video_id, "error": "timeout"}
    if result.returncode != 0:
        message = (result.stderr or "").strip().splitlines()
        return {"id": video_id, "error": message[-1][:200] if message else f"exit {result.returncode}"}
    try:
        item = json.loads(result.stdout.strip().splitlines()[0])
    except (json.JSONDecodeError, IndexError):
        return {"id": video_id, "error": "unparsable"}
    return {
        "id": item.get("id", video_id),
        "title": item.get("title", ""),
        "channel": item.get("channel") or item.get("uploader") or "",
        "duration": item.get("duration"),
        "upload_date": item.get("upload_date"),
        "webpage_url": item.get("webpage_url", f"https://www.youtube.com/watch?v={video_id}"),
        "description_head": (item.get("description") or "")[:400],
        "error": None,
    }


def main() -> None:
    verified: Dict[str, List[Dict]] = {}
    for slug, ids in SHORTLIST.items():
        verified[slug] = []
        for video_id in ids:
            info = fetch(video_id)
            verified[slug].append(info)
            if info.get("error"):
                print(f"  FAIL {slug} {video_id}: {info['error']}", flush=True)
            else:
                dur = info.get("duration") or 0
                print(
                    f"  ok   {slug} {video_id} [{dur // 60}m{dur % 60:02d}] "
                    f"{info['channel'][:30]} | {info['title'][:70]}",
                    flush=True,
                )
    OUT_PATH.write_text(json.dumps(verified, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Written: {OUT_PATH}", flush=True)


if __name__ == "__main__":
    main()
