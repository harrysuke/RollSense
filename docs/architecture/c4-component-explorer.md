# C4 Level 3 — Components: graph explorer and search UI

```mermaid
C4Component
    title Component diagram for the RollSense web explorer

    Container(api, "FastAPI", "Python", "Graph, search and technique endpoints")
    Person(user, "Grappler")

    Container_Boundary(web, "Nuxt 3 application") {
        Component(ssr, "SSR Page Renderer", "Nuxt 3", "SEO metadata, JSON-LD, pre-rendered core pages")
        Component(router, "Graph URL State", "vue-router", "from / to / depth / types / facets in query string")
        Component(searchui, "Search Box", "Vue 3 + shadcn-vue", "Debounced typeahead, facet chips, keyboard nav")
        Component(graphapi, "Graph Client", "TypeScript", "Fetches and normalises /v1/graph payloads")
        Component(layout, "Layout Worker", "Web Worker + dagre/ELK", "Non-blocking node placement")
        Component(flow, "Vue Flow Canvas", "@xyflow/vue", "Pan, zoom, clickable typed edges")
        Component(drawer, "Technique Drawer", "Vue 3", "Steps, aliases, legality, chains")
        Component(facade, "Video Facade", "Vue 3", "Thumbnail + play button; iframe created on click")
        Component(cache, "SWR Cache", "Nuxt useAsyncData", "Stale-while-revalidate for public reads")
    }

    Rel(user, ssr, "requests /techniques/:slug")
    Rel(user, searchui, "types query")
    Rel(user, flow, "pans / clicks edge")
    Rel(router, graphapi, "URL → query")
    Rel(searchui, api, "GET /v1/search")
    Rel(graphapi, api, "GET /v1/graph, /v1/paths")
    Rel(graphapi, cache, "read/write")
    Rel(graphapi, layout, "nodes + edges")
    Rel(layout, flow, "positioned graph")
    Rel(flow, router, "update URL on filter")
    Rel(flow, drawer, "edge click → technique")
    Rel(drawer, api, "GET /v1/techniques/:slug")
    Rel(drawer, facade, "video ids + start_seconds")
    Rel(ssr, api, "server-side fetch")
```

## Component responsibilities

| Component | Owns | Never does |
| --- | --- | --- |
| SSR Page Renderer | Metadata, canonical URLs, JSON-LD, initial HTML | Render the full graph on the server |
| Graph URL State | Serialising filters and selection | Store transient hover state in the URL |
| Search Box | Input UX and facet chips | Implement typo tolerance locally |
| Graph Client | Fetching, normalising, truncating graph data | Compute layout on the main thread |
| Layout Worker | Deterministic node positions for a given graph | Mutate domain data |
| Vue Flow Canvas | Interaction and viewport culling | Fetch arbitrary URLs from edge payloads |
| Technique Drawer | Detail presentation and chain navigation | Embed a player before user interaction |
| Video Facade | Consent-aware lazy iframe creation | Store or cache video bytes |
| SWR Cache | Client/server cache coherence | Hide stale data without a freshness indicator |

## Rendering thresholds

| Graph size | Behaviour |
| --- | --- |
| ≤ 80 nodes | Full layout, all edge labels visible |
| 81–200 nodes | Edge labels on hover/selection only; viewport culling on |
| > 200 nodes or depth > 3 | API returns `truncated: true`; UI asks the user to narrow by position, style or mechanic |
