"""Curated blue-belt syllabus seed data for RollSense.

Pure data only: no database calls, no I/O, no side effects. The API layer is
responsible for mapping these dictionaries onto the SQL schema in schema.sql.
All prose in this file is original and written for this curriculum.
"""

from typing import Any, Dict, List, Optional

from clinch_data import CLINCH_POSITIONS, CLINCH_TECHNIQUES
from clinch_videos import CURATED_VIDEOS as CLINCH_CURATED_VIDEOS
from leg_lock_data import LEG_LOCK_TECHNIQUES
from leg_lock_videos import CURATED_VIDEOS as LEG_LOCK_CURATED_VIDEOS
from striking_data import STRIKING_TECHNIQUES
from striking_videos import CURATED_VIDEOS
from throws_data import THROWING_SYLLABUS
from throws_videos import CURATED_VIDEOS as THROW_CURATED_VIDEOS
from wrist_lock_data import WRIST_LOCK_TECHNIQUES
from wrist_lock_more_data import WRIST_LOCK_MECHANISMS
from wrist_lock_more_videos import CURATED_VIDEOS as WRIST_MECHANIC_CURATED_VIDEOS

POSITIONS: List[Dict[str, Any]] = [
    {
        "id": "pos-standing",
        "slug": "standing",
        "name": "Standing",
        "category": "STANDING",
        "context": "BOTH",
        "description": "Both athletes on their feet, outside of a committed clinch.",
        "aliases": [
            {"text": "Standing", "language": "en", "style": "ANY"},
            {"text": "Em pe", "language": "pt", "style": "BJJ"},
        ],
    },
    {
        "id": "pos-clinch",
        "slug": "clinch",
        "name": "Clinch",
        "category": "CLINCH",
        "context": "BOTH",
        "description": "Upper-body engagement with hands on the opponent's frame.",
        "aliases": [
            {"text": "Clinch", "language": "en", "style": "ANY"},
            {"text": "Clinch", "language": "pt", "style": "BJJ"},
        ],
    },
    {
        "id": "pos-front-headlock",
        "slug": "front-headlock",
        "name": "Front Headlock",
        "category": "CLINCH",
        "context": "BOTH",
        "description": "Head and near arm trapped under the attacker's chest or arm.",
        "aliases": [
            {"text": "Front headlock", "language": "en", "style": "ANY"},
            {"text": "Cabeca e braco", "language": "pt", "style": "BJJ"},
        ],
    },
    {
        "id": "pos-closed-guard",
        "slug": "closed-guard",
        "name": "Closed Guard",
        "category": "GUARD",
        "context": "GI",
        "description": "Bottom athlete wraps the legs around the opponent's waist.",
        "aliases": [
            {"text": "Closed guard", "language": "en", "style": "BJJ"},
            {"text": "Guarda fechada", "language": "pt", "style": "BJJ"},
        ],
    },
    {
        "id": "pos-bottom-closed-guard",
        "slug": "bottom-closed-guard",
        "name": "Bottom Closed Guard",
        "category": "GUARD",
        "context": "GI",
        "description": "The guard player's perspective inside a closed guard.",
        "aliases": [
            {"text": "Bottom closed guard", "language": "en", "style": "BJJ"},
            {"text": "Guarda fechada por baixo", "language": "pt", "style": "BJJ"},
        ],
    },
    {
        "id": "pos-open-guard",
        "slug": "open-guard",
        "name": "Open Guard",
        "category": "OPEN_GUARD",
        "context": "BOTH",
        "description": "Legs uncrossed, using frames and hooks to manage distance.",
        "aliases": [
            {"text": "Open guard", "language": "en", "style": "BJJ"},
            {"text": "Guarda aberta", "language": "pt", "style": "BJJ"},
        ],
    },
    {
        "id": "pos-bottom-open-guard",
        "slug": "bottom-open-guard",
        "name": "Bottom Open Guard",
        "category": "OPEN_GUARD",
        "context": "BOTH",
        "description": "The guard player's perspective with the legs free.",
        "aliases": [
            {"text": "Bottom open guard", "language": "en", "style": "BJJ"},
            {"text": "Guarda aberta por baixo", "language": "pt", "style": "BJJ"},
        ],
    },
    {
        "id": "pos-half-guard",
        "slug": "half-guard",
        "name": "Half Guard",
        "category": "HALF_GUARD",
        "context": "BOTH",
        "description": "One leg trapped between the athletes, with the top athlete over the body.",
        "aliases": [
            {"text": "Half guard", "language": "en", "style": "BJJ"},
            {"text": "Meia guarda", "language": "pt", "style": "BJJ"},
        ],
    },
    {
        "id": "pos-bottom-half-guard",
        "slug": "bottom-half-guard",
        "name": "Bottom Half Guard",
        "category": "HALF_GUARD",
        "context": "BOTH",
        "description": "The trapped-leg player's perspective in half guard.",
        "aliases": [
            {"text": "Bottom half guard", "language": "en", "style": "BJJ"},
            {"text": "Meia guarda por baixo", "language": "pt", "style": "BJJ"},
        ],
    },
    {
        "id": "pos-butterfly-guard",
        "slug": "butterfly-guard",
        "name": "Butterfly Guard",
        "category": "GUARD",
        "context": "BOTH",
        "description": "Seated guard with both heels hooking inside the thighs.",
        "aliases": [
            {"text": "Butterfly guard", "language": "en", "style": "BJJ"},
            {"text": "Guarda borboleta", "language": "pt", "style": "BJJ"},
        ],
    },
    {
        "id": "pos-seated-guard",
        "slug": "seated-guard",
        "name": "Seated Guard",
        "category": "GUARD",
        "context": "BOTH",
        "description": "Bottom athlete sits facing an opponent who stands or kneels.",
        "aliases": [
            {"text": "Seated guard", "language": "en", "style": "BJJ"},
            {"text": "Guarda sentada", "language": "pt", "style": "BJJ"},
        ],
    },
    {
        "id": "pos-de-lariva-guard",
        "slug": "de-lariva-guard",
        "name": "De La Riva Guard",
        "category": "OPEN_GUARD",
        "context": "GI",
        "description": "One leg hooks behind the opponent's leg while a sleeve is held.",
        "aliases": [
            {"text": "De La Riva guard", "language": "en", "style": "BJJ"},
            {"text": "Guarda De La Riva", "language": "pt", "style": "BJJ"},
        ],
    },
    {
        "id": "pos-spider-guard",
        "slug": "spider-guard",
        "name": "Spider Guard",
        "category": "OPEN_GUARD",
        "context": "GI",
        "description": "Both feet on the biceps with sleeve grips controlling posture.",
        "aliases": [
            {"text": "Spider guard", "language": "en", "style": "BJJ"},
            {"text": "Guarda aranha", "language": "pt", "style": "BJJ"},
        ],
    },
    {
        "id": "pos-lasso-guard",
        "slug": "lasso-guard",
        "name": "Lasso Guard",
        "category": "OPEN_GUARD",
        "context": "GI",
        "description": "A leg loops over a sleeveed arm to break the opponent's posture.",
        "aliases": [
            {"text": "Lasso guard", "language": "en", "style": "BJJ"},
            {"text": "Guarda laco", "language": "pt", "style": "BJJ"},
        ],
    },
    {
        "id": "pos-guard-breakdown",
        "slug": "guard-breakdown",
        "name": "Guard Breakdown",
        "category": "BREAKDOWN",
        "context": "BOTH",
        "description": "The guard has been flattened and the legs are no longer framing.",
        "aliases": [
            {"text": "Guard breakdown", "language": "en", "style": "BJJ"},
            {"text": "Guarda quebrada", "language": "pt", "style": "BJJ"},
        ],
    },
    {
        "id": "pos-mount",
        "slug": "mount",
        "name": "Mount",
        "category": "MOUNT",
        "context": "BOTH",
        "description": "Top athlete sits across the opponent's chest with legs outside.",
        "aliases": [
            {"text": "Mount", "language": "en", "style": "BJJ"},
            {"text": "Montada", "language": "pt", "style": "BJJ"},
        ],
    },
    {
        "id": "pos-bottom-mount",
        "slug": "bottom-mount",
        "name": "Bottom Mount",
        "category": "MOUNT",
        "context": "BOTH",
        "description": "The pinned athlete's perspective under the mount.",
        "aliases": [
            {"text": "Bottom mount", "language": "en", "style": "BJJ"},
            {"text": "Montada por baixo", "language": "pt", "style": "BJJ"},
        ],
    },
    {
        "id": "pos-knee-on-belly",
        "slug": "knee-on-belly",
        "name": "Knee on Belly",
        "category": "MOUNT",
        "context": "BOTH",
        "description": "Top athlete places one knee on the opponent's abdomen.",
        "aliases": [
            {"text": "Knee on belly", "language": "en", "style": "BJJ"},
            {"text": "Joelho no ventre", "language": "pt", "style": "BJJ"},
        ],
    },
    {
        "id": "pos-side-control",
        "slug": "side-control",
        "name": "Side Control",
        "category": "SIDE_CONTROL",
        "context": "BOTH",
        "description": "Top athlete lies across the opponent's torso at a ninety-degree angle.",
        "aliases": [
            {"text": "Side control", "language": "en", "style": "BJJ"},
            {"text": "Controle lateral", "language": "pt", "style": "BJJ"},
        ],
    },
    {
        "id": "pos-bottom-side-control",
        "slug": "bottom-side-control",
        "name": "Bottom Side Control",
        "category": "SIDE_CONTROL",
        "context": "BOTH",
        "description": "The flattened athlete's perspective under side control.",
        "aliases": [
            {"text": "Bottom side control", "language": "en", "style": "BJJ"},
            {"text": "Controle lateral por baixo", "language": "pt", "style": "BJJ"},
        ],
    },
    {
        "id": "pos-north-south",
        "slug": "north-south",
        "name": "North South",
        "category": "SIDE_CONTROL",
        "context": "BOTH",
        "description": "Top athlete lies head-to-head across the opponent's chest.",
        "aliases": [
            {"text": "North south", "language": "en", "style": "BJJ"},
            {"text": "Norte-sul", "language": "pt", "style": "BJJ"},
        ],
    },
    {
        "id": "pos-back-control",
        "slug": "back-control",
        "name": "Back Control",
        "category": "BACK",
        "context": "BOTH",
        "description": "Top athlete rides the back with hooks or a body lock.",
        "aliases": [
            {"text": "Back control", "language": "en", "style": "BJJ"},
            {"text": "Controle das costas", "language": "pt", "style": "BJJ"},
        ],
    },
    {
        "id": "pos-back-body-lock",
        "slug": "back-body-lock",
        "name": "Back Body Lock",
        "category": "BACK",
        "context": "BOTH",
        "description": "Back control secured by a clasp around the opponent's torso.",
        "aliases": [
            {"text": "Back body lock", "language": "en", "style": "ANY"},
            {"text": "Tranca de corpo nas costas", "language": "pt", "style": "BJJ"},
        ],
    },
    {
        "id": "pos-bottom-back-control",
        "slug": "bottom-back-control",
        "name": "Bottom Back Control",
        "category": "BACK",
        "context": "BOTH",
        "description": "The athlete whose back is exposed to the opponent.",
        "aliases": [
            {"text": "Bottom back control", "language": "en", "style": "BJJ"},
            {"text": "Costas expostas", "language": "pt", "style": "BJJ"},
        ],
    },
    {
        "id": "pos-turtle",
        "slug": "turtle",
        "name": "Turtle",
        "category": "TURTLE",
        "context": "BOTH",
        "description": "Athlete on hands and knees with the head tucked and elbows tight.",
        "aliases": [
            {"text": "Turtle", "language": "en", "style": "BJJ"},
            {"text": "Tartaruga", "language": "pt", "style": "BJJ"},
        ],
    },
    {
        "id": "pos-scramble",
        "slug": "scramble",
        "name": "Scramble",
        "category": "SCRAMBLE",
        "context": "BOTH",
        "description": "Unstructured transition where neither athlete has stable control.",
        "aliases": [
            {"text": "Scramble", "language": "en", "style": "ANY"},
            {"text": "Escrambulha", "language": "pt", "style": "BJJ"},
        ],
    },
    {
        "id": "pos-armbar-finish",
        "slug": "armbar-finish",
        "name": "Armbar Finish",
        "category": "SUBMISSION",
        "context": "BOTH",
        "description": "Arm isolated and extended across the hips for a straight-arm lock.",
        "aliases": [
            {"text": "Armbar finish", "language": "en", "style": "ANY"},
            {"text": "Final de chave de braco", "language": "pt", "style": "BJJ"},
        ],
    },
    {
        "id": "pos-triangle-finish",
        "slug": "triangle-finish",
        "name": "Triangle Finish",
        "category": "SUBMISSION",
        "context": "BOTH",
        "description": "Legs locked around one arm and the head, compressing the neck.",
        "aliases": [
            {"text": "Triangle finish", "language": "en", "style": "ANY"},
            {"text": "Final de triangulo", "language": "pt", "style": "BJJ"},
        ],
    },
    {
        "id": "pos-choke-finish",
        "slug": "choke-finish",
        "name": "Choke Finish",
        "category": "SUBMISSION",
        "context": "BOTH",
        "description": "Neck constrained by arms, legs, or lapels until surrender.",
        "aliases": [
            {"text": "Choke finish", "language": "en", "style": "ANY"},
            {"text": "Final de estrangulamento", "language": "pt", "style": "BJJ"},
        ],
    },
    {
        "id": "pos-heel-hook-finish",
        "slug": "heel-hook-finish",
        "name": "Heel Hook Finish",
        "category": "SUBMISSION",
        "context": "BOTH",
        "description": "Heel trapped and the foot rotated against the knee joint.",
        "aliases": [
            {"text": "Heel hook finish", "language": "en", "style": "ANY"},
            {"text": "Final de chave de calcanhar", "language": "pt", "style": "BJJ"},
        ],
    },
    {
        "id": "pos-knee-bar-finish",
        "slug": "knee-bar-finish",
        "name": "Knee Bar Finish",
        "category": "SUBMISSION",
        "context": "BOTH",
        "description": "Leg threaded through the arms and the shin levered against the knee.",
        "aliases": [
            {"text": "Knee bar finish", "language": "en", "style": "ANY"},
            {"text": "Final de chave de joelho", "language": "pt", "style": "BJJ"},
        ],
    },
    {
        "id": "pos-joint-lock-finish",
        "slug": "joint-lock-finish",
        "name": "Joint Lock Finish",
        "category": "SUBMISSION",
        "context": "BOTH",
        "description": "Shoulder or elbow isolated in a figure-four or rotational lock.",
        "aliases": [
            {"text": "Joint lock finish", "language": "en", "style": "ANY"},
            {"text": "Final de chave articular", "language": "pt", "style": "BJJ"},
        ],
    },
    {
        "id": "pos-leg-lock-finish",
        "slug": "leg-lock-finish",
        "name": "Leg Lock Finish",
        "category": "SUBMISSION",
        "context": "BOTH",
        "description": "Lower-limb submission attacking the ankle, foot, or knee line.",
        "aliases": [
            {"text": "Leg lock finish", "language": "en", "style": "ANY"},
            {"text": "Final de chave de perna", "language": "pt", "style": "BJJ"},
        ],
    },
]

# Muay Thai clinch positions: the plum, the single collar tie, the double
# underhook, the over-under tie, arm control and the body lock.
POSITIONS += CLINCH_POSITIONS

