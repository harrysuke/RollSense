"""Muay Thai clinch positions and tie-ups.

Six named clinch grips and the six tie-up techniques that establish them. The
Thai clinch is not one hold but a set of grips a fighter cycles through while
staying upright: the plum, the single collar tie, the over-under, the double
underhook, arm control and the body lock.

Each technique is modelled as an edge into its own position node, then onward
into the generic `clinch` node — the tie-up is the entry, the named position is
the grip you hold, and the clinch is where the knees, elbows and sweeps live.

Thai-script aliases are limited to terms confirmed in the Muay Thai Bible
glossary (`ปล้ำ` plum/clinch, `จับเข้า` chap khao, `ทิ้งน้ำหนัก` thip khwam).
Grips with no confirmed native term carry English and romanised aliases only
rather than a transliteration guess.

Sources are named in the migration, not here: `clinch_data.py` is pure data.
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional

CLINCH_NOTE = (
    "Muay Thai clinch: knees and elbows are scored and the clinch is allowed as "
    "long as the fighters keep working. No grabbing below the waist, no taking "
    "the back and no lifting an opponent off the ground. Sweeps score; throwing "
    "an opponent straight backward from a body lock is a foul."
)

MUAY_THAI_STYLE = ["MUAY_THAI", "ANY"]


def _rules(min_belt: str = "WHITE") -> List[Dict[str, str]]:
    return [{
        "code": "MUAY_THAI",
        "legality": "LEGAL",
        "min_belt": min_belt,
        "notes": CLINCH_NOTE,
    }]


def _technique(
    slug: str,
    name: str,
    summary: str,
    description: str,
    mechanics: List[str],
    steps: List[str],
    aliases: List[Dict[str, str]],
    position_slug: str,
    difficulty: str = "BEGINNER",
    risk: str = "LOW",
    min_belt: str = "WHITE",
    links: Optional[List[Dict[str, str]]] = None,
) -> Dict[str, Any]:
    """Build a tie-up technique that enters `position_slug` and settles in the clinch."""
    return {
        "id": f"tech-{slug}",
        "slug": slug,
        "name": name,
        "summary": summary,
        "description_md": f"{description}\n\n{CLINCH_NOTE}",
        "difficulty": difficulty,
        "risk_level": risk,
        "styles": list(MUAY_THAI_STYLE),
        "rule_sets": _rules(min_belt),
        "mechanics": mechanics,
        "steps": steps,
        "aliases": aliases,
        "links": links or [],
        "transitions": [
            {"from": "standing", "to": position_slug, "type": "TRANSITION"},
            {"from": position_slug, "to": "clinch", "type": "TRANSITION"},
        ],
        "videos": [],
    }


# ---------------------------------------------------------------------------
# Positions
# ---------------------------------------------------------------------------

CLINCH_POSITIONS: List[Dict[str, Any]] = [
    {
        "id": "pos-muay-thai-plum",
        "slug": "muay-thai-plum",
        "name": "Muay Thai Plum (Double Collar Tie)",
        "category": "CLINCH",
        "context": "BOTH",
        "description": (
            "Both hands cupped behind the opponent's head with the elbows pinched tight "
            "against the ribs. The plum is the clinch most associated with Muay Thai abroad: "
            "it breaks posture, opens the ribs to straight knees and short elbows, and leads "
            "into almost every other clinch grip."
        ),
        "aliases": [
            {"text": "Muay Thai Plum", "language": "en", "style": "MUAY_THAI"},
            {"text": "Double Collar Tie", "language": "en", "style": "MUAY_THAI"},
            {"text": "Thai Plum", "language": "en", "style": "MUAY_THAI"},
            {"text": "Plum Clinch", "language": "en", "style": "ANY"},
            {"text": "Plam", "language": "en", "style": "MUAY_THAI"},
            {"text": "ปล้ำ", "language": "th", "style": "MUAY_THAI"},
            {"text": "ปล้ำมัดหมู", "language": "th", "style": "MUAY_THAI"},
        ],
    },
    {
        "id": "pos-muay-thai-single-collar-tie",
        "slug": "muay-thai-single-collar-tie",
        "name": "Muay Thai Single Collar Tie",
        "category": "CLINCH",
        "context": "BOTH",
        "description": (
            "One hand on the back of the opponent's neck and the other controlling their "
            "bicep or upper arm. More common in Thailand than the full plum, because it is "
            "harder to counter: it holds the head, keeps a hand free to strike, and gives "
            "better control of the opponent's angle."
        ),
        "aliases": [
            {"text": "Muay Thai Single Collar Tie", "language": "en", "style": "MUAY_THAI"},
            {"text": "Single Collar Tie", "language": "en", "style": "MUAY_THAI"},
            {"text": "Half Plum", "language": "en", "style": "ANY"},
            {"text": "Single Collar", "language": "en", "style": "ANY"},
            {"text": "จับเข้า", "language": "th", "style": "MUAY_THAI"},
            {"text": "จับ", "language": "th", "style": "MUAY_THAI"},
        ],
    },
    {
        "id": "pos-muay-thai-double-underhook",
        "slug": "muay-thai-double-underhook",
        "name": "Muay Thai Double Underhook",
        "category": "CLINCH",
        "context": "BOTH",
        "description": (
            "Both arms hooked under the opponent's armpits with the head pressed into their "
            "chest. The double underhook is the highest-control grip in the Thai clinch: the "
            "arms are pinned, the posture is broken and the ribs are exposed for knees and "
            "body-lock sweeps."
        ),
        "aliases": [
            {"text": "Muay Thai Double Underhook", "language": "en", "style": "MUAY_THAI"},
            {"text": "Double Underhook", "language": "en", "style": "MUAY_THAI"},
            {"text": "Double Underhooks", "language": "en", "style": "ANY"},
            {"text": "Low Clinch", "language": "en", "style": "ANY"},
            {"text": "Double Under", "language": "en", "style": "ANY"},
        ],
    },
    {
        "id": "pos-muay-thai-over-under-tie",
        "slug": "muay-thai-over-under-tie",
        "name": "Muay Thai Over-Under Tie",
        "category": "CLINCH",
        "context": "BOTH",
        "description": (
            "One arm over the opponent's arm and one arm under — the 50/50 or half-half "
            "clinch. A neutral, wrestling-style tie that most clinch exchanges pass through "
            "on the way to something better, used for twisting, sweeping and changing levels "
            "without surrendering head control."
        ),
        "aliases": [
            {"text": "Muay Thai Over-Under Tie", "language": "en", "style": "MUAY_THAI"},
            {"text": "Over-Under Tie", "language": "en", "style": "MUAY_THAI"},
            {"text": "Over Under Clinch", "language": "en", "style": "ANY"},
            {"text": "50/50 Clinch", "language": "en", "style": "ANY"},
            {"text": "Half-Half", "language": "en", "style": "ANY"},
        ],
    },
    {
        "id": "pos-muay-thai-arm-control",
        "slug": "muay-thai-arm-control",
        "name": "Muay Thai Arm / Bicep Control",
        "category": "CLINCH",
        "context": "BOTH",
        "description": (
            "Both hands on the opponent's biceps or upper arms, pinning the arms against "
            "their own ribs so that neither a punch nor a short elbow can be launched. Used "
            "as a frame to hold the distance while attacking the body, and as the platform "
            "for the free low kick."
        ),
        "aliases": [
            {"text": "Muay Thai Arm Control", "language": "en", "style": "MUAY_THAI"},
            {"text": "Bicep Control", "language": "en", "style": "MUAY_THAI"},
            {"text": "Double Bicep Control", "language": "en", "style": "MUAY_THAI"},
            {"text": "Arm Control", "language": "en", "style": "ANY"},
            {"text": "Inside Bicep Control", "language": "en", "style": "ANY"},
        ],
    },
    {
        "id": "pos-muay-thai-side-clinch",
        "slug": "muay-thai-side-clinch",
        "name": "Muay Thai Side Clinch / Body Lock",
        "category": "CLINCH",
        "context": "BOTH",
        "description": (
            "Both arms wrapped around the opponent's torso below their arms, with the head "
            "on the outside of their shoulder. It trades head control for body control: the "
            "ribs are exposed to knees and the hips are in position to turn, sweep or dump. "
            "Throwing an opponent straight backward from a body lock is a foul."
        ),
        "aliases": [
            {"text": "Muay Thai Side Clinch", "language": "en", "style": "MUAY_THAI"},
            {"text": "Side Clinch", "language": "en", "style": "MUAY_THAI"},
            {"text": "Body Lock", "language": "en", "style": "MUAY_THAI"},
            {"text": "Body Lock Clinch", "language": "en", "style": "ANY"},
            {"text": "Side Position Lock", "language": "en", "style": "ANY"},
        ],
    },
]


# ---------------------------------------------------------------------------
# Tie-up techniques
# ---------------------------------------------------------------------------

CLINCH_TECHNIQUES: List[Dict[str, Any]] = [
    _technique(
        "muay-thai-double-collar-tie", "Double Collar Tie (Thai Plum)",
        "Both hands behind the opponent's head with the elbows tight — the plum breaks "
        "posture and opens the ribs to knees.",
        "The plum is taken by reaching both hands behind the opponent's neck and clasping "
        "palm to the back of the hand. Never interlace the fingers: it feels natural and it "
        "is how fingers get broken. Draw the elbows in against their collarbone and move your "
        "head to the side of theirs so it stays out of range of their strikes, then pull the "
        "head down onto your chest. Once the posture is broken the ribs are open for straight "
        "knees and short elbows.\n\n"
        "Outside Thailand the plum is the signature image of the Muay Thai clinch, but it is "
        "comparatively rare in actual Thai practice. Skilled Thai fighters escape it easily "
        "and rarely hold it long, because the single collar tie is easier to keep and harder "
        "to counter. Treat the plum as the position you have seen on film and the single "
        "collar tie as the position you will actually use.",
        ["CLINCH", "CONTROL"],
        [
            "Close the distance behind a strike or off a caught kick, with the guard already up.",
            "Reach both hands behind the opponent's neck and clasp palm to the back of your hand.",
            "Draw the elbows in against their collarbone and move your head to the side of theirs.",
            "Pull the head down onto your chest to break their posture and open the ribs.",
            "Step in and drive a straight knee into the body, or turn the plum into a sweep.",
        ],
        [
            {"text": "Double Collar Tie", "language": "en", "style": "MUAY_THAI"},
            {"text": "Thai Plum", "language": "en", "style": "MUAY_THAI"},
            {"text": "Plum Clinch", "language": "en", "style": "ANY"},
            {"text": "Plam Matum", "language": "en", "style": "MUAY_THAI"},
            {"text": "ปล้ำมัดหมู", "language": "th", "style": "MUAY_THAI"},
            {"text": "ปล้ำ", "language": "th", "style": "MUAY_THAI"},
        ],
        "muay-thai-plum",
        difficulty="INTERMEDIATE", risk="MEDIUM", min_belt="BLUE",
        links=[
            {"to": "muay-thai-knee", "relation": "LEADS_TO"},
            {"to": "muay-thai-elbow", "relation": "LEADS_TO"},
            {"to": "muay-thai-single-collar-tie", "relation": "FOLLOW_UP"},
        ],
    ),
    _technique(
        "muay-thai-single-collar-tie", "Single Collar Tie",
        "One hand behind the neck and the other on the bicep — the grip Thai fighters "
        "actually use most.",
        "The single collar tie puts one hand on the back of the opponent's neck and the other "
        "around their bicep or upper arm. It is the workhorse of the Thai clinch: easier to "
        "hold than the plum, harder for the opponent to counter, and it leaves a hand free to "
        "work a knee or an elbow while the collar hand controls the head.\n\n"
        "The tie also controls angle. With one hand on the neck you can turn the opponent's "
        "head to the side and away from their power hand, then step around it. If they fight "
        "the neck grip, release it and re-establish with the arm control instead — the single "
        "collar tie and bicep control are two halves of the same grip, and the free hand "
        "dropping onto the bicep is what turns one into the other.",
        ["CLINCH", "CONTROL"],
        [
            "Close the distance and place one hand on the back of the opponent's neck.",
            "Place the other hand on their bicep or upper arm, elbow tucked to your own ribs.",
            "Pull the head slightly to the side and down so their chin is off line.",
            "Drop the free hand onto the bicep to load the arm control and shut down the punches.",
            "Step in and drive a diagonal knee into the body.",
        ],
        [
            {"text": "Single Collar Tie", "language": "en", "style": "MUAY_THAI"},
            {"text": "Half Plum", "language": "en", "style": "ANY"},
            {"text": "Single Collar", "language": "en", "style": "ANY"},
            {"text": "Chap Khao", "language": "en", "style": "MUAY_THAI"},
            {"text": "จับเข้า", "language": "th", "style": "MUAY_THAI"},
        ],
        "muay-thai-single-collar-tie",
        links=[
            {"to": "muay-thai-arm-control", "relation": "LEADS_TO"},
            {"to": "muay-thai-knee", "relation": "LEADS_TO"},
        ],
    ),
    _technique(
        "muay-thai-double-underhook", "Double Underhooks (Low Clinch)",
        "Both arms under the armpits with the head on the chest — the highest-control grip "
        "in the Thai clinch.",
        "The double underhook is taken by stepping in chest to chest, threading both arms "
        "under the opponent's armpits and locking the hands behind their back, with your head "
        "pressed into their chest. Your shoulders and biceps go under their armpits and the "
        "elbows stay tight to your own ribs, which removes their hands from the exchange "
        "entirely.\n\n"
        "Control this strong and it is the setup for body-lock sweeps and knees. It is also "
        "the grip most worth escaping: the over-under tie, the body lock and the plum are all "
        "standard answers to being caught in double underhooks, so treat it as a position you "
        "attack from quickly rather than a place you live.",
        ["CLINCH", "CONTROL"],
        [
            "Step in chest to chest as the opponent's weight shifts forward.",
            "Thread both arms under the armpits and clasp the hands behind the back.",
            "Keep the elbows tight to your own ribs and press your head into their chest.",
            "Pin the arms and lift the hips to open the ribs to knees.",
            "Widen the base and turn the hips to sweep, or step out into the body lock.",
        ],
        [
            {"text": "Double Underhooks", "language": "en", "style": "MUAY_THAI"},
            {"text": "Double Underhook Clinch", "language": "en", "style": "MUAY_THAI"},
            {"text": "Low Clinch", "language": "en", "style": "ANY"},
            {"text": "Double Under", "language": "en", "style": "ANY"},
        ],
        "muay-thai-double-underhook",
        difficulty="INTERMEDIATE", risk="MEDIUM", min_belt="BLUE",
        links=[
            {"to": "muay-thai-side-clinch", "relation": "LEADS_TO"},
            {"to": "muay-thai-knee", "relation": "LEADS_TO"},
            {"to": "muay-thai-over-under-tie", "relation": "COUNTERED_BY"},
            {"to": "muay-thai-side-clinch", "relation": "COUNTERED_BY"},
            {"to": "muay-thai-double-collar-tie", "relation": "COUNTERED_BY"},
        ],
    ),
    _technique(
        "muay-thai-over-under-tie", "Over-Under Tie",
        "One arm over, one arm under — the neutral 50/50 clinch where most clinch "
        "exchanges are decided.",
        "The over-under tie places one arm over the opponent's arm and the other under, which "
        "is the neutral 50/50 or half-half position: each fighter holds one side and fights "
        "for the inside hand. It is a wrestling-style tie rather than a pure head control, and "
        "it is the position most clinch exchanges pass through on the way to something better.\n\n"
        "From here the useful directions are a twist, rotating the trapped arm and the spine "
        "together; a sweep, pulling them over your hip as they step; and a level change — the "
        "over-under is the usual road to the double underhook and to the body lock. It is also "
        "the standard answer to being caught in double underhooks, because the over-hook arm "
        "pulls the shoulders down while the under-hook arm keeps working inside.",
        ["CLINCH", "CONTROL"],
        [
            "Reach one arm over the opponent's shoulder and the other under their near armpit.",
            "Lock the hands together and keep the elbows tight to your own body.",
            "Fight for the inside hand — the tie is only secure while you are inside.",
            "Pull the trapped arm across and rotate the hips to twist the spine.",
            "Sweep the feet as they step, or drop the level into the body lock.",
        ],
        [
            {"text": "Over-Under Tie", "language": "en", "style": "MUAY_THAI"},
            {"text": "Over Under Clinch", "language": "en", "style": "MUAY_THAI"},
            {"text": "50/50 Clinch", "language": "en", "style": "ANY"},
            {"text": "Half-Half", "language": "en", "style": "ANY"},
        ],
        "muay-thai-over-under-tie",
        links=[
            {"to": "muay-thai-side-clinch", "relation": "LEADS_TO"},
            {"to": "muay-thai-double-underhook", "relation": "FOLLOW_UP"},
        ],
    ),
    _technique(
        "muay-thai-arm-control", "Arm / Bicep Control",
        "Both hands on the opponent's biceps, pinning the arms so no punch or elbow can be "
        "launched.",
        "Arm control — usually double bicep control — puts both hands on the opponent's "
        "biceps or upper arms and pins them against their own ribs. With the arms stuck, "
        "neither the straight punch nor the short elbow can be thrown, and the opponent has "
        "to break your grip before they can score.\n\n"
        "It is also a frame. Inside bicep control controls the distance without committing the "
        "neck, and it is the platform for the free kick: pin the arms, break the stance, and "
        "the leg comes free for a low kick. Control the arms and the fight comes to you.",
        ["CLINCH", "CONTROL"],
        [
            "Close the distance and place both hands on the opponent's biceps.",
            "Squeeze the arms toward their own ribs and keep the elbows soft.",
            "Widen the stance and drive forward to keep the chest pressure on.",
            "Pin the arms with one hand and break the opponent's stance with a push or a trip.",
            "Step off the line and drive the low kick into the free leg.",
        ],
        [
            {"text": "Arm Control", "language": "en", "style": "MUAY_THAI"},
            {"text": "Bicep Control", "language": "en", "style": "MUAY_THAI"},
            {"text": "Double Bicep Control", "language": "en", "style": "MUAY_THAI"},
            {"text": "Inside Bicep Control", "language": "en", "style": "ANY"},
        ],
        "muay-thai-arm-control",
        links=[
            {"to": "muay-thai-low-kick", "relation": "FOLLOW_UP"},
            {"to": "muay-thai-single-collar-tie", "relation": "FOLLOW_UP"},
        ],
    ),
    _technique(
        "muay-thai-side-clinch", "Side Clinch / Body Lock",
        "Both arms around the torso below the arms — body control that opens the knees and "
        "turns the hips for dumps.",
        "The side clinch, or body lock, wraps both arms around the opponent's torso below "
        "their arms with your head on the outside of their shoulder. Head control is "
        "surrendered for body control: the ribs are exposed to knees and the hips are in "
        "position to turn, sweep or dump.\n\n"
        "In Muay Thai the throw has a shape. You turn over your hip rather than pushing the "
        "opponent straight back, and throwing an opponent directly backward from a body lock "
        "is a foul. The Thai term for the dump that follows is ทิ้งน้ำหนัก (thip khwam), "
        "literally dropping the weight. The same grip in MMA and wrestling has a different "
        "purpose: it is the entry to a takedown, and a fighter who wraps up a pure plum in a "
        "cage is usually on the way down.",
        ["CLINCH", "CONTROL"],
        [
            "Drop your level and drive in under the opponent's arms.",
            "Wrap both arms around the torso below the armpits, hands clasped behind the back.",
            "Lock the position with your head on the outside of their shoulder and your hips in.",
            "Open the knees and drive them into the ribs of the body you are holding.",
            "Turn over the hip to sweep or dump — never push the opponent straight backward.",
        ],
        [
            {"text": "Side Clinch", "language": "en", "style": "MUAY_THAI"},
            {"text": "Body Lock", "language": "en", "style": "MUAY_THAI"},
            {"text": "Body Lock Clinch", "language": "en", "style": "ANY"},
            {"text": "Side Position Lock", "language": "en", "style": "ANY"},
            {"text": "Thip Khwam", "language": "en", "style": "MUAY_THAI"},
            {"text": "ทิ้งน้ำหนัก", "language": "th", "style": "MUAY_THAI"},
        ],
        "muay-thai-side-clinch",
        difficulty="INTERMEDIATE", risk="MEDIUM", min_belt="BLUE",
        links=[
            {"to": "muay-thai-knee", "relation": "LEADS_TO"},
        ],
    ),
]
