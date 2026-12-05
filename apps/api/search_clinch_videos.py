"""Metadata-only YouTube candidate search for the Muay Thai clinch tie-ups.

No media bytes are downloaded. yt-dlp is used purely as a search metadata
provider and the candidates are written to `data/clinch_youtube.json` for
manual curation before anything reaches `video_references`.
"""

from __future__ import annotations

import json
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List

import youtube_backfill as yb

ROOT = Path(__file__).resolve().parents[2]
AUDIT_PATH = ROOT / "data" / "clinch_youtube.json"

RESULTS_PER_QUERY = 8
DELAY_SECONDS = 3.0

# Several phrasings per technique: the Thai names are rarely used on YouTube in
# isolation, and the English tie-up names are used inconsistently.
QUERIES: Dict[str, List[str]] = {
    "muay-thai-double-collar-tie": [
        "muay thai double collar tie plum clinch",
        "muay thai plum clinch position tutorial",
    ],
    "muay-thai-single-collar-tie": [
        "muay thai single collar tie clinch",
        "muay thai one collar clinch tutorial",
    ],
    "muay-thai-double-underhook": [
        "muay thai double underhook clinch",
        "thai boxing clinch underhook tutorial",
    ],
    "muay-thai-over-under-tie": [
        "muay thai over under clinch nam khaeng",
        "muay thai over-under tie clinch tutorial",
    ],
    "muay-thai-arm-control": [
        "muay thai arm control bicep clinch",
        "muay thai clinch arm control elbow control tutorial",
    ],
    "muay-thai-side-clinch": [
        "muay thai side clinch body lock",
        "muay thai body lock clinch side control tutorial",
    ],
}


def main() -> None:
    yb.RESULTS_PER_QUERY = RESULTS_PER_QUERY
    audit: Dict = {
        "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "mode": "metadata-only",
        "download": False,
        "results_per_query": RESULTS_PER_QUERY,
        "delay_seconds": DELAY_SECONDS,
        "searches": [],
    }

    slugs = list(QUERIES)
    for index, slug in enumerate(slugs, start=1):
        print(f"[{index}/{len(slugs)}] {slug}", flush=True)
        entry = {"slug": slug, "queries": [], "candidates": []}
        seen: set[str] = set()
        for query in QUERIES[slug]:
            candidates, error = yb.search(query)
            print(f"  {query!r} -> {len(candidates)} candidates err={error}", flush=True)
            entry["queries"].append({"query": query, "error": error, "count": len(candidates)})
            for item in candidates:
                if item["id"] in seen:
                    continue
                seen.add(item["id"])
                entry["candidates"].append(item)
            time.sleep(DELAY_SECONDS)
        audit["searches"].append(entry)

    audit["summary"] = {
        "techniques": len(slugs),
        "unique_candidates": sum(len(e["candidates"]) for e in audit["searches"]),
    }
    AUDIT_PATH.write_text(json.dumps(audit, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Done: {audit['summary']}", flush=True)
    print(f"Audit: {AUDIT_PATH}", flush=True)


if __name__ == "__main__":
    main()
