"""Named wrist-lock mechanics: the five classical directions of wrist manipulation.

These five entries are the *mechanisms* rather than new positions. A wrist lock
can only ever be finished in a limited number of directions, and the existing
`wrist-lock`, `reverse-wrist-lock` and `figure-four-wrist-lock` records are
positions from which those directions are applied. Each entry below is therefore
linked to `wrist-lock` with `VARIATION_OF`, and the Japanese names (from
Daito-ryu / Aikido / Kote-hineri terminology, widely used in Judo and Sambo) are
registered as `ja` aliases so search by either name resolves.

Slug note: `z-lock` is already taken by the leg lock added in the leg-lock
syllabus, so the hyperextension-and-adduction wrist mechanism is registered as
`kote-hono-gaeshi`, with "Z-Lock" kept as an alias scoped to the wrist family.
"""

from __future__ import annotations

from typing import Any, Dict, List

# Wrist locks are legal in the broad rulesets but age-restricted in IBJJF:
# a straight wrist lock is legal for adults from brown belt in Gi competition
# and the same in No-Gi. Academy policy is modelled as more permissive so the
# belt categorisation surfaces a sensible "learn from blue" default.
_GRIP_RULES: List[Dict[str, Any]] = [
    {"code": "GENERAL", "legality": "LEGAL", "min_belt": "WHITE"},
    {
        "code": "IBJJF_GI",
        "legality": "RESTRICTED",
        "min_belt": "BROWN",
        "notes": "Wrist locks are legal for adults in IBJJF Gi competition from brown belt.",
    },
    {
        "code": "IBJJF_NOGI",
        "legality": "RESTRICTED",
        "min_belt": "BROWN",
        "notes": "Wrist locks are legal for adults in IBJJF No-Gi competition from brown belt.",
    },
    {"code": "ADCC", "legality": "LEGAL", "min_belt": "BLUE"},
    {"code": "ACADEMY", "legality": "LEGAL", "min_belt": "BLUE"},
]

# Judo restricts kansetsu-waza to adults; the IJF rule set is recorded so the
# belt categorisation has a Judo branch to fall back on.
_JUDO_RULES: List[Dict[str, Any]] = [
    {
        "code": "IJF",
        "legality": "RESTRICTED",
        "min_belt": "BLUE",
        "notes": "Kansetsu-waza (joint locks, including wrist locks) is applied standing in "
        "Judo and is restricted to senior grades and senior competition.",
    },
]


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
    links: List[Dict[str, str]],
    extra_rules: List[Dict[str, Any]] | None = None,
) -> Dict[str, Any]:
    return {
        "id": f"tech-{slug}",
        "slug": slug,
        "name": name,
        "summary": summary,
        "description_md": description,
        "difficulty": difficulty,
        "risk_level": risk,
        "styles": ["BJJ", "CATCH", "JUDO", "SAMBO", "ANY"],
        "rule_sets": _GRIP_RULES + list(extra_rules or []),
        "mechanics": mechanics,
        "steps": steps,
        "aliases": aliases,
        "links": links,
        "transitions": transitions,
        "videos": [],
    }


_LOCK = ["JOINT_LOCK", "SUBMISSION"]

