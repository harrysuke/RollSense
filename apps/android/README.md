# RollSense Android

Kotlin + Jetpack Compose client for the RollSense API. It implements the
seven-screen UI design in [`docs/design/mobile-ui.html`](../../docs/design/mobile-ui.html)
on top of the architecture in
[`docs/mobile/android-solution.md`](../../docs/mobile/android-solution.md).

## Status

| Piece | State |
| --- | --- |
| Gradle configuration, version catalog, CI-shaped build types | done |
| Brand theme (Auto / Light / Dark, extended tokens, no dynamic colour) | done |
| Network layer, DTOs, tolerant enum parsing, error envelope | done |
| Room schema, DAO, FTS index, repository | done |
| Five-tab shell (Home, Techniques, Explore, Belts, Profile) | done |
| Search screen (alias-aware, network + offline fallback) | done |
| Technique detail (video facade, steps, legality, CTA) | done |
| Graph ring layout + Map / List / Routes | done |
| Home resume card, offline coverage, theme toggle | done |
| Catalogue sync (paged, on launch, 24 h staleness window) | done — 234 techniques + 39 positions, 60 full records per run |
| Snapshot bootstrap (bundled first-run payload), WorkManager outbox | **not yet** |
| Contribute, Review, per-user progress | **in progress** — progress engine, streaks and the Profile UI are in and tested; contribute and review are not |
| Auth (cookie jar or bearer token) | **done** — Google Sign-In via Credential Manager + backend bearer session |
| Gravatar avatar on the Profile screen | **done** — Coil 3.1.0, initials tile as the offline fallback |
| Signed-in greeting on Home | **done** — "Morning, Khairy."; the given name only, bare "Morning." for a guest |
| Video thumbnails, Baseline Profile, screenshot tests | **not yet** — Coil is in, the thumbnail wiring is not |

## Build status

Verified on this machine, not just authored:

| | |
| --- | --- |
| Toolchain | Android Studio 2026.2.3 (JBR 25.0.4), Gradle 9.5.1, AGP 8.13.2, Kotlin 2.1.0 |
| `./gradlew :app:assembleDebug` | passes from a clean state — `app-debug.apk`, 21.8 MB |
| `./gradlew :app:testDebugUnitTest` | passes — 47 tests (`ProgressEngineTest` 27, `GravatarTest` 7, `RingLayoutTest` 7, `HomeUiStateTest` 6) |
| Install + launch | verified on the `Medium_Phone_API_37.0` emulator (API 37, x86_64) |
| Android Studio Run | works after a re-sync; see notes 3 and 4 below for the two ways it breaks |
| Screens exercised | all seven (Home, Search, Techniques, Explore, Technique, Belts, Profile) with live API data |
| Credential Manager login | **verified end to end** — Google issues an ID token, the API verifies it and creates the user row, the app holds a bearer session and shows the signed-in profile |

Five things to know before you open it:

1. **Do not let Studio bump Gradle to 9.6+.** Gradle 9.6 removed
   `org.gradle.api.problems.internal.InternalProblems`, which AGP 8.x still
   calls, so configuration fails with *"Plugin 'com.android.internal.application'
   relies on ... a Gradle internal API that was removed in Gradle 9.6.0"*.
   The wrapper is pinned to `9.5.1` and carries a comment saying so. Move to
   Gradle 9.6 only together with AGP 9.x. Studio's upgrade assistant has
   re-applied the 9.6 / AGP 9 bump on this machine once already; if a build
   suddenly reports a duplicate `kotlin` extension, check
   `gradle/libs.versions.toml` and the wrapper URL again before debugging code.
2. **A blank screen right after an in-place reinstall is the emulator, not the
   app.** Reinstalling while the process is alive can leave a dead surface;
   `adb shell am force-stop <pkg>` before `install -r` avoids it. Confirm with
   `uiautomator dump` — if the text nodes are there, the app composed fine and
   the capture is stale.
3. **Gradle must run on a JDK whose `jlink` can build the android-36 image.**
   `compileDebugKotlin` passes on newer JDKs, but `assembleDebug` fails in
   `JdkImageTransform` if Gradle picks up a JDK 27. `gradle.properties` pins
   `org.gradle.java.home` to Android Studio's JBR; keep it that way. Studio also
   picks its own Gradle JVM, which is a *separate* setting in
   `.idea/gradle.xml` — it is pinned to the registered SDK name `jbr-25`. Do not
   set it to `#GRADLE_LOCAL_JAVA_HOME`: that variable is unset on this machine,
   so Studio silently falls back to JDK 27 and the run fails in a transform.