TECHNIQUES: List[Dict[str, Any]] = [
    {
        "id": "tech-armbar",
        "slug": "armbar",
        "name": "Armbar",
        "summary": "Hyperextends the elbow from a dominant position by isolating one arm and lifting the hips.",
        "description_md": "The armbar is a foundational joint lock: control the wrist, trap the arm across your body, "
                          "and use your hips rather than your hands to extend the elbow.\n\n"
                          "Keep the thumb pointing upward and the elbow line tight. If the opponent stacks you, "
                          "switch to a different angle instead of forcing the finish.",
        "difficulty": "BEGINNER",
        "risk_level": "MEDIUM",
        "styles": ["BJJ", "JUDO", "ANY"],
        "rule_sets": [
            {"code": "GENERAL", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "IBJJF_GI", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "IBJJF_NOGI", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "ADCC", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "ACADEMY", "legality": "LEGAL", "min_belt": "WHITE"},
        ],
        "mechanics": ["JOINT_LOCK", "SUBMISSION"],
        "steps": [
            "Break posture and isolate one arm before committing your legs.",
            "Clamp the arm between your chest and ribs with the thumb up.",
            "Place one foot on the hip and swing the other leg across the face.",
            "Squeeze the knees and pull the wrist to your chest.",
            "Lift the hips to extend the elbow and finish the tap.",
        ],
        "aliases": [
            {"text": "Armbar", "language": "en", "style": "ANY"},
            {"text": "Juji-gatame", "language": "ja", "style": "JUDO"},
            {"text": "Ude-hishigi-juji-gatame", "language": "ja", "style": "JUDO"},
            {"text": "Chave de braço", "language": "pt", "style": "BJJ"},
            {"text": "Cross-body armbar", "language": "en", "style": "ANY"},
        ],
        "transitions": [
            {"from": "bottom-closed-guard", "to": "armbar-finish", "type": "SUBMISSION"},
            {"from": "mount", "to": "armbar-finish", "type": "SUBMISSION"},
        ],
        "videos": [
            {
                "external_id": "armbar00001",
                "title": "Armbar Fundamentals: Hips, Angles, and Safety",
                "channel": "RollSense Matcraft",
                "start_seconds": 42,
                "duration_seconds": 384,
                "language": "en",
                "is_primary": True,
            },
        ],
        "links": [
            {"to": "closed-guard-armbar", "relation": "VARIATION_OF"},
            {"to": "cross-body-armbar", "relation": "VARIATION_OF"},
            {"to": "armbar-escape", "relation": "COUNTERED_BY"},
        ],
    },
    {
        "id": "tech-cross-body-armbar",
        "slug": "cross-body-armbar",
        "name": "Cross-Body Armbar",
        "summary": "A mounted armbar that uses the chest as a crossbar to isolate one arm and extend it over the hips.",
        "description_md": "From mount, shift your weight to the far side so the near arm is free to snatch. "
                          "Clamp the arm between your chest and torso before you sit back.\n\n"
                          "Keep your knees tight against the ribs. Falling straight back invites a roll, "
                          "so clamp the legs first and finish by lifting the hips.",
        "difficulty": "BEGINNER",
        "risk_level": "MEDIUM",
        "styles": ["BJJ", "ANY"],
        "rule_sets": [
            {"code": "GENERAL", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "IBJJF_GI", "legality": "LEGAL", "min_belt": "BLUE"},
            {"code": "IBJJF_NOGI", "legality": "LEGAL", "min_belt": "BLUE"},
            {"code": "ADCC", "legality": "LEGAL", "min_belt": "BLUE"},
            {"code": "ACADEMY", "legality": "LEGAL", "min_belt": "WHITE"},
        ],
        "mechanics": ["JOINT_LOCK", "SUBMISSION"],
        "steps": [
            "Pin the far wrist to the mat with your chest.",
            "Thread your near arm under the isolated upper arm.",
            "Clamp your knees around the head and arm.",
            "Sit back and place your calf across the chest.",
            "Lift your hips to extend the elbow.",
        ],
        "aliases": [
            {"text": "Cross-body armbar", "language": "en", "style": "ANY"},
            {"text": "Chave de braco cruzada", "language": "pt", "style": "BJJ"},
        ],
        "transitions": [
            {"from": "mount", "to": "armbar-finish", "type": "SUBMISSION"},
        ],
        "videos": [
            {
                "external_id": "vid00000001",
                "title": "Mounted Armbar Weight Distribution",
                "channel": "Matcraft Labs",
                "start_seconds": 12,
                "duration_seconds": 415,
                "language": "en",
                "is_primary": True,
            },
        ],
        "links": [
            {"to": "closed-guard-armbar", "relation": "VARIATION_OF"},
            {"to": "mount-maintenance", "relation": "REQUIRES"},
        ],
    },
    {
        "id": "tech-closed-guard-armbar",
        "slug": "closed-guard-armbar",
        "name": "Closed Guard Armbar",
        "summary": "Break the opponent's posture, isolate a sleeve or wrist, and pivot the hips into a straight arm lock.",
        "description_md": "A first submission most students learn because the hips supply the finishing pressure. "
                          "The key is to control the arm before the legs come off the waist.\n\n"
                          "If the feet are removed too early, the opponent can stand and stack you. "
                          "Pivot sideways and keep the elbow line pointed at your own chest.",
        "difficulty": "BEGINNER",
        "risk_level": "MEDIUM",
        "styles": ["BJJ", "ANY"],
        "rule_sets": [
            {"code": "GENERAL", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "IBJJF_GI", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "IBJJF_NOGI", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "ADCC", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "ACADEMY", "legality": "LEGAL", "min_belt": "WHITE"},
        ],
        "mechanics": ["JOINT_LOCK", "SUBMISSION"],
        "steps": [
            "Break posture by pulling the head down.",
            "Punch the collar grip to isolate one arm.",
            "Place a foot on the hip and swing the other leg over the head.",
            "Pull the wrist to your chest and squeeze the knees.",
            "Extend the hips upward to finish.",
        ],
        "aliases": [
            {"text": "Closed guard armbar", "language": "en", "style": "BJJ"},
            {"text": "Chave de braco na guarda fechada", "language": "pt", "style": "BJJ"},
            {"text": "Juji-gatame", "language": "ja", "style": "JUDO"},
        ],
        "transitions": [
            {"from": "bottom-closed-guard", "to": "armbar-finish", "type": "SUBMISSION"},
        ],
        "videos": [
            {
                "external_id": "vid00000002",
                "title": "Breaking Posture Before the Armbar",
                "channel": "Blue Belt Notes",
                "start_seconds": 0,
                "duration_seconds": 360,
                "language": "en",
                "is_primary": True,
            },
        ],
        "links": [
            {"to": "cross-body-armbar", "relation": "VARIATION_OF"},
            {"to": "triangle-choke", "relation": "LEADS_TO"},
            {"to": "armbar-escape", "relation": "COUNTERED_BY"},
        ],
    },
    {
        "id": "tech-triangle-choke",
        "slug": "triangle-choke",
        "name": "Triangle Choke",
        "summary": "Wrap the legs into a triangle around an arm and head, then squeeze the legs while pulling the head down.",
        "description_md": "The triangle is a guard submission that rewards patience: first make the opponent post, "
                          "then climb the legs over the shoulder before locking the figure-four.\n\n"
                          "Keep the shin across the back of the neck. Closing the legs without controlling the "
                          "head only produces a loose hold that can be stacked.",
        "difficulty": "BEGINNER",
        "risk_level": "MEDIUM",
        "styles": ["BJJ", "ANY"],
        "rule_sets": [
            {"code": "GENERAL", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "IBJJF_GI", "legality": "LEGAL", "min_belt": "BLUE"},
            {"code": "IBJJF_NOGI", "legality": "LEGAL", "min_belt": "BLUE"},
            {"code": "ADCC", "legality": "LEGAL", "min_belt": "BLUE"},
            {"code": "ACADEMY", "legality": "LEGAL", "min_belt": "WHITE"},
        ],
        "mechanics": ["CHOKE", "SUBMISSION"],
        "steps": [
            "Force the opponent to post a hand on the mat.",
            "Cross your near shin over the back of the neck.",
            "Thread the other leg through to lock the triangle.",
            "Pull the head down with both hands.",
            "Squeeze the knees together and elevate the hips.",
        ],
        "aliases": [
            {"text": "Triangle choke", "language": "en", "style": "BJJ"},
            {"text": "Triangulo", "language": "pt", "style": "BJJ"},
            {"text": "Sankaku-jime", "language": "ja", "style": "JUDO"},
        ],
        "transitions": [
            {"from": "bottom-closed-guard", "to": "triangle-finish", "type": "SUBMISSION"},
            {"from": "closed-guard", "to": "triangle-finish", "type": "SUBMISSION"},
        ],
        "videos": [
            {
                "external_id": "vid00000003",
                "title": "Triangle Choke Entry and Finish",
                "channel": "Grip and Lever",
                "start_seconds": 30,
                "duration_seconds": 480,
                "language": "en",
                "is_primary": True,
            },
            {
                "external_id": "vid00000004",
                "title": "Triangle Details for Smaller Students",
                "channel": "Open Mat Archive",
                "start_seconds": 95,
                "duration_seconds": 300,
                "language": "en",
                "is_primary": False,
            },
        ],
        "links": [
            {"to": "triangle-to-armbar", "relation": "LEADS_TO"},
            {"to": "triangle-escape", "relation": "COUNTERED_BY"},
            {"to": "mounted-triangle", "relation": "VARIATION_OF"},
        ],
    },
    {
        "id": "tech-mounted-triangle",
        "slug": "mounted-triangle",
        "name": "Mounted Triangle",
        "summary": "A triangle applied from the top by stepping a leg over the head while keeping one hook under the body.",
        "description_md": "Mounted triangles work when the opponent turns away from an armbar attempt. "
                          "Hop to the side and thread the near leg across the face before sitting through.\n\n"
                          "Retain a hook on the belt or leg so you cannot be tipped. "
                          "The finish comes from the legs and the pull of the head, not from falling backward.",
        "difficulty": "INTERMEDIATE",
        "risk_level": "MEDIUM",
        "styles": ["BJJ"],
        "rule_sets": [
            {"code": "GENERAL", "legality": "LEGAL", "min_belt": "BLUE"},
            {"code": "IBJJF_GI", "legality": "LEGAL", "min_belt": "BLUE"},
            {"code": "IBJJF_NOGI", "legality": "LEGAL", "min_belt": "BLUE"},
            {"code": "ADCC", "legality": "LEGAL", "min_belt": "BLUE"},
            {"code": "ACADEMY", "legality": "LEGAL", "min_belt": "BLUE"},
        ],
        "mechanics": ["CHOKE", "SUBMISSION"],
        "steps": [
            "Threaten the armbar to make the opponent turn.",
            "Step your near leg over the opponent's head.",
            "Thread the second leg behind the arm to lock the triangle.",
            "Keep a hook under the near leg.",
            "Pull the head down and squeeze.",
        ],
        "aliases": [
            {"text": "Mounted triangle", "language": "en", "style": "BJJ"},
            {"text": "Triangulo na montada", "language": "pt", "style": "BJJ"},
        ],
        "transitions": [
            {"from": "mount", "to": "triangle-finish", "type": "SUBMISSION"},
        ],
        "videos": [
            {
                "external_id": "vid00000005",
                "title": "Mounted Triangle Without Losing the Hook",
                "channel": "Matcraft Labs",
                "start_seconds": 20,
                "duration_seconds": 390,
                "language": "en",
                "is_primary": True,
            },
        ],
        "links": [
            {"to": "triangle-choke", "relation": "VARIATION_OF"},
            {"to": "cross-body-armbar", "relation": "LEADS_TO"},
        ],
    },
    {
        "id": "tech-arm-triangle-choke",
        "slug": "arm-triangle-choke",
        "name": "Arm-Triangle Choke",
        "summary": "Fold the opponent's arm across their own neck and clamp the hands behind the head for a head-and-arm choke.",
        "description_md": "The arm-triangle is a pressure submission from side control or mount. "
                          "It works by trapping one arm against the carotid rather than by pulling on the neck.\n\n"
                          "Slide your shin under the ribs and connect your hands behind the skull. "
                          "Squeeze your elbows together while driving your chest down.",
        "difficulty": "BEGINNER",
        "risk_level": "MEDIUM",
        "styles": ["BJJ", "ANY"],
        "rule_sets": [
            {"code": "GENERAL", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "IBJJF_GI", "legality": "LEGAL", "min_belt": "BLUE"},
            {"code": "IBJJF_NOGI", "legality": "LEGAL", "min_belt": "BLUE"},
            {"code": "ADCC", "legality": "LEGAL", "min_belt": "BLUE"},
            {"code": "ACADEMY", "legality": "LEGAL", "min_belt": "WHITE"},
        ],
        "mechanics": ["CHOKE", "SUBMISSION", "CONTROL"],
        "steps": [
            "Slide your near shin under the opponent's ribs.",
            "Wrap the opponent's arm across their neck.",
            "Reach your far arm over the head and clasp hands.",
            "Pull the trapped arm tight with your chest.",
            "Squeeze the elbows and press downward.",
        ],
        "aliases": [
            {"text": "Arm-triangle choke", "language": "en", "style": "BJJ"},
            {"text": "Estrangulamento triangulo de braco", "language": "pt", "style": "BJJ"},
            {"text": "Kata-gatame", "language": "ja", "style": "JUDO"},
        ],
        "transitions": [
            {"from": "side-control", "to": "choke-finish", "type": "SUBMISSION"},
            {"from": "mount", "to": "choke-finish", "type": "SUBMISSION"},
        ],
        "videos": [
            {
                "external_id": "vid00000006",
                "title": "Head and Arm Choke Pressure Chain",
                "channel": "Pressure Project",
                "start_seconds": 0,
                "duration_seconds": 405,
                "language": "en",
                "is_primary": True,
            },
        ],
        "links": [
            {"to": "side-control-pin", "relation": "REQUIRES"},
            {"to": "kimura-from-side-control", "relation": "LEADS_TO"},
        ],
    },
    {
        "id": "tech-rear-naked-choke",
        "slug": "rear-naked-choke",
        "name": "Rear Naked Choke",
        "summary": "From the back, wrap one arm under the chin and lock the hands over the opposite shoulder to constrict the neck.",
        "description_md": "The finishing hold of back control. Keep both hooks in and your chest glued to the "
                          "opponent's back so the choke has a stable platform.\n\n"
                          "The choking arm slides under the chin, not across the throat. "
                          "Lock the figure-four, then drag the opponent's shoulder back as you arch.",
        "difficulty": "BEGINNER",
        "risk_level": "HIGH",
        "styles": ["BJJ", "ANY", "CATCH"],
        "rule_sets": [
            {"code": "GENERAL", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "IBJJF_GI", "legality": "LEGAL", "min_belt": "BLUE"},
            {"code": "IBJJF_NOGI", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "ADCC", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "ACADEMY", "legality": "LEGAL", "min_belt": "WHITE"},
        ],
        "mechanics": ["CHOKE", "SUBMISSION"],
        "steps": [
            "Settle both hooks inside the opponent's thighs.",
            "Slide the choking arm under the chin.",
            "Place your palm on the back of their head.",
            "Lock your hands over the far shoulder.",
            "Arch your chest and draw the elbows together.",
        ],
        "aliases": [
            {"text": "Rear naked choke", "language": "en", "style": "ANY"},
            {"text": "Mata-leao", "language": "pt", "style": "BJJ"},
            {"text": "Hadaka-jime", "language": "ja", "style": "JUDO"},
        ],
        "transitions": [
            {"from": "back-control", "to": "choke-finish", "type": "SUBMISSION"},
            {"from": "back-body-lock", "to": "choke-finish", "type": "SUBMISSION"},
        ],
        "videos": [
            {
                "external_id": "vid00000007",
                "title": "Clean Rear Naked Choke Entry from Hooks",
                "channel": "Back Attack Lab",
                "start_seconds": 15,
                "duration_seconds": 330,
                "language": "en",
                "is_primary": True,
            },
        ],
        "links": [
            {"to": "back-control-seatbelt", "relation": "REQUIRES"},
            {"to": "bow-and-arrow-choke", "relation": "VARIATION_OF"},
            {"to": "rear-naked-choke-escape", "relation": "COUNTERED_BY"},
        ],
    },
    {
        "id": "tech-guillotine-choke",
        "slug": "guillotine-choke",
        "name": "Guillotine Choke",
        "summary": "Trap the opponent's head under your armpit and lock the arms around the neck from the front headlock position.",
        "description_md": "A front-headlock finish that punishes a shot or a level change. "
                          "The head must stay in the armpit; if it slips out, the hold becomes a simple collar tie.\n\n"
                          "Clasp your hands under the chin and lift your chest. "
                          "Step to the side so the opponent cannot square up and run you to the fence.",
        "difficulty": "BEGINNER",
        "risk_level": "HIGH",
        "styles": ["BJJ", "ANY", "CATCH"],
        "rule_sets": [
            {"code": "GENERAL", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "IBJJF_GI", "legality": "LEGAL", "min_belt": "BLUE"},
            {"code": "IBJJF_NOGI", "legality": "LEGAL", "min_belt": "BLUE"},
            {"code": "ADCC", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "ACADEMY", "legality": "LEGAL", "min_belt": "WHITE"},
        ],
        "mechanics": ["CHOKE", "SUBMISSION", "CONTROL"],
        "steps": [
            "Catch the head as the opponent levels down.",
            "Clamp the head tightly in your armpit.",
            "Wrap your arm under the chin and clasp your hands.",
            "Lift your chest and lean back.",
            "Step sideways to prevent the opponent standing.",
        ],
        "aliases": [
            {"text": "Guillotine choke", "language": "en", "style": "ANY"},
            {"text": "Guilhotina", "language": "pt", "style": "BJJ"},
        ],
        "transitions": [
            {"from": "front-headlock", "to": "choke-finish", "type": "SUBMISSION"},
        ],
        "videos": [
            {
                "external_id": "vid00000008",
                "title": "Guillotine from a Failed Shot",
                "channel": "First Line Wrestling",
                "start_seconds": 0,
                "duration_seconds": 350,
                "language": "en",
                "is_primary": True,
            },
        ],
        "links": [
            {"to": "front-headlock-control", "relation": "REQUIRES"},
            {"to": "guillotine-escape", "relation": "COUNTERED_BY"},
            {"to": "standing-guillotine", "relation": "VARIATION_OF"},
        ],
    },
    {
        "id": "tech-kimura",
        "slug": "kimura",
        "name": "Kimura Lock",
        "summary": "A figure-four grip on the elbow and wrist that rotates the shoulder from side control or closed guard.",
        "description_md": "The kimura attacks the shoulder through elbow rotation. From the top, "
                          "pin the head with your chest and use your whole body to turn the forearm.\n\n"
                          "Avoid dropping your chest forward: keep weight on the opponent so they cannot "
                          "bridge and turn into you before the lock is tight.",
        "difficulty": "BEGINNER",
        "risk_level": "MEDIUM",
        "styles": ["BJJ", "ANY"],
        "rule_sets": [
            {"code": "GENERAL", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "IBJJF_GI", "legality": "LEGAL", "min_belt": "BLUE"},
            {"code": "IBJJF_NOGI", "legality": "LEGAL", "min_belt": "BLUE"},
            {"code": "ADCC", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "ACADEMY", "legality": "LEGAL", "min_belt": "WHITE"},
        ],
        "mechanics": ["JOINT_LOCK", "SUBMISSION", "CONTROL"],
        "steps": [
            "Hook the opponent's far arm with your forearm.",
            "Grip your own wrist to form a figure-four.",
            "Pin the head and shoulder with your chest.",
            "Lift the trapped forearm toward the ceiling.",
            "Rotate the arm across to finish the shoulder lock.",
        ],
        "aliases": [
            {"text": "Kimura lock", "language": "en", "style": "ANY"},
            {"text": "Chave de kimura", "language": "pt", "style": "BJJ"},
            {"text": "Kimura-gatame", "language": "ja", "style": "JUDO"},
        ],
        "transitions": [
            {"from": "side-control", "to": "joint-lock-finish", "type": "SUBMISSION"},
            {"from": "closed-guard", "to": "joint-lock-finish", "type": "SUBMISSION"},
        ],
        "videos": [
            {
                "external_id": "vid00000009",
                "title": "Kimura Grip and Rotation Mechanics",
                "channel": "Shoulder Line",
                "start_seconds": 25,
                "duration_seconds": 440,
                "language": "en",
                "is_primary": True,
            },
        ],
        "links": [
            {"to": "kimura-from-side-control", "relation": "VARIATION_OF"},
            {"to": "americana", "relation": "LEADS_TO"},
            {"to": "kimura-escape", "relation": "COUNTERED_BY"},
        ],
    },
    {
        "id": "tech-americana",
        "slug": "americana",
        "name": "Americana",
        "summary": "A figure-four shoulder lock that presses the trapped forearm toward the mat from side control or mount.",
        "description_md": "The americana uses the opposite direction of a kimura, driving the wrist toward "
                          "the opponent's own chest while the elbow stays pinned.\n\n"
                          "Keep your knees off the ribs so the opponent cannot shrimp. "
                          "Finish by walking your hips away and pressing the forearm down.",
        "difficulty": "BEGINNER",
        "risk_level": "MEDIUM",
        "styles": ["BJJ", "ANY", "CATCH"],
        "rule_sets": [
            {"code": "GENERAL", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "IBJJF_GI", "legality": "LEGAL", "min_belt": "BLUE"},
            {"code": "IBJJF_NOGI", "legality": "LEGAL", "min_belt": "BLUE"},
            {"code": "ADCC", "legality": "LEGAL", "min_belt": "BLUE"},
            {"code": "ACADEMY", "legality": "LEGAL", "min_belt": "WHITE"},
        ],
        "mechanics": ["JOINT_LOCK", "SUBMISSION"],
        "steps": [
            "Pin the opponent's wrist to the mat with your hand.",
            "Thread your other arm under the upper arm.",
            "Lock a figure-four on the wrist.",
            "Keep the elbow close to the opponent's ribs.",
            "Press the forearm down and walk your hips away.",
        ],
        "aliases": [
            {"text": "Americana", "language": "en", "style": "ANY"},
            {"text": "Americana", "language": "pt", "style": "BJJ"},
            {"text": "Ude-garami", "language": "ja", "style": "JUDO"},
        ],
        "transitions": [
            {"from": "side-control", "to": "joint-lock-finish", "type": "SUBMISSION"},
            {"from": "mount", "to": "joint-lock-finish", "type": "SUBMISSION"},
        ],
        "videos": [
            {
                "external_id": "vid00000010",
                "title": "Americana from Stable Side Control",
                "channel": "Pressure Project",
                "start_seconds": 40,
                "duration_seconds": 385,
                "language": "en",
                "is_primary": True,
            },
        ],
        "links": [
            {"to": "kimura", "relation": "VARIATION_OF"},
            {"to": "side-control-pin", "relation": "REQUIRES"},
        ],
    },
    {
        "id": "tech-heel-hook",
        "slug": "heel-hook",
        "name": "Heel Hook",
        "summary": "Trap the heel in your armpit and rotate the foot to stress the knee; widely restricted in gi competition.",
        "description_md": "A high-risk leg lock that attacks the knee through the foot. "
                          "Modern coaching treats it as a controlled, technical hold, not a surprise move.\n\n"
                          "Secure the heel before turning the foot, and release immediately on surrender. "
                          "Many academies reserve it for experienced students.",
        "difficulty": "ADVANCED",
        "risk_level": "HIGH",
        "styles": ["BJJ", "SAMBO", "ANY"],
        "rule_sets": [
            {"code": "GENERAL", "legality": "LEGAL", "min_belt": "PURPLE"},
            {"code": "IBJJF_GI", "legality": "ILLEGAL", "min_belt": "BLACK"},
            {"code": "IBJJF_NOGI", "legality": "ILLEGAL", "min_belt": "BLACK"},
            {"code": "ADCC", "legality": "LEGAL", "min_belt": "BLUE"},
            {"code": "ACADEMY", "legality": "RESTRICTED", "min_belt": "PURPLE"},
        ],
        "mechanics": ["LEG_LOCK", "JOINT_LOCK", "SUBMISSION"],
        "steps": [
            "Control the leg line with an inside hook.",
            "Collapse the knee toward the mat.",
            "Slide the heel into your armpit.",
            "Clasp your hands around the shin.",
            "Rotate the foot slowly and stop on the tap.",
        ],
        "aliases": [
            {"text": "Heel hook", "language": "en", "style": "ANY"},
            {"text": "Chave de calcanhar", "language": "pt", "style": "BJJ"},
            {"text": "Zaperev", "language": "ru", "style": "SAMBO"},
        ],
        "transitions": [
            {"from": "open-guard", "to": "heel-hook-finish", "type": "SUBMISSION"},
            {"from": "de-lariva-guard", "to": "heel-hook-finish", "type": "SUBMISSION"},
        ],
        "videos": [
            {
                "external_id": "vid00000011",
                "title": "Safe Heel Hook Control Drills",
                "channel": "Lower Limb Study",
                "start_seconds": 60,
                "duration_seconds": 520,
                "language": "en",
                "is_primary": True,
            },
        ],
        "links": [
            {"to": "kneebar", "relation": "LEADS_TO"},
            {"to": "toehold", "relation": "VARIATION_OF"},
            {"to": "heel-hook-escape", "relation": "COUNTERED_BY"},
        ],
    },
    {
        "id": "tech-kneebar",
        "slug": "kneebar",
        "name": "Kneebar",
        "summary": "Thread your leg through the opponent's and lever their shin upward to hyperextend the knee.",
        "description_md": "A straight leg lock that rewards clean entries from half guard and open guard. "
                          "The finishing action comes from lifting your hips, not from yanking the foot.\n\n"
                          "Keep the opponent's knee aligned with your own body and control the toe line "
                          "so they cannot turn the leg and escape.",
        "difficulty": "INTERMEDIATE",
        "risk_level": "HIGH",
        "styles": ["BJJ", "SAMBO", "ANY"],
        "rule_sets": [
            {"code": "GENERAL", "legality": "LEGAL", "min_belt": "BLUE"},
            {"code": "IBJJF_GI", "legality": "RESTRICTED", "min_belt": "PURPLE"},
            {"code": "IBJJF_NOGI", "legality": "RESTRICTED", "min_belt": "PURPLE"},
            {"code": "ADCC", "legality": "LEGAL", "min_belt": "BLUE"},
            {"code": "ACADEMY", "legality": "RESTRICTED", "min_belt": "BLUE"},
        ],
        "mechanics": ["LEG_LOCK", "JOINT_LOCK", "SUBMISSION"],
        "steps": [
            "Pummel your leg inside the opponent's guard.",
            "Place your shin across the back of their knee.",
            "Clamp their foot under your armpit.",
            "Stack their leg toward their head.",
            "Lift your hips to extend the knee.",
        ],
        "aliases": [
            {"text": "Kneebar", "language": "en", "style": "ANY"},
            {"text": "Chave de joelho", "language": "pt", "style": "BJJ"},
        ],
        "transitions": [
            {"from": "open-guard", "to": "knee-bar-finish", "type": "SUBMISSION"},
            {"from": "half-guard", "to": "knee-bar-finish", "type": "SUBMISSION"},
        ],
        "videos": [
            {
                "external_id": "vid00000012",
                "title": "Kneebar Entry from Half Guard",
                "channel": "Lower Limb Study",
                "start_seconds": 0,
                "duration_seconds": 410,
                "language": "en",
                "is_primary": True,
            },
        ],
        "links": [
            {"to": "heel-hook", "relation": "LEADS_TO"},
            {"to": "knee-bar-escape", "relation": "COUNTERED_BY"},
        ],
    },
    {
        "id": "tech-toehold",
        "slug": "toehold",
        "name": "Toehold",
        "summary": "A rotational foot lock that grips the toes and twists the ankle; restricted for younger and lower belts.",
        "description_md": "The toehold attacks the ankle through the forefoot. "
                          "Beginners should learn the grip and the escape before using it in live rounds.\n\n"
                          "Keep the opponent's heel close to your chest and rotate in small increments. "
                          "A fast twist makes the hold difficult to control safely.",
        "difficulty": "INTERMEDIATE",
        "risk_level": "HIGH",
        "styles": ["BJJ", "SAMBO"],
        "rule_sets": [
            {"code": "GENERAL", "legality": "LEGAL", "min_belt": "PURPLE"},
            {"code": "IBJJF_GI", "legality": "ILLEGAL", "min_belt": "BLACK"},
            {"code": "IBJJF_NOGI", "legality": "ILLEGAL", "min_belt": "BLACK"},
            {"code": "ADCC", "legality": "LEGAL", "min_belt": "BLUE"},
            {"code": "ACADEMY", "legality": "RESTRICTED", "min_belt": "PURPLE"},
        ],
        "mechanics": ["LEG_LOCK", "JOINT_LOCK", "SUBMISSION"],
        "steps": [
            "Secure the foot with both hands.",
            "Pin the heel against your chest.",
            "Grip the toes rather than the shoe.",
            "Rotate the foot away from the center line.",
            "Apply pressure gradually and release on the tap.",
        ],
        "aliases": [
            {"text": "Toehold", "language": "en", "style": "ANY"},
            {"text": "Chave de dedo do pe", "language": "pt", "style": "BJJ"},
        ],
        "transitions": [
            {"from": "open-guard", "to": "leg-lock-finish", "type": "SUBMISSION"},
        ],
        "videos": [
            {
                "external_id": "vid00000013",
                "title": "Toehold Grips and Safe Pressure",
                "channel": "Lower Limb Study",
                "start_seconds": 20,
                "duration_seconds": 340,
                "language": "en",
                "is_primary": True,
            },
        ],
        "links": [
            {"to": "heel-hook", "relation": "VARIATION_OF"},
            {"to": "achilles-lock", "relation": "LEADS_TO"},
        ],
    },
    {
        "id": "tech-bow-and-arrow-choke",
        "slug": "bow-and-arrow-choke",
        "name": "Bow and Arrow Choke",
        "summary": "A back-control choke that uses the gi lapel around the neck while the legs stretch the body into a bow.",
        "description_md": "The bow and arrow stretches the opponent while one lapel edge cuts across the neck. "
                          "It is a natural follow-up when the rear naked choke is blocked by a tucked chin.\n\n"
                          "Hook the lapel with the choking hand and push the head away. "
                          "Extend one leg on the body while pulling the lapel to finish.",
        "difficulty": "INTERMEDIATE",
        "risk_level": "HIGH",
        "styles": ["BJJ"],
        "rule_sets": [
            {"code": "GENERAL", "legality": "LEGAL", "min_belt": "BLUE"},
            {"code": "IBJJF_GI", "legality": "LEGAL", "min_belt": "BLUE"},
            {"code": "ADCC", "legality": "LEGAL", "min_belt": "BLUE"},
            {"code": "ACADEMY", "legality": "LEGAL", "min_belt": "BLUE"},
        ],
        "mechanics": ["CHOKE", "SUBMISSION"],
        "steps": [
            "Secure back control with at least one hook.",
            "Feed the far lapel across the opponent's neck.",
            "Grip the opposite lapel edge.",
            "Place a shin or foot on the opponent's body.",
            "Push with the leg while pulling the lapel.",
        ],
        "aliases": [
            {"text": "Bow and arrow choke", "language": "en", "style": "BJJ"},
            {"text": "Estrangulamento arco e flecha", "language": "pt", "style": "BJJ"},
        ],
        "transitions": [
            {"from": "back-control", "to": "choke-finish", "type": "SUBMISSION"},
        ],
        "videos": [
            {
                "external_id": "vid00000014",
                "title": "Bow and Arrow Lapel Feeding",
                "channel": "Gi Details",
                "start_seconds": 45,
                "duration_seconds": 375,
                "language": "en",
                "is_primary": True,
            },
        ],
        "links": [
            {"to": "rear-naked-choke", "relation": "VARIATION_OF"},
            {"to": "back-control-seatbelt", "relation": "REQUIRES"},
        ],
    },
    {
        "id": "tech-darce-choke",
        "slug": "darce-choke",
        "name": "Darce Choke",
        "summary": "A head-and-arm choke from the front headlock that threads the far arm under the body and locks behind the back.",
        "description_md": "The darce surprises opponents who leave the head low after a shot. "
                          "Your near arm hooks the head while the far arm dives under the chest.\n\n"
                          "Clasp your hands on the far side of the ribs and squeeze your elbows together. "
                          "Do not pull straight back; drive your shoulder across the neck.",
        "difficulty": "INTERMEDIATE",
        "risk_level": "HIGH",
        "styles": ["BJJ", "CATCH", "ANY"],
        "rule_sets": [
            {"code": "GENERAL", "legality": "LEGAL", "min_belt": "BLUE"},
            {"code": "IBJJF_GI", "legality": "LEGAL", "min_belt": "PURPLE"},
            {"code": "IBJJF_NOGI", "legality": "LEGAL", "min_belt": "PURPLE"},
            {"code": "ADCC", "legality": "LEGAL", "min_belt": "BLUE"},
            {"code": "ACADEMY", "legality": "LEGAL", "min_belt": "BLUE"},
        ],
        "mechanics": ["CHOKE", "SUBMISSION", "CONTROL"],
        "steps": [
            "Catch the head in a front headlock.",
            "Hook the near leg or body with your outside leg.",
            "Thread your far arm under the opponent's chest.",
            "Clasp your hands behind their back.",
            "Squeeze your elbows and drive your shoulder across.",
        ],
        "aliases": [
            {"text": "Darce choke", "language": "en", "style": "ANY"},
            {"text": "Darce", "language": "pt", "style": "BJJ"},
        ],
        "transitions": [
            {"from": "front-headlock", "to": "choke-finish", "type": "SUBMISSION"},
            {"from": "clinch", "to": "choke-finish", "type": "SUBMISSION"},
        ],
        "videos": [
            {
                "external_id": "vid00000015",
                "title": "Darce Choke Threading Detail",
                "channel": "First Line Wrestling",
                "start_seconds": 10,
                "duration_seconds": 420,
                "language": "en",
                "is_primary": True,
            },
        ],
        "links": [
            {"to": "anaconda-choke", "relation": "VARIATION_OF"},
            {"to": "front-headlock-control", "relation": "REQUIRES"},
        ],
    },
    {
        "id": "tech-anaconda-choke",
        "slug": "anaconda-choke",
        "name": "Anaconda Choke",
        "summary": "A front-headlock choke that threads one arm through the near armpit and clamps the head under the body.",
        "description_md": "The anaconda is a cousin of the darce that attacks from the same headlock position. "
                          "The arm passes through the near side instead of diving under the far side.\n\n"
                          "Lock your hands behind the opponent's back and squeeze your knees together "
                          "to keep them from turning out.",
        "difficulty": "INTERMEDIATE",
        "risk_level": "HIGH",
        "styles": ["BJJ", "CATCH", "ANY"],
        "rule_sets": [
            {"code": "GENERAL", "legality": "LEGAL", "min_belt": "BLUE"},
            {"code": "IBJJF_GI", "legality": "LEGAL", "min_belt": "PURPLE"},
            {"code": "IBJJF_NOGI", "legality": "LEGAL", "min_belt": "PURPLE"},
            {"code": "ADCC", "legality": "LEGAL", "min_belt": "BLUE"},
            {"code": "ACADEMY", "legality": "LEGAL", "min_belt": "BLUE"},
        ],
        "mechanics": ["CHOKE", "SUBMISSION", "CONTROL"],
        "steps": [
            "Secure the head under your chest.",
            "Thread your arm through the near armpit.",
            "Wrap the far side of the torso.",
            "Lock your hands behind the opponent's back.",
            "Squeeze the elbows and drive the shoulder down.",
        ],
        "aliases": [
            {"text": "Anaconda choke", "language": "en", "style": "ANY"},
            {"text": "Anaconda", "language": "pt", "style": "BJJ"},
        ],
        "transitions": [
            {"from": "front-headlock", "to": "choke-finish", "type": "SUBMISSION"},
        ],
        "videos": [
            {
                "external_id": "vid00000016",
                "title": "Anaconda Choke from a Shot Defense",
                "channel": "Matcraft Labs",
                "start_seconds": 30,
                "duration_seconds": 390,
                "language": "en",
                "is_primary": True,
            },
        ],
        "links": [
            {"to": "darce-choke", "relation": "VARIATION_OF"},
            {"to": "brabo-choke", "relation": "LEADS_TO"},
        ],
    },
    {
        "id": "tech-gogoplata",
        "slug": "gogoplata",
        "name": "Gogoplata",
        "summary": "A guard submission that presses the shin into the neck while the foot hooks over the opponent's throat.",
        "description_md": "The gogoplata uses the foot as the choking edge, usually after a failed omoplata. "
                          "Flexibility and control of the head are both required.\n\n"
                          "Keep the opponent's arm trapped with your own leg so they cannot pull your foot away. "
                          "Pull the head down with your hands and press the shin downward.",
        "difficulty": "ADVANCED",
        "risk_level": "HIGH",
        "styles": ["BJJ"],
        "rule_sets": [
            {"code": "GENERAL", "legality": "LEGAL", "min_belt": "PURPLE"},
            {"code": "IBJJF_GI", "legality": "LEGAL", "min_belt": "BLACK"},
            {"code": "IBJJF_NOGI", "legality": "LEGAL", "min_belt": "BLACK"},
            {"code": "ADCC", "legality": "LEGAL", "min_belt": "BLACK"},
            {"code": "ACADEMY", "legality": "RESTRICTED", "min_belt": "PURPLE"},
        ],
        "mechanics": ["CHOKE", "SUBMISSION"],
        "steps": [
            "Trap the opponent's arm with your leg.",
            "Thread your foot behind the head.",
            "Hook the foot over the throat.",
            "Pull the head down with your hands.",
            "Press the shin into the neck to finish.",
        ],
        "aliases": [
            {"text": "Gogoplata", "language": "en", "style": "BJJ"},
            {"text": "Gogoplata", "language": "pt", "style": "BJJ"},
        ],
        "transitions": [
            {"from": "open-guard", "to": "choke-finish", "type": "SUBMISSION"},
        ],
        "videos": [],
        "links": [
            {"to": "omoplata", "relation": "LEADS_TO"},
            {"to": "triangle-choke", "relation": "VARIATION_OF"},
        ],
    },
    {
        "id": "tech-omoplata",
        "slug": "omoplata",
        "name": "Omoplata",
        "summary": "A shoulder lock made by swinging a leg over the opponent's arm and rolling them into a figure-four.",
        "description_md": "The omoplata begins like a triangle but swings the leg over the shoulder instead of "
                          "locking behind the head. It is both a submission and a sweep threat.\n\n"
                          "Control the opponent's near arm with your hands as you roll. "
                          "If they stand over the position, sit through and take the back.",
        "difficulty": "INTERMEDIATE",
        "risk_level": "MEDIUM",
        "styles": ["BJJ", "JUDO"],
        "rule_sets": [
            {"code": "GENERAL", "legality": "LEGAL", "min_belt": "BLUE"},
            {"code": "IBJJF_GI", "legality": "LEGAL", "min_belt": "BLUE"},
            {"code": "IBJJF_NOGI", "legality": "LEGAL", "min_belt": "BLUE"},
            {"code": "ADCC", "legality": "LEGAL", "min_belt": "BLUE"},
            {"code": "ACADEMY", "legality": "LEGAL", "min_belt": "BLUE"},
        ],
        "mechanics": ["JOINT_LOCK", "SUBMISSION", "SWEEP"],
        "steps": [
            "Break the opponent's posture in guard.",
            "Swing your leg over the opponent's shoulder.",
            "Hook the arm behind the calf.",
            "Roll over your shoulder and extend the leg.",
            "Pull the wrist up to finish the shoulder lock.",
        ],
        "aliases": [
            {"text": "Omoplata", "language": "en", "style": "BJJ"},
            {"text": "Omoplata", "language": "pt", "style": "BJJ"},
        ],
        "transitions": [
            {"from": "open-guard", "to": "joint-lock-finish", "type": "SUBMISSION"},
        ],
        "videos": [
            {
                "external_id": "vid00000017",
                "title": "Omoplata Entry and Roll Mechanics",
                "channel": "Grip and Lever",
                "start_seconds": 50,
                "duration_seconds": 450,
                "language": "en",
                "is_primary": True,
            },
        ],
        "links": [
            {"to": "omoplata-sweep", "relation": "LEADS_TO"},
            {"to": "gogoplata", "relation": "LEADS_TO"},
            {"to": "triangle-choke", "relation": "VARIATION_OF"},
        ],
    },
    {
        "id": "tech-brabo-choke",
        "slug": "brabo-choke",
        "name": "Brabo Choke",
        "summary": "A front-headlock choke that traps one arm while the forearm drives across the opponent's throat.",
        "description_md": "The brabo uses the arm trapped in the headlock as the choking tool. "
                          "It creates strong pressure when the opponent tries to pull their head free.\n\n"
                          "Clamp the trapped arm tight and slide your forearm under the chin. "
                          "Turn the opponent's head to the trapped side to close the space.",
        "difficulty": "INTERMEDIATE",
        "risk_level": "HIGH",
        "styles": ["BJJ", "CATCH"],
        "rule_sets": [
            {"code": "GENERAL", "legality": "LEGAL", "min_belt": "BLUE"},
            {"code": "IBJJF_GI", "legality": "LEGAL", "min_belt": "PURPLE"},
            {"code": "IBJJF_NOGI", "legality": "LEGAL", "min_belt": "PURPLE"},
            {"code": "ADCC", "legality": "LEGAL", "min_belt": "BLUE"},
            {"code": "ACADEMY", "legality": "LEGAL", "min_belt": "BLUE"},
        ],
        "mechanics": ["CHOKE", "SUBMISSION"],
        "steps": [
            "Catch the head and one arm in a front headlock.",
            "Clamp the trapped arm at the elbow.",
            "Slide your forearm across the throat.",
            "Lock your hands behind the opponent's neck.",
            "Turn their head toward the trapped arm.",
        ],
        "aliases": [
            {"text": "Brabo choke", "language": "en", "style": "ANY"},
            {"text": "Brabo", "language": "pt", "style": "BJJ"},
        ],
        "transitions": [
            {"from": "front-headlock", "to": "choke-finish", "type": "SUBMISSION"},
        ],
        "videos": [],
        "links": [
            {"to": "darce-choke", "relation": "VARIATION_OF"},
            {"to": "guillotine-choke", "relation": "LEADS_TO"},
        ],
    },
    {
        "id": "tech-achilles-lock",
        "slug": "achilles-lock",
        "name": "Achilles Lock",
        "summary": "An ankle lock that traps the foot against the chest and leveres the heel backward to stress the Achilles.",
        "description_md": "The achilles lock targets the ankle rather than the knee, making it a useful "
                          "companion to the heel hook in a leg-lock game.\n\n"
                          "Keep the foot placed and the heel seated in your armpit. "
                          "Extend your hips instead of pulling with the arms to keep the pressure steady.",
        "difficulty": "INTERMEDIATE",
        "risk_level": "HIGH",
        "styles": ["BJJ", "SAMBO"],
        "rule_sets": [
            {"code": "GENERAL", "legality": "LEGAL", "min_belt": "BLUE"},
            {"code": "IBJJF_GI", "legality": "LEGAL", "min_belt": "PURPLE"},
            {"code": "IBJJF_NOGI", "legality": "LEGAL", "min_belt": "PURPLE"},
            {"code": "ADCC", "legality": "LEGAL", "min_belt": "BLUE"},
            {"code": "ACADEMY", "legality": "LEGAL", "min_belt": "BLUE"},
        ],
        "mechanics": ["LEG_LOCK", "JOINT_LOCK", "SUBMISSION"],
        "steps": [
            "Control the leg and turn the foot over.",
            "Seat the heel in your armpit.",
            "Wrap your arms around the shin.",
            "Press the foot down with your chest.",
            "Extend your hips to finish.",
        ],
        "aliases": [
            {"text": "Achilles lock", "language": "en", "style": "ANY"},
            {"text": "Chave de Aquiles", "language": "pt", "style": "BJJ"},
        ],
        "transitions": [
            {"from": "open-guard", "to": "leg-lock-finish", "type": "SUBMISSION"},
        ],
        "videos": [
            {
                "external_id": "vid00000018",
                "title": "Achilles Lock Alignment Drill",
                "channel": "Lower Limb Study",
                "start_seconds": 0,
                "duration_seconds": 355,
                "language": "en",
                "is_primary": True,
            },
        ],
        "links": [
            {"to": "toehold", "relation": "LEADS_TO"},
            {"to": "heel-hook", "relation": "VARIATION_OF"},
        ],
    },
    {
        "id": "tech-kimura-from-side-control",
        "slug": "kimura-from-side-control",
        "name": "Kimura from Side Control",
        "summary": "A top-side kimura that uses chest pressure and an underhook to turn the shoulder while pinning the head.",
        "description_md": "This entry isolates the far arm before the opponent can frame. "
                          "Your head stays on their near shoulder so the figure-four cannot be broken.\n\n"
                          "Walk your knees away as you lift the arm. "
                          "If the opponent rolls toward you, switch to a pin rather than chasing the tap.",
        "difficulty": "BEGINNER",
        "risk_level": "MEDIUM",
        "styles": ["BJJ"],
        "rule_sets": [
            {"code": "GENERAL", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "IBJJF_GI", "legality": "LEGAL", "min_belt": "BLUE"},
            {"code": "IBJJF_NOGI", "legality": "LEGAL", "min_belt": "BLUE"},
            {"code": "ADCC", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "ACADEMY", "legality": "LEGAL", "min_belt": "WHITE"},
        ],
        "mechanics": ["JOINT_LOCK", "SUBMISSION", "CONTROL"],
        "steps": [
            "Pin the head with your chest.",
            "Underhook the far arm at the elbow.",
            "Grip your wrist to form the figure-four.",
            "Lift the trapped forearm upward.",
            "Rotate across the opponent's body.",
        ],
        "aliases": [
            {"text": "Kimura from side control", "language": "en", "style": "BJJ"},
            {"text": "Kimura no controle lateral", "language": "pt", "style": "BJJ"},
        ],
        "transitions": [
            {"from": "side-control", "to": "joint-lock-finish", "type": "SUBMISSION"},
        ],
        "videos": [],
        "links": [
            {"to": "kimura", "relation": "VARIATION_OF"},
            {"to": "side-control-pin", "relation": "REQUIRES"},
        ],
    },
    {
        "id": "tech-triangle-to-armbar",
        "slug": "triangle-to-armbar",
        "name": "Triangle to Armbar",
        "summary": "Release a locked triangle and regrip the isolated arm before the opponent can posture up.",
        "description_md": "When the triangle is stacked or the legs slip, the isolated arm is still available. "
                          "Post a foot on the hip and swing the legs down into an armbar.\n\n"
                          "Keep hold of the wrist throughout the change. "
                          "Letting go to adjust the legs gives the opponent a chance to pull the arm free.",
        "difficulty": "INTERMEDIATE",
        "risk_level": "MEDIUM",
        "styles": ["BJJ"],
        "rule_sets": [
            {"code": "GENERAL", "legality": "LEGAL", "min_belt": "BLUE"},
            {"code": "IBJJF_GI", "legality": "LEGAL", "min_belt": "BLUE"},
            {"code": "IBJJF_NOGI", "legality": "LEGAL", "min_belt": "BLUE"},
            {"code": "ADCC", "legality": "LEGAL", "min_belt": "BLUE"},
            {"code": "ACADEMY", "legality": "LEGAL", "min_belt": "BLUE"},
        ],
        "mechanics": ["JOINT_LOCK", "SUBMISSION", "TRANSITION"],
        "steps": [
            "Keep a firm grip on the isolated wrist.",
            "Post a foot against the opponent's hip.",
            "Uncross the triangle legs.",
            "Swing one leg over the opponent's head.",
            "Sit back and extend the arm.",
        ],
        "aliases": [
            {"text": "Triangle to armbar", "language": "en", "style": "BJJ"},
            {"text": "Triangulo para chave de braco", "language": "pt", "style": "BJJ"},
        ],
        "transitions": [
            {"from": "triangle-finish", "to": "armbar-finish", "type": "SUBMISSION"},
        ],
        "videos": [
            {
                "external_id": "vid00000019",
                "title": "Triangle to Armbar Chain",
                "channel": "Open Mat Archive",
                "start_seconds": 0,
                "duration_seconds": 330,
                "language": "en",
                "is_primary": True,
            },
        ],
        "links": [
            {"to": "triangle-choke", "relation": "FOLLOW_UP"},
            {"to": "closed-guard-armbar", "relation": "LEADS_TO"},
        ],
    },
    {
        "id": "tech-reverse-armbar",
        "slug": "reverse-armbar",
        "name": "Reverse Armbar",
        "summary": "An arm lock applied by turning over the opponent's arm from mount so the elbow bends the wrong way.",
        "description_md": "The reverse armbar attacks the elbow from the opposite side of a common mounted "
                          "armbar. It appears when the opponent turns away to protect the near arm.\n\n"
                          "Control the wrist tightly and keep your hips heavy. "
                          "This is a low-percentage finish if the opponent can turn into you, so drill the setup.",
        "difficulty": "ADVANCED",
        "risk_level": "HIGH",
        "styles": ["BJJ"],
        "rule_sets": [
            {"code": "GENERAL", "legality": "LEGAL", "min_belt": "PURPLE"},
            {"code": "IBJJF_GI", "legality": "LEGAL", "min_belt": "PURPLE"},
            {"code": "IBJJF_NOGI", "legality": "LEGAL", "min_belt": "PURPLE"},
            {"code": "ADCC", "legality": "LEGAL", "min_belt": "PURPLE"},
            {"code": "ACADEMY", "legality": "RESTRICTED", "min_belt": "PURPLE"},
        ],
        "mechanics": ["JOINT_LOCK", "SUBMISSION"],
        "steps": [
            "Force the opponent to turn away in mount.",
            "Reach under and trap the far wrist.",
            "Press the forearm against their own back.",
            "Clamp your knees around the upper arm.",
            "Lever the elbow upward to finish.",
        ],
        "aliases": [
            {"text": "Reverse armbar", "language": "en", "style": "BJJ"},
            {"text": "Chave de braco invertida", "language": "pt", "style": "BJJ"},
        ],
        "transitions": [
            {"from": "mount", "to": "armbar-finish", "type": "SUBMISSION"},
        ],
        "videos": [],
        "links": [
            {"to": "cross-body-armbar", "relation": "VARIATION_OF"},
        ],
    },
    {
        "id": "tech-cross-collar-choke",
        "slug": "cross-collar-choke",
        "name": "Cross Collar Choke",
        "summary": "A gi choke from closed guard using crossed lapel grips to press the collar edges into the neck.",
        "description_md": "The cross collar choke rewards grip fighting more than strength. "
                          "Get the first hand deep in the collar before clearing the opponent's defense.\n\n"
                          "Pull the lapels outward and drive the knuckles down. "
                          "Keep your feet on the hips so the opponent cannot simply lean forward.",
        "difficulty": "BEGINNER",
        "risk_level": "MEDIUM",
        "styles": ["BJJ"],
        "rule_sets": [
            {"code": "GENERAL", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "IBJJF_GI", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "ADCC", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "ACADEMY", "legality": "LEGAL", "min_belt": "WHITE"},
        ],
        "mechanics": ["CHOKE", "SUBMISSION"],
        "steps": [
            "Grip the far lapel deep at the neck.",
            "Clear the opponent's grip with your other hand.",
            "Grab the near lapel across the first grip.",
            "Place your feet against the hips.",
            "Pull both lapels and press the knuckles down.",
        ],
        "aliases": [
            {"text": "Cross collar choke", "language": "en", "style": "BJJ"},
            {"text": "Estrangulamento cruzado", "language": "pt", "style": "BJJ"},
            {"text": "Juji-jime", "language": "ja", "style": "JUDO"},
        ],
        "transitions": [
            {"from": "bottom-closed-guard", "to": "choke-finish", "type": "SUBMISSION"},
        ],
        "videos": [
            {
                "external_id": "vid00000020",
                "title": "Cross Collar Grip Depth",
                "channel": "Gi Details",
                "start_seconds": 0,
                "duration_seconds": 340,
                "language": "en",
                "is_primary": True,
            },
        ],
        "links": [
            {"to": "loop-choke", "relation": "VARIATION_OF"},
            {"to": "closed-guard-armbar", "relation": "LEADS_TO"},
        ],
    },
    {
        "id": "tech-loop-choke",
        "slug": "loop-choke",
        "name": "Loop Choke",
        "summary": "A gi choke that loops the lapel around the neck from the collar tie, catching the opponent as they pass.",
        "description_md": "The loop choke turns a simple collar tie into a surprise submission. "
                          "It is especially effective against opponents who drive forward with their head down.\n\n"
                          "Feed the lapel around the neck and step across their body. "
                          "Keep the grip tight while you drop your weight.",
        "difficulty": "INTERMEDIATE",
        "risk_level": "MEDIUM",
        "styles": ["BJJ"],
        "rule_sets": [
            {"code": "GENERAL", "legality": "LEGAL", "min_belt": "BLUE"},
            {"code": "IBJJF_GI", "legality": "LEGAL", "min_belt": "BLUE"},
            {"code": "ADCC", "legality": "LEGAL", "min_belt": "BLUE"},
            {"code": "ACADEMY", "legality": "LEGAL", "min_belt": "BLUE"},
        ],
        "mechanics": ["CHOKE", "SUBMISSION"],
        "steps": [
            "Establish a strong collar grip.",
            "Pull the opponent forward so their head drops.",
            "Wrap the lapel around the far side of the neck.",
            "Step across their body and sit through.",
            "Pull the lapel tight to finish.",
        ],
        "aliases": [
            {"text": "Loop choke", "language": "en", "style": "BJJ"},
            {"text": "Estrangulamento laco", "language": "pt", "style": "BJJ"},
        ],
        "transitions": [
            {"from": "closed-guard", "to": "choke-finish", "type": "SUBMISSION"},
        ],
        "videos": [
            {
                "external_id": "vid00000021",
                "title": "Loop Choke from a Collar Tie",
                "channel": "Gi Details",
                "start_seconds": 25,
                "duration_seconds": 365,
                "language": "en",
                "is_primary": True,
            },
        ],
        "links": [
            {"to": "cross-collar-choke", "relation": "VARIATION_OF"},
            {"to": "collar-drag", "relation": "LEADS_TO"},
        ],
    },
    {
        "id": "tech-reverse-triangle",
        "slug": "reverse-triangle",
        "name": "Reverse Triangle",
        "summary": "A leg choke applied from the bottom with the opponent's head inside a reversed triangle lock.",
        "description_md": "The reverse triangle attacks when the opponent leaves the head inside the guard "
                          "while posturing forward. It requires flexible hips and precise angle.\n\n"
                          "Do not cross the legs until the head is isolated. "
                          "Finish by pulling the head down and closing the legs behind the neck.",
        "difficulty": "ADVANCED",
        "risk_level": "HIGH",
        "styles": ["BJJ"],
        "rule_sets": [
            {"code": "GENERAL", "legality": "LEGAL", "min_belt": "PURPLE"},
            {"code": "IBJJF_GI", "legality": "LEGAL", "min_belt": "PURPLE"},
            {"code": "IBJJF_NOGI", "legality": "LEGAL", "min_belt": "PURPLE"},
            {"code": "ADCC", "legality": "LEGAL", "min_belt": "PURPLE"},
            {"code": "ACADEMY", "legality": "RESTRICTED", "min_belt": "PURPLE"},
        ],
        "mechanics": ["CHOKE", "SUBMISSION"],
        "steps": [
            "Pull the opponent's head down into your guard.",
            "Hook one leg behind the neck.",
            "Cross the other leg to form the reverse lock.",
            "Pull the head downward with both hands.",
            "Squeeze the legs and lift the hips.",
        ],
        "aliases": [
            {"text": "Reverse triangle", "language": "en", "style": "BJJ"},
            {"text": "Triangulo invertido", "language": "pt", "style": "BJJ"},
        ],
        "transitions": [
            {"from": "bottom-closed-guard", "to": "triangle-finish", "type": "SUBMISSION"},
        ],
        "videos": [],
        "links": [
            {"to": "triangle-choke", "relation": "VARIATION_OF"},
        ],
    },
    {
        "id": "tech-standing-guillotine",
        "slug": "standing-guillotine",
        "name": "Standing Guillotine",
        "summary": "A front-headlock choke finished on the feet by locking the hands under the chin and stepping aside.",
        "description_md": "The standing version catches a shot before the opponent can pull guard. "
                          "The head stays pinned in the armpit while the legs keep a strong base.\n\n"
                          "Avoid leaning too far back. Step to the outside and squeeze the arms "
                          "as the opponent's posture collapses.",
        "difficulty": "INTERMEDIATE",
        "risk_level": "HIGH",
        "styles": ["BJJ", "CATCH", "ANY"],
        "rule_sets": [
            {"code": "GENERAL", "legality": "LEGAL", "min_belt": "BLUE"},
            {"code": "IBJJF_GI", "legality": "LEGAL", "min_belt": "BLUE"},
            {"code": "IBJJF_NOGI", "legality": "LEGAL", "min_belt": "BLUE"},
            {"code": "ADCC", "legality": "LEGAL", "min_belt": "BLUE"},
            {"code": "ACADEMY", "legality": "LEGAL", "min_belt": "BLUE"},
        ],
        "mechanics": ["CHOKE", "SUBMISSION", "TAKEDOWN"],
        "steps": [
            "Catch the opponent's head as they shoot.",
            "Clamp the head inside your armpit.",
            "Lock your hands beneath the chin.",
            "Step to the outside of their stance.",
            "Squeeze and lean back to finish.",
        ],
        "aliases": [
            {"text": "Standing guillotine", "language": "en", "style": "ANY"},
            {"text": "Guilhotina em pe", "language": "pt", "style": "BJJ"},
        ],
        "transitions": [
            {"from": "standing", "to": "choke-finish", "type": "SUBMISSION"},
            {"from": "clinch", "to": "choke-finish", "type": "SUBMISSION"},
        ],
        "videos": [
            {
                "external_id": "vid00000022",
                "title": "Standing Guillotine Base and Finish",
                "channel": "First Line Wrestling",
                "start_seconds": 0,
                "duration_seconds": 370,
                "language": "en",
                "is_primary": True,
            },
        ],
        "links": [
            {"to": "guillotine-choke", "relation": "VARIATION_OF"},
            {"to": "snap-down", "relation": "LEADS_TO"},
        ],
    },
    {
        "id": "tech-scissor-sweep",
        "slug": "scissor-sweep",
        "name": "Scissor Sweep",
        "summary": "A closed-guard sweep that uses a shin across the torso and a scissoring leg to topple the opponent.",
        "description_md": "The scissor sweep teaches the fundamental idea of using the legs instead of the arms. "
                          "One leg crosses the belly while the other hooks behind the knee.\n\n"
                          "Pull with the collar arm and push with the shin at the same time. "
                          "The opponent's posted hand is what makes the sweep possible.",
        "difficulty": "BEGINNER",
        "risk_level": "LOW",
        "styles": ["BJJ", "JUDO"],
        "rule_sets": [
            {"code": "GENERAL", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "IBJJF_GI", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "IBJJF_NOGI", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "ADCC", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "ACADEMY", "legality": "LEGAL", "min_belt": "WHITE"},
        ],
        "mechanics": ["SWEEP", "TRANSITION"],
        "steps": [
            "Break the opponent's posture.",
            "Place one shin across their abdomen.",
            "Hook the other leg behind their knee.",
            "Pull with the collar grip and push with the shin.",
            "Turn your body and come up on top.",
        ],
        "aliases": [
            {"text": "Scissor sweep", "language": "en", "style": "BJJ"},
            {"text": "Raspagem com tesoura", "language": "pt", "style": "BJJ"},
        ],
        "transitions": [
            {"from": "bottom-closed-guard", "to": "open-guard", "type": "SWEEP"},
        ],
        "videos": [
            {
                "external_id": "vid00000023",
                "title": "Scissor Sweep Timing and Angles",
                "channel": "Blue Belt Notes",
                "start_seconds": 0,
                "duration_seconds": 320,
                "language": "en",
                "is_primary": True,
            },
        ],
        "links": [
            {"to": "flower-sweep", "relation": "VARIATION_OF"},
            {"to": "closed-guard-armbar", "relation": "LEADS_TO"},
        ],
    },
    {
        "id": "tech-flower-sweep",
        "slug": "flower-sweep",
        "name": "Flower Sweep",
        "summary": "A closed-guard sweep that lifts the opponent's arm overhead and rotates under them to the mount.",
        "description_md": "The flower sweep punishes an opponent who keeps an arm extended. "
                          "Raise the arm high, slide your hips underneath, and turn your body.\n\n"
                          "Keep the leg hooked behind the back as you rotate. "
                          "Finish seated on top rather than stopping halfway.",
        "difficulty": "BEGINNER",
        "risk_level": "LOW",
        "styles": ["BJJ"],
        "rule_sets": [
            {"code": "GENERAL", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "IBJJF_GI", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "IBJJF_NOGI", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "ADCC", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "ACADEMY", "legality": "LEGAL", "min_belt": "WHITE"},
        ],
        "mechanics": ["SWEEP", "TRANSITION"],
        "steps": [
            "Grip the opponent's wrist and lift their arm.",
            "Place a foot on the hip to create space.",
            "Slide your hips under their center.",
            "Hook a leg behind their back.",
            "Rotate and settle into mount.",
        ],
        "aliases": [
            {"text": "Flower sweep", "language": "en", "style": "BJJ"},
            {"text": "Raspagem da flor", "language": "pt", "style": "BJJ"},
        ],
        "transitions": [
            {"from": "bottom-closed-guard", "to": "mount", "type": "SWEEP"},
        ],
        "videos": [
            {
                "external_id": "vid00000024",
                "title": "Flower Sweep Underhook Path",
                "channel": "Grip and Lever",
                "start_seconds": 15,
                "duration_seconds": 335,
                "language": "en",
                "is_primary": True,
            },
        ],
        "links": [
            {"to": "scissor-sweep", "relation": "VARIATION_OF"},
            {"to": "mount-maintenance", "relation": "FOLLOW_UP"},
        ],
    },
    {
        "id": "tech-butterfly-sweep",
        "slug": "butterfly-sweep",
        "name": "Butterfly Sweep",
        "summary": "A seated-guard sweep that lifts the opponent with both heel hooks and tips them sideways.",
        "description_md": "The butterfly sweep uses the legs as a pair of levers under the thighs. "
                          "It works best when the opponent's weight is committed forward.\n\n"
                          "Pull the opponent across with the arms while lifting with the hooks. "
                          "Turn your head away from the direction of the sweep.",
        "difficulty": "BEGINNER",
        "risk_level": "LOW",
        "styles": ["BJJ", "ANY"],
        "rule_sets": [
            {"code": "GENERAL", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "IBJJF_GI", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "IBJJF_NOGI", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "ADCC", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "ACADEMY", "legality": "LEGAL", "min_belt": "WHITE"},
        ],
        "mechanics": ["SWEEP", "TRANSITION"],
        "steps": [
            "Insert both heels inside the opponent's thighs.",
            "Clamp the heels and post your hands.",
            "Pull the opponent's torso across you.",
            "Lift with both legs at once.",
            "Turn over and land on top.",
        ],
        "aliases": [
            {"text": "Butterfly sweep", "language": "en", "style": "BJJ"},
            {"text": "Raspagem de borboleta", "language": "pt", "style": "BJJ"},
        ],
        "transitions": [
            {"from": "butterfly-guard", "to": "mount", "type": "SWEEP"},
        ],
        "videos": [
            {
                "external_id": "vid00000025",
                "title": "Butterfly Sweep Lever Timing",
                "channel": "Matcraft Labs",
                "start_seconds": 0,
                "duration_seconds": 300,
                "language": "en",
                "is_primary": True,
            },
        ],
        "links": [
            {"to": "tripod-sweep", "relation": "VARIATION_OF"},
            {"to": "guard-recovery", "relation": "COUNTERED_BY"},
        ],
    },
    {
        "id": "tech-sit-up-sweep",
        "slug": "sit-up-sweep",
        "name": "Sit-Up Sweep",
        "summary": "An open-guard sweep that sits up to a kneeling base and pushes the opponent over with hand and shin pressure.",
        "description_md": "The sit-up sweep turns a passive guard into an active push. "
                          "Shrimp your hips away, sit through, and drive the opponent's shoulder.\n\n"
                          "Keep your head off the center line. "
                          "If the opponent resists, re-establish the guard instead of muscling the sweep.",
        "difficulty": "BEGINNER",
        "risk_level": "LOW",
        "styles": ["BJJ", "ANY"],
        "rule_sets": [
            {"code": "GENERAL", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "IBJJF_GI", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "IBJJF_NOGI", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "ADCC", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "ACADEMY", "legality": "LEGAL", "min_belt": "WHITE"},
        ],
        "mechanics": ["SWEEP", "TRANSITION"],
        "steps": [
            "Pummel a hand under the opponent's arm.",
            "Shrimp your hips away from their pressure.",
            "Sit up onto a kneeling base.",
            "Place a shin against their thigh.",
            "Push their shoulder and topple them.",
        ],
        "aliases": [
            {"text": "Sit-up sweep", "language": "en", "style": "BJJ"},
            {"text": "Raspagem sentada", "language": "pt", "style": "BJJ"},
        ],
        "transitions": [
            {"from": "bottom-open-guard", "to": "standing", "type": "SWEEP"},
        ],
        "videos": [],
        "links": [
            {"to": "butterfly-sweep", "relation": "VARIATION_OF"},
            {"to": "tripod-sweep", "relation": "FOLLOW_UP"},
        ],
    },
    {
        "id": "tech-tripod-sweep",
        "slug": "tripod-sweep",
        "name": "Tripod Sweep",
        "summary": "A seated-guard sweep that kicks the opponent's planted foot while pushing them across with the hands.",
        "description_md": "The tripod sweep attacks a straight, committed stance. "
                          "One foot hooks the ankle while the hands pull the upper body off balance.\n\n"
                          "Keep your own base wide so you do not fall during the exchange. "
                          "Finish by standing over the opponent rather than falling into guard.",
        "difficulty": "BEGINNER",
        "risk_level": "LOW",
        "styles": ["BJJ", "JUDO"],
        "rule_sets": [
            {"code": "GENERAL", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "IBJJF_GI", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "IBJJF_NOGI", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "ADCC", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "ACADEMY", "legality": "LEGAL", "min_belt": "WHITE"},
        ],
        "mechanics": ["SWEEP", "TAKEDOWN"],
        "steps": [
            "Establish two hand grips on the torso.",
            "Hook the opponent's ankle with your foot.",
            "Pull them forward and slightly across.",
            "Kick their planted foot sideways.",
            "Stand through into top position.",
        ],
        "aliases": [
            {"text": "Tripod sweep", "language": "en", "style": "BJJ"},
            {"text": "Raspagem tripode", "language": "pt", "style": "BJJ"},
        ],
        "transitions": [
            {"from": "seated-guard", "to": "standing", "type": "SWEEP"},
        ],
        "videos": [
            {
                "external_id": "vid00000026",
                "title": "Tripod Sweep Against a Square Stance",
                "channel": "Blue Belt Notes",
                "start_seconds": 0,
                "duration_seconds": 315,
                "language": "en",
                "is_primary": True,
            },
        ],
        "links": [
            {"to": "butterfly-sweep", "relation": "VARIATION_OF"},
            {"to": "de-lariva-sweep", "relation": "LEADS_TO"},
        ],
    },
    {
        "id": "tech-de-lariva-sweep",
        "slug": "de-lariva-sweep",
        "name": "De La Riva Sweep",
        "summary": "A hooked-leg sweep that uses the De La Riva hook and a sleeve grip to tip the opponent forward.",
        "description_md": "The De La Riva sweep relies on the hook behind the leg and a pull on the sleeve. "
                          "It is a core gi guard technique for blue belts.\n\n"
                          "Keep the hooked foot active and pull the opponent's head down. "
                          "Release the hook only once you are standing over them.",
        "difficulty": "INTERMEDIATE",
        "risk_level": "LOW",
        "styles": ["BJJ"],
        "rule_sets": [
            {"code": "GENERAL", "legality": "LEGAL", "min_belt": "BLUE"},
            {"code": "IBJJF_GI", "legality": "LEGAL", "min_belt": "BLUE"},
            {"code": "ADCC", "legality": "LEGAL", "min_belt": "BLUE"},
            {"code": "ACADEMY", "legality": "LEGAL", "min_belt": "BLUE"},
        ],
        "mechanics": ["SWEEP", "TRANSITION"],
        "steps": [
            "Secure a sleeve grip and hook behind the leg.",
            "Point your knee toward the mat.",
            "Pull the sleeve to break their posture.",
            "Hook the near ankle with your free foot.",
            "Lift and turn the opponent over.",
        ],
        "aliases": [
            {"text": "De La Riva sweep", "language": "en", "style": "BJJ"},
            {"text": "Raspagem de De La Riva", "language": "pt", "style": "BJJ"},
        ],
        "transitions": [
            {"from": "de-lariva-guard", "to": "standing", "type": "SWEEP"},
        ],
        "videos": [
            {
                "external_id": "vid00000027",
                "title": "De La Riva Sweep Hook Mechanics",
                "channel": "Gi Details",
                "start_seconds": 20,
                "duration_seconds": 430,
                "language": "en",
                "is_primary": True,
            },
        ],
        "links": [
            {"to": "spider-guard-sweep", "relation": "VARIATION_OF"},
            {"to": "heel-hook", "relation": "LEADS_TO"},
        ],
    },
    {
        "id": "tech-spider-guard-sweep",
        "slug": "spider-guard-sweep",
        "name": "Spider Guard Sweep",
        "summary": "A sleeve-and-foot sweep that extends the opponent's arms, then lifts or trips them off balance.",
        "description_md": "Spider guard creates distance with the feet on the biceps. "
                          "Once the arms are extended, a push or pull on the sleeves topples the opponent.\n\n"
                          "Keep the feet on the arms rather than the body. "
                          "When one sleeve is released, immediately change to a lasso or a back take.",
        "difficulty": "INTERMEDIATE",
        "risk_level": "LOW",
        "styles": ["BJJ"],
        "rule_sets": [
            {"code": "GENERAL", "legality": "LEGAL", "min_belt": "BLUE"},
            {"code": "IBJJF_GI", "legality": "LEGAL", "min_belt": "BLUE"},
            {"code": "ADCC", "legality": "LEGAL", "min_belt": "BLUE"},
            {"code": "ACADEMY", "legality": "LEGAL", "min_belt": "BLUE"},
        ],
        "mechanics": ["SWEEP", "TRANSITION"],
        "steps": [
            "Grip both sleeves.",
            "Place both feet on the opponent's biceps.",
            "Push one arm away and pull the other.",
            "Hook the near leg as they step.",
            "Lift and roll them to the mat.",
        ],
        "aliases": [
            {"text": "Spider guard sweep", "language": "en", "style": "BJJ"},
            {"text": "Raspagem de guarda aranha", "language": "pt", "style": "BJJ"},
        ],
        "transitions": [
            {"from": "spider-guard", "to": "standing", "type": "SWEEP"},
        ],
        "videos": [
            {
                "external_id": "vid00000028",
                "title": "Spider Guard Sweep Angles",
                "channel": "Grip and Lever",
                "start_seconds": 0,
                "duration_seconds": 400,
                "language": "en",
                "is_primary": True,
            },
        ],
        "links": [
            {"to": "lasso-sweep", "relation": "LEADS_TO"},
            {"to": "de-lariva-sweep", "relation": "VARIATION_OF"},
        ],
    },
    {
        "id": "tech-lasso-sweep",
        "slug": "lasso-sweep",
        "name": "Lasso Sweep",
        "summary": "A gi sweep that wraps a leg over a sleeveed arm, breaks posture, and trips the opponent over.",
        "description_md": "The lasso uses the leg like a rope to control an arm and pull the opponent down. "
                          "It is a natural follow-up when a spider-guard foot is knocked away.\n\n"
                          "Keep the lassoed arm close to your body. "
                          "Release the lock only after you have established a hook or a back take.",
        "difficulty": "INTERMEDIATE",
        "risk_level": "LOW",
        "styles": ["BJJ"],
        "rule_sets": [
            {"code": "GENERAL", "legality": "LEGAL", "min_belt": "BLUE"},
            {"code": "IBJJF_GI", "legality": "LEGAL", "min_belt": "BLUE"},
            {"code": "ADCC", "legality": "LEGAL", "min_belt": "BLUE"},
            {"code": "ACADEMY", "legality": "LEGAL", "min_belt": "BLUE"},
        ],
        "mechanics": ["SWEEP", "TRANSITION"],
        "steps": [
            "Catch a sleeve and wrap your leg over the arm.",
            "Pull the sleeve to collapse their posture.",
            "Place your free foot on the hip or thigh.",
            "Hook the near leg as they step.",
            "Pull them over and stand through.",
        ],
        "aliases": [
            {"text": "Lasso sweep", "language": "en", "style": "BJJ"},
            {"text": "Raspagem de laco", "language": "pt", "style": "BJJ"},
        ],
        "transitions": [
            {"from": "lasso-guard", "to": "standing", "type": "SWEEP"},
        ],
        "videos": [],
        "links": [
            {"to": "spider-guard-sweep", "relation": "FOLLOW_UP"},
            {"to": "overhook-back-take", "relation": "LEADS_TO"},
        ],
    },
    {
        "id": "tech-half-guard-underhook-sweep",
        "slug": "half-guard-underhook-sweep",
        "name": "Half Guard Underhook Sweep",
        "summary": "A half-guard sweep that wins the underhook, sits through, and turns the opponent over their trapped leg.",
        "description_md": "Winning the underhook is the prerequisite for most half-guard offense. "
                          "From there, sit through on your hip and turn the opponent over the trapped leg.\n\n"
                          "Keep your head high and your elbows tight. "
                          "If the opponent re-pummels, return to a frame instead of forcing the sweep.",
        "difficulty": "BEGINNER",
        "risk_level": "LOW",
        "styles": ["BJJ", "ANY"],
        "rule_sets": [
            {"code": "GENERAL", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "IBJJF_GI", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "IBJJF_NOGI", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "ADCC", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "ACADEMY", "legality": "LEGAL", "min_belt": "WHITE"},
        ],
        "mechanics": ["SWEEP", "TRANSITION"],
        "steps": [
            "Win an underhook with your near arm.",
            "Clamp the trapped leg with your knees.",
            "Sit your hips through underneath.",
            "Turn your chest toward the opponent.",
            "Tip them over and come up on top.",
        ],
        "aliases": [
            {"text": "Half guard underhook sweep", "language": "en", "style": "BJJ"},
            {"text": "Raspagem com gancho na meia guarda", "language": "pt", "style": "BJJ"},
        ],
        "transitions": [
            {"from": "bottom-half-guard", "to": "mount", "type": "SWEEP"},
        ],
        "videos": [
            {
                "external_id": "vid00000029",
                "title": "Half Guard Underhook Sweep Sequence",
                "channel": "Matcraft Labs",
                "start_seconds": 15,
                "duration_seconds": 350,
                "language": "en",
                "is_primary": True,
            },
        ],
        "links": [
            {"to": "half-guard-frame-escape", "relation": "FOLLOW_UP"},
            {"to": "kneebar", "relation": "LEADS_TO"},
        ],
    },
    {
        "id": "tech-kimura-sweep",
        "slug": "kimura-sweep",
        "name": "Kimura Sweep",
        "summary": "A guard sweep that uses the kimura grip as a handle to tip the opponent and stand through.",
        "description_md": "The kimura grip gives the guard player a secure handle on the opponent's arm. "
                          "Pull the grip across while swinging the legs underneath.\n\n"
                          "Release the figure-four as you pass the legs, or the angle becomes awkward. "
                          "Be ready to finish on the arm if they post.",
        "difficulty": "INTERMEDIATE",
        "risk_level": "MEDIUM",
        "styles": ["BJJ"],
        "rule_sets": [
            {"code": "GENERAL", "legality": "LEGAL", "min_belt": "BLUE"},
            {"code": "IBJJF_GI", "legality": "LEGAL", "min_belt": "BLUE"},
            {"code": "IBJJF_NOGI", "legality": "LEGAL", "min_belt": "BLUE"},
            {"code": "ADCC", "legality": "LEGAL", "min_belt": "BLUE"},
            {"code": "ACADEMY", "legality": "LEGAL", "min_belt": "BLUE"},
        ],
        "mechanics": ["SWEEP", "JOINT_LOCK", "TRANSITION"],
        "steps": [
            "Catch the opponent's arm in a kimura grip.",
            "Pull their shoulder forward and across.",
            "Shrimp your hips to the side.",
            "Swing your legs under their center.",
            "Release the grip and stand through.",
        ],
        "aliases": [
            {"text": "Kimura sweep", "language": "en", "style": "BJJ"},
            {"text": "Raspagem com kimura", "language": "pt", "style": "BJJ"},
        ],
        "transitions": [
            {"from": "bottom-closed-guard", "to": "open-guard", "type": "SWEEP"},
        ],
        "videos": [
            {
                "external_id": "vid00000030",
                "title": "Kimura Guard Sweep Entry",
                "channel": "Shoulder Line",
                "start_seconds": 0,
                "duration_seconds": 380,
                "language": "en",
                "is_primary": True,
            },
        ],
        "links": [
            {"to": "kimura", "relation": "LEADS_TO"},
            {"to": "flower-sweep", "relation": "VARIATION_OF"},
        ],
    },
    {
        "id": "tech-omoplata-sweep",
        "slug": "omoplata-sweep",
        "name": "Omoplata Sweep",
        "summary": "Use the omoplata position as a lever to roll the opponent over before they can turn out of the lock.",
        "description_md": "When the opponent postures over an omoplata, their balance is poor. "
                          "Pull the trapped arm and roll your body to bring them over.\n\n"
                          "Keep your leg wrapped around the arm during the roll. "
                          "Finish in a dominant position or return to the submission.",
        "difficulty": "INTERMEDIATE",
        "risk_level": "MEDIUM",
        "styles": ["BJJ"],
        "rule_sets": [
            {"code": "GENERAL", "legality": "LEGAL", "min_belt": "BLUE"},
            {"code": "IBJJF_GI", "legality": "LEGAL", "min_belt": "BLUE"},
            {"code": "IBJJF_NOGI", "legality": "LEGAL", "min_belt": "BLUE"},
            {"code": "ADCC", "legality": "LEGAL", "min_belt": "BLUE"},
            {"code": "ACADEMY", "legality": "LEGAL", "min_belt": "BLUE"},
        ],
        "mechanics": ["SWEEP", "JOINT_LOCK", "TRANSITION"],
        "steps": [
            "Lock the omoplata around the opponent's arm.",
            "Pull the trapped wrist toward you.",
            "Turn your body perpendicular to theirs.",
            "Roll them over the trapped shoulder.",
            "Land on top and release the leg.",
        ],
        "aliases": [
            {"text": "Omoplata sweep", "language": "en", "style": "BJJ"},
            {"text": "Raspagem de omoplata", "language": "pt", "style": "BJJ"},
        ],
        "transitions": [
            {"from": "open-guard", "to": "standing", "type": "SWEEP"},
        ],
        "videos": [],
        "links": [
            {"to": "omoplata", "relation": "FOLLOW_UP"},
            {"to": "gogoplata", "relation": "LEADS_TO"},
        ],
    },
    {
        "id": "tech-arm-drag",
        "slug": "arm-drag",
        "name": "Arm Drag",
        "summary": "Pull the opponent's arm across their body to steal their back or create a guard sweep opening.",
        "description_md": "The arm drag changes the angle of engagement in a single motion. "
                          "Catch the wrist, pull across, and move your body to the open side.\n\n"
                          "Do not rely on arm strength: use a change of level and your feet to get behind the arm.",
        "difficulty": "BEGINNER",
        "risk_level": "LOW",
        "styles": ["BJJ", "ANY"],
        "rule_sets": [
            {"code": "GENERAL", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "IBJJF_GI", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "IBJJF_NOGI", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "ADCC", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "ACADEMY", "legality": "LEGAL", "min_belt": "WHITE"},
        ],
        "mechanics": ["CONTROL", "SWEEP", "TRANSITION"],
        "steps": [
            "Catch the opponent's wrist.",
            "Pull their arm across their own body.",
            "Step to the open side.",
            "Pummel your other arm under theirs.",
            "Take the back or sweep as they turn.",
        ],
        "aliases": [
            {"text": "Arm drag", "language": "en", "style": "ANY"},
            {"text": "Arrasto de braco", "language": "pt", "style": "BJJ"},
        ],
        "transitions": [
            {"from": "bottom-closed-guard", "to": "open-guard", "type": "SWEEP"},
            {"from": "clinch", "to": "back-control", "type": "TAKEDOWN"},
        ],
        "videos": [
            {
                "external_id": "vid00000031",
                "title": "Arm Drag Angle Change Drill",
                "channel": "First Line Wrestling",
                "start_seconds": 0,
                "duration_seconds": 300,
                "language": "en",
                "is_primary": True,
            },
        ],
        "links": [
            {"to": "overhook-back-take", "relation": "LEADS_TO"},
            {"to": "collar-drag", "relation": "VARIATION_OF"},
        ],
    },
    {
        "id": "tech-collar-drag",
        "slug": "collar-drag",
        "name": "Collar Drag",
        "summary": "A gi takedown that pulls the opponent's collar across and runs behind them as they follow the grip.",
        "description_md": "The collar drag uses the opponent's forward reaction against them. "
                          "Pull across their body and change level as their feet follow the grip.\n\n"
                          "Keep the elbow tight to your ribs. "
                          "If they resist the pull, switch to a tripod sweep or a back take.",
        "difficulty": "INTERMEDIATE",
        "risk_level": "LOW",
        "styles": ["BJJ"],
        "rule_sets": [
            {"code": "GENERAL", "legality": "LEGAL", "min_belt": "BLUE"},
            {"code": "IBJJF_GI", "legality": "LEGAL", "min_belt": "BLUE"},
            {"code": "ADCC", "legality": "LEGAL", "min_belt": "BLUE"},
            {"code": "ACADEMY", "legality": "LEGAL", "min_belt": "BLUE"},
        ],
        "mechanics": ["TAKEDOWN", "CONTROL", "TRANSITION"],
        "steps": [
            "Establish a deep collar grip.",
            "Pull the collar across the opponent's body.",
            "Drop your level and step behind them.",
            "Block their near leg with your body.",
            "Finish the takedown and establish position.",
        ],
        "aliases": [
            {"text": "Collar drag", "language": "en", "style": "BJJ"},
            {"text": "Arrasto de lapela", "language": "pt", "style": "BJJ"},
        ],
        "transitions": [
            {"from": "seated-guard", "to": "standing", "type": "TAKEDOWN"},
            {"from": "standing", "to": "back-control", "type": "TAKEDOWN"},
        ],
        "videos": [
            {
                "external_id": "vid00000032",
                "title": "Collar Drag from Seated Guard",
                "channel": "Gi Details",
                "start_seconds": 10,
                "duration_seconds": 365,
                "language": "en",
                "is_primary": True,
            },
        ],
        "links": [
            {"to": "arm-drag", "relation": "VARIATION_OF"},
            {"to": "loop-choke", "relation": "LEADS_TO"},
        ],
    },
    {
        "id": "tech-collar-and-sleeve-sweep",
        "slug": "collar-and-sleeve-sweep",
        "name": "Collar and Sleeve Sweep",
        "summary": "A closed-guard gi sweep that pulls the collar and sleeve to topple the opponent while scissoring the legs.",
        "description_md": "This sweep combines two grips so the opponent cannot defend both at once. "
                          "Pull the collar down and the sleeve across as the legs scissor.\n\n"
                          "Keep your feet active on the hips. "
                          "Once they post, use the posted arm as the handle for the sweep.",
        "difficulty": "BEGINNER",
        "risk_level": "LOW",
        "styles": ["BJJ"],
        "rule_sets": [
            {"code": "GENERAL", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "IBJJF_GI", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "ADCC", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "ACADEMY", "legality": "LEGAL", "min_belt": "WHITE"},
        ],
        "mechanics": ["SWEEP", "TRANSITION"],
        "steps": [
            "Secure a collar grip and a sleeve grip.",
            "Break their posture by pulling both grips.",
            "Place a shin across their body.",
            "Pull the collar while driving the shin.",
            "Turn through and take top position.",
        ],
        "aliases": [
            {"text": "Collar and sleeve sweep", "language": "en", "style": "BJJ"},
            {"text": "Raspagem de lapela e manga", "language": "pt", "style": "BJJ"},
        ],
        "transitions": [
            {"from": "bottom-closed-guard", "to": "standing", "type": "SWEEP"},
        ],
        "videos": [
            {
                "external_id": "vid00000033",
                "title": "Collar and Sleeve Sweep Timing",
                "channel": "Gi Details",
                "start_seconds": 0,
                "duration_seconds": 330,
                "language": "en",
                "is_primary": True,
            },
        ],
        "links": [
            {"to": "scissor-sweep", "relation": "VARIATION_OF"},
            {"to": "cross-collar-choke", "relation": "LEADS_TO"},
        ],
    },
    {
        "id": "tech-torreando-pass",
        "slug": "torreando-pass",
        "name": "Torreando Pass",
        "summary": "A guard pass that grips the trousers or lapels and runs around the opponent's legs to turn their guard.",
        "description_md": "The torreando, or bullfight pass, beats guards that rely on hooks by moving sideways. "
                          "Grip below the knees and push the legs to one side.\n\n"
                          "Keep your elbows close and your head up. "
                          "If the opponent sits up, change to a knee cut rather than fighting their posture.",
        "difficulty": "BEGINNER",
        "risk_level": "LOW",
        "styles": ["BJJ"],
        "rule_sets": [
            {"code": "GENERAL", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "IBJJF_GI", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "ADCC", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "ACADEMY", "legality": "LEGAL", "min_belt": "WHITE"},
        ],
        "mechanics": ["PASS", "CONTROL"],
        "steps": [
            "Grip both pant legs at the knees.",
            "Stand tall and push the legs to one side.",
            "Step around the opponent's guard.",
            "Keep your knees bent and base wide.",
            "Drop into side control.",
        ],
        "aliases": [
            {"text": "Torreando pass", "language": "en", "style": "BJJ"},
            {"text": "Passagem torreando", "language": "pt", "style": "BJJ"},
            {"text": "Bullfight pass", "language": "en", "style": "BJJ"},
        ],
        "transitions": [
            {"from": "open-guard", "to": "side-control", "type": "PASS"},
        ],
        "videos": [
            {
                "external_id": "vid00000034",
                "title": "Torreando Pass Footwork",
                "channel": "Guard Lab",
                "start_seconds": 0,
                "duration_seconds": 345,
                "language": "en",
                "is_primary": True,
            },
        ],
        "links": [
            {"to": "knee-cut-pass", "relation": "LEADS_TO"},
            {"to": "leg-drag-pass", "relation": "VARIATION_OF"},
        ],
    },
    {
        "id": "tech-knee-cut-pass",
        "slug": "knee-cut-pass",
        "name": "Knee Cut Pass",
        "summary": "A guard pass that drives the knee through the gap between the opponent's legs while controlling the head.",
        "description_md": "The knee cut punishes a guard with a high knee shield. "
                          "Clear the shield with an underhook, then drive the knee to the mat on the far side.\n\n"
                          "Your head should stay on the opponent's chest, not hanging low between the legs. "
                          "Finish by turning the corner into side control.",
        "difficulty": "BEGINNER",
        "risk_level": "LOW",
        "styles": ["BJJ", "ANY"],
        "rule_sets": [
            {"code": "GENERAL", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "IBJJF_GI", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "IBJJF_NOGI", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "ADCC", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "ACADEMY", "legality": "LEGAL", "min_belt": "WHITE"},
        ],
        "mechanics": ["PASS", "CONTROL"],
        "steps": [
            "Win an underhook on the near side.",
            "Clear the opponent's knee shield.",
            "Thread your knee through the open space.",
            "Plant the knee on the mat beside their hip.",
            "Turn the corner and settle into side control.",
        ],
        "aliases": [
            {"text": "Knee cut pass", "language": "en", "style": "BJJ"},
            {"text": "Passagem com o joelho", "language": "pt", "style": "BJJ"},
        ],
        "transitions": [
            {"from": "open-guard", "to": "side-control", "type": "PASS"},
            {"from": "half-guard", "to": "side-control", "type": "PASS"},
        ],
        "videos": [
            {
                "external_id": "vid00000035",
                "title": "Knee Cut Pass Clearing the Shield",
                "channel": "Guard Lab",
                "start_seconds": 20,
                "duration_seconds": 420,
                "language": "en",
                "is_primary": True,
            },
        ],
        "links": [
            {"to": "torreando-pass", "relation": "FOLLOW_UP"},
            {"to": "side-control-pin", "relation": "LEADS_TO"},
        ],
    },
    {
        "id": "tech-over-under-pass",
        "slug": "over-under-pass",
        "name": "Over-Under Pass",
        "summary": "A half-guard pass that uses one overhook and one underhook to lift and stack the opponent's legs.",
        "description_md": "The over-under gives the top player a reliable way to disentangle from half guard. "
                          "Clamp the arms tight and lift the trapped leg off the mat.\n\n"
                          "Stack the opponent toward their shoulders and walk around their legs. "
                          "If they extend, release and take side control.",
        "difficulty": "INTERMEDIATE",
        "risk_level": "LOW",
        "styles": ["BJJ", "CATCH"],
        "rule_sets": [
            {"code": "GENERAL", "legality": "LEGAL", "min_belt": "BLUE"},
            {"code": "IBJJF_GI", "legality": "LEGAL", "min_belt": "BLUE"},
            {"code": "IBJJF_NOGI", "legality": "LEGAL", "min_belt": "BLUE"},
            {"code": "ADCC", "legality": "LEGAL", "min_belt": "BLUE"},
            {"code": "ACADEMY", "legality": "LEGAL", "min_belt": "BLUE"},
        ],
        "mechanics": ["PASS", "CONTROL"],
        "steps": [
            "Secure an overhook on one arm.",
            "Pummel the other arm into an underhook.",
            "Clamp your arms together.",
            "Lift the trapped leg off the mat.",
            "Stack and step around into side control.",
        ],
        "aliases": [
            {"text": "Over-under pass", "language": "en", "style": "BJJ"},
            {"text": "Passagem por cima e por baixo", "language": "pt", "style": "BJJ"},
        ],
        "transitions": [
            {"from": "half-guard", "to": "side-control", "type": "PASS"},
        ],
        "videos": [
            {
                "external_id": "vid00000036",
                "title": "Over-Under Half Guard Passing",
                "channel": "Pressure Project",
                "start_seconds": 0,
                "duration_seconds": 455,
                "language": "en",
                "is_primary": True,
            },
        ],
        "links": [
            {"to": "stack-pass", "relation": "LEADS_TO"},
            {"to": "half-guard-underhook-sweep", "relation": "COUNTERED_BY"},
        ],
    },
    {
        "id": "tech-leg-drag-pass",
        "slug": "leg-drag-pass",
        "name": "Leg Drag Pass",
        "summary": "A guard pass that drags one leg across the body and turns the opponent's hips to bypass the guard.",
        "description_md": "The leg drag redirects the opponent's hips instead of fighting through the guard. "
                          "Control the near leg, pull it across, and step around.\n\n"
                          "Keep your chest pressure on the opponent's upper body. "
                          "Do not let them turn back to face you once their hips have turned.",
        "difficulty": "INTERMEDIATE",
        "risk_level": "LOW",
        "styles": ["BJJ", "ANY"],
        "rule_sets": [
            {"code": "GENERAL", "legality": "LEGAL", "min_belt": "BLUE"},
            {"code": "IBJJF_GI", "legality": "LEGAL", "min_belt": "BLUE"},
            {"code": "IBJJF_NOGI", "legality": "LEGAL", "min_belt": "BLUE"},
            {"code": "ADCC", "legality": "LEGAL", "min_belt": "BLUE"},
            {"code": "ACADEMY", "legality": "LEGAL", "min_belt": "BLUE"},
        ],
        "mechanics": ["PASS", "CONTROL"],
        "steps": [
            "Catch the opponent's near leg.",
            "Pin their upper body with your chest.",
            "Drag the leg across their body.",
            "Turn their hips away from you.",
            "Step around and secure side control.",
        ],
        "aliases": [
            {"text": "Leg drag pass", "language": "en", "style": "BJJ"},
            {"text": "Passagem arrastando a perna", "language": "pt", "style": "BJJ"},
        ],
        "transitions": [
            {"from": "open-guard", "to": "side-control", "type": "PASS"},
        ],
        "videos": [
            {
                "external_id": "vid00000037",
                "title": "Leg Drag Hip Turning Detail",
                "channel": "Guard Lab",
                "start_seconds": 15,
                "duration_seconds": 395,
                "language": "en",
                "is_primary": True,
            },
        ],
        "links": [
            {"to": "torreando-pass", "relation": "VARIATION_OF"},
            {"to": "knee-cut-pass", "relation": "FOLLOW_UP"},
        ],
    },
    {
        "id": "tech-stack-pass",
        "slug": "stack-pass",
        "name": "Stack Pass",
        "summary": "A pressure pass that folds the opponent's legs toward their head and steps around the compressed guard.",
        "description_md": "Stacking removes the space a guard needs to frame. "
                          "Lift the opponent's legs onto their chest, then walk your hips over them.\n\n"
                          "Keep your own back straight and your head up. "
                          "If the opponent frames against the stack, switch to a knee cut.",
        "difficulty": "INTERMEDIATE",
        "risk_level": "LOW",
        "styles": ["BJJ", "CATCH"],
        "rule_sets": [
            {"code": "GENERAL", "legality": "LEGAL", "min_belt": "BLUE"},
            {"code": "IBJJF_GI", "legality": "LEGAL", "min_belt": "BLUE"},
            {"code": "IBJJF_NOGI", "legality": "LEGAL", "min_belt": "BLUE"},
            {"code": "ADCC", "legality": "LEGAL", "min_belt": "BLUE"},
            {"code": "ACADEMY", "legality": "LEGAL", "min_belt": "BLUE"},
        ],
        "mechanics": ["PASS", "CONTROL"],
        "steps": [
            "Control the opponent's knees.",
            "Lift their legs toward their chest.",
            "Step your foot between their legs.",
            "Keep your chest over their hips.",
            "Settle into side control.",
        ],
        "aliases": [
            {"text": "Stack pass", "language": "en", "style": "BJJ"},
            {"text": "Passagem empilhando", "language": "pt", "style": "BJJ"},
        ],
        "transitions": [
            {"from": "closed-guard", "to": "side-control", "type": "PASS"},
        ],
        "videos": [],
        "links": [
            {"to": "over-under-pass", "relation": "FOLLOW_UP"},
            {"to": "pressure-pass", "relation": "VARIATION_OF"},
        ],
    },
    {
        "id": "tech-cartwheel-pass",
        "slug": "cartwheel-pass",
        "name": "Cartwheel Pass",
        "summary": "An acrobatic guard pass that places a hand on the mat and swings the legs over the opponent's guard.",
        "description_md": "The cartwheel pass avoids the guard by moving the body over it rather than through it. "
                          "Plant one hand and turn your hips over the opponent's legs.\n\n"
                          "Do not fall onto the opponent. Land in a stable side control and keep your elbow "
                          "close to their head as you settle.",
        "difficulty": "INTERMEDIATE",
        "risk_level": "MEDIUM",
        "styles": ["BJJ"],
        "rule_sets": [
            {"code": "GENERAL", "legality": "LEGAL", "min_belt": "BLUE"},
            {"code": "IBJJF_GI", "legality": "LEGAL", "min_belt": "BLUE"},
            {"code": "IBJJF_NOGI", "legality": "LEGAL", "min_belt": "BLUE"},
            {"code": "ADCC", "legality": "LEGAL", "min_belt": "BLUE"},
            {"code": "ACADEMY", "legality": "LEGAL", "min_belt": "BLUE"},
        ],
        "mechanics": ["PASS", "TRANSITION"],
        "steps": [
            "Grip the opponent's lapel or pant leg.",
            "Plant your free hand on the mat.",
            "Swing both legs over their guard.",
            "Turn your hips toward their torso.",
            "Land in side control with a tight elbow.",
        ],
        "aliases": [
            {"text": "Cartwheel pass", "language": "en", "style": "BJJ"},
            {"text": "Passagem de roda de carroca", "language": "pt", "style": "BJJ"},
        ],
        "transitions": [
            {"from": "open-guard", "to": "side-control", "type": "PASS"},
        ],
        "videos": [
            {
                "external_id": "vid00000038",
                "title": "Cartwheel Pass Safe Landing",
                "channel": "Guard Lab",
                "start_seconds": 0,
                "duration_seconds": 310,
                "language": "en",
                "is_primary": True,
            },
        ],
        "links": [
            {"to": "torreando-pass", "relation": "VARIATION_OF"},
            {"to": "side-control-pin", "relation": "FOLLOW_UP"},
        ],
    },
    {
        "id": "tech-pressure-pass",
        "slug": "pressure-pass",
        "name": "Pressure Pass",
        "summary": "A slow guard pass that flattens the opponent's legs with chest pressure before stepping around.",
        "description_md": "Pressure passing relies on structure and patience. "
                          "Keep your shoulders over your hips and refuse to let the guard reset.\n\n"
                          "Break the guard down before trying to pass. "
                          "When the legs flatten, step around and connect to side control.",
        "difficulty": "BEGINNER",
        "risk_level": "LOW",
        "styles": ["BJJ", "CATCH"],
        "rule_sets": [
            {"code": "GENERAL", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "IBJJF_GI", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "IBJJF_NOGI", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "ADCC", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "ACADEMY", "legality": "LEGAL", "min_belt": "WHITE"},
        ],
        "mechanics": ["PASS", "CONTROL"],
        "steps": [
            "Plant your hands on the mat beside the opponent's hips.",
            "Drive your chest into their legs.",
            "Flatten their guard to the floor.",
            "Walk your hips around their legs.",
            "Settle your weight into side control.",
        ],
        "aliases": [
            {"text": "Pressure pass", "language": "en", "style": "BJJ"},
            {"text": "Passagem de pressao", "language": "pt", "style": "BJJ"},
        ],
        "transitions": [
            {"from": "open-guard", "to": "guard-breakdown", "type": "PASS"},
            {"from": "guard-breakdown", "to": "side-control", "type": "PASS"},
        ],
        "videos": [
            {
                "external_id": "vid00000039",
                "title": "Pressure Passing Structure Basics",
                "channel": "Pressure Project",
                "start_seconds": 0,
                "duration_seconds": 480,
                "language": "en",
                "is_primary": True,
            },
        ],
        "links": [
            {"to": "stack-pass", "relation": "VARIATION_OF"},
            {"to": "side-control-pin", "relation": "LEADS_TO"},
        ],
    },
    {
        "id": "tech-step-through-pass",
        "slug": "step-through-pass",
        "name": "Step-Through Pass",
        "summary": "A half-guard pass that threads a leg through and steps around the trapped knee into side control.",
        "description_md": "The step-through is a simple answer to a shallow half guard. "
                          "Clear the knee, thread your leg through, and turn your hips.\n\n"
                          "Keep an underhook so the opponent cannot sit up. "
                          "Stop the pass if the trapped leg becomes dangerous.",
        "difficulty": "BEGINNER",
        "risk_level": "LOW",
        "styles": ["BJJ"],
        "rule_sets": [
            {"code": "GENERAL", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "IBJJF_GI", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "IBJJF_NOGI", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "ADCC", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "ACADEMY", "legality": "LEGAL", "min_belt": "WHITE"},
        ],
        "mechanics": ["PASS", "CONTROL"],
        "steps": [
            "Secure an underhook on the near arm.",
            "Push the trapped knee down.",
            "Thread your free leg through the gap.",
            "Step around the opponent's legs.",
            "Drop into side control.",
        ],
        "aliases": [
            {"text": "Step-through pass", "language": "en", "style": "BJJ"},
            {"text": "Passagem pisando through", "language": "pt", "style": "BJJ"},
        ],
        "transitions": [
            {"from": "half-guard", "to": "side-control", "type": "PASS"},
        ],
        "videos": [],
        "links": [
            {"to": "knee-cut-pass", "relation": "VARIATION_OF"},
            {"to": "over-under-pass", "relation": "FOLLOW_UP"},
        ],
    },
    {
        "id": "tech-sleeve-drag-pass",
        "slug": "sleeve-drag-pass",
        "name": "Sleeve Drag Pass",
        "summary": "A gi pass that drags a sleeveed arm across the body to turn the opponent's shoulders away.",
        "description_md": "The sleeve drag turns the opponent before their guard can engage. "
                          "Pull the sleeve across and step to the same side.\n\n"
                          "Keep the grip until your chest is connected. "
                          "If the opponent turns back, switch to a knee cut through the opening.",
        "difficulty": "INTERMEDIATE",
        "risk_level": "LOW",
        "styles": ["BJJ"],
        "rule_sets": [
            {"code": "GENERAL", "legality": "LEGAL", "min_belt": "BLUE"},
            {"code": "IBJJF_GI", "legality": "LEGAL", "min_belt": "BLUE"},
            {"code": "ADCC", "legality": "LEGAL", "min_belt": "BLUE"},
            {"code": "ACADEMY", "legality": "LEGAL", "min_belt": "BLUE"},
        ],
        "mechanics": ["PASS", "CONTROL", "TRANSITION"],
        "steps": [
            "Grip the opponent's sleeve at the elbow.",
            "Pull their arm across their chest.",
            "Step to the same side as the pull.",
            "Turn their shoulders away from you.",
            "Connect and settle into side control.",
        ],
        "aliases": [
            {"text": "Sleeve drag pass", "language": "en", "style": "BJJ"},
            {"text": "Passagem arrastando a manga", "language": "pt", "style": "BJJ"},
        ],
        "transitions": [
            {"from": "open-guard", "to": "side-control", "type": "PASS"},
        ],
        "videos": [
            {
                "external_id": "vid00000040",
                "title": "Sleeve Drag to Side Control",
                "channel": "Gi Details",
                "start_seconds": 25,
                "duration_seconds": 360,
                "language": "en",
                "is_primary": True,
            },
        ],
        "links": [
            {"to": "torreando-pass", "relation": "VARIATION_OF"},
            {"to": "leg-drag-pass", "relation": "LEADS_TO"},
        ],
    },
    {
        "id": "tech-double-leg-takedown",
        "slug": "double-leg-takedown",
        "name": "Double Leg Takedown",
        "summary": "A penetration step to both legs that drives the opponent down and lands in side control.",
        "description_md": "The double leg is the foundation of most wrestling-based BJJ takedowns. "
                          "Change level, shoot forward, and keep your head up.\n\n"
                          "Connect your hands behind the knees and drive with your legs. "
                          "Land on top rather than falling into guard.",
        "difficulty": "BEGINNER",
        "risk_level": "MEDIUM",
        "styles": ["BJJ", "CATCH", "ANY"],
        "rule_sets": [
            {"code": "GENERAL", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "IBJJF_GI", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "IBJJF_NOGI", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "ADCC", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "ACADEMY", "legality": "LEGAL", "min_belt": "WHITE"},
        ],
        "mechanics": ["TAKEDOWN", "CONTROL"],
        "steps": [
            "Set up with a feint or collar tie.",
            "Change level and step between their legs.",
            "Wrap both legs behind the knees.",
            "Pull their legs toward you and stand up.",
            "Drive them down into side control.",
        ],
        "aliases": [
            {"text": "Double leg takedown", "language": "en", "style": "ANY"},
            {"text": "Queda de duas pernas", "language": "pt", "style": "BJJ"},
        ],
        "transitions": [
            {"from": "standing", "to": "side-control", "type": "TAKEDOWN"},
        ],
        "videos": [
            {
                "external_id": "vid00000041",
                "title": "Double Leg Penetration Step",
                "channel": "First Line Wrestling",
                "start_seconds": 0,
                "duration_seconds": 400,
                "language": "en",
                "is_primary": True,
            },
            {
                "external_id": "vid00000042",
                "title": "Double Leg Finishing Position",
                "channel": "Matcraft Labs",
                "start_seconds": 45,
                "duration_seconds": 290,
                "language": "en",
                "is_primary": False,
            },
        ],
        "links": [
            {"to": "single-leg-takedown", "relation": "VARIATION_OF"},
            {"to": "guillotine-escape", "relation": "REQUIRES"},
        ],
    },
    {
        "id": "tech-single-leg-takedown",
        "slug": "single-leg-takedown",
        "name": "Single Leg Takedown",
        "summary": "A takedown that isolates one leg and lifts or trips the opponent down while keeping head position.",
        "description_md": "The single leg is versatile because it can finish with a lift or a trip. "
                          "Keep the captured leg between your legs and your head on the torso.\n\n"
                          "Do not pull straight back. Turn the corner and use your hips to bring them down.",
        "difficulty": "BEGINNER",
        "risk_level": "MEDIUM",
        "styles": ["BJJ", "CATCH", "ANY"],
        "rule_sets": [
            {"code": "GENERAL", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "IBJJF_GI", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "IBJJF_NOGI", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "ADCC", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "ACADEMY", "legality": "LEGAL", "min_belt": "WHITE"},
        ],
        "mechanics": ["TAKEDOWN", "CONTROL"],
        "steps": [
            "Penetrate to one side of the opponent's stance.",
            "Wrap the target leg with both arms.",
            "Keep your head against their torso.",
            "Turn the corner and lift or trip.",
            "Land on top of the opponent.",
        ],
        "aliases": [
            {"text": "Single leg takedown", "language": "en", "style": "ANY"},
            {"text": "Queda de uma perna", "language": "pt", "style": "BJJ"},
        ],
        "transitions": [
            {"from": "standing", "to": "half-guard", "type": "TAKEDOWN"},
        ],
        "videos": [
            {
                "external_id": "vid00000043",
                "title": "Single Leg Corner Step",
                "channel": "First Line Wrestling",
                "start_seconds": 20,
                "duration_seconds": 425,
                "language": "en",
                "is_primary": True,
            },
        ],
        "links": [
            {"to": "double-leg-takedown", "relation": "VARIATION_OF"},
            {"to": "kneebar", "relation": "COUNTERED_BY"},
        ],
    },
    {
        "id": "tech-hip-toss",
        "slug": "hip-toss",
        "name": "Hip Toss",
        "summary": "A judo hip throw that turns the opponent over your hip using an underhook and a rotational step.",
        "description_md": "The hip toss rewards a good collar tie and underhook. "
                          "Step across, rotate your hips, and pull the opponent over.\n\n"
                          "Keep your knees bent and your center low. "
                          "Land with your weight on top rather than pulling the opponent down on you.",
        "difficulty": "BEGINNER",
        "risk_level": "MEDIUM",
        "styles": ["JUDO", "BJJ", "ANY"],
        "rule_sets": [
            {"code": "GENERAL", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "IBJJF_GI", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "IBJJF_NOGI", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "ADCC", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "ACADEMY", "legality": "LEGAL", "min_belt": "WHITE"},
        ],
        "mechanics": ["THROW", "TAKEDOWN"],
        "steps": [
            "Establish a collar tie and an underhook.",
            "Step your near foot across their stance.",
            "Turn your hips and point your knee.",
            "Pull the opponent over your hip.",
            "Follow them to the mat in side control.",
        ],
        "aliases": [
            {"text": "Hip toss", "language": "en", "style": "ANY"},
            {"text": "O-goshi", "language": "ja", "style": "JUDO"},
            {"text": "Queda de quadril", "language": "pt", "style": "BJJ"},
        ],
        "transitions": [
            {"from": "standing", "to": "side-control", "type": "THROW"},
        ],
        "videos": [
            {
                "external_id": "vid00000044",
                "title": "Hip Toss Entry and Rotation",
                "channel": "Throw Mechanics",
                "start_seconds": 0,
                "duration_seconds": 410,
                "language": "en",
                "is_primary": True,
            },
        ],
        "links": [
            {"to": "shoulder-throw", "relation": "VARIATION_OF"},
            {"to": "osoto-gari", "relation": "FOLLOW_UP"},
        ],
    },
    {
        "id": "tech-shoulder-throw",
        "slug": "shoulder-throw",
        "name": "Shoulder Throw",
        "summary": "A judo throw that loads the opponent onto the shoulder and rotates them to the mat.",
        "description_md": "The shoulder throw uses a pull on the collar and a deep step to load the opponent. "
                          "Rotate on the balls of your feet and keep your elbow tight.\n\n"
                          "Beginners often pull with the arms alone. Drive the turn with your hips and legs.",
        "difficulty": "INTERMEDIATE",
        "risk_level": "MEDIUM",
        "styles": ["JUDO", "BJJ"],
        "rule_sets": [
            {"code": "GENERAL", "legality": "LEGAL", "min_belt": "BLUE"},
            {"code": "IBJJF_GI", "legality": "LEGAL", "min_belt": "BLUE"},
            {"code": "IBJJF_NOGI", "legality": "LEGAL", "min_belt": "BLUE"},
            {"code": "ADCC", "legality": "LEGAL", "min_belt": "BLUE"},
            {"code": "ACADEMY", "legality": "LEGAL", "min_belt": "BLUE"},
        ],
        "mechanics": ["THROW", "TAKEDOWN"],
        "steps": [
            "Pull the opponent into a collar tie.",
            "Step deep and turn your back.",
            "Load their torso onto your shoulder.",
            "Extend your knees and rotate.",
            "Guide them to the mat.",
        ],
        "aliases": [
            {"text": "Shoulder throw", "language": "en", "style": "ANY"},
            {"text": "Seoi-nage", "language": "ja", "style": "JUDO"},
        ],
        "transitions": [
            {"from": "standing", "to": "side-control", "type": "THROW"},
        ],
        "videos": [
            {
                "external_id": "vid00000045",
                "title": "Shoulder Throw Rotation Drill",
                "channel": "Throw Mechanics",
                "start_seconds": 30,
                "duration_seconds": 440,
                "language": "en",
                "is_primary": True,
            },
        ],
        "links": [
            {"to": "hip-toss", "relation": "VARIATION_OF"},
        ],
    },
    {
        "id": "tech-fireman-carry",
        "slug": "fireman-carry",
        "name": "Fireman's Carry",
        "summary": "A takedown that lifts the opponent across the shoulders and drops them to the mat on the far side.",
        "description_md": "The fireman's carry is a high-amplitude takedown that works off a single-leg entry. "
                          "Stand up with the leg captured and hoist the opponent across.\n\n"
                          "Keep your head on the same side as the trapped leg. "
                          "Finish by landing on top rather than collapsing under the weight.",
        "difficulty": "INTERMEDIATE",
        "risk_level": "MEDIUM",
        "styles": ["BJJ", "CATCH", "ANY"],
        "rule_sets": [
            {"code": "GENERAL", "legality": "LEGAL", "min_belt": "BLUE"},
            {"code": "IBJJF_GI", "legality": "LEGAL", "min_belt": "BLUE"},
            {"code": "IBJJF_NOGI", "legality": "LEGAL", "min_belt": "BLUE"},
            {"code": "ADCC", "legality": "LEGAL", "min_belt": "BLUE"},
            {"code": "ACADEMY", "legality": "LEGAL", "min_belt": "BLUE"},
        ],
        "mechanics": ["TAKEDOWN", "THROW"],
        "steps": [
            "Catch the opponent in a single-leg position.",
            "Stand up with your back straight.",
            "Thread their leg across your shoulders.",
            "Hoist their torso over your back.",
            "Drop them to the mat and hold on top.",
        ],
        "aliases": [
            {"text": "Fireman's carry", "language": "en", "style": "ANY"},
            {"text": "Carrego de bombeiro", "language": "pt", "style": "BJJ"},
        ],
        "transitions": [
            {"from": "standing", "to": "side-control", "type": "TAKEDOWN"},
        ],
        "videos": [
            {
                "external_id": "vid00000046",
                "title": "Fireman's Carry Lift Mechanics",
                "channel": "First Line Wrestling",
                "start_seconds": 0,
                "duration_seconds": 430,
                "language": "en",
                "is_primary": True,
            },
        ],
        "links": [
            {"to": "single-leg-takedown", "relation": "FOLLOW_UP"},
            {"to": "hip-toss", "relation": "VARIATION_OF"},
        ],
    },
    {
        "id": "tech-osoto-gari",
        "slug": "osoto-gari",
        "name": "Osoto Gari",
        "summary": "A judo outer reap that pulls the opponent off balance and reaps their supporting leg.",
        "description_md": "Osoto gari breaks balance upward before reaping the leg. "
                          "The pull of the arms and the reap of the leg happen together.\n\n"
                          "Keep your own supporting foot close and your chest connected. "
                          "Finish with a controlled landing.",
        "difficulty": "INTERMEDIATE",
        "risk_level": "MEDIUM",
        "styles": ["JUDO", "BJJ", "ANY"],
        "rule_sets": [
            {"code": "GENERAL", "legality": "LEGAL", "min_belt": "BLUE"},
            {"code": "IBJJF_GI", "legality": "LEGAL", "min_belt": "BLUE"},
            {"code": "IBJJF_NOGI", "legality": "LEGAL", "min_belt": "BLUE"},
            {"code": "ADCC", "legality": "LEGAL", "min_belt": "BLUE"},
            {"code": "ACADEMY", "legality": "LEGAL", "min_belt": "BLUE"},
        ],
        "mechanics": ["THROW", "TAKEDOWN"],
        "steps": [
            "Secure a collar tie and an underhook.",
            "Step to the outside of their stance.",
            "Pull their upper body back.",
            "Reap their supporting leg with your shin.",
            "Follow down into a dominant position.",
        ],
        "aliases": [
            {"text": "Osoto gari", "language": "en", "style": "JUDO"},
            {"text": "Osoto-gari", "language": "ja", "style": "JUDO"},
            {"text": "Grande rolagem externa", "language": "pt", "style": "JUDO"},
        ],
        "transitions": [
            {"from": "standing", "to": "side-control", "type": "THROW"},
        ],
        "videos": [
            {
                "external_id": "vid00000047",
                "title": "Osoto Gari Off Balance Timing",
                "channel": "Throw Mechanics",
                "start_seconds": 15,
                "duration_seconds": 415,
                "language": "en",
                "is_primary": True,
            },
        ],
        "links": [
            {"to": "hip-toss", "relation": "FOLLOW_UP"},
        ],
    },
    {
        "id": "tech-body-lock-takedown",
        "slug": "body-lock-takedown",
        "name": "Body Lock Takedown",
        "summary": "A clinch takedown that locks the hands around the torso and trips or drives the opponent down.",
        "description_md": "The body lock removes the opponent's ability to fence with their arms. "
                          "Clasp hands behind the back and use your head position to turn them.\n\n"
                          "Add an inside trip when their feet are close. "
                          "Keep the lock tight through the fall to land on top.",
        "difficulty": "BEGINNER",
        "risk_level": "LOW",
        "styles": ["BJJ", "CATCH", "ANY"],
        "rule_sets": [
            {"code": "GENERAL", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "IBJJF_GI", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "IBJJF_NOGI", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "ADCC", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "ACADEMY", "legality": "LEGAL", "min_belt": "WHITE"},
        ],
        "mechanics": ["TAKEDOWN", "CONTROL"],
        "steps": [
            "Penetrate to the opponent's torso.",
            "Clasp your hands behind their back.",
            "Rest your head on their chest.",
            "Trap their near leg with yours.",
            "Trip or drive them to the mat.",
        ],
        "aliases": [
            {"text": "Body lock takedown", "language": "en", "style": "ANY"},
            {"text": "Queda com tranca de corpo", "language": "pt", "style": "BJJ"},
        ],
        "transitions": [
            {"from": "standing", "to": "side-control", "type": "TAKEDOWN"},
            {"from": "clinch", "to": "side-control", "type": "TAKEDOWN"},
        ],
        "videos": [
            {
                "external_id": "vid00000048",
                "title": "Body Lock and Inside Trip",
                "channel": "First Line Wrestling",
                "start_seconds": 0,
                "duration_seconds": 370,
                "language": "en",
                "is_primary": True,
            },
        ],
        "links": [
            {"to": "spin-back-take", "relation": "LEADS_TO"},
            {"to": "double-leg-takedown", "relation": "VARIATION_OF"},
        ],
    },
    {
        "id": "tech-snap-down",
        "slug": "snap-down",
        "name": "Snap Down",
        "summary": "A clinch move that pulls the opponent's head down to force a reaction or open a front headlock.",
        "description_md": "The snap down changes the height of the opponent's head instantly. "
                          "Pull down on the collar tie while stepping to the side.\n\n"
                          "Follow the reaction: a guillotine if the head stays low, a whizzer if they turn, "
                          "or a back take if they spin away.",
        "difficulty": "BEGINNER",
        "risk_level": "LOW",
        "styles": ["BJJ", "CATCH", "ANY"],
        "rule_sets": [
            {"code": "GENERAL", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "IBJJF_GI", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "IBJJF_NOGI", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "ADCC", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "ACADEMY", "legality": "LEGAL", "min_belt": "WHITE"},
        ],
        "mechanics": ["CONTROL", "TAKEDOWN", "TRANSITION"],
        "steps": [
            "Secure a collar tie or front head grip.",
            "Step to the outside of their stance.",
            "Pull their head down sharply.",
            "Follow their reaction with a front headlock.",
            "Drop to a shot or finish a choke.",
        ],
        "aliases": [
            {"text": "Snap down", "language": "en", "style": "ANY"},
            {"text": "Puxada para baixo", "language": "pt", "style": "BJJ"},
        ],
        "transitions": [
            {"from": "clinch", "to": "front-headlock", "type": "TAKEDOWN"},
        ],
        "videos": [],
        "links": [
            {"to": "standing-guillotine", "relation": "LEADS_TO"},
            {"to": "front-headlock-control", "relation": "FOLLOW_UP"},
        ],
    },
    {
        "id": "tech-spin-back-take",
        "slug": "spin-back-take",
        "name": "Spin Back Take",
        "summary": "A standing back take that spins behind the opponent after they commit a strike or a level change.",
        "description_md": "The spin back take punishes an opponent whose weight is committed forward. "
                          "Drop your level, circle behind, and lock a body lock.\n\n"
                          "Do not run past them. Keep your forehead on their back and connect your hooks "
                          "before they can turn.",
        "difficulty": "INTERMEDIATE",
        "risk_level": "LOW",
        "styles": ["BJJ", "ANY"],
        "rule_sets": [
            {"code": "GENERAL", "legality": "LEGAL", "min_belt": "BLUE"},
            {"code": "IBJJF_GI", "legality": "LEGAL", "min_belt": "BLUE"},
            {"code": "IBJJF_NOGI", "legality": "LEGAL", "min_belt": "BLUE"},
            {"code": "ADCC", "legality": "LEGAL", "min_belt": "BLUE"},
            {"code": "ACADEMY", "legality": "LEGAL", "min_belt": "BLUE"},
        ],
        "mechanics": ["TAKEDOWN", "CONTROL", "TRANSITION"],
        "steps": [
            "Watch for the opponent's committed movement.",
            "Change level and circle to their back side.",
            "Wrap a body lock around the torso.",
            "Place your forehead against their back.",
            "Insert hooks and pull them down.",
        ],
        "aliases": [
            {"text": "Spin back take", "language": "en", "style": "BJJ"},
            {"text": "Giro para as costas", "language": "pt", "style": "BJJ"},
        ],
        "transitions": [
            {"from": "standing", "to": "back-control", "type": "TRANSITION"},
        ],
        "videos": [
            {
                "external_id": "vid00000049",
                "title": "Spin Back Take Timing",
                "channel": "Back Attack Lab",
                "start_seconds": 0,
                "duration_seconds": 355,
                "language": "en",
                "is_primary": True,
            },
        ],
        "links": [
            {"to": "body-lock-takedown", "relation": "FOLLOW_UP"},
            {"to": "rear-naked-choke", "relation": "LEADS_TO"},
        ],
    },
    {
        "id": "tech-overhook-back-take",
        "slug": "overhook-back-take",
        "name": "Overhook Back Take",
        "summary": "A guard back take that uses an overhook on the near arm to swing the legs behind the opponent.",
        "description_md": "An overhook gives a stable handle on the opponent's upper body. "
                          "Swing your legs to the far side and come up facing their back.\n\n"
                          "Keep the overhook tight until both hooks are in. "
                          "Letting go early lets them turn and pass.",
        "difficulty": "INTERMEDIATE",
        "risk_level": "LOW",
        "styles": ["BJJ"],
        "rule_sets": [
            {"code": "GENERAL", "legality": "LEGAL", "min_belt": "BLUE"},
            {"code": "IBJJF_GI", "legality": "LEGAL", "min_belt": "BLUE"},
            {"code": "IBJJF_NOGI", "legality": "LEGAL", "min_belt": "BLUE"},
            {"code": "ADCC", "legality": "LEGAL", "min_belt": "BLUE"},
            {"code": "ACADEMY", "legality": "LEGAL", "min_belt": "BLUE"},
        ],
        "mechanics": ["CONTROL", "TRANSITION"],
        "steps": [
            "Catch an overhook on the opponent's near arm.",
            "Pull their shoulder across your body.",
            "Swing your legs to the far side.",
            "Come up on your knees behind them.",
            "Insert hooks and secure back control.",
        ],
        "aliases": [
            {"text": "Overhook back take", "language": "en", "style": "BJJ"},
            {"text": "Volta as costas com gancho", "language": "pt", "style": "BJJ"},
        ],
        "transitions": [
            {"from": "bottom-closed-guard", "to": "back-control", "type": "TRANSITION"},
        ],
        "videos": [
            {
                "external_id": "vid00000050",
                "title": "Overhook to Back Control",
                "channel": "Back Attack Lab",
                "start_seconds": 20,
                "duration_seconds": 385,
                "language": "en",
                "is_primary": True,
            },
        ],
        "links": [
            {"to": "arm-drag", "relation": "FOLLOW_UP"},
            {"to": "rear-naked-choke", "relation": "LEADS_TO"},
        ],
    },
    {
        "id": "tech-turtle-back-take",
        "slug": "turtle-back-take",
        "name": "Turtle Back Take",
        "summary": "Turn a turtled opponent over by lifting an arm and stepping a leg over to ride the back.",
        "description_md": "When an opponent turtles, the far arm is usually available. "
                          "Lift that arm and step over their body to the back.\n\n"
                          "Keep your head low and your weight on them. "
                          "If they sit up, switch to a front headlock or a guillotine.",
        "difficulty": "BEGINNER",
        "risk_level": "LOW",
        "styles": ["BJJ", "ANY"],
        "rule_sets": [
            {"code": "GENERAL", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "IBJJF_GI", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "IBJJF_NOGI", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "ADCC", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "ACADEMY", "legality": "LEGAL", "min_belt": "WHITE"},
        ],
        "mechanics": ["CONTROL", "TRANSITION"],
        "steps": [
            "Clamp the opponent's head down.",
            "Lift the far arm at the elbow.",
            "Step a leg over their back.",
            "Turn your hips and slide your chest down.",
            "Insert hooks and secure the back.",
        ],
        "aliases": [
            {"text": "Turtle back take", "language": "en", "style": "BJJ"},
            {"text": "Volta as costas pela tartaruga", "language": "pt", "style": "BJJ"},
        ],
        "transitions": [
            {"from": "turtle", "to": "back-control", "type": "TRANSITION"},
        ],
        "videos": [
            {
                "external_id": "vid00000051",
                "title": "Turtle to Back Control Finish",
                "channel": "Back Attack Lab",
                "start_seconds": 0,
                "duration_seconds": 340,
                "language": "en",
                "is_primary": True,
            },
        ],
        "links": [
            {"to": "rear-naked-choke", "relation": "LEADS_TO"},
            {"to": "turtle-stand-up", "relation": "COUNTERED_BY"},
        ],
    },
    {
        "id": "tech-roll-through-back-take",
        "slug": "roll-through-back-take",
        "name": "Roll-Through Back Take",
        "summary": "A half-guard back take that rolls under the opponent and comes up behind them as they follow.",
        "description_md": "The roll-through uses the opponent's forward pressure. "
                          "Frame, shrimp under, and roll so your legs end up behind their torso.\n\n"
                          "Stay connected with a body lock through the roll. "
                          "Come up on your knees immediately to avoid being stacked.",
        "difficulty": "INTERMEDIATE",
        "risk_level": "LOW",
        "styles": ["BJJ"],
        "rule_sets": [
            {"code": "GENERAL", "legality": "LEGAL", "min_belt": "BLUE"},
            {"code": "IBJJF_GI", "legality": "LEGAL", "min_belt": "BLUE"},
            {"code": "IBJJF_NOGI", "legality": "LEGAL", "min_belt": "BLUE"},
            {"code": "ADCC", "legality": "LEGAL", "min_belt": "BLUE"},
            {"code": "ACADEMY", "legality": "LEGAL", "min_belt": "BLUE"},
        ],
        "mechanics": ["TRANSITION", "CONTROL"],
        "steps": [
            "Frame against the opponent's chest.",
            "Shrimp your hips underneath them.",
            "Roll through with your body lock.",
            "Come up on your knees behind them.",
            "Insert hooks and control the back.",
        ],
        "aliases": [
            {"text": "Roll-through back take", "language": "en", "style": "BJJ"},
            {"text": "Volta as costas rolando", "language": "pt", "style": "BJJ"},
        ],
        "transitions": [
            {"from": "bottom-half-guard", "to": "back-control", "type": "TRANSITION"},
        ],
        "videos": [],
        "links": [
            {"to": "half-guard-frame-escape", "relation": "FOLLOW_UP"},
            {"to": "turtle-back-take", "relation": "VARIATION_OF"},
        ],
    },
    {
        "id": "tech-sit-out-back-take",
        "slug": "sit-out-back-take",
        "name": "Sit-Out Back Take",
        "summary": "An open-guard back take that sits out to the side and swings the legs behind the opponent's torso.",
        "description_md": "The sit-out back take uses an overhook or a collar tie to turn the opponent. "
                          "Sit your hips out and swing your legs behind them in one motion.\n\n"
                          "Keep your grip until your chest is on their back. "
                          "Finish by locking hooks before they can turn to face you.",
        "difficulty": "INTERMEDIATE",
        "risk_level": "LOW",
        "styles": ["BJJ", "ANY"],
        "rule_sets": [
            {"code": "GENERAL", "legality": "LEGAL", "min_belt": "BLUE"},
            {"code": "IBJJF_GI", "legality": "LEGAL", "min_belt": "BLUE"},
            {"code": "IBJJF_NOGI", "legality": "LEGAL", "min_belt": "BLUE"},
            {"code": "ADCC", "legality": "LEGAL", "min_belt": "BLUE"},
            {"code": "ACADEMY", "legality": "LEGAL", "min_belt": "BLUE"},
        ],
        "mechanics": ["CONTROL", "TRANSITION"],
        "steps": [
            "Secure an overhook or collar tie.",
            "Sit your hips out to the side.",
            "Swing your legs behind the opponent.",
            "Pull their torso back onto you.",
            "Lock hooks and stabilize the back.",
        ],
        "aliases": [
            {"text": "Sit-out back take", "language": "en", "style": "BJJ"},
            {"text": "Volta as costas sentando", "language": "pt", "style": "BJJ"},
        ],
        "transitions": [
            {"from": "open-guard", "to": "back-control", "type": "TRANSITION"},
        ],
        "videos": [
            {
                "external_id": "vid00000052",
                "title": "Sit-Out Back Take Mechanics",
                "channel": "Back Attack Lab",
                "start_seconds": 30,
                "duration_seconds": 375,
                "language": "en",
                "is_primary": True,
            },
        ],
        "links": [
            {"to": "overhook-back-take", "relation": "VARIATION_OF"},
            {"to": "rear-naked-choke", "relation": "LEADS_TO"},
        ],
    },
    {
        "id": "tech-bridge-and-roll-escape",
        "slug": "bridge-and-roll-escape",
        "name": "Bridge and Roll Escape",
        "summary": "A mount escape that traps one arm, bridges hard, and rolls the opponent over onto their back.",
        "description_md": "The bridge and roll works when the mounted opponent posts a hand on the mat. "
                          "Trap that hand and turn your hips under them.\n\n"
                          "Bridge before you turn, then roll as a single unit. "
                          "Recover guard immediately instead of lying on your back.",
        "difficulty": "BEGINNER",
        "risk_level": "LOW",
        "styles": ["BJJ", "ANY"],
        "rule_sets": [
            {"code": "GENERAL", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "IBJJF_GI", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "IBJJF_NOGI", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "ADCC", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "ACADEMY", "legality": "LEGAL", "min_belt": "WHITE"},
        ],
        "mechanics": ["ESCAPE", "TRANSITION"],
        "steps": [
            "Trap the opponent's posting arm.",
            "Place your foot flat on the mat.",
            "Bridge your hips upward.",
            "Turn your body toward the trapped arm.",
            "Roll the opponent over and recover guard.",
        ],
        "aliases": [
            {"text": "Bridge and roll escape", "language": "en", "style": "BJJ"},
            {"text": "Escape com ponte e rolagem", "language": "pt", "style": "BJJ"},
        ],
        "transitions": [
            {"from": "mount", "to": "bottom-closed-guard", "type": "ESCAPE"},
        ],
        "videos": [
            {
                "external_id": "vid00000053",
                "title": "Bridge and Roll Mount Escape",
                "channel": "Blue Belt Notes",
                "start_seconds": 0,
                "duration_seconds": 320,
                "language": "en",
                "is_primary": True,
            },
        ],
        "links": [
            {"to": "mount-maintenance", "relation": "COUNTERED_BY"},
            {"to": "guard-recovery", "relation": "FOLLOW_UP"},
        ],
    },
    {
        "id": "tech-frame-and-shrimp-escape",
        "slug": "frame-and-shrimp-escape",
        "name": "Frame and Shrimp Escape",
        "summary": "A side-control escape that creates frames at the neck and hips, then shrimps the knees back into guard.",
        "description_md": "Escaping side control starts with space at the neck and the hips. "
                          "Frame with your elbows, shrimp your knees toward the opponent, and turn.\n\n"
                          "Move in one connected motion. "
                          "If the opponent flattens the frame, rebuild it before trying to turn.",
        "difficulty": "BEGINNER",
        "risk_level": "LOW",
        "styles": ["BJJ", "ANY"],
        "rule_sets": [
            {"code": "GENERAL", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "IBJJF_GI", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "IBJJF_NOGI", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "ADCC", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "ACADEMY", "legality": "LEGAL", "min_belt": "WHITE"},
        ],
        "mechanics": ["ESCAPE", "TRANSITION"],
        "steps": [
            "Frame your near elbow against the opponent's neck.",
            "Frame your other hand at their hip.",
            "Shrimp your knees toward their chest.",
            "Turn onto your side.",
            "Bring your legs in to recover guard.",
        ],
        "aliases": [
            {"text": "Frame and shrimp escape", "language": "en", "style": "BJJ"},
            {"text": "Escapada com quadris", "language": "pt", "style": "BJJ"},
        ],
        "transitions": [
            {"from": "side-control", "to": "bottom-closed-guard", "type": "ESCAPE"},
            {"from": "bottom-side-control", "to": "bottom-half-guard", "type": "ESCAPE"},
        ],
        "videos": [
            {
                "external_id": "vid00000054",
                "title": "Side Control Frame and Shrimp",
                "channel": "Matcraft Labs",
                "start_seconds": 15,
                "duration_seconds": 360,
                "language": "en",
                "is_primary": True,
            },
        ],
        "links": [
            {"to": "side-control-pin", "relation": "COUNTERED_BY"},
            {"to": "guard-recovery", "relation": "FOLLOW_UP"},
        ],
    },
    {
        "id": "tech-back-control-escape",
        "slug": "back-control-escape",
        "name": "Back Control Escape",
        "summary": "Peel the opponent's hooks and turn to face them before a rear choke can be locked.",
        "description_md": "Escaping the back requires removing hooks and denying the seatbelt grip. "
                          "Grab the hands, peel them away, and turn into the opponent.\n\n"
                          "Protect the neck as you turn. "
                          "Once you face them, immediately establish frames with your legs.",
        "difficulty": "INTERMEDIATE",
        "risk_level": "MEDIUM",
        "styles": ["BJJ", "ANY"],
        "rule_sets": [
            {"code": "GENERAL", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "IBJJF_GI", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "IBJJF_NOGI", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "ADCC", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "ACADEMY", "legality": "LEGAL", "min_belt": "WHITE"},
        ],
        "mechanics": ["ESCAPE", "TRANSITION"],
        "steps": [
            "Grab the opponent's hands before they lock.",
            "Peel the top hand away from the seatbelt.",
            "Remove the hooks with your legs.",
            "Turn your body toward theirs.",
            "Frame with your legs once you face them.",
        ],
        "aliases": [
            {"text": "Back control escape", "language": "en", "style": "BJJ"},
            {"text": "Escape do controle das costas", "language": "pt", "style": "BJJ"},
        ],
        "transitions": [
            {"from": "back-control", "to": "bottom-closed-guard", "type": "ESCAPE"},
        ],
        "videos": [
            {
                "external_id": "vid00000055",
                "title": "Peeling Hooks and Turning From Back",
                "channel": "Back Attack Lab",
                "start_seconds": 20,
                "duration_seconds": 440,
                "language": "en",
                "is_primary": True,
            },
        ],
        "links": [
            {"to": "back-control-seatbelt", "relation": "COUNTERED_BY"},
            {"to": "rear-naked-choke-escape", "relation": "VARIATION_OF"},
        ],
    },
    {
        "id": "tech-closed-guard-opening",
        "slug": "closed-guard-opening",
        "name": "Closed Guard Opening",
        "summary": "Break the opponent's locked legs from the top by standing and using a hand to peel the top knee.",
        "description_md": "Opening closed guard starts with posture, not brute force. "
                          "Stand with a wide base, then peel the top leg with your hand.\n\n"
                          "Keep your back straight and your head up. "
                          "Once the legs open, immediately step around into a pass.",
        "difficulty": "BEGINNER",
        "risk_level": "LOW",
        "styles": ["BJJ"],
        "rule_sets": [
            {"code": "GENERAL", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "IBJJF_GI", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "IBJJF_NOGI", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "ADCC", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "ACADEMY", "legality": "LEGAL", "min_belt": "WHITE"},
        ],
        "mechanics": ["ESCAPE", "PASS"],
        "steps": [
            "Posture up with a straight back.",
            "Place one hand on the mat for balance.",
            "Peel the top knee downward with your hand.",
            "Step one foot back to create space.",
            "Begin passing as the guard opens.",
        ],
        "aliases": [
            {"text": "Closed guard opening", "language": "en", "style": "BJJ"},
            {"text": "Abertura da guarda fechada", "language": "pt", "style": "BJJ"},
        ],
        "transitions": [
            {"from": "bottom-closed-guard", "to": "bottom-open-guard", "type": "ESCAPE"},
        ],
        "videos": [
            {
                "external_id": "vid00000056",
                "title": "Standing Guard Opening Basics",
                "channel": "Guard Lab",
                "start_seconds": 0,
                "duration_seconds": 310,
                "language": "en",
                "is_primary": True,
            },
        ],
        "links": [
            {"to": "torreando-pass", "relation": "FOLLOW_UP"},
            {"to": "closed-guard-armbar", "relation": "COUNTERED_BY"},
        ],
    },
    {
        "id": "tech-half-guard-frame-escape",
        "slug": "half-guard-frame-escape",
        "name": "Half Guard Frame Escape",
        "summary": "A bottom half-guard escape that rebuilds a frame under the head and frees the trapped knee.",
        "description_md": "Half guard survival depends on a strong frame under the opponent's head. "
                          "Recover the underhook, free the knee, and shrimp back to open guard.\n\n"
                          "Do not reach across with both arms. "
                          "One good frame and coordinated hips beat constant scrambling.",
        "difficulty": "BEGINNER",
        "risk_level": "LOW",
        "styles": ["BJJ", "ANY"],
        "rule_sets": [
            {"code": "GENERAL", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "IBJJF_GI", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "IBJJF_NOGI", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "ADCC", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "ACADEMY", "legality": "LEGAL", "min_belt": "WHITE"},
        ],
        "mechanics": ["ESCAPE", "TRANSITION"],
        "steps": [
            "Rebuild a frame under the opponent's head.",
            "Pummel for an underhook.",
            "Free the trapped knee.",
            "Shrimp your hips away.",
            "Recover to open guard.",
        ],
        "aliases": [
            {"text": "Half guard frame escape", "language": "en", "style": "BJJ"},
            {"text": "Escape com frame na meia guarda", "language": "pt", "style": "BJJ"},
        ],
        "transitions": [
            {"from": "bottom-half-guard", "to": "bottom-open-guard", "type": "ESCAPE"},
        ],
        "videos": [],
        "links": [
            {"to": "half-guard-underhook-sweep", "relation": "FOLLOW_UP"},
            {"to": "roll-through-back-take", "relation": "LEADS_TO"},
        ],
    },
    {
        "id": "tech-guillotine-escape",
        "slug": "guillotine-escape",
        "name": "Guillotine Escape",
        "summary": "Create headroom with the hands and turn the body to slide the head free of a front headlock.",
        "description_md": "The first job in a guillotine is to stop the pressure. "
                          "Frame on the choking arm and turn your head toward the open side.\n\n"
                          "Bring your knees in and stand if possible. "
                          "Once the head is free, immediately post your hands.",
        "difficulty": "BEGINNER",
        "risk_level": "MEDIUM",
        "styles": ["BJJ", "ANY"],
        "rule_sets": [
            {"code": "GENERAL", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "IBJJF_GI", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "IBJJF_NOGI", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "ADCC", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "ACADEMY", "legality": "LEGAL", "min_belt": "WHITE"},
        ],
        "mechanics": ["ESCAPE", "TRANSITION"],
        "steps": [
            "Frame both hands against the choking arm.",
            "Turn your head toward the open side.",
            "Bring your knees toward your chest.",
            "Push with your legs and shrug your shoulders.",
            "Pull your head free and post.",
        ],
        "aliases": [
            {"text": "Guillotine escape", "language": "en", "style": "ANY"},
            {"text": "Escape da guilhotina", "language": "pt", "style": "BJJ"},
        ],
        "transitions": [
            {"from": "front-headlock", "to": "standing", "type": "ESCAPE"},
        ],
        "videos": [
            {
                "external_id": "vid00000057",
                "title": "Guillotine Headroom and Turn",
                "channel": "First Line Wrestling",
                "start_seconds": 0,
                "duration_seconds": 335,
                "language": "en",
                "is_primary": True,
            },
        ],
        "links": [
            {"to": "guillotine-choke", "relation": "COUNTERED_BY"},
            {"to": "front-headlock-control", "relation": "COUNTERED_BY"},
        ],
    },
    {
        "id": "tech-armbar-escape",
        "slug": "armbar-escape",
        "name": "Armbar Escape",
        "summary": "Straighten the arm, stack the attacker, and turn your elbow free before the extension is complete.",
        "description_md": "The armbar escape begins the moment the leg crosses your face. "
                          "Straighten the arm and bring your hands together immediately.\n\n"
                          "Stack your opponent by driving forward with your legs. "
                          "Turn your thumb toward their feet and pull the arm out.",
        "difficulty": "BEGINNER",
        "risk_level": "MEDIUM",
        "styles": ["BJJ", "ANY"],
        "rule_sets": [
            {"code": "GENERAL", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "IBJJF_GI", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "IBJJF_NOGI", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "ADCC", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "ACADEMY", "legality": "LEGAL", "min_belt": "WHITE"},
        ],
        "mechanics": ["ESCAPE", "TRANSITION"],
        "steps": [
            "Straighten the trapped arm immediately.",
            "Stack the attacker with your legs.",
            "Bring your hands together.",
            "Turn your elbow toward their feet.",
            "Pull the arm free and recover guard.",
        ],
        "aliases": [
            {"text": "Armbar escape", "language": "en", "style": "ANY"},
            {"text": "Escape da chave de braco", "language": "pt", "style": "BJJ"},
        ],
        "transitions": [
            {"from": "armbar-finish", "to": "bottom-closed-guard", "type": "ESCAPE"},
        ],
        "videos": [
            {
                "external_id": "vid00000058",
                "title": "Armbar Stacking Escape",
                "channel": "Blue Belt Notes",
                "start_seconds": 15,
                "duration_seconds": 315,
                "language": "en",
                "is_primary": True,
            },
        ],
        "links": [
            {"to": "closed-guard-armbar", "relation": "COUNTERED_BY"},
            {"to": "triangle-to-armbar", "relation": "COUNTERED_BY"},
        ],
    },
    {
        "id": "tech-triangle-escape",
        "slug": "triangle-escape",
        "name": "Triangle Escape",
        "summary": "Post the free arm, stack the opponent, and pull your head out of the triangle lock.",
        "description_md": "Triangle defense starts before the legs are locked. "
                          "Never leave an arm isolated in the guard.\n\n"
                          "Once caught, stack forward and use your hands to create space at the neck. "
                          "Turn your head and pull it out before extending the legs.",
        "difficulty": "BEGINNER",
        "risk_level": "MEDIUM",
        "styles": ["BJJ", "ANY"],
        "rule_sets": [
            {"code": "GENERAL", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "IBJJF_GI", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "IBJJF_NOGI", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "ADCC", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "ACADEMY", "legality": "LEGAL", "min_belt": "WHITE"},
        ],
        "mechanics": ["ESCAPE", "TRANSITION"],
        "steps": [
            "Post the free hand on the mat.",
            "Stack your shoulders forward.",
            "Frame against the opponent's shin.",
            "Turn your head toward the open side.",
            "Pull your head free and stand.",
        ],
        "aliases": [
            {"text": "Triangle escape", "language": "en", "style": "ANY"},
            {"text": "Escape do triangulo", "language": "pt", "style": "BJJ"},
        ],
        "transitions": [
            {"from": "triangle-finish", "to": "bottom-closed-guard", "type": "ESCAPE"},
        ],
        "videos": [
            {
                "external_id": "vid00000059",
                "title": "Triangle Stack Escape Details",
                "channel": "Guard Lab",
                "start_seconds": 30,
                "duration_seconds": 390,
                "language": "en",
                "is_primary": True,
            },
        ],
        "links": [
            {"to": "triangle-choke", "relation": "COUNTERED_BY"},
        ],
    },
    {
        "id": "tech-rear-naked-choke-escape",
        "slug": "rear-naked-choke-escape",
        "name": "Rear Naked Choke Escape",
        "summary": "Tuck the chin, peel the choking arm, and turn into the opponent before the hold is locked.",
        "description_md": "Defense begins with the chin tuck as soon as the back is exposed. "
                          "Keep both hands on the choking arm and remove the hooks.\n\n"
                          "Turn toward the side of the choking arm. "
                          "Once you face the opponent, frame with your legs immediately.",
        "difficulty": "BEGINNER",
        "risk_level": "HIGH",
        "styles": ["BJJ", "ANY"],
        "rule_sets": [
            {"code": "GENERAL", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "IBJJF_GI", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "IBJJF_NOGI", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "ADCC", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "ACADEMY", "legality": "LEGAL", "min_belt": "WHITE"},
        ],
        "mechanics": ["ESCAPE", "TRANSITION"],
        "steps": [
            "Tuck your chin immediately.",
            "Grab the choking arm with both hands.",
            "Peel the hands before they lock.",
            "Remove the hooks and turn your body.",
            "Frame with your legs once you face them.",
        ],
        "aliases": [
            {"text": "Rear naked choke escape", "language": "en", "style": "ANY"},
            {"text": "Escape do mata-leao", "language": "pt", "style": "BJJ"},
        ],
        "transitions": [
            {"from": "choke-finish", "to": "bottom-closed-guard", "type": "ESCAPE"},
        ],
        "videos": [
            {
                "external_id": "vid00000060",
                "title": "Rear Choke Defense Before the Lock",
                "channel": "Back Attack Lab",
                "start_seconds": 0,
                "duration_seconds": 365,
                "language": "en",
                "is_primary": True,
            },
        ],
        "links": [
            {"to": "rear-naked-choke", "relation": "COUNTERED_BY"},
            {"to": "back-control-escape", "relation": "VARIATION_OF"},
        ],
    },
    {
        "id": "tech-kimura-escape",
        "slug": "kimura-escape",
        "name": "Kimura Escape",
        "summary": "Break the figure-four grip by turning the elbow and stacking before the shoulder rotates.",
        "description_md": "The kimura escape relies on breaking the grip before the arm turns. "
                          "Pull your elbow to your ribs and stack the opponent.\n\n"
                          "Grab their wrist to stop the rotation. "
                          "Once the grip is broken, turn into them and recover guard.",
        "difficulty": "INTERMEDIATE",
        "risk_level": "MEDIUM",
        "styles": ["BJJ", "ANY"],
        "rule_sets": [
            {"code": "GENERAL", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "IBJJF_GI", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "IBJJF_NOGI", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "ADCC", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "ACADEMY", "legality": "LEGAL", "min_belt": "WHITE"},
        ],
        "mechanics": ["ESCAPE", "TRANSITION"],
        "steps": [
            "Tuck the trapped elbow to your ribs.",
            "Grab their wrist with your free hand.",
            "Stack the opponent forward.",
            "Break the figure-four grip.",
            "Turn and recover guard.",
        ],
        "aliases": [
            {"text": "Kimura escape", "language": "en", "style": "ANY"},
            {"text": "Escape da kimura", "language": "pt", "style": "BJJ"},
        ],
        "transitions": [
            {"from": "joint-lock-finish", "to": "bottom-side-control", "type": "ESCAPE"},
        ],
        "videos": [],
        "links": [
            {"to": "kimura", "relation": "COUNTERED_BY"},
            {"to": "frame-and-shrimp-escape", "relation": "FOLLOW_UP"},
        ],
    },
    {
        "id": "tech-heel-hook-escape",
        "slug": "heel-hook-escape",
        "name": "Heel Hook Escape",
        "summary": "Point the foot, turn the knee toward the lock, and pull the heel free before rotation builds.",
        "description_md": "Heel hook defense starts with the foot position. "
                          "Point the toes and turn the knee toward the attacker to remove the angle.\n\n"
                          "Do not wait for the rotation to finish. "
                          "Use your hands to break the grip and pull the heel out immediately.",
        "difficulty": "ADVANCED",
        "risk_level": "HIGH",
        "styles": ["BJJ", "SAMBO"],
        "rule_sets": [
            {"code": "GENERAL", "legality": "LEGAL", "min_belt": "PURPLE"},
            {"code": "ADCC", "legality": "LEGAL", "min_belt": "BLUE"},
            {"code": "ACADEMY", "legality": "LEGAL", "min_belt": "PURPLE"},
        ],
        "mechanics": ["ESCAPE", "TRANSITION"],
        "steps": [
            "Point the foot as soon as the heel is caught.",
            "Turn your knee toward the attacker.",
            "Break their hand connection with your hands.",
            "Pull the heel out of the armpit.",
            "Recover your guard or stand up.",
        ],
        "aliases": [
            {"text": "Heel hook escape", "language": "en", "style": "ANY"},
            {"text": "Escape da chave de calcanhar", "language": "pt", "style": "BJJ"},
        ],
        "transitions": [
            {"from": "heel-hook-finish", "to": "open-guard", "type": "ESCAPE"},
        ],
        "videos": [
            {
                "external_id": "vid00000061",
                "title": "Heel Hook Defense Foot Position",
                "channel": "Lower Limb Study",
                "start_seconds": 0,
                "duration_seconds": 400,
                "language": "en",
                "is_primary": True,
            },
        ],
        "links": [
            {"to": "heel-hook", "relation": "COUNTERED_BY"},
            {"to": "knee-bar-escape", "relation": "VARIATION_OF"},
        ],
    },
    {
        "id": "tech-turtle-stand-up",
        "slug": "turtle-stand-up",
        "name": "Turtle Stand-Up",
        "summary": "Rise from the turtle position by posting a foot and elevating under the opponent's pressure.",
        "description_md": "The turtle stand-up converts a defensive position into a return to the feet. "
                          "Post one foot between your hands and drive through your hips.\n\n"
                          "Keep your head tucked until you are upright. "
                          "Turn to face the opponent as soon as you stand.",
        "difficulty": "BEGINNER",
        "risk_level": "LOW",
        "styles": ["BJJ", "ANY"],
        "rule_sets": [
            {"code": "GENERAL", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "IBJJF_GI", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "IBJJF_NOGI", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "ADCC", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "ACADEMY", "legality": "LEGAL", "min_belt": "WHITE"},
        ],
        "mechanics": ["ESCAPE", "TRANSITION"],
        "steps": [
            "Keep your elbows tight and head tucked.",
            "Step one foot between your hands.",
            "Grab your shin or pant leg.",
            "Drive through your hips to stand.",
            "Turn to face the opponent.",
        ],
        "aliases": [
            {"text": "Turtle stand-up", "language": "en", "style": "BJJ"},
            {"text": "Levantar da tartaruga", "language": "pt", "style": "BJJ"},
        ],
        "transitions": [
            {"from": "turtle", "to": "standing", "type": "RECOVERY"},
        ],
        "videos": [
            {
                "external_id": "vid00000062",
                "title": "Turtle to Standing Recovery",
                "channel": "Blue Belt Notes",
                "start_seconds": 0,
                "duration_seconds": 330,
                "language": "en",
                "is_primary": True,
            },
        ],
        "links": [
            {"to": "turtle-back-take", "relation": "COUNTERED_BY"},
            {"to": "guard-recovery", "relation": "VARIATION_OF"},
        ],
    },
    {
        "id": "tech-knee-bar-escape",
        "slug": "knee-bar-escape",
        "name": "Knee Bar Escape",
        "summary": "Turn the knee toward the lock and straighten the leg before the attacker can extend the joint.",
        "description_md": "A kneebar is best defended before it is fully locked. "
                          "Rotate your knee toward the attacker and turn your foot over.\n\n"
                          "Use your hands to break their grip. "
                          "Once the leg is free, turn toward them and re-establish guard.",
        "difficulty": "INTERMEDIATE",
        "risk_level": "HIGH",
        "styles": ["BJJ", "SAMBO"],
        "rule_sets": [
            {"code": "GENERAL", "legality": "LEGAL", "min_belt": "BLUE"},
            {"code": "ADCC", "legality": "LEGAL", "min_belt": "BLUE"},
            {"code": "ACADEMY", "legality": "LEGAL", "min_belt": "BLUE"},
        ],
        "mechanics": ["ESCAPE", "TRANSITION"],
        "steps": [
            "Turn your knee toward the attacker.",
            "Point and rotate your foot.",
            "Break their grip with your hands.",
            "Straighten the leg and pull it away.",
            "Recover guard or stand up.",
        ],
        "aliases": [
            {"text": "Knee bar escape", "language": "en", "style": "ANY"},
            {"text": "Escape da chave de joelho", "language": "pt", "style": "BJJ"},
        ],
        "transitions": [
            {"from": "knee-bar-finish", "to": "open-guard", "type": "ESCAPE"},
        ],
        "videos": [],
        "links": [
            {"to": "kneebar", "relation": "COUNTERED_BY"},
            {"to": "heel-hook-escape", "relation": "VARIATION_OF"},
        ],
    },
    {
        "id": "tech-side-control-pin",
        "slug": "side-control-pin",
        "name": "Side Control Pin",
        "summary": "A stable side-control hold using head position, chest pressure, and a far-side crossface.",
        "description_md": "Side control is held with structure rather than weight alone. "
                          "Keep your head on the near shoulder and your chest over their torso.\n\n"
                          "Prevent the shrimp with a crossface and a knee in the ribs. "
                          "Move with the opponent instead of fighting their every movement.",
        "difficulty": "BEGINNER",
        "risk_level": "LOW",
        "styles": ["BJJ", "ANY"],
        "rule_sets": [
            {"code": "GENERAL", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "IBJJF_GI", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "IBJJF_NOGI", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "ADCC", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "ACADEMY", "legality": "LEGAL", "min_belt": "WHITE"},
        ],
        "mechanics": ["PIN", "CONTROL"],
        "steps": [
            "Place your head on the opponent's near shoulder.",
            "Wrap your near arm around their head.",
            "Press your chest into their torso.",
            "Put a knee against their ribs.",
            "Adjust your position as they move.",
        ],
        "aliases": [
            {"text": "Side control pin", "language": "en", "style": "BJJ"},
            {"text": "Fixacao no controle lateral", "language": "pt", "style": "BJJ"},
        ],
        "transitions": [
            {"from": "half-guard", "to": "side-control", "type": "PIN"},
        ],
        "videos": [
            {
                "external_id": "vid00000063",
                "title": "Side Control Head Position",
                "channel": "Pressure Project",
                "start_seconds": 0,
                "duration_seconds": 400,
                "language": "en",
                "is_primary": True,
            },
        ],
        "links": [
            {"to": "frame-and-shrimp-escape", "relation": "COUNTERED_BY"},
            {"to": "americana", "relation": "LEADS_TO"},
        ],
    },
    {
        "id": "tech-mount-maintenance",
        "slug": "mount-maintenance",
        "name": "Mount Maintenance",
        "summary": "Keep mount by tracking the opponent's hips with your knees and re-clamping whenever they bridge.",
        "description_md": "Mount is lost when the knees drift too high. "
                          "Keep your knees at the opponent's ribs and adjust as they move.\n\n"
                          "Post a hand when they bridge and follow their roll. "
                          "A stable mount opens armbars and triangles.",
        "difficulty": "BEGINNER",
        "risk_level": "LOW",
        "styles": ["BJJ", "ANY"],
        "rule_sets": [
            {"code": "GENERAL", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "IBJJF_GI", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "IBJJF_NOGI", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "ADCC", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "ACADEMY", "legality": "LEGAL", "min_belt": "WHITE"},
        ],
        "mechanics": ["PIN", "CONTROL"],
        "steps": [
            "Keep your knees at the opponent's ribs.",
            "Clamp your legs when they bridge.",
            "Post a hand to maintain balance.",
            "Follow their movement with your hips.",
            "Reclaim center immediately.",
        ],
        "aliases": [
            {"text": "Mount maintenance", "language": "en", "style": "BJJ"},
            {"text": "Manutencao da montada", "language": "pt", "style": "BJJ"},
        ],
        "transitions": [
            {"from": "side-control", "to": "mount", "type": "TRANSITION"},
        ],
        "videos": [
            {
                "external_id": "vid00000064",
                "title": "Mount Knee Position and Recovery",
                "channel": "Matcraft Labs",
                "start_seconds": 20,
                "duration_seconds": 360,
                "language": "en",
                "is_primary": True,
            },
        ],
        "links": [
            {"to": "bridge-and-roll-escape", "relation": "COUNTERED_BY"},
            {"to": "cross-body-armbar", "relation": "LEADS_TO"},
        ],
    },
    {
        "id": "tech-back-control-seatbelt",
        "slug": "back-control-seatbelt",
        "name": "Back Control Seatbelt",
        "summary": "Secure the back with one arm around the torso and the other across the chest, then insert hooks.",
        "description_md": "The seatbelt grip is the foundation of back control. "
                          "One arm wraps the waist while the other crosses the near shoulder.\n\n"
                          "Keep your chest on their back and insert hooks. "
                          "Once stable, look for the rear naked choke or bow and arrow.",
        "difficulty": "BEGINNER",
        "risk_level": "LOW",
        "styles": ["BJJ", "ANY"],
        "rule_sets": [
            {"code": "GENERAL", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "IBJJF_GI", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "IBJJF_NOGI", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "ADCC", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "ACADEMY", "legality": "LEGAL", "min_belt": "WHITE"},
        ],
        "mechanics": ["CONTROL", "PIN"],
        "steps": [
            "Wrap one arm around the opponent's waist.",
            "Cross the other arm over their chest.",
            "Glue your chest to their back.",
            "Insert both hooks inside the thighs.",
            "Adjust to the choke when stable.",
        ],
        "aliases": [
            {"text": "Back control seatbelt", "language": "en", "style": "BJJ"},
            {"text": "Cinto de seguranca nas costas", "language": "pt", "style": "BJJ"},
        ],
        "transitions": [
            {"from": "back-control", "to": "back-body-lock", "type": "TRANSITION"},
        ],
        "videos": [
            {
                "external_id": "vid00000065",
                "title": "Seatbelt Grip and Hook Entry",
                "channel": "Back Attack Lab",
                "start_seconds": 10,
                "duration_seconds": 385,
                "language": "en",
                "is_primary": True,
            },
        ],
        "links": [
            {"to": "rear-naked-choke", "relation": "LEADS_TO"},
            {"to": "back-control-escape", "relation": "COUNTERED_BY"},
        ],
    },
    {
        "id": "tech-knee-on-belly-control",
        "slug": "knee-on-belly-control",
        "name": "Knee on Belly Control",
        "summary": "A mobile pin with one knee pressing the abdomen and the other leg posting for balance.",
        "description_md": "Knee on belly creates pressure while keeping the top athlete mobile. "
                          "Point your toes and keep the knee on the soft part of the abdomen.\n\n"
                          "If the opponent rolls, hop over and re-establish. "
                          "Use the position to attack armbars or move to mount.",
        "difficulty": "BEGINNER",
        "risk_level": "LOW",
        "styles": ["BJJ", "ANY"],
        "rule_sets": [
            {"code": "GENERAL", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "IBJJF_GI", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "IBJJF_NOGI", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "ADCC", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "ACADEMY", "legality": "LEGAL", "min_belt": "WHITE"},
        ],
        "mechanics": ["PIN", "CONTROL"],
        "steps": [
            "Place one knee across the opponent's abdomen.",
            "Point the toes of the planted leg.",
            "Post the other foot wide.",
            "Keep your hands ready to frame.",
            "Hop over as the opponent rolls.",
        ],
        "aliases": [
            {"text": "Knee on belly control", "language": "en", "style": "BJJ"},
            {"text": "Controle de joelho no ventre", "language": "pt", "style": "BJJ"},
        ],
        "transitions": [
            {"from": "side-control", "to": "knee-on-belly", "type": "PIN"},
        ],
        "videos": [
            {
                "external_id": "vid00000066",
                "title": "Knee on Belly Balance Drill",
                "channel": "Pressure Project",
                "start_seconds": 0,
                "duration_seconds": 350,
                "language": "en",
                "is_primary": True,
            },
        ],
        "links": [
            {"to": "side-control-pin", "relation": "FOLLOW_UP"},
            {"to": "mount-maintenance", "relation": "LEADS_TO"},
        ],
    },
    {
        "id": "tech-front-headlock-control",
        "slug": "front-headlock-control",
        "name": "Front Headlock Control",
        "summary": "Pin the opponent's head under your chest and control an arm to deny their escape and set up chokes.",
        "description_md": "Front headlock control is a hub for many submissions. "
                          "Keep the head in the armpit and the near arm trapped.\n\n"
                          "Follow the opponent's movement with your legs. "
                          "Darce, anaconda, guillotine, and snap-down attacks all start here.",
        "difficulty": "BEGINNER",
        "risk_level": "LOW",
        "styles": ["BJJ", "CATCH", "ANY"],
        "rule_sets": [
            {"code": "GENERAL", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "IBJJF_GI", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "IBJJF_NOGI", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "ADCC", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "ACADEMY", "legality": "LEGAL", "min_belt": "WHITE"},
        ],
        "mechanics": ["CONTROL", "PIN"],
        "steps": [
            "Catch the opponent's head under your chest.",
            "Trap the near arm with your forearm.",
            "Keep your elbows tight.",
            "Post your legs for balance.",
            "Attack a choke or a turn as they react.",
        ],
        "aliases": [
            {"text": "Front headlock control", "language": "en", "style": "ANY"},
            {"text": "Controle de cabeca e braco", "language": "pt", "style": "BJJ"},
        ],
        "transitions": [
            {"from": "standing", "to": "front-headlock", "type": "TRANSITION"},
        ],
        "videos": [],
        "links": [
            {"to": "guillotine-choke", "relation": "LEADS_TO"},
            {"to": "darce-choke", "relation": "LEADS_TO"},
            {"to": "guillotine-escape", "relation": "COUNTERED_BY"},
        ],
    },
    {
        "id": "tech-guard-recovery",
        "slug": "guard-recovery",
        "name": "Guard Recovery",
        "summary": "Re-establish guard frames after a scramble by pulling the legs between you and the opponent.",
        "description_md": "Guard recovery is the ability to reset after a pass or a scramble. "
                          "Get your shins between the bodies before trying to stand.\n\n"
                          "Use frames and hips together. "
                          "Once the legs are back in place, choose a guard and stabilize.",
        "difficulty": "BEGINNER",
        "risk_level": "LOW",
        "styles": ["BJJ", "ANY"],
        "rule_sets": [
            {"code": "GENERAL", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "IBJJF_GI", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "IBJJF_NOGI", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "ADCC", "legality": "LEGAL", "min_belt": "WHITE"},
            {"code": "ACADEMY", "legality": "LEGAL", "min_belt": "WHITE"},
        ],
        "mechanics": ["TRANSITION", "ESCAPE"],
        "steps": [
            "Frame with your hands at the neck or hip.",
            "Bring your knees between the bodies.",
            "Turn your hips toward the opponent.",
            "Establish shin frames.",
            "Settle into closed or open guard.",
        ],
        "aliases": [
            {"text": "Guard recovery", "language": "en", "style": "BJJ"},
            {"text": "Recuperacao da guarda", "language": "pt", "style": "BJJ"},
        ],
        "transitions": [
            {"from": "scramble", "to": "closed-guard", "type": "RECOVERY"},
            {"from": "bottom-side-control", "to": "bottom-closed-guard", "type": "RECOVERY"},
        ],
        "videos": [
            {
                "external_id": "vid00000067",
                "title": "Guard Recovery After a Scramble",
                "channel": "Guard Lab",
                "start_seconds": 0,
                "duration_seconds": 345,
                "language": "en",
                "is_primary": True,
            },
        ],
        "links": [
            {"to": "frame-and-shrimp-escape", "relation": "FOLLOW_UP"},
            {"to": "turtle-stand-up", "relation": "VARIATION_OF"},
        ],
    },
]

