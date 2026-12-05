"""Competition KPI engine for the RollSense dashboard.

Every number produced here is derived from SQLite alone — no external feed, no
estimate, no hard-coded technique list. The engine answers one question per
competition: *how efficiently can this rule set actually be used?*

Five families of KPI are produced.

1. **Reach** — how many techniques the competition's taxonomy touches.
2. **Legality headroom** — of the techniques actually adjudicated under the
   competition's rule set, what share is legal, restricted or outright
   illegal. The gap between reach and adjudicated is reported separately as a
   data-quality KPI and is never silently counted as legal.
3. **Usability** — whether a technique is executable (has transitions),
   combinable (has chain links) and documented well enough to teach.
4. **Scoring conversion** — how much of the pool actually converts into points
   or finishes under the competition's rules.
5. **Leverage** — how many competitions a single technique serves at once.

The composite `efficiency_index` is a *derived* number with a published
formula and published weights. It is not a measured quantity: it is always
shipped alongside the raw components it was built from, and alongside a
confidence tier that says how much the underlying data can be trusted.
"""

from __future__ import annotations

import sqlite3
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any


# ---------------------------------------------------------------------------
# Competition registry
# ---------------------------------------------------------------------------
#
# `coverage` records how faithfully the database models the competition:
#   EXACT   - a dedicated rule set exists in the database
#   PROXY   - modelled by a close rule set, with a stated approximation
#   STYLE   - modelled by style taxonomy only, with no rule set at all
#
# `pool_styles` are the style codes whose techniques belong to the technical
# pool. `pool_rule_sets` are the rule sets whose adjudicated techniques also
# belong to the pool (a technique can be pulled into a competition by an
# explicit legality ruling even when its style tag is style-agnostic).
#
# A competition with several rule sets uses *union* semantics: a technique is
# usable there if it is legal under any one of them.

@dataclass(frozen=True)
class Competition:
    code: str
    label: str
    short: str
    family: str
    org: str
    coverage: str
    pool_styles: tuple[str, ...]
    pool_rule_sets: tuple[str, ...]
    scoring_transitions: tuple[str, ...]
    scoring_mechanics: tuple[str, ...]
    note: str