4. **If Studio reports a compile error about a file that does not exist, the
   incremental state is stale — not the code.** Typical shapes:
   `KotlinCompilerCrash: java.io.FileNotFoundException: ...SplashActivity.kt`
   (a source deleted in an earlier edit), `NoSuchFileException:
   ...build/tmp/kotlin-classes/.../MainActivity.class`, or
   `AAPT2 ... Daemon #0: Daemon startup failed` (the binary is fine — run
   `aapt2.exe version` to confirm). Reset the build state from the project root:

   ```sh
   ./gradlew --stop
   mv app/build /tmp/rs-app-build
   mv build /tmp/rs-build
   mv .gradle /tmp/rs-gradle
   ```

   Then `./gradlew :app:assembleDebug` once — from scratch — before pressing Run
   again. This is also why `org.gradle.configuration-cache=false` is set: with
   the cache on, Studio has replayed a stale graph and resurrected deleted
   sources.
5. **"AAPT2 … Daemon #0: Daemon startup failed" is not a toolchain problem.**
   The real error is on the line above it, under
   `Execution failed for task ':app:processDebugResources'`. AGP spawns
   `aapt2.exe daemon` with a raw `ProcessBuilder`, and the child inherits the
   Gradle daemon's environment — which Android Studio replaces per build with
   the IDE's own. When that environment is the problem, aapt2 dies before it
   prints its "Ready" handshake. Ignore the trailing "Deprecated Gradle
   features were used in this build" notice: Gradle prints it on **every**
   build, successful or not.

   `apps/android/settings.gradle.kts` writes the environment each build
   actually runs with to `build/build-env.txt`, so the IDE's environment can be
   compared against a plain shell instead of guessed at.

## Repository hygiene

Build output and Gradle's project-local caches are **not** in version control:

| Path | Why it must stay untracked |
| --- | --- |
| `apps/android/app/build/`, `apps/android/build/` | Build output. Committed copies get resurrected on every checkout and reappear as "file not found" compile errors. |
| `apps/android/.gradle/` | Gradle's execution history and configuration cache — the source of the stale-graph replays. |
| `apps/android/local.properties` | Machine-specific `sdk.dir`, and later the OAuth client ID. Its own header says it must not be committed. |

