"""Kyokushin and Muay Thai striking syllabus for ACBJJ Battle Jiu-Jitsu.

ACBJJ Battle permits punches, kicks, knees and elbows standing and on the
ground, but no strike may land above the collarbone. These records are a
curated training syllabus for that ruleset, not a reproduction of an official
rulebook. Videos are attached by `backfill_striking_videos.py`.
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional

BATTLE_NOTE = (
    "ACBJJ Battle: legal to the body only, standing or on the ground; "
    "no strikes above the collarbone."
)


def _rules(min_belt: str = "WHITE") -> List[Dict[str, str]]:
    return [{
        "code": "ACBJJ_BATTLE",
        "legality": "RESTRICTED",
        "min_belt": min_belt,
        "notes": BATTLE_NOTE,
    }]


def _technique(
    slug: str,
    name: str,
    summary: str,
    description: str,
    styles: List[str],
    mechanics: List[str],
    steps: List[str],
    aliases: List[Dict[str, str]],
    difficulty: str = "BEGINNER",
    risk: str = "MEDIUM",
    min_belt: str = "WHITE",
    links: Optional[List[Dict[str, str]]] = None,
    transitions: Optional[List[Dict[str, str]]] = None,
) -> Dict[str, Any]:
    return {
        "id": f"tech-{slug}",
        "slug": slug,
        "name": name,
        "summary": summary,
        "description_md": f"{description}\n\n{BATTLE_NOTE}",
        "difficulty": difficulty,
        "risk_level": risk,
        "styles": styles,
        "rule_sets": _rules(min_belt),
        "mechanics": mechanics,
        "steps": steps,
        "aliases": aliases,
        "links": links or [],
        "transitions": transitions or [],
        "videos": [],
    }


KYOKUSHIN_STYLE = ["KYOKUSHIN", "ANY"]
MUAY_THAI_STYLE = ["MUAY_THAI", "ANY"]

STRIKING_TECHNIQUES: List[Dict[str, Any]] = [
    _technique(
        "gyaku-zuki", "Gyaku Zuki (Reverse Punch)",
        "A reverse punch thrown with the rear hand, driven by hip rotation rather than arm strength.",
        "The rear fist travels straight from the chamber while the lead hip rotates into the target. "
        "In Battle Jiu-Jitsu the strike is aimed at the body, where it can interrupt an entry or punish a squared stance.",
        KYOKUSHIN_STYLE, ["STRIKE", "PUNCH"],
        ["Set the lead hand as a measuring reference.", "Rotate the rear hip and drive the rear fist straight.", "Recoil immediately so the hand returns to guard."],
        [{"text": "Gyaku Zuki", "language": "en", "style": "KYOKUSHIN"}, {"text": "Reverse Punch", "language": "en", "style": "ANY"}, {"text": "Gyaku-zuki", "language": "ja", "style": "KYOKUSHIN"}],
        links=[{"to": "kizami-zuki", "relation": "FOLLOW_UP"}],
    ),
    _technique(
        "oi-zuki", "Oi Zuki (Lunge Punch)",
        "A stepping lunge punch that closes distance behind the lead foot.",
        "The punch and the step land together. Kyokushin uses it to cover ground without telegraphing the commitment, "
        "but against a grappler the step must be backed by an immediate frame or exit.",
        KYOKUSHIN_STYLE, ["STRIKE", "PUNCH"],
        ["Step the lead foot forward as the lead shoulder advances.", "Extend the same-side fist straight to the body.", "Keep the rear heel high and the guard tight."],
        [{"text": "Oi Zuki", "language": "en", "style": "KYOKUSHIN"}, {"text": "Lunge Punch", "language": "en", "style": "ANY"}, {"text": "Stepping Punch", "language": "en", "style": "ANY"}, {"text": "Oi-zuki", "language": "ja", "style": "KYOKUSHIN"}],
        links=[{"to": "mae-geri", "relation": "FOLLOW_UP"}],
    ),
    _technique(
        "kizami-zuki", "Kizami Zuki (Jab)",
        "A short lead-hand jab used to measure range and disrupt an opponent's entry.",
        "The lead fist shoots out and snaps back without shifting the weight. It is the fastest Kyokushin hand strike "
        "and the natural setup for the rear reverse punch.",
        KYOKUSHIN_STYLE, ["STRIKE", "PUNCH"],
        ["Fire the lead fist straight from the guard.", "Keep the elbow quiet and the chin tucked.", "Return the hand before stepping or punching again."],
        [{"text": "Kizami Zuki", "language": "en", "style": "KYOKUSHIN"}, {"text": "Karate Jab", "language": "en", "style": "ANY"}, {"text": "Jab", "language": "en", "style": "ANY"}, {"text": "Kizami-zuki", "language": "ja", "style": "KYOKUSHIN"}],
        links=[{"to": "gyaku-zuki", "relation": "LEADS_TO"}],
    ),
    _technique(
        "mae-geri", "Mae Geri (Front Kick)",
        "A front kick driven straight from the knee to the body or lead leg.",
        "Chamber the knee, extend the foot on a straight line and recoil with the same speed. "
        "In ACBJJ Battle the kick is a distance-management tool against an opponent shooting for the clinch.",
        KYOKUSHIN_STYLE, ["STRIKE", "KICK"],
        ["Lift the knee in front of the body without leaning back.", "Extend the foot straight into the target.", "Recoil the knee and replace the foot quickly."],
        [{"text": "Mae Geri", "language": "en", "style": "KYOKUSHIN"}, {"text": "Front Kick", "language": "en", "style": "ANY"}, {"text": "Mae-geri", "language": "ja", "style": "KYOKUSHIN"}],
    ),
    _technique(
        "mawashi-geri", "Mawashi Geri (Roundhouse Kick)",
        "A roundhouse kick that swings the shin or instep across the opponent's body.",
        "Turn the support foot, rotate the hip and strike through the target with the shin. "
        "Body-level rounds are legal in Battle Jiu-Jitsu; head-level rounds are not.",
        KYOKUSHIN_STYLE, ["STRIKE", "KICK"],
        ["Turn the support foot toward the target.", "Chamber the kicking leg and rotate the hip.", "Strike through with the shin, then recover to stance."],
        [{"text": "Mawashi Geri", "language": "en", "style": "KYOKUSHIN"}, {"text": "Roundhouse Kick", "language": "en", "style": "ANY"}, {"text": "Mawashi-geri", "language": "ja", "style": "KYOKUSHIN"}],
        links=[{"to": "gyaku-zuki", "relation": "LEADS_TO"}],
    ),
    _technique(
        "yoko-geri", "Yoko Geri (Side Kick)",
        "A side kick delivered with the heel or blade of the foot along a lateral line.",
        "The knee chambers across the body and the hip drives the heel outward. It is a strong stopping strike "
        "but telegraphs more than a front kick, so it works best after a hand feint.",
        KYOKUSHIN_STYLE, ["STRIKE", "KICK"],
        ["Chamber the knee across the midline.", "Push the heel sideways into the body target.", "Keep the torso braced and return the leg under control."],
        [{"text": "Yoko Geri", "language": "en", "style": "KYOKUSHIN"}, {"text": "Side Kick", "language": "en", "style": "ANY"}, {"text": "Yoko-geri", "language": "ja", "style": "KYOKUSHIN"}],
        difficulty="INTERMEDIATE",
    ),
    _technique(
        "ushiro-geri", "Ushiro Geri (Back Kick)",
        "A back kick turned from the hip and driven behind the practitioner.",
        "The strike is aimed over the shoulder with the heel. It is useful when an opponent circles behind or "
        "shoots from distance, but it requires careful control under Battle target restrictions.",
        KYOKUSHIN_STYLE, ["STRIKE", "KICK"],
        ["Turn the head and shoulders to sight the target.", "Chamber the knee and drive the heel backward.", "Land balanced and ready to frame or turn."],
        [{"text": "Ushiro Geri", "language": "en", "style": "KYOKUSHIN"}, {"text": "Back Kick", "language": "en", "style": "ANY"}, {"text": "Ushiro-geri", "language": "ja", "style": "KYOKUSHIN"}],
        difficulty="INTERMEDIATE", risk="HIGH",
    ),
    _technique(
        "hiza-geri", "Hiza Geri (Knee Strike)",
        "A direct knee strike used from close range or after securing the clinch.",
        "Drive the knee upward from the hip while controlling the opponent's posture with the hands. "
        "Battle rules allow knees to the body both standing and on the ground.",
        KYOKUSHIN_STYLE, ["STRIKE", "KNEE"],
        ["Close distance and control the opponent's frame.", "Lift the knee straight up from the hip.", "Recover the foot immediately into stance or the clinch."],
        [{"text": "Hiza Geri", "language": "en", "style": "KYOKUSHIN"}, {"text": "Knee Strike", "language": "en", "style": "ANY"}, {"text": "Knee Kick", "language": "en", "style": "ANY"}, {"text": "Hiza-geri", "language": "ja", "style": "KYOKUSHIN"}],
        difficulty="INTERMEDIATE", risk="HIGH", min_belt="BLUE",
        transitions=[{"from": "standing", "to": "clinch", "type": "TRANSITION"}],
        links=[{"to": "muay-thai-knee", "relation": "VARIATION_OF"}],
    ),
    _technique(
        "muay-thai-jab", "Muay Thai Jab",
        "A fast lead-hand punch that manages distance and sets up the straight right.",
        "The jab is thrown from the lead shoulder with a small step and a tight recoil. "
        "In Battle Jiu-Jitsu it is most valuable as a range gauge before an opponent can shoot or clinch.",
        MUAY_THAI_STYLE, ["STRIKE", "PUNCH"],
        ["Step lightly with the lead foot.", "Extend the lead fist straight to the body line.", "Snap the hand back to guard."],
        [{"text": "Muay Thai Jab", "language": "en", "style": "MUAY_THAI"}, {"text": "Thai Jab", "language": "en", "style": "ANY"}],
        links=[{"to": "muay-thai-cross", "relation": "LEADS_TO"}],
    ),
    _technique(
        "muay-thai-cross", "Muay Thai Cross",
        "A straight rear-hand punch fired after the lead hand returns to guard.",
        "Rotate the rear hip and shoulder together, driving the fist down the centre line. "
        "The cross is the main body punch from the Thai squared stance.",
        MUAY_THAI_STYLE, ["STRIKE", "PUNCH"],
        ["Retrieve the lead hand to guard.", "Rotate the rear hip and extend the rear fist.", "Keep the weight grounded and recoil straight back."],
        [{"text": "Muay Thai Cross", "language": "en", "style": "MUAY_THAI"}, {"text": "Straight Right", "language": "en", "style": "ANY"}],
    ),
    _technique(
        "muay-thai-hook", "Muay Thai Hook",
        "A horizontal punch that rounds the guard and targets the body at close range.",
        "The elbow stays high as the shoulder rotates around the centre line. "
        "It is effective when an opponent shells up, but it exposes the back if missed.",
        MUAY_THAI_STYLE, ["STRIKE", "PUNCH"],
        ["Load the rear shoulder and keep the elbow bent.", "Rotate the torso and sweep the fist across.", "Return the guard before turning away."],
        [{"text": "Muay Thai Hook", "language": "en", "style": "MUAY_THAI"}, {"text": "Thai Hook", "language": "en", "style": "ANY"}],
        difficulty="INTERMEDIATE",
    ),
    _technique(
        "muay-thai-uppercut", "Muay Thai Uppercut",
        "A rising punch thrown under the guard from a lowered stance.",
        "Drop the weight, rotate the hip and lift the fist on a steep line. "
        "Under Battle rules the uppercut must finish on the body, not the head.",
        MUAY_THAI_STYLE, ["STRIKE", "PUNCH"],
        ["Dip the shoulder and bend the knees.", "Rotate the hip while lifting the fist.", "Recover the guard and stance immediately."],
        [{"text": "Muay Thai Uppercut", "language": "en", "style": "MUAY_THAI"}, {"text": "Thai Uppercut", "language": "en", "style": "ANY"}],
        difficulty="INTERMEDIATE", risk="HIGH", min_belt="BLUE",
    ),
    _technique(
        "teep", "Teep",
        "A lead-foot push kick used to control distance, interrupt entries and off-balance the opponent.",
        "Lift the knee, turn the hip and drive the ball of the foot into the body or thigh. "
        "The teep is the signature Muay Thai range-management strike and translates well to Battle Jiu-Jitsu.",
        MUAY_THAI_STYLE, ["STRIKE", "KICK"],
        ["Lift the lead knee toward the chest.", "Extend the foot straight into the target.", "Push off the standing leg and recover the foot quickly."],
        [{"text": "Teep", "language": "en", "style": "MUAY_THAI"}, {"text": "Push Kick", "language": "en", "style": "ANY"}, {"text": "Front Push Kick", "language": "en", "style": "MUAY_THAI"}],
        links=[{"to": "muay-thai-cross", "relation": "LEADS_TO"}],
    ),
    _technique(
        "muay-thai-round-kick", "Muay Thai Round Kick",
        "A full-hip rotation kick that strikes with the shin across the body or lead leg.",
        "Step the rear foot outside, swing the shin through the target and bring the leg down in stance. "
        "Unlike a karate roundhouse, the Thai kick uses the whole body turn for weight.",
        MUAY_THAI_STYLE, ["STRIKE", "KICK"],
        ["Pivot the support foot and turn the hip over.", "Swing the shin through the body or thigh target.", "Land the kicking foot back in stance, ready to frame."],
        [{"text": "Muay Thai Round Kick", "language": "en", "style": "MUAY_THAI"}, {"text": "Thai Round Kick", "language": "en", "style": "ANY"}],
        links=[{"to": "muay-thai-elbow", "relation": "LEADS_TO"}],
    ),
    _technique(
        "muay-thai-low-kick", "Muay Thai Low Kick",
        "A round kick aimed at the opponent's lead leg to disrupt stance, movement and weight transfer.",
        "Turn the hip over and drive the shin into the thigh or calf below the knee. "
        "The low kick is legal under ACBJJ Battle because it stays well below the collarbone, "
        "but the kicking leg must be recovered quickly before the opponent can catch it or close distance.",
        MUAY_THAI_STYLE, ["STRIKE", "KICK"],
        ["Step the support foot outside the target line.", "Turn the hip over and swing the shin into the lead leg.", "Recover the foot to stance before the opponent can catch it."],
        [{"text": "Muay Thai Low Kick", "language": "en", "style": "MUAY_THAI"}, {"text": "Low Kick", "language": "en", "style": "ANY"}, {"text": "Leg Kick", "language": "en", "style": "ANY"}, {"text": "Low Roundhouse Kick", "language": "en", "style": "ANY"}],
        links=[{"to": "muay-thai-round-kick", "relation": "VARIATION_OF"}, {"to": "teep", "relation": "FOLLOW_UP"}],
    ),
    _technique(
        "muay-thai-knee", "Muay Thai Knee Strike",
        "A rising knee delivered from the clinch or a short entry to the body.",
        "Control the opponent's head or shoulder, lift the knee from the hip and drive it upward. "
        "Battle rules permit knees on the feet and on the ground as long as the target stays below the collarbone.",
        MUAY_THAI_STYLE, ["STRIKE", "KNEE"],
        ["Secure a clinch or frame on the opponent.", "Lift the knee from the hip without leaning back.", "Drive straight up and settle the foot before the next action."],
        [{"text": "Muay Thai Knee Strike", "language": "en", "style": "MUAY_THAI"}, {"text": "Thai Knee", "language": "en", "style": "ANY"}],
        difficulty="INTERMEDIATE", risk="HIGH", min_belt="BLUE",
        transitions=[{"from": "standing", "to": "clinch", "type": "TRANSITION"}],
        links=[{"to": "muay-thai-elbow", "relation": "FOLLOW_UP"}],
    ),
    _technique(
        "muay-thai-elbow", "Muay Thai Elbow Strike",
        "A close-range strike thrown with the point of the elbow from horizontal, upward or downward angles.",
        "The elbow is a short, blunt weapon that works after a clinch entry or a round kick. "
        "It is high risk in Battle Jiu-Jitsu because missed entries immediately expose the back and neck.",
        MUAY_THAI_STYLE, ["STRIKE", "ELBOW"],
        ["Create a close-range angle with the hands or a kick.", "Rotate the shoulder and drive the elbow through the body target.", "Recover the guard and posture as the strike lands."],
        [{"text": "Muay Thai Elbow Strike", "language": "en", "style": "MUAY_THAI"}, {"text": "Thai Elbow", "language": "en", "style": "ANY"}],
        difficulty="ADVANCED", risk="HIGH", min_belt="PURPLE",
        transitions=[{"from": "standing", "to": "clinch", "type": "TRANSITION"}],
    ),
]
