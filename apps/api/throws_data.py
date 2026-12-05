"""Comprehensive Judo, Sambo and wrestling throwing/takedown syllabus.

Judo: the 66 remaining Kodokan throws (Osoto Gari already exists in the seed).
Sambo: 20 core throws and takedowns from a standard sport-Sambo curriculum.
Wrestling: 20 core takedowns and entries across folkstyle/freestyle.

These are curriculum records, not a claim that every governing body uses the
same names or classifications.
"""

from __future__ import annotations

from typing import Any, Dict, List

_THROW_RULES = [
    {"code": "GENERAL", "legality": "LEGAL", "min_belt": "WHITE"},
    {"code": "ACADEMY", "legality": "LEGAL", "min_belt": "WHITE"},
]

# Techniques that are restricted or prohibited in IJF competition. Keeping this
# explicit avoids presenting every Kodokan throw as competition-legal.
_IJF_RESTRICTED: Dict[str, Dict[str, Any]] = {
    "kani-basami": {
        "legality": "ILLEGAL",
        "notes": "Prohibited in IJF competition: the leg scissors (Kani Basami) is a direct hansoku-make.",
    },
    "kawazu-gake": {
        "legality": "ILLEGAL",
        "notes": "Prohibited in IJF competition: Kawazu Gake is a direct hansoku-make.",
    },
    "morote-gari": {
        "legality": "RESTRICTED",
        "notes": "Prohibited in IJF competition when the hands attack below the belt; still part of the Kodokan syllabus.",
    },
    "kuchiki-taoshi": {
        "legality": "RESTRICTED",
        "notes": "Prohibited in IJF competition when the hands attack below the belt; still part of the Kodokan syllabus.",
    },
    "kibisu-gaeshi": {
        "legality": "RESTRICTED",
        "notes": "Prohibited in IJF competition when the hands attack below the belt; still part of the Kodokan syllabus.",
    },
    "daki-age": {
        "legality": "RESTRICTED",
        "notes": "Restricted in IJF competition: lifting the opponent off the mat is penalised.",
    },
}


def _judo_rules(slug: str) -> List[Dict[str, Any]]:
    override = _IJF_RESTRICTED.get(slug)
    if not override:
        return list(_THROW_RULES)
    return _THROW_RULES + [
        {
            "code": "IJF",
            "legality": override["legality"],
            "min_belt": "WHITE",
            "notes": override["notes"],
        }
    ]

_TAKEDOWN_RULES = [
    {"code": "GENERAL", "legality": "LEGAL", "min_belt": "WHITE"},
    {"code": "ACADEMY", "legality": "LEGAL", "min_belt": "WHITE"},
    {"code": "ADCC", "legality": "LEGAL", "min_belt": "WHITE"},
]