COMPETITIONS: tuple[Competition, ...] = (
    Competition(
        code="OLYMPIC_JUDO",
        label="Olympic Judo",
        short="Olympic Judo",
        family="OLYMPIC",
        org="IJF / IOC",
        coverage="EXACT",
        pool_styles=("JUDO",),
        pool_rule_sets=("IJF",),
        scoring_transitions=("THROW", "PIN", "SWEEP", "SUBMISSION"),
        scoring_mechanics=("THROW", "PIN", "SUBMISSION", "JOINT_LOCK", "CHOKE"),
        note=(
            "Dedicated IJF rule set plus the JUDO style taxonomy. Note the IJF "
            "rulings are prohibition-only: every adjudicated entry is "
            "restricted or illegal, none is recorded as legal."
        ),
    ),
    Competition(
        code="OLYMPIC_FREESTYLE",
        label="Olympic Freestyle Wrestling",
        short="Olympic Freestyle",
        family="OLYMPIC",
        org="UWW / IOC",
        coverage="STYLE",
        pool_styles=("WRESTLING",),
        pool_rule_sets=(),
        scoring_transitions=("THROW", "PIN", "TAKEDOWN"),
        scoring_mechanics=("THROW", "TAKEDOWN", "PIN", "CONTROL"),
        note=(
            "No UWW rule set exists in the database, so legality cannot be "
            "scored here. Freestyle and Greco-Roman are not separated by any "
            "column and therefore share one pool."
        ),
    ),
    Competition(
        code="OLYMPIC_GRECO",
        label="Olympic Greco-Roman Wrestling",
        short="Olympic Greco",
        family="OLYMPIC",
        org="UWW / IOC",
        coverage="STYLE",
        pool_styles=("WRESTLING",),
        pool_rule_sets=(),
        scoring_transitions=("THROW", "PIN", "TAKEDOWN"),
        scoring_mechanics=("THROW", "TAKEDOWN", "PIN", "CONTROL"),
        note=(
            "Shares the WRESTLING pool with freestyle: the database carries no "
            "Greco-Roman marker. The upper-body bias of Greco-Roman is not "
            "represented, so this KPI over-reports lower-body entries."
        ),
    ),
    Competition(
        code="UFC",
        label="UFC (MMA)",
        short="UFC MMA",
        family="MMA",
        org="UFC",
        coverage="PROXY",
        pool_styles=("BJJ", "KYOKUSHIN", "MUAY_THAI"),
        pool_rule_sets=("ACBJJ_BATTLE", "IBJJF_NOGI", "ADCC"),
        scoring_transitions=("TAKEDOWN", "PIN", "SUBMISSION"),
        scoring_mechanics=(
            "STRIKE", "PUNCH", "KICK", "KNEE", "ELBOW",
            "TAKEDOWN", "THROW", "SUBMISSION", "JOINT_LOCK", "CHOKE", "PIN",
        ),
        note=(
            "There is no MMA rule set in the database. The pool is the union of "
            "the grappling and striking taxonomies; scoring weight is inferred "
            "from the mechanics attached to each technique, so striking entries "
            "count as score-bearing by construction."
        ),
    ),
    Competition(
        code="UFC_BJJ",
        label="UFC BJJ",
        short="UFC BJJ",
        family="MMA",
        org="UFC",
        coverage="PROXY",
        pool_styles=("BJJ",),
        pool_rule_sets=("ACBJJ_BATTLE", "IBJJF_NOGI"),
        scoring_transitions=("SUBMISSION", "PASS", "PIN"),
        scoring_mechanics=("SUBMISSION", "JOINT_LOCK", "CHOKE", "LEG_LOCK", "PASS", "CONTROL"),
        note=(
            "Approximated by the ACBJJ Battle rule set — the Brazilian "
            "promotion that shaped the UFC's BJJ rules — unioned with "
            "IBJJF No-Gi."
        ),
    ),
    Competition(
        code="IBJJF_GI",
        label="IBJJF (Gi)",
        short="IBJJF Gi",
        family="BJJ",
        org="IBJJF",
        coverage="EXACT",
        pool_styles=("BJJ",),
        pool_rule_sets=("IBJJF_GI",),
        scoring_transitions=("SUBMISSION", "PASS", "PIN"),
        scoring_mechanics=("SUBMISSION", "JOINT_LOCK", "CHOKE", "LEG_LOCK", "PASS", "CONTROL"),
        note="Dedicated rule set with per-technique legality and belt restrictions.",
    ),
    Competition(
        code="IBJJF_NOGI",
        label="IBJJF (No-Gi)",
        short="IBJJF No-Gi",
        family="BJJ",
        org="IBJJF",
        coverage="EXACT",
        pool_styles=("BJJ",),
        pool_rule_sets=("IBJJF_NOGI",),
        scoring_transitions=("SUBMISSION", "PASS", "PIN"),
        scoring_mechanics=("SUBMISSION", "JOINT_LOCK", "CHOKE", "LEG_LOCK", "PASS", "CONTROL"),
        note="Dedicated rule set with per-technique legality and belt restrictions.",
    ),
    Competition(
        code="ADCC",
        label="ADCC",
        short="ADCC",
        family="BJJ",
        org="ADCC",
        coverage="EXACT",
        pool_styles=("BJJ",),
        pool_rule_sets=("ADCC",),
        scoring_transitions=("SUBMISSION", "PASS", "PIN"),
        scoring_mechanics=("SUBMISSION", "JOINT_LOCK", "CHOKE", "LEG_LOCK", "PASS", "CONTROL"),
        note="Dedicated rule set; open no-gi submission with the largest technical field.",
    ),
    Competition(
        code="ACBJJ",
        label="ACBJJ Battle Jiu-Jitsu",
        short="ACBJJ",
        family="BJJ",
        org="ACBJJ",
        coverage="EXACT",
        pool_styles=("BJJ",),
        pool_rule_sets=("ACBJJ_BATTLE",),
        scoring_transitions=("SUBMISSION", "PASS", "PIN"),
        scoring_mechanics=("SUBMISSION", "JOINT_LOCK", "CHOKE", "LEG_LOCK", "PASS", "CONTROL"),
        note=(
            "Dedicated rule set, but adjudicated for striking entries only: the "
            "grappling side of the pool carries no ACBJJ ruling."
        ),
    ),
    Competition(
        code="SAMBO",
        label="Sambo",
        short="Sambo",
        family="OLYMPIC",
        org="FIAS / IOC",
        coverage="STYLE",
        pool_styles=("SAMBO",),
        pool_rule_sets=(),
        scoring_transitions=("THROW", "PIN", "TAKEDOWN", "SUBMISSION"),
        scoring_mechanics=("THROW", "TAKEDOWN", "PIN", "CONTROL", "SUBMISSION", "JOINT_LOCK"),
        note=(
            "Combat Sambo has been on the Olympic programme since Tokyo 2020, "
            "but the database carries no FIAS rule set: legality is not "
            "scored and the pool is the SAMBO style taxonomy."
        ),
    ),
    Competition(
        code="CATCH",
        label="Catch Wrestling",
        short="Catch Wrestling",
        family="WRESTLING",
        org="Catch Wrestling Federation",
        coverage="STYLE",
        pool_styles=("CATCH",),
        pool_rule_sets=(),
        scoring_transitions=("THROW", "PIN", "TAKEDOWN", "SUBMISSION"),
        scoring_mechanics=("THROW", "TAKEDOWN", "PIN", "CONTROL", "SUBMISSION", "CHOKE"),
        note=(
            "No federation rule set exists in the database; legality is not "
            "scored. Catch techniques share BJJ mechanics, so the pool "
            "overlaps heavily with the BJJ competitions."
        ),
    ),
)


