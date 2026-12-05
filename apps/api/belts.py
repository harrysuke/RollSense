"""Shared BJJ belt categorization helpers.

A technique can carry several rule-set-specific minimum belts. For browsing we
use the strictest (highest ordered) minimum belt across IBJJF Gi and IBJJF
No-Gi. When a technique has no IBJJF rule set, the strictest available rule
set is used instead. This keeps the catalogue aligned with the most
conservative rank a practitioner is likely to encounter.
"""

from __future__ import annotations

from typing import Any

IBJJF_RULE_SETS = frozenset({"IBJJF_GI", "IBJJF_NOGI"})


def derive_belt_categories(conn: Any) -> dict[str, str]:
    """Return {technique_id: belt_code} for every technique with a minimum belt."""
    rows = conn.execute(
        "SELECT trs.technique_id, rs.code AS rule_set, b.code AS belt, b.order_index "
        "FROM technique_rule_sets trs "
        "JOIN rule_sets rs ON rs.id = trs.rule_set_id "
        "JOIN belts b ON b.id = trs.min_belt_id "
        "WHERE b.code IS NOT NULL"
    ).fetchall()

    by_technique: dict[str, list[Any]] = {}
    for row in rows:
        by_technique.setdefault(row["technique_id"], []).append(row)

    categories: dict[str, str] = {}
    for technique_id, candidates in by_technique.items():
        ibjjf = [row for row in candidates if row["rule_set"] in IBJJF_RULE_SETS]
        pool = ibjjf or candidates
        categories[technique_id] = max(pool, key=lambda row: row["order_index"])["belt"]
    return categories


def derive_belt_category(conn: Any, technique_id: str) -> str | None:
    """Return the belt category for a single technique, if one exists."""
    return derive_belt_categories(conn).get(technique_id)


def belt_definitions(conn: Any) -> list[dict[str, Any]]:
    """Return visible belt definitions in promotion order."""
    return [
        {"code": row["code"], "order": row["order_index"]}
        for row in conn.execute("SELECT code, order_index FROM belts ORDER BY order_index")
    ]


BELT_METHOD = (
    "Strictest minimum belt across IBJJF Gi and IBJJF No-Gi; "
    "other rule sets are used only when no IBJJF rule set exists."
)