_CATEGORY: Dict[str, Dict[str, Any]] = {
    "ashi": {
        "summary": "A foot technique that removes the opponent's base with a sweep, reap or hook.",
        "description": "Ashi-waza attacks the legs while the hands break posture. The timing of the hands and the foot must match so the opponent cannot step out of the technique.",
        "steps": ["Break posture with the sleeves or collar.", "Sweep or reap the supporting leg.", "Turn through and control the landing."],
        "difficulty": "BEGINNER",
        "risk": "MEDIUM",
    },
    "koshi": {
        "summary": "A hip technique that loads the opponent onto the hips before rotating them to the mat.",
        "description": "Koshi-waza depends on a close hip connection and a strong pull. The thrower turns underneath the opponent's centre rather than lifting with the back.",
        "steps": ["Break posture and close the distance.", "Load the opponent onto your hips.", "Rotate your hips and finish the throw."],
        "difficulty": "BEGINNER",
        "risk": "MEDIUM",
    },
    "te": {
        "summary": "A hand technique that uses grip, rotation and body position to throw or take the opponent down.",
        "description": "Te-waza uses the arms and shoulders to steer the opponent's upper body while the legs and hips provide the actual throwing action.",
        "steps": ["Break posture and secure the attacking grip.", "Turn your body under or across the opponent's centre.", "Drive with the legs and rotate them to the mat."],
        "difficulty": "INTERMEDIATE",
        "risk": "MEDIUM",
    },
    "sutemi": {
        "summary": "A sacrifice technique that uses the thrower's falling bodyweight to rotate the opponent over.",
        "description": "Sutemi-waza gives up standing position to create a strong rotational throw. The landing must be controlled so the thrower does not end underneath a settled opponent.",
        "steps": ["Break posture and commit your weight.", "Drop underneath or across the opponent's centre.", "Use the fall to rotate them over and control the landing."],
        "difficulty": "INTERMEDIATE",
        "risk": "HIGH",
    },
    "shot": {
        "summary": "A level-change leg attack that penetrates the opponent's stance and finishes through their hips.",
        "description": "The shot starts with a change of level, a penetration step and a tight connection to the lead leg. Finishing requires the head and hips to stay connected.",
        "steps": ["Change level and penetrate with the lead foot.", "Secure the leg and connect your head to the opponent's body.", "Drive through with the hips and finish the takedown."],
        "difficulty": "BEGINNER",
        "risk": "MEDIUM",
    },
    "clinch": {
        "summary": "An upper-body takedown that uses a body lock, bear hug or tie to break balance and rotate the opponent down.",
        "description": "Clinch takedowns depend on chest-to-chest connection and inside control. The finish comes from a step, hip rotation or a controlled lift rather than a single explosive pull.",
        "steps": ["Establish inside control or a body lock.", "Break the opponent's base with a step or lift.", "Rotate or lower them to the mat under control."],
        "difficulty": "INTERMEDIATE",
        "risk": "MEDIUM",
    },
    "duck": {
        "summary": "A tie-based entry that ducks under the opponent's control to take the back or finish a takedown.",
        "description": "Duck-unders and arm drags use the opponent's forward pressure against them. The key is to keep a tight connection while changing levels and angles.",
        "steps": ["Establish a collar tie or wrist control.", "Duck under or drag the opponent's arm across.", "Circle behind and secure the takedown or back position."],
        "difficulty": "INTERMEDIATE",
        "risk": "MEDIUM",
    },
    "trip": {
        "summary": "A trip that uses a leg block or hook while the upper body breaks the opponent's posture.",
        "description": "Trips are low-risk takedowns when the upper-body control is tight. The leg blocks the opponent's stepping line while the hands and hips finish the rotation.",
        "steps": ["Secure upper-body control and break posture.", "Block or hook the opponent's stepping leg.", "Rotate through and settle into top position."],
        "difficulty": "BEGINNER",
        "risk": "LOW",
    },
    "counter": {
        "summary": "A counter-throw that redirects the opponent's attack into a scoring throw or takedown.",
        "description": "Counters depend on feeling the opponent's weight commit before changing direction. The counter must be timed before the original throw reaches its finishing phase.",
        "steps": ["Recognise the opponent's attacking angle.", "Redirect their momentum as they commit.", "Turn through and finish the counter."],
        "difficulty": "ADVANCED",
        "risk": "MEDIUM",
    },
}


_TRANSITION_TARGET: Dict[str, str] = {
    "ashi": "side-control",
    "koshi": "side-control",
    "te": "side-control",
    "sutemi": "mount",
    "shot": "side-control",
    "clinch": "side-control",
    "duck": "back-control",
    "trip": "side-control",
    "counter": "back-control",
}


def _transitions(category: str, kind: str) -> List[Dict[str, str]]:
    """Every throw starts standing and lands in a controlling position."""
    return [{"from": "standing", "to": _TRANSITION_TARGET[category], "type": kind}]


