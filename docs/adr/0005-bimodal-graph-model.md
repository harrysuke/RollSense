# ADR-0005: Bimodal graph — positions as nodes, techniques as typed edges

- **Status:** Accepted
- **Date:** 2026-12-04
- **Deciders:** Software Architect

## Context

Users think of "Armbar" both as a move and as a state you arrive at. A naive graph with one node per technique loses the shared starting/ending positions (many moves begin in closed guard); a graph with one node per move and arbitrary edges cannot answer "show all sweeps from half guard to mount" reliably. Judo/Sambo overlap adds a third dimension: the same physical move has different names and legs.

## Decision

- Store **positions** as nodes and **techniques** as canonical entities.
- Store each use of a technique as a **typed `transitions` row**: `(technique_id, from_position_id, to_position_id, type)`.
- Represent chains separately in **`technique_links`** with explicit relations (`LEADS_TO`, `FOLLOW_UP`, `COUNTERED_BY`, `VARIATION_OF`, `REQUIRES`).
- Resolve identities through **style- and language-scoped alias tables** rather than duplicating technique rows per style.
- Compute paths with a bounded recursive CTE and a cycle guard; never materialise infinite chains.

## Consequences

### Positive

- One technique can serve multiple transitions and styles without duplication.
- Graph queries are simple SQL and map directly to Vue Flow nodes/edges.
- Multilingual synonyms resolve to a single canonical entity.

### Negative / risks

- A submission edge needs a terminal "submission state" position (e.g. `armbar-finish`), which adds nodes some users may not expect. Mitigation: collapse terminal states visually in the default explorer view.
- Two levels of relation (transitions and technique links) require clear UI explanation.
- Alias ambiguity remains a data-quality problem; human review is required.

## Alternatives considered

| Option | Why not |
| --- | --- |
| One node per technique, edges = "next move" | Cannot answer position-based queries; loses shared states |
| Flat list with tags | No path finding, no visual flows, poor graph UX |
| Neo4j graph database | Adds a third data store for a graph that fits comfortably in SQL recursive CTEs |