WRIST_LOCK_MECHANISMS: List[Dict[str, Any]] = [
    _technique(
        slug="wrist-lock-gooseneck",
        name="Hyperflexion (Gooseneck / Tekubi Gatame)",
        summary="Fold the hand forward so the wrist takes a sharp flexion angle, the most direct of the wrist-lock directions.",
        description=(
            "The gooseneck folds the hand toward the inside of the forearm. The wrist "
            "is taken into full flexion while the forearm is pinned, so the joint is "
            "loaded in the direction it has the least travel.\n\n"
            "**Mechanism.** Hyperflexion, also called palmar flexion: the palm is driven "
            "toward the inner forearm and the hand is curled over the knuckles. In "
            "Japanese terminology this family is *tekubi gatame* — literally 'wrist lock' "
            "— and it is the base grip from which the other four directions are usually "
            "reached.\n\n"
            "**Why it works.** The wrist can extend far further back than it can move "
            "forward. A folded hand has only a few degrees of travel before the "
            "carpal bones and the joint capsule are at their limit, which is why the "
            "gooseneck is the fastest to reach from a handshake grip but also the "
            "easiest for a defender to recognise.\n\n"
            "**Where it shows up.** Wrestling and catch wrestling adopt it as the "
            "wrist ride from top position; Judo and Aikido apply it from a standing "
            "grip and as the first stage of a *kote gaeshi* throw. Control the elbow "
            "line before folding the hand, or the opponent simply curls the arm in."
        ),
        difficulty="INTERMEDIATE",
        risk="MEDIUM",
        mechanics=_LOCK,
        steps=[
            "Take a wrist grip with the thumb on the inside of the opponent's wrist and the fingers wrapped over the back of the hand.",
            "Pin their forearm against your chest, hip or the mat so the elbow cannot travel.",
            "Curl the hand toward their inner forearm by rolling your knuckles over theirs.",
            "Keep your elbows tight and let your body weight load the angle rather than squeezing.",
            "Increase the fold slowly and release the moment the tap arrives.",
        ],
        aliases=[
            {"text": "Hyperflexion", "language": "en", "style": "ANY"},
            {"text": "Gooseneck", "language": "en", "style": "ANY"},
            {"text": "Gooseneck Wrist Lock", "language": "en", "style": "BJJ"},
            {"text": "Tekubi Gatame", "language": "ja", "style": "JUDO"},
            {"text": "手首固め", "language": "ja", "style": "JUDO"},
            {"text": "Chave de pulso em flexão", "language": "pt", "style": "BJJ"},
        ],
        transitions=[
            {"from": "side-control", "to": "joint-lock-finish", "type": "SUBMISSION"},
            {"from": "mount", "to": "joint-lock-finish", "type": "SUBMISSION"},
            {"from": "clinch", "to": "joint-lock-finish", "type": "SUBMISSION"},
        ],
        links=[
            {"to": "wrist-lock", "relation": "VARIATION_OF"},
            {"to": "figure-four-wrist-lock", "relation": "LEADS_TO"},
            {"to": "wrist-lock-escape", "relation": "COUNTERED_BY"},
        ],
        extra_rules=_JUDO_RULES,
    ),
    _technique(
        slug="wrist-lock-kote-gaeshi",
        name="Supination / Outward Twist (Kote Gaeshi)",
        summary="Turn the hand outward so the palm faces away, rotating the wrist into supination away from the body.",
        description=(
            "*Kote gaeshi* — 'forearm reversal' — turns the hand outward so the palm "
            "rotates up and away from the opponent's centre line. The rotation is "
            "taken through the small joint while the forearm is blocked.\n\n"
            "**Mechanism.** Supination plus radial deviation: the palm is rotated "
            "outward and the hand bent toward the thumb side at the same time. The two "
            "forces combine into a spiral through the wrist rather than a single hinge.\n\n"
            "**Why it works.** The forearm has a large range of supination, but the "
            "wrist cannot supinate far on its own. Once the hand is turned out, the "
            "rim of the joint and the ulnar side of the capsule are loaded, and the "
            "opponent's whole arm has to turn with it or the wrist finishes.\n\n"
            "**Where it shows up.** It is the signature Aikido throw and appears in "
            "Judo as a standing technique and counter. In grappling it is reached from "
            "a handshake or sleeve grip, most often when the opponent postures up with "
            "an arm inside your guard. Because the finish rotates the arm away from the "
            "body, the opponent's shoulder — not the wrist — is what usually taps."
        ),
        difficulty="INTERMEDIATE",
        risk="MEDIUM",
        mechanics=_LOCK,
        steps=[
            "Grip the opponent's hand with your thumb on the back of their hand and your fingers in their palm.",
            "Step or turn your body so their elbow is forced to stay extended.",
            "Rotate their palm outward and away from their centre line.",
            "Cover their hand with your other hand and keep both thumbs together as an axis.",
            "Turn your hips rather than your arms; the whole body supplies the rotation.",
        ],
        aliases=[
            {"text": "Supination Wrist Lock", "language": "en", "style": "ANY"},
            {"text": "Outward Twist", "language": "en", "style": "ANY"},
            {"text": "Kote Gaeshi", "language": "ja", "style": "JUDO"},
            {"text": "小手返し", "language": "ja", "style": "JUDO"},
            {"text": "Kote Gaeshi Wrist Lock", "language": "en", "style": "BJJ"},
            {"text": "Chave de pulso em supinação", "language": "pt", "style": "BJJ"},
        ],
        transitions=[
            {"from": "closed-guard", "to": "joint-lock-finish", "type": "SUBMISSION"},
            {"from": "bottom-closed-guard", "to": "joint-lock-finish", "type": "SUBMISSION"},
            {"from": "standing", "to": "joint-lock-finish", "type": "SUBMISSION"},
        ],
        links=[
            {"to": "wrist-lock", "relation": "VARIATION_OF"},
            {"to": "wrist-lock-kote-hineri", "relation": "LEADS_TO"},
            {"to": "guard-wrist-lock", "relation": "VARIATION_OF"},
            {"to": "wrist-lock-escape", "relation": "COUNTERED_BY"},
        ],
        extra_rules=_JUDO_RULES,
    ),
    _technique(
        slug="wrist-lock-kote-mawashi",
        name="Pronation / Inward Twist (Nikyō / Kote Mawashi)",
        summary="Turn the hand inward so the palm faces the opponent's own body, loading the wrist in pronation.",
        description=(
            "*Kote mawashi*, the second teaching of Aikido's *nikyō*, rotates the hand "
            "inward so the palm turns toward the opponent's own torso. The elbow is "
            "lifted and the shoulder is dragged along with the wrist.\n\n"
            "**Mechanism.** Pronation plus ulnar deviation, with the arm internally "
            "rotated at the shoulder: the palm turns down and in while the hand is "
            "bent toward the little finger. The elbow is driven up so the forearm "
            "rotates around its own axis against a blocked hand.\n\n"
            "**Why it works.** Where the outward twist throws the arm away, the inward "
            "twist folds the arm across the body and takes the shoulder with it. The "
            "wrist is doing the twisting, but the pressure that makes the opponent tap "
            "is often in the shoulder, which is why it is a reliable control for a "
            "smaller grappler.\n\n"
            "**Where it shows up.** Nicknamed the 'cop lock' in self-defence circles "
            "because it can be taken from a lapel grab. In BJJ it is found on the "
            "bottom when the opponent posts a hand on your chest, and from top position "
            "when you pin the far wrist during a pass."
        ),
        difficulty="INTERMEDIATE",
        risk="MEDIUM",
        mechanics=_LOCK,
        steps=[
            "Grip the hand with your thumb underneath and your fingers over the back of their fingers.",
            "Tuck their elbow tight against your ribs so their forearm cannot rotate freely.",
            "Turn their palm in toward their own chest and press your thumb through the back of their hand.",
            "Lift their elbow as you rotate so the shoulder follows the wrist.",
            "Keep their hand close to your body; extending it gives back the range.",
        ],
        aliases=[
            {"text": "Pronation Wrist Lock", "language": "en", "style": "ANY"},
            {"text": "Inward Twist", "language": "en", "style": "ANY"},
            {"text": "Kote Mawashi", "language": "ja", "style": "JUDO"},
            {"text": "小手回し", "language": "ja", "style": "JUDO"},
            {"text": "Nikyo", "language": "ja", "style": "ANY"},
            {"text": "Nikyō", "language": "ja", "style": "ANY"},
            {"text": "二教", "language": "ja", "style": "ANY"},
            {"text": "Cop Lock", "language": "en", "style": "CATCH"},
        ],
        transitions=[
            {"from": "bottom-side-control", "to": "joint-lock-finish", "type": "SUBMISSION"},
            {"from": "half-guard", "to": "joint-lock-finish", "type": "SUBMISSION"},
            {"from": "bottom-half-guard", "to": "joint-lock-finish", "type": "SUBMISSION"},
        ],
        links=[
            {"to": "wrist-lock", "relation": "VARIATION_OF"},
            {"to": "overhand-wrist-lock", "relation": "VARIATION_OF"},
            {"to": "reverse-wrist-lock", "relation": "VARIATION_OF"},
            {"to": "wrist-lock-escape", "relation": "COUNTERED_BY"},
        ],
        extra_rules=_JUDO_RULES,
    ),
    _technique(
        slug="wrist-lock-kote-hineri",
        name="Rotational / Corkscrew (Sankyō / Kote Hineri)",
        summary="Twist the hand around the forearm axis like a corkscrew, combining rotation with a bend to lock the wrist in place.",
        description=(
            "*Kote hineri* — 'forearm twist' — is the third teaching, *sankyō*. Rather "
            "than folding the hand in one plane, it corkscrews it: the wrist is rotated "
            "around the axis of the forearm while being bent, so every direction is "
            "blocked at once.\n\n"
            "**Mechanism.** Axial rotation combined with flexion or extension: the four "
            "corners of the wrist's range are taken away simultaneously. The grip is "
            "usually taken palm-to-palm with the fingers laced, or with both hands "
            "cupping the single hand.\n\n"
            "**Why it works.** Because no single direction is being loaded to its limit, "
            "the lock feels like a solid block rather than a sharp crank — until the "
            "opponent tries to pull free, which is when the rotation bites. That makes "
            "it an excellent controlling grip as well as a submission.\n\n"
            "**Where it shows up.** It is the most common wrist ride in catch wrestling "
            "and the standard hand control for passing a seated guard. In Judo and "
            "Aikido it is the control that precedes many standing throws, and in modern "
            "No-Gi it is used to break a post so the passer can settle."
        ),
        difficulty="ADVANCED",
        risk="MEDIUM",
        mechanics=_LOCK,
        steps=[
            "Lace your fingers with the opponent's or cup their hand palm-to-palm.",
            "Draw their elbow toward your centre and pin it against your torso.",
            "Rotate the hand around the forearm axis as if turning a screwdriver.",
            "Add a slight bend so the wrist has no direction left to escape into.",
            "Hold the block and let their own pull provide the pressure; release early.",
        ],
        aliases=[
            {"text": "Rotational Wrist Lock", "language": "en", "style": "ANY"},
            {"text": "Corkscrew Wrist Lock", "language": "en", "style": "ANY"},
            {"text": "Kote Hineri", "language": "ja", "style": "JUDO"},
            {"text": "小手捻り", "language": "ja", "style": "JUDO"},
            {"text": "Sankyo", "language": "ja", "style": "ANY"},
            {"text": "Sankyō", "language": "ja", "style": "ANY"},
            {"text": "三教", "language": "ja", "style": "ANY"},
            {"text": "Wrist Ride", "language": "en", "style": "CATCH"},
        ],
        transitions=[
            {"from": "turtle", "to": "joint-lock-finish", "type": "SUBMISSION"},
            {"from": "seated-guard", "to": "joint-lock-finish", "type": "SUBMISSION"},
            {"from": "north-south", "to": "joint-lock-finish", "type": "SUBMISSION"},
        ],
        links=[
            {"to": "wrist-lock", "relation": "VARIATION_OF"},
            {"to": "figure-four-wrist-lock", "relation": "VARIATION_OF"},
            {"to": "underhand-wrist-lock", "relation": "LEADS_TO"},
            {"to": "wrist-lock-escape", "relation": "COUNTERED_BY"},
        ],
        extra_rules=_JUDO_RULES,
    ),
    _technique(
        slug="wrist-lock-z-lock",
        name="Hyperextension & Adduction (Z-Lock / Kote Hono Gaeshi)",
        summary="Bend the hand backward and pull it across the body so the wrist is hyperextended and adducted at once.",
        description=(
            "The Z-lock combines two directions that are dangerous apart and worse "
            "together: the hand is bent backward into extension and then pulled across "
            "the body toward the midline.\n\n"
            "**Mechanism.** Hyperextension plus adduction: the palm is driven back "
            "toward the top of the forearm while the hand is drawn toward the "
            "opponent's opposite shoulder. *Kote hono gaeshi* — the 'forearm-blade "
            "reversal' — names the same shape in Judo and Aikido terminology.\n\n"
            "**Why it works.** Extension alone is the direction most wrist locks use, "
            "and a defender trained against it knows to turn the elbow. Adding the "
            "sideways pull removes that escape: the elbow can no longer rotate the "
            "wrist clear because the adduction is closing the other axis. The result is "
            "a very sharp, very fast finish, which is why it is taught late.\n\n"
            "**Where it shows up.** It appears from a two-on-one (Russian tie) hand "
            "control, from a failed gooseneck, and from stacked positions where the "
            "opponent posts flat. Slug note: the plain `z-lock` name belongs to the "
            "calf-compression leg lock in this database; this record is the wrist "
            "mechanism of the same name."
        ),
        difficulty="ADVANCED",
        risk="HIGH",
        mechanics=_LOCK,
        steps=[
            "Secure a two-on-one on the hand with your thumbs on the back of their hand and fingers in the palm.",
            "Pin their elbow to your ribs or the mat so the forearm cannot rotate.",
            "Bend their hand backward toward the top of the forearm.",
            "Pull the hand across toward their opposite shoulder to add the adduction.",
            "Move in millimetres; the joint reaches its limit almost immediately.",
        ],
        aliases=[
            {"text": "Z-Lock", "language": "en", "style": "BJJ"},
            {"text": "Z Lock Wrist Lock", "language": "en", "style": "BJJ"},
            {"text": "Hyperextension and Adduction Wrist Lock", "language": "en", "style": "ANY"},
            {"text": "Kote Hono Gaeshi", "language": "ja", "style": "JUDO"},
            {"text": "小手反し", "language": "ja", "style": "JUDO"},
            {"text": "Chave de pulso em extensão", "language": "pt", "style": "BJJ"},
        ],
        transitions=[
            {"from": "side-control", "to": "joint-lock-finish", "type": "SUBMISSION"},
            {"from": "front-headlock", "to": "joint-lock-finish", "type": "SUBMISSION"},
            {"from": "turtle", "to": "joint-lock-finish", "type": "SUBMISSION"},
        ],
        links=[
            {"to": "wrist-lock", "relation": "VARIATION_OF"},
            {"to": "wrist-lock-gooseneck", "relation": "VARIATION_OF"},
            {"to": "wrist-lock-kote-gaeshi", "relation": "LEADS_TO"},
            {"to": "wrist-lock-escape", "relation": "COUNTERED_BY"},
        ],
        extra_rules=_JUDO_RULES,
    ),
]
