# C4 Level 1 — System Context

```mermaid
C4Context
    title System context for RollSense

    Person(reader, "Grappler / student", "Reads technique pages, explores transition flows, searches by alias")
    Person(moderator, "Curator / moderator", "Reviews scraped claims, approves transitions and video links")
    Person(contributor, "Community contributor", "Submits missing transitions, aliases and videos")

    System(rollsense, "RollSense", "Interactive submission-grappling encyclopedia with a typed transition graph")

    System_Ext(wiki, "Public BJJ glossaries & wikis", "BJJ Heroes, Wikipedia lists, GitHub JSON/CSV datasets")
    System_Ext(rulebook, "IBJJF rulebook PDF", "Canonical legality / belt-level checklist (not redistributed)")
    System_Ext(youtube, "YouTube Data API v3", "Video IDs, titles, channels — no media bytes stored")
    System_Ext(llm, "LLM API", "Structured normalisation of scraped text")
    System_Ext(community, "Community flowcharts", "Reddit r/bjj outlines, Coggle / Miro transition trees")

    Rel(reader, rollsense, "Browses, searches, shares graph links")
    Rel(contributor, rollsense, "Suggests transitions / videos")
    Rel(moderator, rollsense, "Reviews and publishes claims")

    Rel(rollsense, wiki, "Rate-limited, robots.txt-checked harvest")
    Rel(rollsense, rulebook, "Manual/assisted canonical checklist extraction")
    Rel(rollsense, community, "Human-curated outline import")
    Rel(rollsense, youtube, "Quota-aware video lookup")
    Rel(rollsense, llm, "Strict-schema extraction requests")
```

## External-system trust levels

| System | Trust | What we take | What we never take |
| --- | --- | --- | --- |
| Public wikis | Untrusted | Names, short descriptions, source URL, retrieval date | Verbatim long-form text, copyrighted images |
| IBJJF rulebook | Canonical reference, copyrighted | Technique names, belt/legality facts | PDF redistribution, bulk text copies |
| Community flowcharts | Untrusted | Transition outlines, proposed aliases | Unattributed diagrams |
| YouTube API | Semi-trusted | Public video ID, title, channel, duration | Video bytes, private data, comments |
| LLM | Untrusted | Candidate structured objects with confidence | Final canonical status without review |

## Trust boundary

Everything crossing from the external systems into RollSense lands in `raw_items` and `source_claims` with `status = needs_review`. Only a moderator (or an explicitly allowlisted auto-approve rule for verified video IDs) can promote it to canonical tables. This boundary is the single most important architectural constraint in the system.