def _judo_throw(slug: str, japanese: str, english: str, category: str) -> Dict[str, Any]:
    data = _CATEGORY[category]
    return {
        "id": f"tech-judo-{slug}",
        "slug": f"judo-{slug}",
        "name": f"{japanese} ({english})",
        "summary": data["summary"],
        "description_md": f"{data['description']}\n\nThis technique is part of the Kodokan throwing syllabus.",
        "difficulty": data["difficulty"],
        "risk_level": data["risk"],
        "styles": ["JUDO", "ANY"],
        "rule_sets": _judo_rules(slug),
        "mechanics": ["THROW"],
        "steps": data["steps"],
        "aliases": [
            {"text": japanese, "language": "ja", "style": "JUDO"},
            {"text": english, "language": "en", "style": "JUDO"},
        ],
        "links": [],
        "transitions": _transitions(category, "THROW"),
        "videos": [],
    }


def _sambo_throw(
    slug: str,
    name: str,
    category: str,
    aliases: List[Dict[str, str]],
    link: str | None = None,
) -> Dict[str, Any]:
    data = _CATEGORY[category]
    links = [{"to": link, "relation": "VARIATION_OF"}] if link else []
    return {
        "id": f"tech-sambo-{slug}",
        "slug": f"sambo-{slug}",
        "name": name,
        "summary": data["summary"],
        "description_md": f"{data['description']}\n\nThis entry is part of the sport-Sambo throwing curriculum.",
        "difficulty": data["difficulty"],
        "risk_level": data["risk"],
        "styles": ["SAMBO", "ANY"],
        "rule_sets": _THROW_RULES,
        "mechanics": ["THROW", "TAKEDOWN"],
        "steps": data["steps"],
        "aliases": [{"text": name, "language": "en", "style": "SAMBO"}] + aliases,
        "links": links,
        "transitions": _transitions(category, "THROW"),
        "videos": [],
    }


def _wrestling_takedown(
    slug: str,
    name: str,
    category: str,
    aliases: List[Dict[str, str]],
) -> Dict[str, Any]:
    data = _CATEGORY[category]
    return {
        "id": f"tech-wrestling-{slug}",
        "slug": f"wrestling-{slug}",
        "name": name,
        "summary": data["summary"],
        "description_md": f"{data['description']}\n\nThis entry is part of the wrestling takedown curriculum.",
        "difficulty": data["difficulty"],
        "risk_level": data["risk"],
        "styles": ["WRESTLING", "ANY"],
        "rule_sets": _TAKEDOWN_RULES,
        "mechanics": ["TAKEDOWN"],
        "steps": data["steps"],
        "aliases": [{"text": name, "language": "en", "style": "WRESTLING"}] + aliases,
        "links": [],
        "transitions": _transitions(category, "TAKEDOWN"),
        "videos": [],
    }


