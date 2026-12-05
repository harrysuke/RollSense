# RollSense — C4 architecture views

| Level | View | Document |
| --- | --- | --- |
| L1 | System context — actors, external systems, trust boundaries | [c4-context.md](c4-context.md) |
| L2 | Containers — apps, services, data stores | [c4-container.md](c4-container.md) |
| L3 | Components — ingestion and enrichment pipeline | [c4-component-pipeline.md](c4-component-pipeline.md) |
| L3 | Components — graph explorer and search UI | [c4-component-explorer.md](c4-component-explorer.md) |

The authoritative narrative is [../sad.md](../sad.md). Keep these views in sync with it when changing boundaries or responsibilities.

## Ownership rule

Every component has exactly one owner:

- **FastAPI** owns canonical writes, authorisation and moderation.
- **Python pipeline** owns source acquisition and proposal generation; it never publishes directly to canonical tables without the review gate.
- **Nuxt** owns presentation and URL state; it never writes to SQLite.
- **Typesense sync** owns the derived search projection; it never writes to SQLite except outbox acknowledgements.
