# RollSense brand kit

Brand identity for **RollSense** — an interactive submission-grappling knowledge graph.
Kit version 1.0 · 5 December 2026.

---

## The mark

The RollSense mark is an **RS ligature**. The two letters are drawn from one
typeface master at one size, on a shared baseline, and the **S is drawn over the
R with a knocked-out channel** along its outline — so the two letters read as
interlaced rather than merely adjacent.

That single gesture carries the product idea: a knowledge graph is two nodes
bound by an edge, and the weave is that edge.

| | |
|---|---|
| **Monogram** | Outfit ExtraBold. Its geometric `R` and `S` interlock cleanly; Manrope's wider `S` broke the ligature during testing. |
| **Wordmark** | Manrope ExtraBold, matching the app's existing `font-display` stack (`tailwind.config.ts` → `fontFamily.display`), so the logo and the running header are the same typeface. |
| **Tile** | A 23.5 %-radius squircle in the app's brand gradient (`#4f46e5` → `#6366f1`), on the existing brand tokens. |

All artwork ships as **outlines**. There is no font dependency at runtime, so the
mark renders identically everywhere and cannot shift.

---

## Files

### Vector (source of truth)

| File | Purpose |
|---|---|
| `logo.svg` | Horizontal lockup — RS monogram + RollSense wordmark |
| `logo-light.svg` | Horizontal lockup, reversed for dark backgrounds |
| `logo-mark.svg` | RS monogram alone, for light backgrounds |
| `logo-mark-light.svg` | RS monogram alone, reversed for dark backgrounds |
| `logo-stacked.svg` | Stacked lockup — mark above wordmark |
| `favicon.svg` | App tile: monogram on the indigo squircle |
| `icon-flat.svg` | Same tile with a flat fill, for platforms that flatten gradients |

### Raster

| File | Purpose |
|---|---|
| `favicon.ico` | Multi-size ICO — 16 / 32 / 48 |
| `favicon.svg` | Scalable favicon (the browser's first choice) |
| `apple-touch-icon.png` | 180 × 180, iOS home screen |
| `icon-16 … icon-512.png` | Square PNG set (16/32/48/64/96/128/180/192/256/512) |
| `icon-maskable-512.png` | Android maskable icon, mark inside the 80 % safe circle |
| `brand-guidelines.png` | One-page visual reference |

### Source

| Path | Purpose |
|---|---|
| `src/brandlib.py` | Glyph extraction and geometry helpers (fontTools) |
| `src/mark.py` | Monogram, wordmark, lockup and tile builders |
| `src/build.py` | Emits the vector set → `out/` |
| `src/build_icons.py` | Emits the raster set → `out/` |
| `src/guidelines.py` | Renders `brand-guidelines.png` |
| `src/variants*.py` | Design exploration contact sheets (kept for reference) |
| `src/raster.js` | SVG → PNG via resvg (no native cairo dependency) |
| `src/shoot.js` | Playwright screenshot helper for verifying the live app |

Rebuild everything:

```bash
cd brand/src
python build.py        # vector assets
python build_icons.py  # raster icons
python guidelines.py   # guidelines sheet
```

---

## Colour

| Token | Hex | Use |
|---|---|---|
| Brand 600 | `#4f46e5` | Tile, favicon, monogram |
| Brand 500 | `#6366f1` | Gradient stop, hover states |
| Brand 900 | `#312e81` | Wordmark |
| Emerald 500 | `#10b981` | Live / active accent |
| Ink 900 | `#0f172a` | Text on light surfaces |

These are the app's existing Tailwind tokens — the identity adds no new colour.

---

## Usage rules

- **Clear space:** keep at least 1/8 of the icon width free on every side.
- **Minimum size:** 16 px digital, 8 mm print.
- **Do not** recolour, rotate, outline, add effects to, or rearrange the mark.
- On dark backgrounds use the `-light` variants, not an inverted `logo.svg`.

---

## Installed in the app

The kit is wired into the Nuxt app at `apps/web/`:

- `public/favicon.svg`, `public/favicon.ico`, `public/apple-touch-icon.png`
- `public/icon-192.png`, `public/icon-512.png`
- `public/site.webmanifest` — PWA manifest
- `public/brand/` — the vector lockups for use in marketing surfaces
- `nuxt.config.ts` — favicon, apple-touch-icon and manifest `<link>` tags
- `components/AppHeader.vue` and `components/AppFooter.vue` — the brand lockups
  now use the RS monogram instead of a generic branch glyph

The `GitBranch` lucide icon is still used where it carries meaning (typed
transitions, "open in graph explorer"); only the two brand lockups changed.