TECHNIQUES += WRIST_LOCK_TECHNIQUES
for _technique in STRIKING_TECHNIQUES:
    _technique["videos"] = CURATED_VIDEOS.get(_technique["slug"], [])
TECHNIQUES += STRIKING_TECHNIQUES

# Judo, Sambo and wrestling throwing syllabus. Osoto Gari is already part of the
# core list above, so the duplicate slug is dropped here for fresh installs.
_EXISTING_SLUGS = {_technique["slug"] for _technique in TECHNIQUES}
for _technique in THROWING_SYLLABUS:
    if _technique["slug"] in _EXISTING_SLUGS:
        continue
    _technique["videos"] = THROW_CURATED_VIDEOS.get(_technique["slug"], [])
    TECHNIQUES.append(_technique)
    _EXISTING_SLUGS.add(_technique["slug"])

# Leg-lock syllabus (ankle locks, heel hooks, splay and spine attacks).
for _technique in LEG_LOCK_TECHNIQUES:
    if _technique["slug"] in _EXISTING_SLUGS:
        continue
    _technique["videos"] = LEG_LOCK_CURATED_VIDEOS.get(_technique["slug"], [])
    TECHNIQUES.append(_technique)
    _EXISTING_SLUGS.add(_technique["slug"])

# Named wrist-lock mechanisms (flexion, supination, pronation, rotation,
# extension plus adduction) with their Japanese terminology.
for _technique in WRIST_LOCK_MECHANISMS:
    if _technique["slug"] in _EXISTING_SLUGS:
        continue
    _technique["videos"] = WRIST_MECHANIC_CURATED_VIDEOS.get(_technique["slug"], [])
    TECHNIQUES.append(_technique)
    _EXISTING_SLUGS.add(_technique["slug"])