# Weights of the composite efficiency index. Published so the number can be
# audited and re-derived. Components that do not apply to a competition (for
# example legality where no rule set exists) are dropped and the remaining
# weights are renormalised; the set of applied components is reported.
EFFICIENCY_WEIGHTS = {
    "legality": 0.35,
    "actionable": 0.25,
    "chainable": 0.15,
    "documentation": 0.15,
    "scoring": 0.10,
}

# Documentation depth targets. A technique counts as fully documented at
# 400 characters of description and 5 execution steps.
DOC_DESCRIPTION_TARGET = 400
DOC_STEPS_TARGET = 5


# ---------------------------------------------------------------------------
# Snapshot extraction
# ---------------------------------------------------------------------------

@dataclass
class TechniqueRow:
    id: str
    name: str
    slug: str
    difficulty: str
    risk_level: str
    styles: frozenset[str]
    rule_sets: frozenset[str]
    mechanics: frozenset[str]
    transitions: tuple[str, ...]
    links_out: int
    links_in: int
    steps: int
    description_len: int
    videos: int
    primary_videos: int
    verified_videos: int

    @property
    def depth(self) -> float:
        """Documentation depth, 0..1."""
        desc = min(1.0, self.description_len / DOC_DESCRIPTION_TARGET)
        steps = min(1.0, self.steps / DOC_STEPS_TARGET)
        return round(desc * steps, 4)


