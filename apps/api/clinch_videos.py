"""Curated, metadata-only YouTube references for the Muay Thai clinch syllabus.

Every external ID below was resolved with `yt-dlp --dump-json --skip-download`
and the title, channel and duration are the values that came back. No video
bytes are stored; only provider, external ID, title, channel and thumbnail URLs.

The set is deliberately coach-led rather than highlight-led: TAG Muay Thai,
Coach Vic / The Thai Boxing Institute, Evolve, Tiger Muay Thai and
TeachMeGrappling cover the grips in sequence, and the counter-video on the
double underhook documents the three escapes that the graph links to.
"""

from __future__ import annotations

from typing import Dict, List

CURATED_VIDEOS: Dict[str, List[dict]] = {
    "muay-thai-double-collar-tie": [
        {"external_id": "hWuOTCM5xA8", "title": "How to hold the Thai Clinch or Thai Plum", "channel": "Ron Scolesdang", "duration_seconds": 38, "language": "en", "is_primary": True},
        {"external_id": "79d8zUo-pcY", "title": "Muay Thai Plum Clinching - Swim Neutral position", "channel": "Progressive Fighting Academy", "duration_seconds": 97, "language": "en", "is_primary": False},
        {"external_id": "AUGMOVZ54f0", "title": "Muay Thai 101: Introduction to Clinch Wrestling | WEST LA MUAY THAI", "channel": "Coach Vic", "duration_seconds": 965, "language": "en", "is_primary": False},
        {"external_id": "3W5P0zZeRoI", "title": "MUAY THAI: 6 Basic Muay Thai Clinch Positions | Evolve University", "channel": "Evolve Mixed Martial Arts", "duration_seconds": 39, "language": "en", "is_primary": False},
    ],
    "muay-thai-single-collar-tie": [
        {"external_id": "TrU9NVUGzFo", "title": "Muay Thai Clinch Basics- Single Collar Tie  | WEST LOS ANGELES MUAY THAI", "channel": "Coach Vic", "duration_seconds": 178, "language": "en", "is_primary": True},
        {"external_id": "M2wvqeREPfw", "title": "Single Collar Tie   Two on One Finish", "channel": "GrapplingMechanics", "duration_seconds": 50, "language": "en", "is_primary": False},
    ],
    "muay-thai-double-underhook": [
        {"external_id": "SFf4k7UN9uw", "title": "Double Underhook Attacks with Sean Sherk and Chris Aboy", "channel": "TAG Muay Thai", "duration_seconds": 67, "language": "en", "is_primary": True},
        {"external_id": "My_Km1DyCxU", "title": "Clinch Options in Over Hook and Double Under Hook with Chris Aboy", "channel": "TAG Muay Thai", "duration_seconds": 49, "language": "en", "is_primary": False},
        {"external_id": "xHDmNJ6xatk", "title": "3 Strong Counters to the Double Under Clinch in Muay Thai", "channel": "Stuart Tomlinson", "duration_seconds": 278, "language": "en", "is_primary": False},
    ],
    "muay-thai-over-under-tie": [
        {"external_id": "zypTf9b_m08", "title": "Clinch Arm Weaving Technique: Over and Under with Chris Aboy", "channel": "TAG Muay Thai", "duration_seconds": 177, "language": "en", "is_primary": True},
        {"external_id": "O3Zr-dpXG18", "title": "MUAY THAI CLINCH: Basic Pummeling - Outside and Inside Pummeling", "channel": "TAG Muay Thai", "duration_seconds": 170, "language": "en", "is_primary": False},
        {"external_id": "W_zYES2K510", "title": "Body Lock from Over & Under Clinch Position with Sean Sherk and Chris Aboy", "channel": "TAG Muay Thai", "duration_seconds": 145, "language": "en", "is_primary": False},
    ],
    "muay-thai-arm-control": [
        {"external_id": "Qm8wIdoYYMY", "title": "Muay Thai Clinch - Double Bicep Control Pummeling Drill with Chris Aboy, Eddie Ramirez, Rehan Ilyas", "channel": "TAG Muay Thai", "duration_seconds": 156, "language": "en", "is_primary": True},
        {"external_id": "J5QLf9yN5t8", "title": "Learn how to Dominate Muay Thai Clinching with these Arm Control Techniques", "channel": "Muay Thai PROS", "duration_seconds": 220, "language": "en", "is_primary": False},
        {"external_id": "2BNcTPqeVAY", "title": "T.A.G. Muay Thai: Double Bicep Control (Law Enforcement) with Ajarn Bryan Dobler", "channel": "TAG Muay Thai", "duration_seconds": 163, "language": "en", "is_primary": False},
        {"external_id": "kr7cgDrc69E", "title": "Muay Thai Technique Breakdown - Using Inside Bicep Control to Land Free Kicks", "channel": "IronMonkey_muaythai", "duration_seconds": 110, "language": "en", "is_primary": False},
    ],
    "muay-thai-side-clinch": [
        {"external_id": "P4lp4teWN4w", "title": "Tiger Muay Thai Techniques: Throw opponent from body lock clinch", "channel": "Tiger Muay Thai and MMA Training Camp, Phuket, Thailand", "duration_seconds": 117, "language": "en", "is_primary": True},
        {"external_id": "tEzPdk9Pa0o", "title": "Muay Thai Minute- Side Postition Lock-Muay Thai Techniques", "channel": "My Muay Thai", "duration_seconds": 71, "language": "en", "is_primary": False},
        {"external_id": "EVVdF8YPy1Y", "title": "Basic CLINCH Bodylock Takedowns for EVERYONE!", "channel": "TeachMeGrappling Coach Brian", "duration_seconds": 279, "language": "en", "is_primary": False},
    ],
}