`.gitignore` in the repository root enforces this. If a stale-state error
appears after a branch switch or a `git checkout`, check that these paths have
not come back — clearing the caches on disk is pointless if the repository
restores them.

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
# Required for Google Sign-In. Must match the web OAuth client ID configured
# in apps/api via ROLLSENSE_GOOGLE_CLIENT_ID.
rollsense.google.webClientId=<your-web-client-id>.apps.googleusercontent.com
```

## Authentication

The app uses AndroidX Credential Manager with Google Sign-In:

- `LoginScreen` requests a Google ID token with `GetGoogleIdOption`.
- The ID token is sent to `POST /v1/auth/google`.
- On success the API returns a Bearer access token; the app stores it in
  DataStore (`SessionStore`) and the OkHttp interceptor attaches it to every
  request.
- `ProfileScreen` observes the session and shows **Sign in with Google** or the
  signed-in user's name/email with a sign-out option.
- `AuthRepository.signOut()` calls `POST /v1/auth/logout` before clearing local
  state so the server can revoke the token.

If `rollsense.google.webClientId` is missing, tapping **Continue with Google**
shows an inline error naming the file to edit.

### Setting up Google sign-in

Tapping **Continue with Google** without a client ID fails with
*"Google sign-in is not configured…"*. That guard is deliberate — the app will
not send a request it cannot complete.

Two OAuth clients are needed, **in the same Google Cloud project**, and they
are not interchangeable:

| Client | Type | Where its ID goes |
| --- | --- | --- |
| Web client | Web application | `rollsense.google.webClientId` in `local.properties`, and `ROLLSENSE_GOOGLE_CLIENT_ID` in `apps/api/.env` |
| Android client | Android | Nowhere in the app. Register it so Google recognises this build: package `dev.rollsense.app.debug`, SHA-1 `57:8C:00:25:02:36:F3:37:39:54:D9:22:B0:D0:6A:52:C1:45:D0:A4` |

The web client ID is the one the app and the API exchange — it is the
`serverClientId` and the ID token's audience. The Android client is what proves
to Google that *this* app is allowed to ask for an ID token; Google finds it by
the calling package and signing certificate, so its own ID is never typed into
the app (RFC 8252).

**Pasting the Android client's ID into `rollsense.google.webClientId` fails**,
with Google replying *"You must use a Web client as the server client ID"*.
Play Services surfaces that as the generic
*`[28444] Developer console is not set up correctly`*, which is also what an
unregistered app produces — the two are indistinguishable from the raw error.

**The app tells you what to register.** After a failed attempt the sign-in
screen shows a *Google Cloud setup* card: the project number, the server client
ID currently compiled in (labelled *must be a Web client*), and the package
name and SHA-1 read from the running APK — each with a **Copy** button. The
package and SHA-1 are read from `PackageManager` at runtime rather than
written down here, so the card is correct even on a machine with a different
debug keystore.

The SHA-1 above is this machine's debug keystore (`~/.android/debug.keystore`,
password `android`, alias `androiddebugkey`). A different keystore needs a
different SHA-1, and a release build needs the release keystore's. The release
build is a different application id too (`dev.rollsense.app`, no `.debug`
suffix), so it needs its own Android client.

**1. Give the app the web client ID** — `apps/android/local.properties`:

```properties
rollsense.google.webClientId=<web-client-id>.apps.googleusercontent.com
```

**2. Give the API the same value** — `apps/api/.env` (copy `.env.example`):

```properties
ROLLSENSE_GOOGLE_CLIENT_ID=<the same web-client-id>.apps.googleusercontent.com
```

Real environment variables take precedence over `.env`, so an exported
`ROLLSENSE_GOOGLE_CLIENT_ID` wins.

**3. Rebuild the app.** The client ID is compiled into `BuildConfig`, so editing
`local.properties` alone changes nothing until the app is rebuilt.

**4. Sign in on the device.** The emulator needs a Google account added
(Settings → Accounts) and, for a real Google-branded system image, Play
Services. The `Medium_Phone_API_37.0` image has Play Services but starts with
no account.

The first Google sign-in for an unknown email creates a `users` row with the
`READER` role and the display name from the token's `name` claim. Elevated
roles still come from the moderation flow, never from the IdP claims.

#### Reading a sign-in failure

| Symptom | Cause |
| --- | --- |
| *"Google sign-in is not configured…"* | `rollsense.google.webClientId` is blank in `local.properties`, or the app was not rebuilt after it was set. |
| *"You must use a Web client as the server client ID"* | The ID in `rollsense.google.webClientId` is an **Android** client ID. Credential Manager's `serverClientId` must be a **Web** client ID. |
| *"This android application is not registered to use OAuth2.0"* | No Android OAuth client exists for this build's package name and SHA-1, in the same project as the web client. |
| *"Google would not issue an ID token…"* + setup card | Either of the two above — Play Services reports both as `[28444]`. The card names the project, the client ID in use, and the package name and SHA-1 to register. |
| *"The OAuth client was deleted"* (from Google) | The client ID was removed in the console. Create a replacement of the same type. |
| API answers `503 Google sign-in is not configured on this server` | `ROLLSENSE_GOOGLE_CLIENT_ID` is missing from `apps/api/.env`. |
| API answers `401 Invalid Google ID token` | The token was issued for a different audience than the API expects — the web client ID in `.env` and in `local.properties` disagree. |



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
- Video thumbnails render as a placeholder facade. Coil 3.1.0 is already a
  dependency (added for the Gravatar avatar), so wiring `video.thumbnailUrl`
  needs no new library — just an `AsyncImage` where the facade is.
- Gravatar is a remote service, so the avatar is a *best effort*: the initials
  tile renders underneath and shows through while the picture loads or when it
  cannot (offline, 404). Coil 3.1.0 is the newest release whose Kotlin metadata
  this project can read — 3.2.0+ needs Compose foundation 1.8, 3.3.0+ needs
  Kotlin 2.2.
- Manrope and Inter are bundled as variable TTFs in `res/font/`; there is no
  runtime font fetch or font download API call.
- `fallbackToDestructiveMigration()` is acceptable for a cache, not for release:
  write real migrations before shipping.

## Before the first Play upload

1. Replace `res/mipmap-anydpi-v26/ic_launcher*.xml` with the RS ligature from
   `brand/out/` (the placeholder is two nodes and an edge).
2. Add `assetlinks.json` at `https://rollsense.app/.well-known/` so App Links
   verify.
3. Move auth off the demo cookie (design §9.2).
4. Generate a Baseline Profile and upload `mapping.txt` per release.
