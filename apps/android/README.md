# RollSense Android

Kotlin + Jetpack Compose client for the RollSense API. This directory is a
**reference scaffold** for the design in
[`docs/mobile/android-solution.md`](../../docs/mobile/android-solution.md), not a
finished app.

## Status

| Piece | State |
| --- | --- |
| Gradle configuration, version catalog, CI-shaped build types | done |
| Brand theme (light + dark, belt palette, no dynamic colour) | done |
| Network layer, DTOs, tolerant enum parsing, error envelope | done |
| Room schema, DAO, FTS index, repository | done |
| Search screen (network + offline fallback) | done |
| Technique detail (videos, steps, transitions, aliases, legality) | done |
| Graph ring layout + canvas + list view | done |
| Explore / Search navigation | done |
| Snapshot bootstrap, full sync, WorkManager outbox | **not yet** |
| Belts, Positions, Contribute, Profile, Review | **not yet** |
| Auth (cookie jar or bearer token) | **not yet** |
| Coil thumbnails, Baseline Profile, screenshot tests | **not yet** |

**Not compiled here.** This scaffold was authored without a Gradle wrapper
distribution or a matching SDK platform on the machine. Open it in Android
Studio and let the first Gradle sync resolve `compileSdk 36`; treat that sync as
the compile check. Expect to bump versions in `gradle/libs.versions.toml` to
whatever the installed Studio recommends.

## Running

```sh
# 1. API (from apps/api)
.venv/Scripts/python.exe -m uvicorn main:app --host 127.0.0.1 --port 8000

# 2. App — open apps/android in Android Studio, run on an emulator.
#    Debug points at http://10.0.2.2:8000 (host loopback).
```

Override the origin without touching git by adding to `local.properties`:

```properties
rollsense.api.debug=http://10.0.2.2:8000/
rollsense.api.release=https://api.rollsense.app/
```

## What the scaffold demonstrates

- **Offline-first read path.** Screens observe Room; the network only writes into
  it. `CatalogueRepository` is the only class that knows both sides.
- **Tolerant decoding.** Enum-ish fields are `String` on the wire and parsed to
  domain enums with an `UNKNOWN` fallback, so a new server value cannot crash an
  older build.
- **Deterministic graph layout.** `RingLayout` is pure Kotlin and covered by
  `RingLayoutTest`; the same payload always produces the same pixels.
- **One error taxonomy.** `ApiError` maps transport failures, the server's
  `{error:{...}}` envelope, and the unlabelled 429 into one type with a
  `retryable` flag.
- **Brand fidelity.** Colours come from `apps/web/assets/css/main.css`; the dark
  theme remaps tokens instead of inverting them, and solid CTAs stay indigo-600.

## Deliberate omissions

- Single `:app` module. Split into `:core:*` / `:feature:*` when the feature set
  justifies it (design §3.2); the package layout already matches the target
  modules.
- No Hilt `@Binds` module: the repository uses constructor injection, so the
  graph is smaller.
- Video thumbnails render as a placeholder facade. Add Coil
  (`io.coil-kt.coil3:coil-compose`) and use `video.thumbnailUrl`.
- Fonts use the platform sans. Bundle Manrope and Inter in `res/font/`.
- `fallbackToDestructiveMigration()` is acceptable for a cache, not for release:
  write real migrations before shipping.

## Before the first Play upload

1. Replace `res/mipmap-anydpi-v26/ic_launcher*.xml` with the RS ligature from
   `brand/out/` (the placeholder is two nodes and an edge).
2. Add `assetlinks.json` at `https://rollsense.app/.well-known/` so App Links
   verify.
3. Move auth off the demo cookie (design §9.2).
4. Generate a Baseline Profile and upload `mapping.txt` per release.
