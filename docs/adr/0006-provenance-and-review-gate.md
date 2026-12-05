# ADR-0006: Provenance and a mandatory review gate for scraped/LLM data

- **Status:** Accepted
- **Date:** 2026-12-04
- **Deciders:** Software Architect

## Context

The data comes from public wikis, GitHub datasets, a copyrighted rulebook, community mind-maps, YouTube metadata and LLM extraction. Each source has different reliability and licensing constraints. Publishing any of it directly would risk wrong aliases, duplicated techniques, copyright infringement and untraceable errors.

## Decision

- Every external fact is first stored as an immutable **`raw_items`** row keyed by `content_hash` and a **`source_claims`** row with `extracted_by`, `confidence` and `status = NEEDS_REVIEW`.
- Only a moderator can promote a claim to canonical tables; the sole exception is a verified YouTube ID with confidence ≥ 0.99 and no conflicting claim.
- LLM summaries are **rewritten in our own words**, capped in length, and prompted with a controlled vocabulary; raw source prose is not copied.
- Promotion is a single transaction: canonical row + `search_outbox` + claim status + `audit_log`.
- Rejected claims are retained as evidence and deduplicated by `claim_hash`.

## Consequences

### Positive

- Every canonical field can be traced to a source and a reviewer.
- Copyright exposure is reduced; attribution is preserved.
- Bad LLM output cannot silently corrupt the encyclopedia.

### Negative / risks

- Human review is a throughput bottleneck at scale. Mitigation: confidence-sorted queue, auto-approve allowlist, batch approval for homogeneous claims.
- More tables and more code than a simple ETL.
- Confidence scores are heuristic; they must not be presented as objective truth in the UI.

## Alternatives considered

| Option | Why not |
| --- | --- |
| Auto-publish everything with a confidence threshold | Wrong merges across styles are costly and hard to undo |
| Store only final rows with a source URL | Loses rejected evidence and extraction provenance |
| Manual data entry only | Cannot reach 150–200 techniques plus aliases in a reasonable time |