_JUDO_CORE = [
    ("deashi-harai", "Deashi Harai", "Forward Foot Sweep", "ashi"),
    ("hiza-guruma", "Hiza Guruma", "Knee Wheel", "ashi"),
    ("sasae-tsurikomi-ashi", "Sasae Tsurikomi Ashi", "Lifting Pulling Ankle Block", "ashi"),
    ("uki-goshi", "Uki Goshi", "Floating Hip", "koshi"),
    ("o-goshi", "O Goshi", "Large Hip Throw", "koshi"),
    ("ouchi-gari", "Ouchi Gari", "Large Inner Reap", "ashi"),
    ("seoi-nage", "Seoi Nage", "Two Arm Shoulder Throw", "te"),
    ("kosoto-gari", "Kosoto Gari", "Small Outside Reap", "ashi"),
    ("kouchi-gari", "Kouchi Gari", "Small Inner Reap", "ashi"),
    ("koshi-guruma", "Koshi Guruma", "Hip Wheel", "koshi"),
    ("tsurikomi-goshi", "Tsurikomi Goshi", "Lifting Pulling Hip", "koshi"),
    ("okuriashi-harai", "Okuriashi Harai", "Following Foot Sweep", "ashi"),
    ("tai-otoshi", "Tai Otoshi", "Body Drop", "te"),
    ("harai-goshi", "Harai Goshi", "Sweeping Hip Throw", "koshi"),
    ("uchi-mata", "Uchi Mata", "Inner Thigh Throw", "ashi"),
    ("kosoto-gake", "Kosoto Gake", "Small Outside Hook", "ashi"),
    ("tsuri-goshi", "Tsuri Goshi", "Lifting Hip", "koshi"),
    ("yoko-otoshi", "Yoko Otoshi", "Side Drop", "sutemi"),
    ("ashi-guruma", "Ashi Guruma", "Leg Wheel", "ashi"),
    ("hane-goshi", "Hane Goshi", "Spring Hip Throw", "koshi"),
    ("harai-tsurikomi-ashi", "Harai Tsurikomi Ashi", "Lifting Pulling Foot Sweep", "ashi"),
    ("tomoe-nage", "Tomoe Nage", "Circle Throw", "sutemi"),
    ("kata-guruma", "Kata Guruma", "Shoulder Wheel", "te"),
    ("sumi-gaeshi", "Sumi Gaeshi", "Corner Reversal", "sutemi"),
    ("tani-otoshi", "Tani Otoshi", "Valley Drop", "sutemi"),
    ("hane-makikomi", "Hane Makikomi", "Spring Wrap-around Throw", "sutemi"),
    ("sukui-nage", "Sukui Nage", "Scoop Throw", "te"),
    ("utsuri-goshi", "Utsuri Goshi", "Changing Hip Throw", "koshi"),
    ("o-guruma", "O Guruma", "Large Wheel", "ashi"),
    ("soto-makikomi", "Soto Makikomi", "Outer Wrap Around", "sutemi"),
    ("uki-otoshi", "Uki Otoshi", "Floating Drop", "te"),
    ("osoto-guruma", "Osoto Guruma", "Large Outer Wheel", "ashi"),
    ("uki-waza", "Uki Waza", "Floating Technique", "sutemi"),
    ("yoko-wakare", "Yoko Wakare", "Side Separation", "sutemi"),
    ("yoko-guruma", "Yoko Guruma", "Side Wheel", "sutemi"),
    ("ushiro-goshi", "Ushiro Goshi", "Rear Hip Throw", "koshi"),
    ("ura-nage", "Ura Nage", "Rear Throw", "sutemi"),
    ("sumi-otoshi", "Sumi Otoshi", "Corner Drop", "te"),
    ("yoko-gake", "Yoko Gake", "Side Hook", "sutemi"),
    ("obi-otoshi", "Obi Otoshi", "Belt Drop", "te"),
    ("seoi-otoshi", "Seoi Otoshi", "Shoulder Drop", "te"),
    ("yama-arashi", "Yama Arashi", "Mountain Storm", "ashi"),
    ("osoto-otoshi", "Osoto Otoshi", "Large Outer Drop", "ashi"),
    ("daki-wakare", "Daki Wakare", "High Lift and Separate", "koshi"),
    ("hikikomi-gaeshi", "Hikikomi Gaeshi", "Pulling-in Reversal", "sutemi"),
    ("tawara-gaeshi", "Tawara Gaeshi", "Rice Bale Reversal", "sutemi"),
    ("uchi-makikomi", "Uchi Makikomi", "Inner Wraparound", "sutemi"),
    ("morote-gari", "Morote Gari", "Two Hand Reap", "te"),
    ("kuchiki-taoshi", "Kuchiki Taoshi", "Single Leg Takedown", "te"),
    ("kibisu-gaeshi", "Kibisu Gaeshi", "Heel Trip Reversal", "te"),
    ("uchi-mata-sukashi", "Uchi Mata Sukashi", "Inner Thigh Counter", "counter"),
    ("daki-age", "Daki Age", "High Lift", "te"),
    ("tsubame-gaeshi", "Tsubame Gaeshi", "Swallow's Flight Reversal", "counter"),
    ("kouchi-gaeshi", "Kouchi Gaeshi", "Small Inner Reversal", "counter"),
    ("ouchi-gaeshi", "Ouchi Gaeshi", "Large Inner Reversal", "counter"),
    ("osoto-gaeshi", "Osoto Gaeshi", "Large Outer Reversal", "counter"),
    ("harai-goshi-gaeshi", "Harai Goshi Gaeshi", "Sweeping Hip Counter", "counter"),
    ("uchi-mata-gaeshi", "Uchi Mata Gaeshi", "Inner Thigh Counter", "counter"),
    ("hane-goshi-gaeshi", "Hane Goshi Gaeshi", "Spring Hip Counter", "counter"),
    ("kani-basami", "Kani Basami", "Flying Scissors", "sutemi"),
    ("osoto-makikomi", "Osoto Makikomi", "Major Outer Wrap Around", "sutemi"),
    ("kawazu-gake", "Kawazu Gake", "Side Sacrifice Technique", "sutemi"),
    ("harai-makikomi", "Harai Makikomi", "Sweeping Wrap Around", "sutemi"),
    ("uchi-mata-makikomi", "Uchi Mata Makikomi", "Inner Thigh Wrap Around", "sutemi"),
    ("sode-tsurikomi-goshi", "Sode Tsurikomi Goshi", "Sleeve Lifting Pulling Hip", "koshi"),
    ("ippon-seoinage", "Ippon Seoinage", "One Arm Shoulder Throw", "te"),
]

