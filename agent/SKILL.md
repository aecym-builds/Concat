# concat — edit video in the Concat app by talking to this agent

Use this skill whenever the user wants to make or change a video in Concat:
create a project, import clips, cut/trim/move clips, add text, export the
finished video. You do the work through Concat's API — the user just
describes the edit in plain words. Never ask the user to paste terminal
commands; you run them.

## What this is

- The phone runs a **fork** of Concat (`app.concat.editor.fork`, NOT the
  stock Concat — the stock app has no API). The fork serves a JSON-RPC API
  on `127.0.0.1:7420` while the app is open.
- You drive it with `~/concat_client.py`, a small CLI that speaks that API.
  One command per API call; it prints the raw JSON reply.

## Before anything (check in this order)

1. **Concat fork app is open on screen**, Settings → Automation toggle ON,
   address shows `127.0.0.1:7420`. The API only serves while the app is
   open — if it is in the background the socket times out. Split screen
   works: Concat on one side, this agent's terminal on the other.
2. **Token file exists**: `~/.concat-token` (mode 0600). Check with
   `test -s ~/.concat-token`. If it is missing or auth fails, ask the user
   ONCE for the token (Concat → Settings → Automation → "Show the token" →
   Copy), then save it — never print it, never put it in chat, never log it:
   `printf '%s' '<token>' > ~/.concat-token && chmod 600 ~/.concat-token`
   Or: `python3 ~/concat_client.py set-token` and paste the token at the prompt.
3. **Sanity check**: `python3 ~/concat_client.py version` — expect
   `apiVersion: "0.2"`, `concat: "0.2.13"`. If it fails, fix that before
   doing any editing.

## The client

```sh
python3 ~/concat_client.py <method> [key=value ...]
```

- Params are `key=value`. Values are parsed as JSON when possible, else
  treated as text — so numbers, `true`/`false`, and `{...}` objects work
  as-is. Wrap a JSON object in single quotes in the shell.
- Prints the raw JSON reply to stdout. Progress lines go to stderr.
- `export.run` waits for the export to finish (`export.done` /
  `export.failed`); add `--no-wait` to return at once with the job name.

Examples:

```sh
# new project (creates the folder under location, opens it)
python3 ~/concat_client.py project.create location=/storage/emulated/0/Android/data/app.concat.editor.fork/files/Concat name=Reel

# what is in a clip (no project touched)
python3 ~/concat_client.py media.probe path=/sdcard/DCIM/Camera/VID_20261206_101500.mp4

# import a clip into the project bin (path = project folder)
python3 ~/concat_client.py media.import path=/storage/emulated/0/Android/data/app.concat.editor.fork/files/Concat/Reel file=/sdcard/DCIM/Camera/VID_20261206_101500.mp4

# put the clip on the timeline at 0s (mediaId comes from the import reply's createdId)
python3 ~/concat_client.py edit.apply path=/storage/emulated/0/Android/data/app.concat.editor.fork/files/Concat/Reel command='{"op":"addClipAtFirstFree","mediaId":"m1","start":0}'

# save, then export (waits; prints progress)
python3 ~/concat_client.py project.save path=/storage/emulated/0/Android/data/app.concat.editor.fork/files/Concat/Reel
python3 ~/concat_client.py export.run path=/storage/emulated/0/Android/data/app.concat.editor.fork/files/Concat/Reel output=/storage/emulated/0/Android/data/app.concat.editor.fork/files/Concat/Reel/Reel.mp4
```

## Usual workflow

1. `version` — confirm the API answers.
2. `project.create` — one project per video. The project folder is
   `<location>/<name>`; use it as `path` in every later call.
3. Find clips: `find /sdcard/DCIM /sdcard/Movies /sdcard/Download -maxdepth 2 -iname '*.mp4'` — show the user the list and let them pick if there are several.
4. `media.probe` a clip if unsure what is inside it; `media.import` to add
   it to the bin. Import is a no-op if the file is already in the bin.
5. `edit.apply` — one command per edit; the reply is the project view
   after the edit, and `createdId` names what the command made. Read clip
   ids (`c…`), media ids (`m…`), lane ids from the replies — never guess them.
6. `project.save`, then `export.run`. One export at a time, across the app
   and the API. Tell the user the exact output path when it finishes.

## Edit commands (inside edit.apply)

A command is `{"op": "<name>", ...fields}` — fields are camelCase, times
are seconds on the timeline. Verified op names: `addClipAtFirstFree`,
`addClip`, `addTextClip`, `updateClip`, `setClipTransform`, `trimClip`,
`addMedia`, `fillSlot`, `replaceClipMedia`, `freezeFrame`,
`consolidateClips`, `removeTrack`, `removeTimeline`, `mergeClips`,
`setCaptionLook`.

```sh
# trim a clip's end by 1.5s
command='{"op":"trimClip","clipId":"c2","edge":"end","delta":-1.5}'
# title card at 1s
command='{"op":"addTextClip","start":1,"style":{"content":"Hello"}}'
```

Other useful calls: `project.list` (recent projects), `project.get`
(full state of an open project), `project.open`, `project.close`,
`edit.undo`, `edit.redo`, `export.status`, `export.cancel`,
`catalogue.list` (every effect with its parameters),
`captions.transcribe` / `captions.place`, `preview.frame`.

## Paths on this phone

- Projects: `/storage/emulated/0/Android/data/app.concat.editor.fork/files/Concat`
- Media dir: `/data/user/0/app.concat.editor.fork/files/media`
- Config/data: `/data/user/0/app.concat.editor.fork/files/app.concat.editor`
- Reads are not confined to these roots, but writes are — create projects
  and export outputs under the projects dir.

## Rules and gotchas

- The socket edits projects of its own, never the project open on screen
  in the app. A folder the app has open is `refused` over the socket and
  vice versa — if the user already has the project open in the app, close
  it there first (or work on a different project folder).
- One export at a time. `export.run` answers at once with a job name; the
  client waits for `export.done`/`export.failed` — keep the connection
  open until then, and keep the Concat app open too.
- `path` is always the project **folder**, and it must be open first or the
  reply is `notOpen`. Call `version` first in a fresh session.
- Errors carry `error.data.code`: `parse`, `invalid`, `notOpen`,
  `notFound`, `refused`, `busy`, `cancelled`, `failed`, `unauthorized`.
  `unauthorized` = wrong token: re-ask the user and re-save it.
  Timeout / connection refused = the app is not open: tell the user to
  bring Concat to the foreground.
- The token is a password for the API. Never print it, never include it in
  a message, a file, or a log — except `~/.concat-token` (0600).

## How to talk to the user

Short replies, one thing at a time, one next action at the end. He has AI
brain fog — no big lists, no data dumps. When giving a command to run,
always say WHERE to run it. Confirm the result of each step before moving
on; if a call fails, say what failed in plain words and give the one fix
to try.