def _load_snapshot(conn: sqlite3.Connection) -> dict[str, TechniqueRow]:
    """Pull every technique with its taxonomy, graph and media attributes."""
    techniques: dict[str, TechniqueRow] = {}

    for row in conn.execute(
        "SELECT id, canonical_name, slug, difficulty, risk_level, "
        "LENGTH(description_md) AS description_len "
        "FROM techniques WHERE status='CANONICAL' AND deleted_at IS NULL"
    ):
        techniques[row["id"]] = TechniqueRow(
            id=row["id"],
            name=row["canonical_name"],
            slug=row["slug"],
            difficulty=row["difficulty"],
            risk_level=row["risk_level"],
            styles=frozenset(),
            rule_sets=frozenset(),
            mechanics=frozenset(),
            transitions=(),
            links_out=0,
            links_in=0,
            steps=0,
            description_len=row["description_len"] or 0,
            videos=0,
            primary_videos=0,
            verified_videos=0,
        )

    styles: dict[str, set[str]] = {}
    for row in conn.execute(
        "SELECT ts.technique_id, s.code FROM technique_styles ts "
        "JOIN styles s ON s.id = ts.style_id"
    ):
        styles.setdefault(row["technique_id"], set()).add(row["code"])

    rule_sets: dict[str, set[str]] = {}
    for row in conn.execute(
        "SELECT trs.technique_id, rs.code FROM technique_rule_sets trs "
        "JOIN rule_sets rs ON rs.id = trs.rule_set_id"
    ):
        rule_sets.setdefault(row["technique_id"], set()).add(row["code"])

    mechanics: dict[str, set[str]] = {}
    for row in conn.execute(
        "SELECT tm.technique_id, m.code FROM technique_mechanics tm "
        "JOIN mechanics m ON m.id = tm.mechanic_id"
    ):
        mechanics.setdefault(row["technique_id"], set()).add(row["code"])

    transitions: dict[str, list[str]] = {}
    for row in conn.execute("SELECT technique_id, type FROM transitions"):
        transitions.setdefault(row["technique_id"], []).append(row["type"])

    links_out: dict[str, int] = {}
    links_in: dict[str, int] = {}
    for row in conn.execute("SELECT from_technique_id, to_technique_id FROM technique_links"):
        links_out[row["from_technique_id"]] = links_out.get(row["from_technique_id"], 0) + 1
        links_in[row["to_technique_id"]] = links_in.get(row["to_technique_id"], 0) + 1

    steps: dict[str, int] = {}
    for row in conn.execute("SELECT technique_id, COUNT(*) c FROM steps GROUP BY 1"):
        steps[row["technique_id"]] = row["c"]

    videos: dict[str, tuple[int, int, int]] = {}
    for row in conn.execute(
        "SELECT technique_id, COUNT(*) AS total, "
        "SUM(CASE WHEN is_primary=1 THEN 1 ELSE 0 END) AS primary_count, "
        "SUM(CASE WHEN verified_at IS NOT NULL THEN 1 ELSE 0 END) AS verified_count "
        "FROM video_references GROUP BY 1"
    ):
        videos[row["technique_id"]] = (
            row["total"], row["primary_count"] or 0, row["verified_count"] or 0
        )

    for tid, tech in techniques.items():
        tech.styles = frozenset(styles.get(tid, ()))
        tech.rule_sets = frozenset(rule_sets.get(tid, ()))
        tech.mechanics = frozenset(mechanics.get(tid, ()))
        tech.transitions = tuple(transitions.get(tid, ()))
        tech.links_out = links_out.get(tid, 0)
        tech.links_in = links_in.get(tid, 0)
        tech.steps = steps.get(tid, 0)
        total, primary, verified = videos.get(tid, (0, 0, 0))
        tech.videos = total
        tech.primary_videos = primary
        tech.verified_videos = verified

    return techniques


def _legality_map(conn: sqlite3.Connection) -> dict[tuple[str, str], str]:
    """(technique_id, rule_set_code) -> LEGAL / RESTRICTED / ILLEGAL."""
    out: dict[tuple[str, str], str] = {}
    for row in conn.execute(
        "SELECT trs.technique_id, rs.code, trs.legality FROM technique_rule_sets trs "
        "JOIN rule_sets rs ON rs.id = trs.rule_set_id"
    ):
        out[(row["technique_id"], row["code"])] = row["legality"]
    return out


# ---------------------------------------------------------------------------
# KPI computation
# ---------------------------------------------------------------------------

def _pct(part: int, whole: int) -> float:
    return round((part / whole) * 100, 1) if whole else 0.0


def _classify(verdicts: list[str]) -> str:
    """Union semantics across a competition's rule sets.

    Usable if legal under any of them; restricted if legal nowhere but
    restricted somewhere; illegal only if every ruling is a prohibition.
    """
    if not verdicts:
        return "UNADJUDICATED"
    if "LEGAL" in verdicts:
        return "LEGAL"
    if "RESTRICTED" in verdicts:
        return "RESTRICTED"
    return "ILLEGAL"


def _pool_for(
    comp: Competition,
    techniques: dict[str, TechniqueRow],
) -> list[TechniqueRow]:
    """Techniques reachable in this competition.

    A technique joins the pool when its style taxonomy matches the
    competition, or when it has been explicitly adjudicated under one of the
    competition's rule sets.
    """
    pool: list[TechniqueRow] = []
    for tech in techniques.values():
        by_style = bool(set(comp.pool_styles) & tech.styles)
        by_rule = any(rs in comp.pool_rule_sets for rs in tech.rule_sets)
        if by_style or by_rule:
            pool.append(tech)
    return pool


def _score_bearing(tech: TechniqueRow, comp: Competition) -> bool:
    """Does this technique convert into points or a finish under the rules?"""
    if set(comp.scoring_transitions) & set(tech.transitions):
        return True
    return bool(set(comp.scoring_mechanics) & tech.mechanics)