JUDO_THROWS: List[Dict[str, Any]] = [_judo_throw(*item) for item in _JUDO_CORE]

SAMBO_THROWS: List[Dict[str, Any]] = [
    _sambo_throw("hip-throw", "Sambo Hip Throw", "koshi", [
        {"text": "Bedro", "language": "ru", "style": "SAMBO"},
        {"text": "O Goshi", "language": "ja", "style": "JUDO"},
    ], "judo-o-goshi"),
    _sambo_throw("sweeping-hip-throw", "Sambo Sweeping Hip Throw", "koshi", [
        {"text": "Podkhvat", "language": "ru", "style": "SAMBO"},
        {"text": "Harai Goshi", "language": "ja", "style": "JUDO"},
    ], "judo-harai-goshi"),
    _sambo_throw("inner-thigh-throw", "Sambo Inner Thigh Throw", "ashi", [
        {"text": "Podkhvat", "language": "ru", "style": "SAMBO"},
        {"text": "Uchi Mata", "language": "ja", "style": "JUDO"},
    ], "judo-uchi-mata"),
    _sambo_throw("outside-trip", "Sambo Outside Trip", "trip", [
        {"text": "Zadnyaya Podnozhka", "language": "ru", "style": "SAMBO"},
        {"text": "Osoto Gari", "language": "ja", "style": "JUDO"},
    ], "osoto-gari"),
    _sambo_throw("body-drop", "Sambo Body Drop", "te", [
        {"text": "Perednyaya Podnozhka", "language": "ru", "style": "SAMBO"},
        {"text": "Tai Otoshi", "language": "ja", "style": "JUDO"},
    ], "judo-tai-otoshi"),
    _sambo_throw("shoulder-throw", "Sambo Shoulder Throw", "te", [
        {"text": "Spina", "language": "ru", "style": "SAMBO"},
        {"text": "Ippon Seoi Nage", "language": "ja", "style": "JUDO"},
    ], "judo-ippon-seoinage"),
    _sambo_throw("drop-shoulder-throw", "Sambo Drop Shoulder Throw", "te", [
        {"text": "Drop Spina", "language": "ru", "style": "SAMBO"},
        {"text": "Seoi Otoshi", "language": "ja", "style": "JUDO"},
    ], "judo-seoi-otoshi"),
    _sambo_throw("sleeve-shoulder-throw", "Sambo Sleeve Shoulder Throw", "koshi", [
        {"text": "Obratnaya Spina", "language": "ru", "style": "SAMBO"},
        {"text": "Sode Tsurikomi Goshi", "language": "ja", "style": "JUDO"},
    ], "judo-sode-tsurikomi-goshi"),
    _sambo_throw("firemans-carry", "Sambo Fireman's Carry", "te", [
        {"text": "Melnitsa", "language": "ru", "style": "SAMBO"},
        {"text": "Kata Guruma", "language": "ja", "style": "JUDO"},
    ], "judo-kata-guruma"),
    _sambo_throw("reverse-firemans-carry", "Sambo Reverse Fireman's Carry", "te", [
        {"text": "Reverse Melnitsa", "language": "ru", "style": "SAMBO"},
    ], "judo-kata-guruma"),
    _sambo_throw("lateral-drop", "Sambo Lateral Drop", "sutemi", [
        {"text": "Bokovoy", "language": "ru", "style": "SAMBO"},
        {"text": "Yoko Otoshi", "language": "ja", "style": "JUDO"},
    ], "judo-yoko-otoshi"),
    _sambo_throw("arm-spin", "Sambo Arm Spin", "sutemi", [
        {"text": "Vertushka", "language": "ru", "style": "SAMBO"},
        {"text": "Yoko Wakare", "language": "ja", "style": "JUDO"},
    ], "judo-yoko-wakare"),
    _sambo_throw("corner-reversal", "Sambo Corner Reversal", "sutemi", [
        {"text": "Cherez Golovu", "language": "ru", "style": "SAMBO"},
        {"text": "Sumi Gaeshi", "language": "ja", "style": "JUDO"},
    ], "judo-sumi-gaeshi"),
    _sambo_throw("circle-throw", "Sambo Circle Throw", "sutemi", [
        {"text": "Tomoe Nage", "language": "ja", "style": "JUDO"},
    ], "judo-tomoe-nage"),
    _sambo_throw("valley-drop", "Sambo Valley Drop", "sutemi", [
        {"text": "Podsad Bedro", "language": "ru", "style": "SAMBO"},
        {"text": "Tani Otoshi", "language": "ja", "style": "JUDO"},
    ], "judo-tani-otoshi"),
    _sambo_throw("front-sweep", "Sambo Front Sweep", "ashi", [
        {"text": "Perednyaya Podsechka", "language": "ru", "style": "SAMBO"},
        {"text": "Sasae Tsurikomi Ashi", "language": "ja", "style": "JUDO"},
    ], "judo-sasae-tsurikomi-ashi"),
    _sambo_throw("side-foot-sweep", "Sambo Side Foot Sweep", "ashi", [
        {"text": "Side Podsechka", "language": "ru", "style": "SAMBO"},
        {"text": "Deashi Harai", "language": "ja", "style": "JUDO"},
    ], "judo-deashi-harai"),
    _sambo_throw("inside-trip", "Sambo Inside Trip", "trip", [
        {"text": "Zacep Goleni", "language": "ru", "style": "SAMBO"},
        {"text": "Ouchi Gari", "language": "ja", "style": "JUDO"},
    ], "judo-ouchi-gari"),
    _sambo_throw("scissor-throw", "Sambo Scissor Throw", "sutemi", [
        {"text": "Nozhnitsy", "language": "ru", "style": "SAMBO"},
        {"text": "Kani Basami", "language": "ja", "style": "JUDO"},
    ], "judo-kani-basami"),
    _sambo_throw("single-leg", "Sambo Single Leg", "shot", [
        {"text": "Single Leg Takedown", "language": "en", "style": "WRESTLING"},
    ], "single-leg-takedown"),
]

