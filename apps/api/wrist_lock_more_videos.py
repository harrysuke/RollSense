"""Curated metadata-only YouTube references for the five wrist-lock mechanisms.

Filled in by `backfill_wrist_lock_more_videos.py` and reviewed by hand. The
initial Z-Lock search returned only generic wrist-lock seminars, so that entry
uses explicitly verified clips covering the standing two-on-one entry. Only
metadata is stored: no video or audio bytes are ever downloaded.
"""

from __future__ import annotations

from typing import Any, Dict, List

CURATED_VIDEOS: Dict[str, List[Dict[str, Any]]] = {
    "wrist-lock-gooseneck": [
        {
            "external_id": "MT2wdq5Gehw",
            "title": 'The "Gooseneck Wristlock From The Triangle Choke Position',
            "channel": "Bam Bam Martial Arts Houston",
            "duration_seconds": 219,
            "is_primary": True,
        },
        {
            "external_id": "YPE9zMJgM84",
            "title": "Arm Triangle Deep Dive, Part 5: Inverted Gooseneck Wrist Lock",
            "channel": "Cheat Code Jiu Jitsu",
            "duration_seconds": 350,
            "is_primary": False,
        },
    ],
    "wrist-lock-kote-gaeshi": [
        {
            "external_id": "rOUlF8R67Dg",
            "title": "KOTEGAESHI Japanese Jujutsu",
            "channel": "Shintaro Higashi",
            "duration_seconds": 67,
            "is_primary": True,
        },
        {
            "external_id": "Taq2iuajWYQ",
            "title": "Do Wrist Locks REALLY Work?! | Kote Gaeshi (Aikijutsu) for Self-Defense & Sport",
            "channel": "TRITAC Martial Arts",
            "duration_seconds": 673,
            "is_primary": False,
        },
    ],
    "wrist-lock-kote-mawashi": [
        {
            "external_id": "4sdqbAdr6D0",
            "title": "The Nikyo Wristlock will make your No-Gi BJJ better. Get easy Underhooks",
            "channel": "EffortlessJiuJitsu",
            "duration_seconds": 309,
            "is_primary": True,
        },
        {
            "external_id": "IatAwEswxJw",
            "title": "Powerful Wrist Lock of Japanese Jujutsu (Morote Kote Gime / Nikyo) - Part 2",
            "channel": "Jukido Academy",
            "duration_seconds": 124,
            "is_primary": False,
        },
    ],
    "wrist-lock-kote-hineri": [
        {
            "external_id": "tPXT9B2LQXY",
            "title": "Aikido McLean: Technique, Kote-Hineri in Omote and Ura. Many ways to perform Sankyo",
            "channel": "Aikido McLean",
            "duration_seconds": 185,
            "is_primary": True,
        },
        {
            "external_id": "fBC5ZznBQto",
            "title": "Vertical Wrist Lock (Tate Kote Hineri) - Body Dynamics Detail | JUKIDO JUJITSU",
            "channel": "Jukido Academy",
            "duration_seconds": 197,
            "is_primary": False,
        },
    ],
    "wrist-lock-z-lock": [
        {
            "external_id": "gooara7ckck",
            "title": "Devastating Wrist Lock by Pete the Greek",
            "channel": "Bernardo Faria BJJ Fanatics",
            "duration_seconds": 226,
            "is_primary": True,
        },
        {
            "external_id": "co4dUQT0GJ4",
            "title": "Russian Tie to Hurricane Throw To Wristlock in the GI",
            "channel": "Donny Blue",
            "duration_seconds": 46,
            "is_primary": False,
        },
    ],
}
