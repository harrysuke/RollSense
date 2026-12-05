"""Curated metadata-only YouTube references for the leg-lock syllabus.

Filled in by `backfill_leg_lock_videos.py` and reviewed by hand: clips covering a
different technique (the Mir lock, an outside heel hook) were replaced. Only
metadata is stored: no video or audio bytes are ever downloaded.
"""

from __future__ import annotations

from typing import Any, Dict, List

CURATED_VIDEOS: Dict[str, List[Dict[str, Any]]] = {
    "aoki-lock": [
        {
            "external_id": "S2DMBU42Yl0",
            "title": "Get The Aoki Lock Finish Every Time",
            "channel": "Brian Glick",
            "duration_seconds": 273,
            "is_primary": True,
        },
        {
            "external_id": "7UZ2nx0cyHs",
            "title": "UFC BJJ Leglocks Explained: Aoki lock & Kneebar",
            "channel": "Jason Rau | No-Gi Jiu-Jitsu",
            "duration_seconds": 466,
            "is_primary": False,
        },
    ],
    "banana-split": [
        {
            "external_id": "MEvAjmuoQwg",
            "title": "Banana Split Submission Jiu Jitsu Technique",
            "channel": "Andy Tong",
            "duration_seconds": 50,
            "is_primary": True,
        },
        {
            "external_id": "_TPwJM8JCD4",
            "title": "The Banana Split Submission by Andre Galvao",
            "channel": "BJJ Fanatics",
            "duration_seconds": 472,
            "is_primary": False,
        },
    ],
    "cross-ankle-lock": [
        {
            "external_id": "lQeaSWUCfvw",
            "title": "Cross ankle locks 101",
            "channel": "David Stoilescu",
            "duration_seconds": 292,
            "is_primary": True,
        },
        {
            "external_id": "5ZAqUQpsus8",
            "title": "Straight Ankle Lock for White Belts (Powerful Details for More Finishes)",
            "channel": "Chewjitsu",
            "duration_seconds": 695,
            "is_primary": False,
        },
    ],
    "electric-chair": [
        {
            "external_id": "7ysQ7U7KrWo",
            "title": "Electric Chair Sweep • Half Guard",
            "channel": "Gorilla BJJ Academy",
            "duration_seconds": 140,
            "is_primary": True,
        },
        {
            "external_id": "5hgWmm9gUyY",
            "title": "The electric chair sweep",
            "channel": "JOEL BOUHEY",
            "duration_seconds": 52,
            "is_primary": False,
        },
    ],
    "estima-lock": [
        {
            "external_id": "nLDyhWFeS9U",
            "title": "Victor Estima, Estima Lock/Footlock from DLR/Open Guard",
            "channel": "JiuJitsuMag",
            "duration_seconds": 128,
            "is_primary": True,
        },
        {
            "external_id": "lPyQnojQfKQ",
            "title": "Estima Lock - Single Leg X - Toe Hold by Braulio Estima",
            "channel": "BJJ Fanatics",
            "duration_seconds": 217,
            "is_primary": False,
        },
    ],
    "inside-heel-hook": [
        {
            "external_id": "Twkyo0A09Q8",
            "title": "How to Properly Finish an Inside Heel Hook by Dan Manasoiu",
            "channel": "BJJ Fanatics",
            "duration_seconds": 219,
            "is_primary": True,
        },
        {
            "external_id": "w-W0ug7Edag",
            "title": "Inside Heel Hook: Setup and Safety (Lachlan Giles)",
            "channel": "Absolute MMA St Kilda",
            "duration_seconds": 401,
            "is_primary": False,
        },
    ],
    "outside-heel-hook": [
        {
            "external_id": "zQ-FNH5a01k",
            "title": "How to Perfect the Outside Heel Hook Finish by Jason Rau",
            "channel": "Bernardo Faria BJJ Fanatics",
            "duration_seconds": 452,
            "is_primary": True,
        },
        {
            "external_id": "2WGoiVMGvrQ",
            "title": "Outside Heel Hook Mechanics with Dr Lachlan Giles",
            "channel": "Absolute MMA St Kilda",
            "duration_seconds": 365,
            "is_primary": False,
        },
    ],
    "shotgun-ankle-lock": [
        {
            "external_id": "dKY-ZMLr4kc",
            "title": "How to do the “Shotgun” Ankle Lock in NOGI BJJ",
            "channel": "Mads H. BJJ",
            "duration_seconds": 918,
            "is_primary": True,
        },
        {
            "external_id": "EWwWb2Ibfsk",
            "title": "Shotgun Ankle Aoki Locks with Mateusz Szczecinski",
            "channel": "Learn Faster BJJ - Jiu Jitsu",
            "duration_seconds": 406,
            "is_primary": False,
        },
    ],
    "texas-cloverleaf": [
        {
            "external_id": "IjkIEOoUUlc",
            "title": "BJJ technique: Texas Cloverleaf Leglock!",
            "channel": "Revolution BJJ",
            "duration_seconds": 126,
            "is_primary": True,
        },
        {
            "external_id": "r4W6fA8VGVw",
            "title": "How to do the Texas Cloverleaf",
            "channel": "Santino Bros. Wrestling",
            "duration_seconds": 131,
            "is_primary": False,
        },
    ],
    "z-lock": [
        {
            "external_id": "tRJTWrJChtE",
            "title": "How to do the Perfect Z Lock in Jiu Jitsu by Junny Ocasio",
            "channel": "BJJ Fanatics",
            "duration_seconds": 252,
            "is_primary": True,
        },
        {
            "external_id": "0xlaA6T1A14",
            "title": "How to Enter Into Z Lock From Double Trouble by Pawel Jaworski",
            "channel": "BJJ Fanatics",
            "duration_seconds": 159,
            "is_primary": False,
        },
    ],
}
