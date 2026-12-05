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

## Next
- 1. Wait on issue #980 (~a week from Dec 6). If upstream refuses or stays
     silent, build the fork; if they say it is planned, stop here.
- 2. Decide the applicationId: keep `app.concat.editor` (must uninstall the
     official app first) or fork id (side-by-side install). Recommended: fork id.
- 3. Milestone 1 (Rust): `concat-server` dep in `concat-mobile`, one-line
     `open_projects()` getter in `concat-api`, server lifecycle in
     `concat-mobile/src/api.rs` (`start_server` / `server_token` /
     `server_address` / `stop_server`), token persisted, roots set explicitly.
- 4. Milestone 2 (Kotlin): call start from `NativeEngineBridge.kt` init;
     Automation section in `SettingsScreen.kt` (toggle, address, token + copy).
- 5. Milestone 3 (CI + test): push to fork `main` → mobile.yml builds the
     arm64 APK artifact `Concat-android-arm64` → install on the phone →
     socket test from AntiGem terminal (see PLAN.md Verification).
- 6. Later, separate project: MCP ↔ JSON-RPC bridge (Python in Termux).
     The fork does not do MCP.

## How to run
- Build: push to the fork's `main` (or workflow_dispatch) — GitHub Actions
  runs `.github/workflows/mobile.yml` and uploads the arm64 APK. Do not try
  to compile this on the phone; the build needs the NDK + FFmpeg + Gradle.
- Test: open the fork app → Settings → Automation for address + token →
  Python client from `~/workspace/concat-api/concat-api-reference.md`
  against 127.0.0.1:7420 from the AntiGem terminal.
- Resume: read this file + LEDGER.md + PLAN.md, continue from the next
  milestone. Commit + push after every milestone; update this file and
  LEDGER.md each time.

## Blockers
- Upstream issue #980 unanswered as of Dec 6 — build only after ~a week of
  silence or a refusal.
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
- The socket edits projects of its own, never the one open on screen —
  same rule as desktop.
