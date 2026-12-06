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
- 2026-12-06: Milestone 1 BUILT + PROVEN on the phone. Build #1 (run
  47599708126) arm64 passed; API proven live Dec 6 ~10:32 IST (auth OK,
  version → apiVersion 0.2, concat 0.2.13, project.create worked).
  Media-permission fix (commit 86783342, `android-api`): manifest gains
  READ_MEDIA_IMAGES/VIDEO + Settings requests it on toggle-on; the socket
  still starts even if denied. Rebuild #3 (run 47619410877) delivered
  ~13:09 IST; OpenCode made a 2-sec video through the API the same day.
  The fork app runs on the phone now. Smoke jobs fail on every run (they
  look for the stock app id `app.concat.editor`) — known, ignore.
- 2026-12-06: Milestone 3 scoped (foreground service, no code changed).
  The server dies when the app is backgrounded (proven: TimeoutError with
  Concat backgrounded, OPEN on screen). Scope, type decision
  (`specialUse`, NOT `dataSync` — Android 15 caps dataSync at 6h/24h),
  wiring points and verification are in PLAN.md Milestone 3. Next step is
  to build it.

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
- 4. Milestone 1 CI + test — DONE Dec 6 (see Done above). The socket works
     on the phone; OpenCode drives it from AntiGem (agent/ on `main`).
- 5. Milestone 3 (foreground service — NEXT STEP): keep the API server up
     in the background, no split screen or popup needed. New
     `automation/AutomationService.kt`, `specialUse` type + new
     `FOREGROUND_SERVICE_SPECIAL_USE` permission, toggle starts/stops the
     service in `SettingsViewModel.setAutomationEnabled`. No Rust change,
     no token change. Full scope + verification in PLAN.md Milestone 3.
     Do NOT change `agent/SKILL.md` until the service works — its "app
     must be open on screen" line is still true for the installed APK.
- 6. Milestone 2 (Intents + Deep Links — AFTER Milestone 3): intent filters
     so clips shared from the gallery land in Concat; a custom URI scheme
     that launches the app and queues a render; documented for Tasker /
     Macrodroid / Automate. See PLAN.md Milestone 2. Does NOT replace the
     socket server.
- 7. Later, separate project: MCP ↔ JSON-RPC bridge (Python in Termux).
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
  while Concat is open on screen, not in the background. Milestone 3
  (foreground service) is the fix; it is the next step, not a blocker.
- Honest limit for Milestone 3: a foreground service keeps the process
  alive while the phone is awake; deep sleep / Doze can still pause the
  socket. No wake lock, no battery-optimization exemption without Aseem's
  explicit decision — both cost battery. The 30+ min idle test in PLAN.md
  measures the real behaviour.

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
- Milestone 3 (foreground service) comes before Milestone 2 — background
  serving is what Aseem asked for next, and it is what the editing agent
  needs every day.
- Foreground service type is `specialUse`, NOT `dataSync`: Android 15 caps
  `dataSync` (and `mediaProcessing`) at 6 hours per 24 hours for apps
  targeting API 35, then demotes the service — a server meant to stay up
  indefinitely cannot use it. `specialUse` has no such cap. New permission
  `FOREGROUND_SERVICE_SPECIAL_USE` only; no wake lock, no battery
  exemption without Aseem's say-so.
- The socket edits projects of its own, never the one open on screen —
  same rule as desktop.
- `agent/SKILL.md` changes WITH the code it describes: its "app must be
  open on screen" line stays until Milestone 3 ships, then OpenCode
  updates it in the same milestone.
