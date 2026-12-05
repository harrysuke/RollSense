# ADR-0008: Store video IDs only and load embeds lazily

- **Status:** Accepted
- **Date:** 2026-12-04
- **Deciders:** Software Architect

## Context

Every technique should have a visual reference, but technique pages are read-heavy and often viewed on mobile. Embedding YouTube iframes eagerly would add third-party requests, cookies and layout cost to every page, and storing media bytes would create legal and storage problems.

## Decision

- Store only `external_id`, `start_seconds`, title, channel, duration, language and thumbnail URL in `video_references`.
- Render a lightweight **facade** (thumbnail + play button) in the technique side drawer.
- Create the iframe only after an explicit click, using `youtube-nocookie.com` with the `start` parameter.
- Do not download, cache or proxy video bytes.
- Prefer one primary video per technique; show up to three.

## Consequences

### Positive

- Fast pages, no third-party cookies before interaction, predictable cost.
- Database stays small; backups are trivial.
- Clear compliance story with YouTube ToS.

### Negative / risks

- One extra click before playback; acceptable for an encyclopedia.
- Videos can disappear from YouTube; `verified_at` supports periodic link checks and replacement suggestions.
- Thumbnail URLs are third-party assets; fail gracefully with a local placeholder.

## Alternatives considered

| Option | Why not |
| --- | --- |
| Eager iframes on every page | Slow, privacy-invasive, high third-party request count |
| Download/host videos | Copyright and storage exposure; no benefit for an encyclopedia |
| Link out only | Loses inline context and timestamped reference |