# Muay Thai clinch tie-ups and the positions they establish.
for _technique in CLINCH_TECHNIQUES:
    if _technique["slug"] in _EXISTING_SLUGS:
        continue
    _technique["videos"] = CLINCH_CURATED_VIDEOS.get(_technique["slug"], [])
    TECHNIQUES.append(_technique)
    _EXISTING_SLUGS.add(_technique["slug"])

SOURCE_CLAIMS: List[Dict[str, Any]] = [
    {
        "id": "claim-0001",
        "entity_type": "TECHNIQUE",
        "entity_id": "tech-cross-body-armbar",
        "field": "summary",
        "value_json": '"An arm lock applied from mount by isolating the arm across the body."',
        "source_kind": "WIKI",
        "source_title": "Community syllabus notes: mounted arm locks",
        "source_url": "https://example.org/wiki/mounted-arm-locks",
        "extracted_by": "SCRAPER",
        "confidence": 0.62,
        "status": "NEEDS_REVIEW",
    },
    {
        "id": "claim-0002",
        "entity_type": "ALIAS",
        "entity_id": "tech-rear-naked-choke",
        "field": "aliases",
        "value_json": '[{"text":"Mata-leao","language":"pt","style":"BJJ"}]',
        "source_kind": "COMMUNITY",
        "source_title": "Lusophone grappling glossary thread",
        "source_url": "https://example.org/forum/glossary-thread",
        "extracted_by": "COMMUNITY",
        "confidence": 0.78,
        "status": "NEEDS_REVIEW",
    },
    {
        "id": "claim-0003",
        "entity_type": "STEP",
        "entity_id": "tech-kneebar",
        "field": "steps",
        "value_json": '["Thread the leg through and clamp the foot."]',
        "source_kind": "LLM",
        "source_title": "Generated instruction draft for knee line entries",
        "source_url": "https://example.org/drafts/knee-line-entry",
        "extracted_by": "LLM",
        "confidence": 0.44,
        "status": "NEEDS_REVIEW",
    },
    {
        "id": "claim-0004",
        "entity_type": "TRANSITION",
        "entity_id": "tech-de-lariva-sweep",
        "field": "transitions",
        "value_json": '{"from":"de-lariva-guard","to":"standing","type":"SWEEP"}',
        "source_kind": "HUMAN",
        "source_title": "Instructor review notes, guard week",
        "source_url": "https://example.org/notes/guard-week",
        "extracted_by": "HUMAN",
        "confidence": 0.91,
        "status": "NEEDS_REVIEW",
    },
    {
        "id": "claim-0005",
        "entity_type": "RULE_SET",
        "entity_id": "tech-heel-hook",
        "field": "rule_sets",
        "value_json": '{"code":"IBJJF_GI","legality":"ILLEGAL","min_belt":"BLACK"}',
        "source_kind": "RULEBOOK",
        "source_title": "Competition rules summary, leg positions",
        "source_url": "https://example.org/rules/leg-positions",
        "extracted_by": "SCRAPER",
        "confidence": 0.55,
        "status": "NEEDS_REVIEW",
    },
    {
        "id": "claim-0006",
        "entity_type": "VIDEO",
        "entity_id": "tech-triangle-choke",
        "field": "videos",
        "value_json": '{"external_id":"vid00000003","is_primary":true}',
        "source_kind": "YOUTUBE",
        "source_title": "Triangle breakdown, unlabeled clip",
        "source_url": "https://example.org/video/triangle-breakdown",
        "extracted_by": "SCRAPER",
        "confidence": 0.35,
        "status": "REJECTED",
    },
    {
        "id": "claim-0007",
        "entity_type": "POSITION",
        "entity_id": None,
        "field": "name",
        "value_json": '"Coyote Guard"',
        "source_kind": "COMMUNITY",
        "source_title": "Informal position name proposal",
        "source_url": "https://example.org/forum/position-proposal",
        "extracted_by": "COMMUNITY",
        "confidence": 0.22,
        "status": "REJECTED",
    },
    {
        "id": "claim-0008",
        "entity_type": "ALIAS",
        "entity_id": "tech-hip-toss",
        "field": "aliases",
        "value_json": '[{"text":"O-goshi","language":"ja","style":"JUDO"}]',
        "source_kind": "WIKI",
        "source_title": "Throwing terminology reference",
        "source_url": "https://example.org/wiki/throwing-terms",
        "extracted_by": "SCRAPER",
        "confidence": 0.83,
        "status": "NEEDS_REVIEW",
    },
    {
        "id": "claim-0009",
        "entity_type": "TECHNIQUE",
        "entity_id": None,
        "field": "canonical_name",
        "value_json": '"Flying Scissor Sweep"',
        "source_kind": "LLM",
        "source_title": "Proposed advanced syllabus addition",
        "source_url": "https://example.org/drafts/advanced-syllabus",
        "extracted_by": "LLM",
        "confidence": 0.48,
        "status": "NEEDS_REVIEW",
    },
    {
        "id": "claim-0010",
        "entity_type": "STEP",
        "entity_id": "tech-rear-naked-choke",
        "field": "steps",
        "value_json": '["Slide the choking arm beneath the chin."]',
        "source_kind": "HUMAN",
        "source_title": "Coach correction on choke mechanics",
        "source_url": "https://example.org/notes/choke-mechanics",
        "extracted_by": "HUMAN",
        "confidence": 0.95,
        "status": "NEEDS_REVIEW",
    },
]

