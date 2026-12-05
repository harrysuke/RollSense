# ADR-0007: Nuxt 3 SSR with URL-encoded graph state

- **Status:** Accepted
- **Date:** 2026-12-04
- **Deciders:** Software Architect

## Context

Technique pages need SEO (they are the discovery surface for a public encyclopedia), while the graph explorer needs a highly interactive client. These are different rendering needs inside one product. Flows also need to be shareable between practitioners and linkable from technique pages.

## Decision

- Use **Nuxt 3 with SSR** for all public pages; pre-render the locked core syllabus at build time and use `swr` for the rest.
- Hydrate the **Vue Flow explorer only on the client**, inside a dedicated `/explore` route.
- Encode `from`, `to`, `depth`, `types` and facet filters in the **query string**; the URL is the single source of graph state.
- Fetch through FastAPI with a server-side base URL for SSR and same-origin `/v1/*` proxy for client navigation.
- Use Tailwind + shadcn-vue with a light theme; layout computation moves to a Web Worker for > 80 nodes.

## Consequences

### Positive

- Technique pages are indexable with proper metadata and JSON-LD.
- Any graph view can be bookmarked, shared and reproduced in tests.
- Large graph layout does not block interaction.

### Negative / risks

- Two rendering modes increase frontend complexity; clear component boundaries are required (see [../architecture/c4-component-explorer.md](../architecture/c4-component-explorer.md)).
- SSR adds a network hop to FastAPI; SWR caching and pre-render mitigate this.
- Query strings can grow with many facets; only serialise non-default values.

## Alternatives considered

| Option | Why not |
| --- | --- |
| Pure SPA (Vite) | Poor SEO for the primary content pages |
| Client-side graph only, state in component memory | Flows cannot be shared or linked |
| Server-rendered SVG graph | No interactivity, no zoom/pan, poor exploration UX |