WRESTLING_TAKEDOWNS: List[Dict[str, Any]] = [
    _wrestling_takedown("high-crotch", "Wrestling High Crotch", "shot", [
        {"text": "High Crotch Takedown", "language": "en", "style": "WRESTLING"},
        {"text": "High Crotch Single", "language": "en", "style": "WRESTLING"},
    ]),
    _wrestling_takedown("low-single", "Wrestling Low Single", "shot", [
        {"text": "Low Single Leg", "language": "en", "style": "WRESTLING"},
    ]),
    _wrestling_takedown("ankle-pick", "Wrestling Ankle Pick", "shot", [
        {"text": "Ankle Pick Takedown", "language": "en", "style": "WRESTLING"},
    ]),
    _wrestling_takedown("knee-tap", "Wrestling Knee Tap", "shot", [
        {"text": "Knee Tap Takedown", "language": "en", "style": "WRESTLING"},
    ]),
    _wrestling_takedown("duck-under", "Wrestling Duck Under", "duck", [
        {"text": "Duck Under Takedown", "language": "en", "style": "WRESTLING"},
    ]),
    _wrestling_takedown("arm-drag", "Wrestling Arm Drag", "duck", [
        {"text": "Arm Drag Takedown", "language": "en", "style": "WRESTLING"},
    ]),
    _wrestling_takedown("bear-hug", "Wrestling Bear Hug", "clinch", [
        {"text": "Bear Hug Takedown", "language": "en", "style": "WRESTLING"},
    ]),
    _wrestling_takedown("lateral-drop", "Wrestling Lateral Drop", "sutemi", [
        {"text": "Lateral Drop Takedown", "language": "en", "style": "WRESTLING"},
    ]),
    _wrestling_takedown("headlock-throw", "Wrestling Headlock Throw", "clinch", [
        {"text": "Headlock Takedown", "language": "en", "style": "WRESTLING"},
    ]),
    _wrestling_takedown("whizzer-kick", "Wrestling Whizzer Kick", "counter", [
        {"text": "Whizzer Kick Takedown", "language": "en", "style": "WRESTLING"},
    ]),
    _wrestling_takedown("russian-tie", "Wrestling Russian Tie", "clinch", [
        {"text": "Russian Tie Takedown", "language": "en", "style": "WRESTLING"},
    ]),
    _wrestling_takedown("underhook-throw-by", "Wrestling Underhook Throw By", "clinch", [
        {"text": "Throw By", "language": "en", "style": "WRESTLING"},
    ]),
    _wrestling_takedown("far-ankle-pick", "Wrestling Far Ankle Pick", "shot", [
        {"text": "Far Ankle Pick Takedown", "language": "en", "style": "WRESTLING"},
    ]),
    _wrestling_takedown("blast-double", "Wrestling Blast Double", "shot", [
        {"text": "Blast Double Leg", "language": "en", "style": "WRESTLING"},
    ]),
    _wrestling_takedown("sweep-single", "Wrestling Sweep Single", "shot", [
        {"text": "Sweep Single Leg", "language": "en", "style": "WRESTLING"},
    ]),
    _wrestling_takedown("inside-trip", "Wrestling Inside Trip", "trip", [
        {"text": "Inside Trip Takedown", "language": "en", "style": "WRESTLING"},
    ]),
    _wrestling_takedown("outside-trip", "Wrestling Outside Trip", "trip", [
        {"text": "Outside Trip Takedown", "language": "en", "style": "WRESTLING"},
    ]),
    _wrestling_takedown("knee-block", "Wrestling Knee Block", "shot", [
        {"text": "Knee Block Takedown", "language": "en", "style": "WRESTLING"},
    ]),
    _wrestling_takedown("cutback", "Wrestling Cutback", "counter", [
        {"text": "Cutback Takedown", "language": "en", "style": "WRESTLING"},
    ]),
    _wrestling_takedown("front-headlock-go-behind", "Wrestling Front Headlock Go-Behind", "duck", [
        {"text": "Front Headlock Takedown", "language": "en", "style": "WRESTLING"},
    ]),
]

# Osoto Gari already ships with the core seed, so the migration inserts this
# list after skipping any slug that already exists.
THROWING_SYLLABUS: List[Dict[str, Any]] = JUDO_THROWS + SAMBO_THROWS + WRESTLING_TAKEDOWNS