CONTRIBUTIONS: List[Dict[str, Any]] = [
    {
        "id": "contrib-0001",
        "user_email": "mina@example.com",
        "kind": "NEW_TRANSITION",
        "payload_json": '{"technique":"tech-omoplata","from":"open-guard","to":"back-control","type":"TRANSITION"}',
        "status": "PENDING",
        "note": "Observed in training; needs instructor confirmation.",
    },
    {
        "id": "contrib-0002",
        "user_email": "rafa@example.com",
        "kind": "NEW_ALIAS",
        "payload_json": '{"technique":"tech-americana","text":"Chave americana","language":"pt","style":"BJJ"}',
        "status": "APPROVED",
        "note": "Verified by two native Portuguese speakers.",
    },
    {
        "id": "contrib-0003",
        "user_email": "yuki@example.com",
        "kind": "CORRECTION",
        "payload_json": '{"technique":"tech-hip-toss","field":"aliases","value":"O-goshi"}',
        "status": "APPROVED",
        "note": "Language tag corrected from en to ja.",
    },
    {
        "id": "contrib-0004",
        "user_email": "sam@example.com",
        "kind": "NEW_VIDEO",
        "payload_json": '{"technique":"tech-turtle-stand-up","external_id":"vid00000062","is_primary":false}',
        "status": "REJECTED",
        "note": "External id duplicated an existing primary reference.",
    },
    {
        "id": "contrib-0005",
        "user_email": "leo@example.com",
        "kind": "NEW_TECHNIQUE",
        "payload_json": '{"name":"Flying Scissor Sweep","difficulty":"ADVANCED"}',
        "status": "DUPLICATE",
        "note": "Covered by the existing scissor sweep family.",
    },
    {
        "id": "contrib-0006",
        "user_email": "ana@example.com",
        "kind": "NEW_ALIAS",
        "payload_json": '{"technique":"tech-triangle-choke","text":"Sankaku-jime","language":"ja","style":"JUDO"}',
        "status": "PENDING",
        "note": "Awaiting judo terminology review.",
    },
    {
        "id": "contrib-0007",
        "user_email": "tomas@example.com",
        "kind": "CORRECTION",
        "payload_json": '{"technique":"tech-kneebar","field":"risk_level","value":"HIGH"}',
        "status": "APPROVED",
        "note": "Aligned with the academy safety policy.",
    },
]
