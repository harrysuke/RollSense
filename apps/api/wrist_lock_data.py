"""Canonical wrist-lock syllabus additions for RollSense.

Kept in a dedicated module so the main seed_data.py list stays readable.
The migration script `add_wrist_locks.py` applies these records to an existing
database, and `database.seed()` includes them on a fresh install.
"""

from __future__ import annotations

from typing import Any, Dict, List

_SUBMISSION_RULES: List[Dict[str, str]] = [
    {"code": "GENERAL", "legality": "LEGAL", "min_belt": "WHITE"},
    {"code": "IBJJF_GI", "legality": "RESTRICTED", "min_belt": "BROWN"},
    {"code": "IBJJF_NOGI", "legality": "RESTRICTED", "min_belt": "BROWN"},
    {"code": "ADCC", "legality": "LEGAL", "min_belt": "BLUE"},
    {"code": "ACADEMY", "legality": "LEGAL", "min_belt": "BLUE"},
]

_ESCAPE_RULES: List[Dict[str, str]] = [
    {"code": "GENERAL", "legality": "LEGAL", "min_belt": "WHITE"},
    {"code": "IBJJF_GI", "legality": "LEGAL", "min_belt": "WHITE"},
    {"code": "IBJJF_NOGI", "legality": "LEGAL", "min_belt": "WHITE"},
    {"code": "ADCC", "legality": "LEGAL", "min_belt": "WHITE"},
    {"code": "ACADEMY", "legality": "LEGAL", "min_belt": "WHITE"},
]

