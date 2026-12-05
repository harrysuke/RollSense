"""Leg-lock syllabus: ankle locks, heel hooks, locks and leg entanglements.

Ten named techniques requested as a set. Rule sets follow the same shape used by
the existing `heel-hook`, `kneebar` and `toehold` records so the belt categories
and legality filtering stay consistent:

* GENERAL / ADCC / ACADEMY are the working assumptions.
* IBJJF Gi is modelled for brown/black belt leg-lock legality; IBJJF No-Gi
  follows the same ages-and-belts restrictions.
* Pins, splays and spine-twisting attacks are described as they are commonly
  taught. They are not official IBJJF technique names.
"""

from __future__ import annotations

from typing import Any, Dict, List

_ADULT_NOGI = "ADCC"
_GI_RESTRICTED = "IBJJF_GI"


def _rules(
    gi_legality: str,
    gi_belt: str,
    academy_legality: str,
    academy_belt: str,
    nogi_legality: str | None = None,
    nogi_belt: str | None = None,
    note: str | None = None,
) -> List[Dict[str, Any]]:
    entries = [
        {"code": "GENERAL", "legality": "LEGAL", "min_belt": "BLUE"},
        {"code": "ADCC", "legality": "LEGAL", "min_belt": "WHITE"},
        {
            "code": "ACADEMY",
            "legality": academy_legality,
            "min_belt": academy_belt,
            "notes": note,
        },
        {"code": "IBJJF_GI", "legality": gi_legality, "min_belt": gi_belt, "notes": note},
        {
            "code": "IBJJF_NOGI",
            "legality": nogi_legality or gi_legality,
            "min_belt": nogi_belt or gi_belt,
            "notes": note,
        },
    ]
    return entries


def _technique(
    slug: str,
    name: str,
    summary: str,
    description: str,
    difficulty: str,
    risk: str,
    mechanics: List[str],
    steps: List[str],
    aliases: List[Dict[str, str]],
    transitions: List[Dict[str, str]],
    rules: List[Dict[str, Any]],
    links: List[Dict[str, str]] | None = None,
) -> Dict[str, Any]:
    return {
        "id": f"tech-{slug}",
        "slug": slug,
        "name": name,
        "summary": summary,
        "description_md": description,
        "difficulty": difficulty,
        "risk_level": risk,
        "styles": ["BJJ", "SAMBO"],
        "rule_sets": rules,
        "mechanics": mechanics,
        "steps": steps,
        "aliases": aliases,
        "links": links or [],
        "transitions": transitions,
        "videos": [],
    }


_SUB = ["JOINT_LOCK", "LEG_LOCK", "SUBMISSION"]