def _confidence(comp: Competition, adjudicated_share: float) -> str:
    """How much the underlying data supports the index for this competition."""
    if comp.coverage == "STYLE":
        return "LOW"
    if comp.coverage == "PROXY":
        return "MEDIUM"
    return "HIGH" if adjudicated_share >= 80 else "MEDIUM"


def _competition_kpi(
    comp: Competition,
    techniques: dict[str, TechniqueRow],
    legality: dict[tuple[str, str], str],
) -> dict[str, Any]:
    pool = _pool_for(comp, techniques)
    n = len(pool)

    # --- legality ---------------------------------------------------------
    verdicts: dict[str, list[str]] = {}
    for tech in pool:
        found = [
            legality[(tech.id, rs)]
            for rs in comp.pool_rule_sets
            if (tech.id, rs) in legality
        ]
        if found:
            verdicts[tech.id] = found

    classified = {tid: _classify(v) for tid, v in verdicts.items()}
    legal = sum(1 for v in classified.values() if v == "LEGAL")
    restricted = sum(1 for v in classified.values() if v == "RESTRICTED")
    illegal = sum(1 for v in classified.values() if v == "ILLEGAL")
    adjudicated = len(classified)

    # --- usability --------------------------------------------------------
    actionable = sum(1 for t in pool if t.transitions)
    chainable = sum(1 for t in pool if t.links_out or t.links_in)
    with_video = sum(1 for t in pool if t.videos)
    with_primary = sum(1 for t in pool if t.primary_videos)
    with_verified = sum(1 for t in pool if t.verified_videos)
    mean_depth = round(sum(t.depth for t in pool) / n, 4) if n else 0.0

    # --- scoring ----------------------------------------------------------
    scoring = sum(1 for t in pool if _score_bearing(t, comp))
    transition_total = sum(len(t.transitions) for t in pool)
    scoring_transitions = sum(
        1 for t in pool for tt in t.transitions if tt in comp.scoring_transitions
    )

    # --- composite ---------------------------------------------------------
    components = {
        "legality": (legal / adjudicated) if adjudicated else 0.0,
        "actionable": (actionable / n) if n else 0.0,
        "chainable": (chainable / n) if n else 0.0,
        "documentation": mean_depth,
        "scoring": (scoring / n) if n else 0.0,
    }
    # Legality only applies where the competition actually has a rule set.
    applicable = [k for k in components if not (k == "legality" and not comp.pool_rule_sets)]
    weight_total = sum(EFFICIENCY_WEIGHTS[k] for k in applicable)
    efficiency_index = round(
        100 * sum(EFFICIENCY_WEIGHTS[k] * components[k] for k in applicable) / weight_total,
        1,
    ) if weight_total else 0.0

    return {
        "code": comp.code,
        "label": comp.label,
        "short": comp.short,
        "family": comp.family,
        "org": comp.org,
        "coverage": comp.coverage,
        "note": comp.note,
        "pool": n,
        "pool_share_of_db": _pct(n, len(techniques)),
        "adjudicated": adjudicated,
        "adjudicated_share": _pct(adjudicated, n),
        "unadjudicated": n - adjudicated,
        "legal": legal,
        "restricted": restricted,
        "illegal": illegal,
        "legal_share_of_adjudicated": _pct(legal, adjudicated),
        "actionable": actionable,
        "actionable_rate": _pct(actionable, n),
        "chainable": chainable,
        "chainable_rate": _pct(chainable, n),
        "documented": sum(1 for t in pool if t.depth >= 0.999),
        "documented_rate": _pct(sum(1 for t in pool if t.depth >= 0.999), n),
        "mean_depth": mean_depth,
        "with_video": with_video,
        "video_rate": _pct(with_video, n),
        "with_primary_video": with_primary,
        "primary_video_rate": _pct(with_primary, n),
        "with_verified_video": with_verified,
        "verified_video_rate": _pct(with_verified, n),
        "scoring_techniques": scoring,
        "scoring_rate": _pct(scoring, n),
        "transitions": transition_total,
        "scoring_transitions": scoring_transitions,
        "scoring_transition_rate": _pct(scoring_transitions, transition_total),
        "efficiency_index": efficiency_index,
        "confidence": _confidence(comp, _pct(adjudicated, n)),
        "efficiency_components": {k: round(components[k], 4) for k in applicable},
    }


