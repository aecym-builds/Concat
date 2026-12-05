# Handoff — Concat Android API fork

Fork: https://github.com/aecym-builds/Concat (from jub0t/Concat, v0.2.13)
Upstream issue: https://github.com/jub0t/Concat/issues/980
Full build plan: PLAN.md in this folder (also `~/workspace/concat-fork/PLAN.md`).

## Done
- 2026-12-06: Scoped the build (no code changed). Read the API reference
  (`~/workspace/concat-api/concat-api-reference.md`) and the repo via the
  GitHub connector. Wiring points, minimal change, CI path and open questions
  are all in PLAN.md.
- 2026-12-06: Feature request issue #980 filed on jub0t/Concat as
  aecym-builds. No such issue existed before; upstream is not planning this
  in public.
- 2026-12-06: Fork created at github.com/aecym-builds/Concat.
- 2026-12-06: Milestone 2 planned (Intents + Deep Links) — plan in PLAN.md;
  comes after Milestone 1, does not replace the socket server.
- 2026-12-06: Milestone 1 implemented on the `android-api` branch (9 files,
  unmerged): `concat-server` dep in `concat-mobile`, `open_projects()`
  getter in `concat-api`, server lifecycle in `concat-mobile/src/api.rs`,
  start from `NativeEngineBridge.kt` init (default ON), Automation section
  in `SettingsScreen.kt`, applicationId `app.concat.editor.fork`. NOT
  compiled anywhere yet — no Rust/Android toolchain on the build VM; CI
  is the first compile.

## Next
- 1. Build the base now (Dec 6 decision — supersedes the wait on #980):
     if upstream reacts positively, offer the `android-api` branch as a
     contribution (PR to jub0t/Concat); if they refuse or stay silent,
     ship the fork.
- 2. Decide the applicationId: keep `app.concat.editor` (must uninstall the
     official app first) or fork id (side-by-side install). Recommended: fork id.
- 3. Milestone 1 (socket server — Rust + Kotlin) — IMPLEMENTED Dec 6 on
     `android-api`, awaiting CI build. `concat-server` dep in `concat-mobile`,
     one-line `open_projects()` getter in `concat-api`, server lifecycle in
     `concat-mobile/src/api.rs` (`start_server` / `server_token` /
     `server_address` / `stop_server`), token persisted, roots set explicitly;
     start from `NativeEngineBridge.kt` init (default ON); Automation section
     in `SettingsScreen.kt` (toggle, address, token + copy).
- 4. Milestone 1 CI + test (NEXT STEP): push to fork `android-api` → open a PR to `main`
     (or workflow_dispatch) — mobile.yml runs on pull_request / push to main /
     workflow_dispatch; a push to the branch alone builds nothing. The run
     uploads the arm64 APK artifact `Concat-android-arm64` → install on the
     phone → socket test from AntiGem terminal (see PLAN.md Verification).
- 5. Milestone 2 (Intents + Deep Links — AFTER Milestone 1): intent filters
     so clips shared from the gallery land in Concat; a custom URI scheme
     that launches the app and queues a render; documented for Tasker /
     Macrodroid / Automate. See PLAN.md Milestone 2. Does NOT replace the
     socket server.
- 6. Later, separate project: MCP ↔ JSON-RPC bridge (Python in Termux).
     The fork does not do MCP.

## How to run
- Build: push to the fork's `android-api` branch, then open a PR to `main`
  (or run workflow_dispatch) — GitHub Actions runs
  `.github/workflows/mobile.yml` and uploads the arm64 APK. A push to the
  branch alone builds nothing (mobile.yml runs on pull_request / push to
  main / workflow_dispatch). Do not try to compile this on the phone; the
  build needs the NDK + FFmpeg + Gradle.
- Test: open the fork app → Settings → Automation for address + token →
  Python client from `~/workspace/concat-api/concat-api-reference.md`
  against 127.0.0.1:7420 from the AntiGem terminal.
- Resume: read this file + LEDGER.md + PLAN.md, continue from the next
  milestone. Commit + push after every milestone; update this file and
  LEDGER.md each time.

## Blockers
- Upstream issue #980 unanswered as of Dec 6 — no longer a blocker: Dec 6
  decision is to build the base now and offer it as a contribution if
  upstream reacts positively.
- Fork APKs are debug-signed (no ANDROID_KEYSTORE secrets in the fork) —
  cannot update the official app install; see applicationId decision above.
- Server dies when Android suspends the app process — agent editing works
  while Concat is open on screen, not in the background (no foreground
  service in this build).

## Decisions
- JSON-RPC socket first; MCP is a later bridge, not a fork change.
- Build on GitHub Actions, never on the phone.
- Recommended toggle default ON in the fork (a fork for agent use that
  defaults off is useless until toggled); Aseem can flip it.
- AGPL: fork stays open source; no permission needed to fork.
- Build the base now (Dec 6): if upstream reacts positively to #980,
  contribute the `android-api` branch upstream; if not, ship the fork.
- Milestone 2 (Intents + Deep Links) comes after Milestone 1 and does NOT
  replace the socket server — agents need the socket; intents are the
  regular-user / automation-app route.
- The socket edits projects of its own, never the one open on screen —
  same rule as desktop.