LEG_LOCK_TECHNIQUES: List[Dict[str, Any]] = [
    _technique(
        "shotgun-ankle-lock",
        "Shotgun Ankle Lock",
        "Trap the foot deep in your armpit, then sit back and lever the heel to hyperextend the ankle.",
        "The shotgun ankle lock is the finishing position for the straight ankle-lock family. "
        "The foot is clamped deep in the armpit rather than held in the hands, and the legs "
        "close around the shin like a shotgun break. Sitting back drives the heel down and "
        "puts the ankle into extension.\n\nBecause the grip is a body clamp rather than a "
        "wrist grip, the lock is hard to strip once it is set. The trade-off is that the "
        "entry must be committed: half-sitting back allows the opponent to stand and stack.",
        "INTERMEDIATE",
        "HIGH",
        _SUB,
        [
            "Break the opponent's posture and secure a collar-and-sleeve or leg-entanglement entry.",
            "Thread the foot deep into your armpit so the toes point behind you.",
            "Clamp your elbow to your ribs and close your legs over the shin.",
            "Sit back to extend the ankle while keeping the knee grip tight.",
            "Apply pressure slowly; the ankle goes before the defender feels the danger.",
        ],
        [
            {"text": "Shotgun Ankle Lock", "language": "en", "style": "BJJ"},
            {"text": "Shotgun Foot Lock", "language": "en", "style": "BJJ"},
            {"text": "Straight Ankle Lock", "language": "en", "style": "ANY"},
        ],
        [
            {"from": "open-guard", "to": "leg-lock-finish", "type": "SUBMISSION"},
            {"from": "de-lariva-guard", "to": "leg-lock-finish", "type": "SUBMISSION"},
        ],
        _rules(
            gi_legality="RESTRICTED",
            gi_belt="PURPLE",
            academy_legality="LEGAL",
            academy_belt="BLUE",
            note="Straight ankle locks are legal from purple belt in IBJJF competition; "
            "many academies teach the grip earlier than that.",
        ),
        [
            {"to": "achilles-lock", "relation": "VARIATION_OF"},
            {"to": "kneebar", "relation": "FOLLOW_UP"},
            {"to": "heel-hook", "relation": "FOLLOW_UP"},
        ],
    ),
    _technique(
        "aoki-lock",
        "Aoki Lock",
        "A triangle-based shoulder and arm lock applied from the back or from leg-entanglement positions.",
        "The Aoki lock is a shoulder lock built with a figure-four of the arms rather than a "
        "classic Americana or Kimura grip. One arm threads under the opponent's upper arm and "
        "the hands clasp so the elbow is trapped against your chest; closing the elbow line "
        "rotates the shoulder.\n\nIt is most often seen from the back and from scrambles where "
        "the opponent turns away. The lock is not a true leg lock despite commonly being filed "
        "with one, so it survives when leg attacks are restricted.",
        "ADVANCED",
        "HIGH",
        ["JOINT_LOCK", "SUBMISSION"],
        [
            "Secure the opponent's arm and thread your forearm under their upper arm.",
            "Clasp your hands or grip your own wrist to build the figure-four.",
            "Trap the elbow against your chest and close your elbow line.",
            "Rotate your torso to take the shoulder through its range.",
            "Keep the head controlled so the opponent cannot roll through the lock.",
        ],
        [
            {"text": "Aoki Lock", "language": "en", "style": "BJJ"},
            {"text": "Aoki Lockdown", "language": "en", "style": "BJJ"},
        ],
        [
            {"from": "back-control", "to": "joint-lock-finish", "type": "SUBMISSION"},
            {"from": "scramble", "to": "joint-lock-finish", "type": "SUBMISSION"},
        ],
        _rules(
            gi_legality="LEGAL",
            gi_belt="BLUE",
            academy_legality="LEGAL",
            academy_belt="BLUE",
            note="A shoulder lock built from the arms; it is legal wherever joint locks "
            "to the upper body are legal.",
        ),
        [
            {"to": "kimura", "relation": "VARIATION_OF"},
            {"to": "back-control-seatbelt", "relation": "FOLLOW_UP"},
        ],
    ),
    _technique(
        "estima-lock",
        "Estima Lock",
        "A foot lock finished by pushing the toes toward the shin, used mostly to counter leg-drag defence.",
        "The Estima lock is named after the Estima brothers and is finished with the foot "
        "pushed in the opposite direction of a heel hook: the toes are driven toward the "
        "shin rather than the heel rotated. It is usually caught while the opponent defends "
        "a leg drag by trapping the foot in the armpit and extending the ankle.\n\nIt is a "
        "practical counter to the leg-drag passing game and does not require a full leg "
        "entanglement, which makes it fast to apply.",
        "INTERMEDIATE",
        "HIGH",
        _SUB,
        [
            "Catch the opponent's foot as they look to leg-drag pass.",
            "Pin the foot against your chest with the toes pointing at your opposite shoulder.",
            "Wrap your arm so your forearm crosses the toes and your grip closes over the heel.",
            "Push the toes toward the shin while pulling the heel toward you.",
            "Keep the foot pinned to your body so it cannot be rotated clear.",
        ],
        [
            {"text": "Estima Lock", "language": "en", "style": "BJJ"},
            {"text": "Estima Foot Lock", "language": "en", "style": "BJJ"},
            {"text": "Toe Push Ankle Lock", "language": "en", "style": "BJJ"},
        ],
        [
            {"from": "open-guard", "to": "leg-lock-finish", "type": "SUBMISSION"},
            {"from": "half-guard", "to": "leg-lock-finish", "type": "SUBMISSION"},
        ],
        _rules(
            gi_legality="RESTRICTED",
            gi_belt="PURPLE",
            academy_legality="LEGAL",
            academy_belt="BLUE",
            note="A compression-style ankle lock; most rulesets treat it like other "
            "straight foot locks.",
        ),
        [
            {"to": "achilles-lock", "relation": "VARIATION_OF"},
            {"to": "shotgun-ankle-lock", "relation": "VARIATION_OF"},
        ],
    ),
    _technique(
        "cross-ankle-lock",
        "Cross Ankle Lock",
        "Trap the ankle across your body and extend it to finish, a common alternative to the shotgun grip.",
        "The cross ankle lock keeps the opponent's foot across your torso instead of deep "
        "under the armpit. Your forearm crosses the ankle and your other hand grips the "
        "heel or toes, letting you sit back into extension.\n\nThis crossing grip makes it "
        "easier to finish on an opponent who keeps turning out of the shotgun position, "
        "because the shin is blocked on the other side.",
        "INTERMEDIATE",
        "HIGH",
        _SUB,
        [
            "Secure a grip on the opponent's ankle and pull the foot across your body.",
            "Cross your forearm over the ankle so the wrist bone sits on the Achilles.",
            "Grip the heel or toes with the other hand and close your elbow line.",
            "Lean back to extend the ankle while keeping the legs closed over the shin.",
            "Follow the opponent's turn so the foot stays crossed across your body.",
        ],
        [
            {"text": "Cross Ankle Lock", "language": "en", "style": "BJJ"},
            {"text": "Cross Body Ankle Lock", "language": "en", "style": "BJJ"},
        ],
        [
            {"from": "open-guard", "to": "leg-lock-finish", "type": "SUBMISSION"},
            {"from": "seated-guard", "to": "leg-lock-finish", "type": "SUBMISSION"},
        ],
        _rules(
            gi_legality="RESTRICTED",
            gi_belt="PURPLE",
            academy_legality="LEGAL",
            academy_belt="BLUE",
            note="A straight ankle lock variant; same legality as the shotgun ankle lock.",
        ),
        [
            {"to": "shotgun-ankle-lock", "relation": "VARIATION_OF"},
            {"to": "estima-lock", "relation": "LEADS_TO"},
        ],
    ),
    _technique(
        "inside-heel-hook",
        "Inside Heel Hook (Reverse Heel Hook)",
        "Rotate the heel inward while the knee is trapped, stressing the inside of the knee.",
        "The inside heel hook takes the heel across your body so the leg rotates inward. "
        "The knee line must be controlled by your legs closing over the thigh, because the "
        "heel alone is not enough to finish.\n\nInward rotation attacks the ligaments on the "
        "inside of the knee and can damage the knee quickly and without much warning. It is "
        "treated as the more dangerous of the two heel-hook directions in most academies.",
        "ADVANCED",
        "HIGH",
        _SUB,
        [
            "Enter the leg entanglement and close your legs over the opponent's knee line.",
            "Cup the heel with your hand and pin the foot to your chest.",
            "Hide your heel and keep your own toes turned away from the opponent.",
            "Draw the heel across your body to rotate the leg inward.",
            "Rotate from the torso, not the arms, and release on the tap immediately.",
        ],
        [
            {"text": "Inside Heel Hook", "language": "en", "style": "BJJ"},
            {"text": "Reverse Heel Hook", "language": "en", "style": "BJJ"},
            {"text": "Inverted Heel Hook", "language": "en", "style": "BJJ"},
        ],
        [
            {"from": "de-lariva-guard", "to": "heel-hook-finish", "type": "SUBMISSION"},
            {"from": "open-guard", "to": "heel-hook-finish", "type": "SUBMISSION"},
        ],
        _rules(
            gi_legality="ILLEGAL",
            gi_belt="BLACK",
            academy_legality="RESTRICTED",
            academy_belt="BROWN",
            note="Heel hooks are prohibited in IBJJF Gi and No-Gi competition at every belt; "
            "most academies reserve them for brown and black belts.",
        ),
        [
            {"to": "heel-hook", "relation": "VARIATION_OF"},
            {"to": "outside-heel-hook", "relation": "VARIATION_OF"},
            {"to": "heel-hook-escape", "relation": "COUNTERED_BY"},
        ],
    ),
    _technique(
        "outside-heel-hook",
        "Outside Heel Hook",
        "Rotate the heel away from your centre line to finish, the standard heel-hook direction from outside ashi.",
        "The outside heel hook takes the heel out and away. From an outside leg entanglement "
        "your body is already on the far side of the knee line, so the rotation comes from "
        "turning your torso rather than reaching across.\n\nIt is the more commonly drilled of "
        "the two directions because the mechanics line up with the most common entries, and "
        "it is also the easier one for the defender to recognise early.",
        "ADVANCED",
        "HIGH",
        _SUB,
        [
            "Establish the outside leg entanglement and close the knee line.",
            "Grip the heel with four fingers on the tendon and the thumb on the outside.",
            "Turn your own toes away so your heel cannot be attacked.",
            "Rotate your torso to take the heel outward and finish the lock.",
            "Keep the knee line closed; the lock fails as soon as the opponent straightens the leg.",
        ],
        [
            {"text": "Outside Heel Hook", "language": "en", "style": "BJJ"},
            {"text": "Standard Heel Hook", "language": "en", "style": "BJJ"},
        ],
        [
            {"from": "de-lariva-guard", "to": "heel-hook-finish", "type": "SUBMISSION"},
            {"from": "open-guard", "to": "heel-hook-finish", "type": "SUBMISSION"},
        ],
        _rules(
            gi_legality="ILLEGAL",
            gi_belt="BLACK",
            academy_legality="RESTRICTED",
            academy_belt="BROWN",
            note="Heel hooks are prohibited in IBJJF Gi and No-Gi competition at every belt.",
        ),
        [
            {"to": "heel-hook", "relation": "VARIATION_OF"},
            {"to": "inside-heel-hook", "relation": "VARIATION_OF"},
            {"to": "kneebar", "relation": "LEADS_TO"},
        ],
    ),
    _technique(
        "z-lock",
        "Z-Lock",
        "A calf and ankle compression built with the legs woven into a Z shape.",
        "The Z-lock uses your own legs to weave a lock around the opponent's shin. One leg "
        "threads behind the knee and the other crosses in front, forming a Z, and the "
        "opponent's foot is trapped against your shin.\n\nIt is a control-heavy lock: applied "
        "from back-control and scramble positions, it compresses the calf and ankle while "
        "holding the opponent in place rather than being a fast finish.",
        "ADVANCED",
        "MEDIUM",
        ["JOINT_LOCK", "LEG_LOCK", "CONTROL"],
        [
            "Take the opponent's back or a leg entanglement and isolate one shin.",
            "Thread your top leg behind their knee and hook your foot back.",
            "Cross your bottom shin over the front of theirs so the legs form a Z.",
            "Squeeze your knees together and pull the foot into the compression.",
            "Drive your hips through to finish rather than cranking with the arms.",
        ],
        [
            {"text": "Z-Lock", "language": "en", "style": "BJJ"},
            {"text": "Z Lock Calf Slicer", "language": "en", "style": "BJJ"},
        ],
        [
            {"from": "back-control", "to": "leg-lock-finish", "type": "SUBMISSION"},
            {"from": "scramble", "to": "leg-lock-finish", "type": "SUBMISSION"},
        ],
        _rules(
            gi_legality="ILLEGAL",
            gi_belt="BROWN",
            academy_legality="RESTRICTED",
            academy_belt="PURPLE",
            note="Compression locks that attack the knee are restricted in IBJJF competition; "
            "verify against the current rulebook for the division.",
        ),
        [
            {"to": "heel-hook", "relation": "FOLLOW_UP"},
            {"to": "toehold", "relation": "LEADS_TO"},
        ],
    ),
    _technique(
        "texas-cloverleaf",
        "Texas Cloverleaf",
        "A leg-lace pin that twists the lower back, commonly used in wrestling and catch wrestling.",
        "The Texas cloverleaf starts from a leg lace: both of the opponent's legs are "
        "threaded and crossed so the feet are trapped against your body. Reaching through "
        "for the far arm and pulling creates a lateral twist through the lower back and hips.\n\n"
        "It is a pinning and submission threat rather than a joint lock on a single joint, "
        "and it is legal in most submission grappling rulesets as a spine twist.",
        "INTERMEDIATE",
        "HIGH",
        ["JOINT_LOCK", "CONTROL", "PIN"],
        [
            "Thread both of the opponent's legs and cross your ankles over the shin line.",
            "Reach through past their hips and take the far arm or their own belt.",
            "Pull the arm through while keeping the legs laced tight.",
            "Sit back and twist your torso to load the lower back.",
            "Hold the position rather than cranking; increase the twist gradually.",
        ],
        [
            {"text": "Texas Cloverleaf", "language": "en", "style": "ANY"},
            {"text": "Cloverleaf Lock", "language": "en", "style": "ANY"},
            {"text": "Cloverleaf", "language": "en", "style": "CATCH"},
        ],
        [
            {"from": "bottom-open-guard", "to": "leg-lock-finish", "type": "SUBMISSION"},
            {"from": "turtle", "to": "leg-lock-finish", "type": "SUBMISSION"},
        ],
        _rules(
            gi_legality="RESTRICTED",
            gi_belt="BROWN",
            academy_legality="LEGAL",
            academy_belt="BLUE",
            note="A spine-twisting attack; IBJJF restricts twisting submissions where the "
            "force is applied to the spine.",
        ),
        [
            {"to": "banana-split", "relation": "VARIATION_OF"},
            {"to": "kneebar", "relation": "LEADS_TO"},
        ],
    ),
    _technique(
        "banana-split",
        "Banana Split (Crotch Ripper)",
        "Splay the opponent's legs apart from a leg entanglement to attack the hips and groin.",
        "The banana split takes one leg in each of your legs and then splays them apart. The "
        "opponent's hips are forced into a straddle far beyond their range, loading the "
        "hamstrings, adductors and hips.\n\nIt is usually entered from a leg entanglement or "
        "from back-control when the opponent turns in, and it doubles as a pinning position "
        "because the opponent cannot easily turn back.",
        "INTERMEDIATE",
        "HIGH",
        ["JOINT_LOCK", "CONTROL"],
        [
            "Take a leg entanglement or back position and isolate both of the opponent's legs.",
            "Hook one leg with each of your legs, feet on the inside of their thighs.",
            "Open your own legs to splay theirs apart.",
            "Keep your hips low so the opponent cannot sit up into the splay.",
            "Increase the splay under control and watch for the tap, which can be sudden.",
        ],
        [
            {"text": "Banana Split", "language": "en", "style": "ANY"},
            {"text": "Crotch Ripper", "language": "en", "style": "ANY"},
            {"text": "Splitting Leg Lock", "language": "en", "style": "ANY"},
        ],
        [
            {"from": "back-control", "to": "leg-lock-finish", "type": "SUBMISSION"},
            {"from": "turtle", "to": "leg-lock-finish", "type": "SUBMISSION"},
        ],
        _rules(
            gi_legality="ILLEGAL",
            gi_belt="BLUE",
            academy_legality="RESTRICTED",
            academy_belt="PURPLE",
            note="Attacks that splay or twist the hips are restricted in IBJJF competition; "
            "many academies treat the position as advanced-only.",
        ),
        [
            {"to": "electric-chair", "relation": "VARIATION_OF"},
            {"to": "texas-cloverleaf", "relation": "LEADS_TO"},
        ],
    ),
    _technique(
        "electric-chair",
        "Electric Chair",
        "A splayed leg-lock and sweep from lockdown or half-guard that attacks the hips.",
        "The electric chair is the half-guard family's splay attack. From lockdown or a "
        "deep half-guard you underhook the opponent's far leg, then fall to the side and "
        "splay their legs apart while your hips lift under them.\n\nIt is a sweep as much as "
        "a lock: the rotation puts the opponent on their hip, and the splay is what forces "
        "the tap. It works best against an opponent who stands or drives forward in half-guard.",
        "INTERMEDIATE",
        "HIGH",
        ["JOINT_LOCK", "SWEEP", "CONTROL"],
        [
            "Enter lockdown or a deep half-guard and secure the opponent's far leg.",
            "Underhook the far leg with your arm and grab your own shin if you can.",
            "Fall to your side and lift your hips to start the splay.",
            "Drive the opponent's knee toward the mat while keeping their other leg trapped.",
            "Finish the sweep, or hold the splay as a submission if they do not tap.",
        ],
        [
            {"text": "Electric Chair", "language": "en", "style": "ANY"},
            {"text": "Electric Chair Sweep", "language": "en", "style": "ANY"},
            {"text": "Electric Chair Leg Lock", "language": "en", "style": "ANY"},
        ],
        [
            {"from": "bottom-half-guard", "to": "leg-lock-finish", "type": "SUBMISSION"},
            {"from": "half-guard", "to": "leg-lock-finish", "type": "SWEEP"},
        ],
        _rules(
            gi_legality="ILLEGAL",
            gi_belt="BLUE",
            academy_legality="RESTRICTED",
            academy_belt="PURPLE",
            note="The splay attacks the hips the same way the banana split does, so it is "
            "restricted wherever hip splays are restricted.",
        ),
        [
            {"to": "banana-split", "relation": "VARIATION_OF"},
            {"to": "half-guard-underhook-sweep", "relation": "FOLLOW_UP"},
        ],
    ),
]