def _competition_reach(
    techniques: dict[str, TechniqueRow],
    legality: dict[tuple[str, str], str],
) -> dict[str, list[str]]:
    """technique_id -> competitions where the technique is reachable / usable."""
    reachable: dict[str, list[str]] = {}
    usable: dict[str, list[str]] = {}
    scoreable: dict[str, list[str]] = {}

    for comp_ in COMPETITIONS:
        for tech in _pool_for(comp_, techniques):
            reachable.setdefault(tech.id, []).append(comp_.code)
            if _score_bearing(tech, comp_):
                scoreable.setdefault(tech.id, []).append(comp_.code)
            verdicts = [
                legality[(tech.id, rs)]
                for rs in comp_.pool_rule_sets
                if (tech.id, rs) in legality
            ]
            if _classify(verdicts) == "LEGAL":
                usable.setdefault(tech.id, []).append(comp_.code)

    return {"reachable": reachable, "usable": usable, "scoreable": scoreable}


def _technique_fit(
    techniques: dict[str, TechniqueRow],
    legality: dict[tuple[str, str], str],
) -> list[dict[str, Any]]:
    """Per-technique competition fit — the technique-level view of the KPI."""
    reach = _competition_reach(techniques, legality)
    rows: list[dict[str, Any]] = []
    for tid, tech in techniques.items():
        reachable = reach["reachable"].get(tid, [])
        usable = reach["usable"].get(tid, [])
        rows.append(
            {
                "slug": tech.slug,
                "name": tech.name,
                "difficulty": tech.difficulty,
                "risk": tech.risk_level,
                "styles": sorted(tech.styles),
                "mechanics": sorted(tech.mechanics),
                "reachable": reachable,
                "usable": usable,
                "scoreable": reach["scoreable"].get(tid, []),
                "reach_count": len(reachable),
                "usable_count": len(usable),
                "depth": tech.depth,
                "transitions": len(tech.transitions),
                "links": tech.links_out + tech.links_in,
            }
        )
    rows.sort(key=lambda r: (-r["usable_count"], -r["reach_count"], r["name"]))
    return rows


def _cross_context(
    techniques: dict[str, TechniqueRow],
    legality: dict[tuple[str, str], str],
) -> dict[str, Any]:
    """How many competitions each technique reaches and is legally usable in."""
    reach = _competition_reach(techniques, legality)
    reachable_hist: dict[int, int] = {}
    usable_hist: dict[int, int] = {}
    for tid in techniques:
        r = len(reach["reachable"].get(tid, []))
        u = len(reach["usable"].get(tid, []))
        reachable_hist[r] = reachable_hist.get(r, 0) + 1
        usable_hist[u] = usable_hist.get(u, 0) + 1

    n = len(techniques)
    single = sum(1 for tid in techniques if len(reach["usable"].get(tid, [])) <= 1)
    multi = n - single
    return {
        "techniques": n,
        "reachable_histogram": {str(k): v for k, v in sorted(reachable_hist.items())},
        "usable_histogram": {str(k): v for k, v in sorted(usable_hist.items())},
        "single_context": single,
        "multi_context": multi,
        "multi_context_share": _pct(multi, n),
    }


def _adjudication_queue(
    techniques: dict[str, TechniqueRow],
    legality: dict[tuple[str, str], str],
) -> list[dict[str, Any]]:
    """Highest-value techniques still missing a legality ruling.

    Ranked by how much is actually at stake: a technique whose mechanics are
    score-bearing under the missing ruleset outranks one that is merely
    positional.
    """
    queue: list[dict[str, Any]] = []
    for comp in COMPETITIONS:
        if not comp.pool_rule_sets:
            continue
        for tech in _pool_for(comp, techniques):
            if any((tech.id, rs) in legality for rs in comp.pool_rule_sets):
                continue
            if not (tech.transitions or tech.mechanics):
                continue
            stakes = "scoring" if _score_bearing(tech, comp) else "positional"
            queue.append(
                {
                    "technique": tech.name,
                    "slug": tech.slug,
                    "competition": comp.short,
                    "competition_code": comp.code,
                    "family": comp.family,
                    "coverage": comp.coverage,
                    "mechanics": sorted(tech.mechanics),
                    "stakes": stakes,
                    "depth": tech.depth,
                }
            )
    order = {"scoring": 0, "positional": 1}
    queue.sort(key=lambda r: (order[r["stakes"]], r["family"], r["competition_code"], r["technique"]))
    return queue