WRIST_LOCK_TECHNIQUES: List[Dict[str, Any]] = [
    {
        "id": "tech-wrist-lock",
        "slug": "wrist-lock",
        "name": "Wrist Lock",
        "summary": "A joint lock that twists or hyperextends the wrist by controlling the hand against the forearm.",
        "description_md": "The wrist lock isolates a small joint and uses the forearm as a lever. "
                          "Control the hand before applying pressure so the opponent cannot rotate away.\n\n"
                          "Apply these submissions slowly in training. Many rule sets restrict them for lower belts "
                          "because the joint is small and reacts quickly.",
        "difficulty": "INTERMEDIATE",
        "risk_level": "MEDIUM",
        "styles": ["BJJ", "CATCH", "ANY"],
        "rule_sets": _SUBMISSION_RULES,
        "mechanics": ["JOINT_LOCK", "SUBMISSION"],
        "steps": [
            "Isolate the opponent's hand with a tight grip.",
            "Pin the forearm to limit their ability to turn.",
            "Rotate the hand beyond its normal range.",
            "Keep your elbows close and your grip square.",
            "Finish slowly and release immediately on the tap.",
        ],
        "aliases": [
            {"text": "Wrist Lock", "language": "en", "style": "ANY"},
            {"text": "Chave de pulso", "language": "pt", "style": "BJJ"},
            {"text": "Wristbar", "language": "en", "style": "CATCH"},
        ],
        "transitions": [
            {"from": "closed-guard", "to": "joint-lock-finish", "type": "SUBMISSION"},
            {"from": "side-control", "to": "joint-lock-finish", "type": "SUBMISSION"},
        ],
        "videos": [
            {
                "external_id": "I0MN4sIiXME",
                "title": "Five Wristlocks that Really Work in BJJ",
                "channel": "Stephan Kesting",
                "start_seconds": 0,
                "duration_seconds": 290,
                "language": "en",
                "is_primary": True,
            },
            {
                "external_id": "naqkxfkccSA",
                "title": "This is the first wrist lock you should learn! #jiujitsu #jiujitsutips",
                "channel": "Matt Arroyo Jiu Jitsu",
                "start_seconds": 0,
                "duration_seconds": 90,
                "language": "en",
                "is_primary": False,
            },
        ],
        "links": [
            {"to": "reverse-wrist-lock", "relation": "VARIATION_OF"},
            {"to": "wrist-lock-escape", "relation": "COUNTERED_BY"},
        ],
    },
    {
        "id": "tech-reverse-wrist-lock",
        "slug": "reverse-wrist-lock",
        "name": "Reverse Wrist Lock",
        "summary": "A wrist lock applied by reversing the hand's angle and rotating against the natural direction of the joint.",
        "description_md": "The reverse wrist lock attacks the same joint from the opposite angle. "
                          "It often appears after a failed grip fight when the hand turns palm down.\n\n"
                          "Secure the forearm first. Without that control the opponent can roll with the pressure "
                          "and remove the submission.",
        "difficulty": "INTERMEDIATE",
        "risk_level": "MEDIUM",
        "styles": ["BJJ", "CATCH", "ANY"],
        "rule_sets": _SUBMISSION_RULES,
        "mechanics": ["JOINT_LOCK", "SUBMISSION"],
        "steps": [
            "Trap the opponent's wrist with your thumb side down.",
            "Turn their palm away from their body.",
            "Pin the elbow to the mat or your torso.",
            "Rotate the hand in the reverse direction.",
            "Stop as soon as the tap comes.",
        ],
        "aliases": [
            {"text": "Reverse Wrist Lock", "language": "en", "style": "ANY"},
            {"text": "Chave de pulso invertida", "language": "pt", "style": "BJJ"},
        ],
        "transitions": [
            {"from": "bottom-side-control", "to": "joint-lock-finish", "type": "SUBMISSION"},
            {"from": "half-guard", "to": "joint-lock-finish", "type": "SUBMISSION"},
        ],
        "videos": [
            {
                "external_id": "ni2SUeJFWdE",
                "title": "Reverse wrist lock",
                "channel": "Trevor Anders",
                "start_seconds": 0,
                "duration_seconds": 41,
                "language": "en",
                "is_primary": True,
            },
            {
                "external_id": "xL4OmwtUVOk",
                "title": "Small Circle Jujitsu Class - Wrist Lock to Reverse Wrist Lock",
                "channel": "Wayne Sniffen",
                "start_seconds": 0,
                "duration_seconds": 135,
                "language": "en",
                "is_primary": False,
            },
        ],
        "links": [
            {"to": "wrist-lock", "relation": "VARIATION_OF"},
            {"to": "wrist-lock-escape", "relation": "COUNTERED_BY"},
        ],
    },
    {
        "id": "tech-overhand-wrist-lock",
        "slug": "overhand-wrist-lock",
        "name": "Overhand Wrist Lock",
        "summary": "A wrist lock applied from over the opponent's hand, using the palm and forearm to lever the joint.",
        "description_md": "The overhand grip crosses above the opponent's hand and presses the wrist into a sharp angle. "
                          "It is common from top positions where the arm is pinned.\n\n"
                          "Keep the grip high on the hand and drive through the forearm rather than squeezing with the fingers.",
        "difficulty": "INTERMEDIATE",
        "risk_level": "MEDIUM",
        "styles": ["BJJ", "CATCH", "ANY"],
        "rule_sets": _SUBMISSION_RULES,
        "mechanics": ["JOINT_LOCK", "SUBMISSION"],
        "steps": [
            "Pin the opponent's arm with your body weight.",
            "Reach over their hand and secure the wrist.",
            "Keep their palm facing the mat.",
            "Lever the heel of your hand across the joint.",
            "Finish with a slow, controlled turn.",
        ],
        "aliases": [
            {"text": "Overhand Wrist Lock", "language": "en", "style": "ANY"},
            {"text": "Chave de pulso por cima", "language": "pt", "style": "BJJ"},
        ],
        "transitions": [
            {"from": "mount", "to": "joint-lock-finish", "type": "SUBMISSION"},
            {"from": "side-control", "to": "joint-lock-finish", "type": "SUBMISSION"},
        ],
        "videos": [
            {
                "external_id": "PULjcvEeudA",
                "title": "The Wrist Lock",
                "channel": "KageRyuJujitsu",
                "start_seconds": 0,
                "duration_seconds": 168,
                "language": "en",
                "is_primary": True,
            },
            {
                "external_id": "4oEOW4sPFeQ",
                "title": "over hand to standing arm lock",
                "channel": "BJJInAction",
                "start_seconds": 0,
                "duration_seconds": 23,
                "language": "en",
                "is_primary": False,
            },
        ],
        "links": [
            {"to": "wrist-lock", "relation": "VARIATION_OF"},
            {"to": "wrist-lock-escape", "relation": "COUNTERED_BY"},
        ],
    },
    {
        "id": "tech-underhand-wrist-lock",
        "slug": "underhand-wrist-lock",
        "name": "Underhand Wrist Lock",
        "summary": "A wrist lock taken from underneath the hand, turning the palm upward while the forearm stays pinned.",
        "description_md": "The underhand wrist lock uses a low grip on the hand and rotates the palm upward. "
                          "It fits well when the opponent's arm is extended into your guard.\n\n"
                          "Control the elbow line first; attacking the wrist alone lets the opponent pull the arm free.",
        "difficulty": "INTERMEDIATE",
        "risk_level": "MEDIUM",
        "styles": ["BJJ", "CATCH", "ANY"],
        "rule_sets": _SUBMISSION_RULES,
        "mechanics": ["JOINT_LOCK", "SUBMISSION"],
        "steps": [
            "Catch the opponent's hand from below.",
            "Draw their arm across your center line.",
            "Pin the forearm with your chest or shin.",
            "Turn the palm upward against the joint.",
            "Apply pressure gradually and tap out on their signal.",
        ],
        "aliases": [
            {"text": "Underhand Wrist Lock", "language": "en", "style": "ANY"},
            {"text": "Chave de pulso por baixo", "language": "pt", "style": "BJJ"},
        ],
        "transitions": [
            {"from": "closed-guard", "to": "joint-lock-finish", "type": "SUBMISSION"},
            {"from": "butterfly-guard", "to": "joint-lock-finish", "type": "SUBMISSION"},
        ],
        "videos": [
            {
                "external_id": "-vLUBE5f0aQ",
                "title": "Small Circle Jujitsu Wrist Grab Counters Part 2 - Underhand Wrist Lock",
                "channel": "Wayne Sniffen",
                "start_seconds": 0,
                "duration_seconds": 182,
                "language": "en",
                "is_primary": True,
            },
            {
                "external_id": "UgTips7ffMg",
                "title": "Hapkido Outer Wrist Lock with Underhand Grab from Wrist Grab",
                "channel": "Your Warrior's Edge",
                "start_seconds": 0,
                "duration_seconds": 120,
                "language": "en",
                "is_primary": False,
            },
        ],
        "links": [
            {"to": "wrist-lock", "relation": "VARIATION_OF"},
            {"to": "wrist-lock-escape", "relation": "COUNTERED_BY"},
        ],
    },
    {
        "id": "tech-guard-wrist-lock",
        "slug": "guard-wrist-lock",
        "name": "Guard Wrist Lock",
        "summary": "A wrist attack from guard that isolates a sleeve or hand while the legs control posture and distance.",
        "description_md": "From guard, the wrist lock becomes available when the opponent posts a hand or reaches into your guard. "
                          "Break their posture first so the arm cannot be withdrawn.\n\n"
                          "Use your legs to keep them close, then rotate the wrist with your hips rather than pulling with your arms.",
        "difficulty": "INTERMEDIATE",
        "risk_level": "MEDIUM",
        "styles": ["BJJ", "ANY"],
        "rule_sets": _SUBMISSION_RULES,
        "mechanics": ["JOINT_LOCK", "SUBMISSION"],
        "steps": [
            "Break the opponent's posture with your guard.",
            "Isolate one hand as it posts.",
            "Clamp the wrist between your hands.",
            "Rotate the joint while keeping your legs connected.",
            "Release immediately when they tap.",
        ],
        "aliases": [
            {"text": "Guard Wrist Lock", "language": "en", "style": "BJJ"},
            {"text": "Chave de pulso na guarda", "language": "pt", "style": "BJJ"},
        ],
        "transitions": [
            {"from": "bottom-closed-guard", "to": "joint-lock-finish", "type": "SUBMISSION"},
            {"from": "open-guard", "to": "joint-lock-finish", "type": "SUBMISSION"},
        ],
        "videos": [
            {
                "external_id": "zvdRMMg4hc8",
                "title": "Two WristLocks From Closed Guard - ZombieProofBJJ (Gi)",
                "channel": "ZombieProofBJJ",
                "start_seconds": 0,
                "duration_seconds": 114,
                "language": "en",
                "is_primary": True,
            },
            {
                "external_id": "_hU6slRM6kc",
                "title": "Effective Uses of Wrist Locks in Grappling",
                "channel": "Knight Jiu-Jitsu",
                "start_seconds": 0,
                "duration_seconds": 650,
                "language": "en",
                "is_primary": False,
            },
        ],
        "links": [
            {"to": "wrist-lock", "relation": "VARIATION_OF"},
            {"to": "closed-guard-armbar", "relation": "LEADS_TO"},
        ],
    },
    {
        "id": "tech-side-control-wrist-lock",
        "slug": "side-control-wrist-lock",
        "name": "Side Control Wrist Lock",
        "summary": "A top-side wrist lock that isolates the near arm while the chest controls the opponent's shoulder line.",
        "description_md": "Side control gives stable access to the near wrist. Pin the shoulder first, then free one hand to attack the joint. "
                          "The finish comes from rotating the hand, not from leaning on the arm.\n\n"
                          "Because the opponent can roll through the pressure, keep your chest heavy and your base wide.",
        "difficulty": "INTERMEDIATE",
        "risk_level": "MEDIUM",
        "styles": ["BJJ", "CATCH", "ANY"],
        "rule_sets": _SUBMISSION_RULES,
        "mechanics": ["JOINT_LOCK", "SUBMISSION"],
        "steps": [
            "Settle your chest across the opponent's torso.",
            "Trap the near wrist under your hand.",
            "Free the arm you need for the grip.",
            "Rotate the hand while pinning the shoulder.",
            "Finish slowly and reset position after the tap.",
        ],
        "aliases": [
            {"text": "Side Control Wrist Lock", "language": "en", "style": "BJJ"},
            {"text": "Chave de pulso lateral", "language": "pt", "style": "BJJ"},
        ],
        "transitions": [
            {"from": "side-control", "to": "joint-lock-finish", "type": "SUBMISSION"},
        ],
        "videos": [
            {
                "external_id": "NnQGrV6eA9U",
                "title": "Low Risk, High Reward Wrist Lock from Side Control (If They Frame)",
                "channel": "Chewjitsu",
                "start_seconds": 0,
                "duration_seconds": 213,
                "language": "en",
                "is_primary": True,
            },
            {
                "external_id": "yjltE4zCRnQ",
                "title": "Rolando Samson - Wrist Lock From Side Control",
                "channel": "JiuJitsuMag",
                "start_seconds": 0,
                "duration_seconds": 101,
                "language": "en",
                "is_primary": False,
            },
        ],
        "links": [
            {"to": "wrist-lock", "relation": "VARIATION_OF"},
            {"to": "side-control-pin", "relation": "REQUIRES"},
        ],
    },
    {
        "id": "tech-figure-four-wrist-lock",
        "slug": "figure-four-wrist-lock",
        "name": "Figure-Four Wrist Lock",
        "summary": "A wrist finish from a figure-four grip that attacks the hand while the shoulder remains controlled.",
        "description_md": "The figure-four grip is best known from the kimura, but the same shape can isolate the wrist. "
                          "Keep the shoulder pinned so the finish stays on the small joint.\n\n"
                          "This is a distinct variant from the Kimura Lock: the target is the wrist, not the rotating shoulder.",
        "difficulty": "ADVANCED",
        "risk_level": "MEDIUM",
        "styles": ["BJJ", "CATCH", "ANY"],
        "rule_sets": _SUBMISSION_RULES,
        "mechanics": ["JOINT_LOCK", "SUBMISSION"],
        "steps": [
            "Build a figure-four grip around the isolated arm.",
            "Pin the opponent's shoulder to the mat.",
            "Slide your grip down to the wrist.",
            "Rotate the hand against the joint.",
            "Release as soon as the tap arrives.",
        ],
        "aliases": [
            {"text": "Figure-Four Wrist Lock", "language": "en", "style": "ANY"},
            {"text": "Kimura grip wrist lock", "language": "en", "style": "BJJ"},
            {"text": "Chave de pulso em quatro", "language": "pt", "style": "BJJ"},
        ],
        "transitions": [
            {"from": "mount", "to": "joint-lock-finish", "type": "SUBMISSION"},
            {"from": "side-control", "to": "joint-lock-finish", "type": "SUBMISSION"},
        ],
        "videos": [
            {
                "external_id": "nStJPEXzfek",
                "title": "3 New Figure 4 Wrist Locks for Jiu Jitsu by Pete the Greek",
                "channel": "Jordan Hix",
                "start_seconds": 0,
                "duration_seconds": 269,
                "language": "en",
                "is_primary": True,
            },
            {
                "external_id": "yHCIdsdkq4E",
                "title": "Four Wrist Locks (From Side Control)",
                "channel": "Jordan Hix",
                "start_seconds": 0,
                "duration_seconds": 127,
                "language": "en",
                "is_primary": False,
            },
        ],
        "links": [
            {"to": "kimura", "relation": "VARIATION_OF"},
            {"to": "wrist-lock", "relation": "VARIATION_OF"},
        ],
    },
    {
        "id": "tech-wrist-lock-escape",
        "slug": "wrist-lock-escape",
        "name": "Wrist Lock Escape",
        "summary": "A defensive response that breaks the grip, turns the elbow, and restores a safe frame before countering.",
        "description_md": "The first defence is to stop the rotation by turning your elbow toward the pressure. "
                          "Once the angle is reduced, use your free hand to break the grip.\n\n"
                          "Do not wait until the joint is fully extended. React early, stack when possible, and rebuild guard or scramble.",
        "difficulty": "INTERMEDIATE",
        "risk_level": "LOW",
        "styles": ["BJJ", "CATCH", "ANY"],
        "rule_sets": _ESCAPE_RULES,
        "mechanics": ["ESCAPE", "CONTROL"],
        "steps": [
            "Turn your elbow toward the direction of the twist.",
            "Bring your free hand over to break the grip.",
            "Stack your shoulder to remove the angle.",
            "Pull your arm free and rebuild a frame.",
            "Return to guard or scramble to a safe position.",
        ],
        "aliases": [
            {"text": "Wrist Lock Escape", "language": "en", "style": "ANY"},
            {"text": "Defesa de chave de pulso", "language": "pt", "style": "BJJ"},
        ],
        "transitions": [
            {"from": "joint-lock-finish", "to": "scramble", "type": "ESCAPE"},
            {"from": "bottom-side-control", "to": "bottom-closed-guard", "type": "RECOVERY"},
        ],
        "videos": [
            {
                "external_id": "e9JIt8PPLDM",
                "title": "Counter Any Wrist Lock",
                "channel": "Kevin Goat Self Defense",
                "start_seconds": 0,
                "duration_seconds": 536,
                "language": "en",
                "is_primary": True,
            },
            {
                "external_id": "I1ipXby9uGA",
                "title": "Wrist Escape, Counter Arrest Technique Escape",
                "channel": "Ninja Training TV",
                "start_seconds": 0,
                "duration_seconds": 309,
                "language": "en",
                "is_primary": False,
            },
        ],
        "links": [
            {"to": "wrist-lock", "relation": "COUNTERED_BY"},
            {"to": "reverse-wrist-lock", "relation": "COUNTERED_BY"},
        ],
    },
]