def _library_health(
    techniques: dict[str, TechniqueRow],
    conn: sqlite3.Connection,
) -> dict[str, Any]:
    """Whole-library KPIs that are not competition-specific."""
    all_tech = list(techniques.values())
    n = len(all_tech)
    by_difficulty: dict[str, int] = {}
    by_risk: dict[str, int] = {}
    by_style: dict[str, int] = {}
    for tech in all_tech:
        by_difficulty[tech.difficulty] = by_difficulty.get(tech.difficulty, 0) + 1
        by_risk[tech.risk_level] = by_risk.get(tech.risk_level, 0) + 1
        for s in tech.styles:
            by_style[s] = by_style.get(s, 0) + 1

    depth = sorted(len(t.transitions) for t in all_tech)
    median_transitions = (
        (depth[n // 2 - 1] + depth[n // 2]) / 2 if n % 2 == 0 else depth[n // 2]
    ) if n else 0

    return {
        "techniques": n,
        "positions": conn.execute(
            "SELECT COUNT(*) FROM positions WHERE deleted_at IS NULL"
        ).fetchone()[0],
        "with_transitions": sum(1 for t in all_tech if t.transitions),
        "with_links": sum(1 for t in all_tech if t.links_out or t.links_in),
        "with_steps": sum(1 for t in all_tech if t.steps),
        "with_video": sum(1 for t in all_tech if t.videos),
        "with_primary_video": sum(1 for t in all_tech if t.primary_videos),
        "with_verified_video": sum(1 for t in all_tech if t.verified_videos),
        "median_transitions": median_transitions,
        "mean_depth": round(sum(t.depth for t in all_tech) / n, 4) if n else 0.0,
        "by_difficulty": dict(sorted(by_difficulty.items())),
        "by_risk": dict(sorted(by_risk.items())),
        "by_style": dict(sorted(by_style.items(), key=lambda kv: -kv[1])),
    }


def _data_as_of(conn: sqlite3.Connection) -> str | None:
    """Deterministic "data as of" stamp.

    Taken from the canonical tables rather than the wall clock so the value is
    stable for a given database state — it survives SSR caching and client
    hydration without the payload changing underneath the render.
    """
    row = conn.execute(
        "SELECT MAX(updated_at) FROM techniques "
        "WHERE status='CANONICAL' AND deleted_at IS NULL"
    ).fetchone()
    if row and row[0]:
        return row[0]
    row = conn.execute("SELECT MAX(retrieved_at) FROM sources").fetchone()
    return row[0] if row else None


def compute_dashboard(conn: sqlite3.Connection) -> dict[str, Any]:
    """Build the full KPI payload. Pure function of the database contents."""
    techniques = _load_snapshot(conn)
    legality = _legality_map(conn)

    competitions = [_competition_kpi(c, techniques, legality) for c in COMPETITIONS]
    fit = _technique_fit(techniques, legality)

    return {
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "data_as_of": _data_as_of(conn),
        "library": _library_health(techniques, conn),
        "competitions": competitions,
        "cross_context": _cross_context(techniques, legality),
        "technique_fit": fit,
        "adjudication_queue": _adjudication_queue(techniques, legality)[:80],
        "methodology": {
            "weights": EFFICIENCY_WEIGHTS,
            "components": [
                "legality",
                "actionable",
                "chainable",
                "documentation",
                "scoring",
            ],
            "documentation_targets": {
                "description_chars": DOC_DESCRIPTION_TARGET,
                "steps": DOC_STEPS_TARGET,
            },
            "note": (
                "efficiency_index is a derived composite: 100 x sum(weight x "
                "component) / sum(weight over applicable components), where "
                "each component is a 0..1 ratio of the competition's technique "
                "pool. Legality is measured over the adjudicated subset only; "
                "the unadjudicated remainder is reported separately and is "
                "never counted as legal. Where a competition has no rule set "
                "in the database the legality component is dropped and the "
                "remaining weights renormalised."
            ),
        },
    }
