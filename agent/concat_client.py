#!/usr/bin/env python3
"""concat_client.py -- one-shot CLI for the Concat JSON-RPC API (Android fork).

Talks to the Concat fork app on 127.0.0.1:7420 while the app is open with
Settings -> Automation ON. The API is newline-delimited JSON-RPC 2.0 over a
raw TCP socket (NOT HTTP). Every connection must auth first with the token.

Token: read from ~/.concat-token (mode 0600) or the CONCAT_API_TOKEN env var.
Never put the token in a chat message, a log, or any file except
~/.concat-token.

Usage:
  python3 concat_client.py version
  python3 concat_client.py project.create location=<dir> name=<Name>
  python3 concat_client.py media.import path=<project-dir> file=<clip>
  python3 concat_client.py edit.apply path=<project-dir> command='<json>'
  python3 concat_client.py export.run path=<project-dir> output=<file.mp4>
  python3 concat_client.py set-token   # reads token from stdin, saves 0600

Params are key=value; values are JSON-parsed when possible, else strings.
The raw JSON reply is printed to stdout. export.run waits for
export.done / export.failed and prints progress to stderr
(pass --no-wait to return at once with the job name).
"""

import getpass
import itertools
import json
import os
import socket
import sys

DEFAULT_HOST = "127.0.0.1"
DEFAULT_PORT = 7420
TOKEN_FILE = os.path.expanduser("~/.concat-token")


def eprint(*a):
    print(*a, file=sys.stderr)


class ApiError(Exception):
    """An error reply from the server; carries the raw message."""

    def __init__(self, code, message, raw):
        super().__init__(f"{code}: {message}")
        self.code = code
        self.message = message
        self.raw = raw


def load_token():
    env = os.environ.get("CONCAT_API_TOKEN", "").strip()
    if env:
        return env
    try:
        with open(TOKEN_FILE, "r", encoding="utf-8") as f:
            token = f.read().strip()
    except FileNotFoundError:
        eprint("no token: ~/.concat-token is missing and CONCAT_API_TOKEN is not set.")
        eprint("Ask the user once for the token (Concat app > Settings > Automation > Show the token),")
        eprint("then save it with: python3 concat_client.py set-token")
        sys.exit(2)
    if not token:
        eprint("~/.concat-token is empty.")
        sys.exit(2)
    return token


def save_token():
    if sys.stdin.isatty():
        token = getpass.getpass("Concat API token: ").strip()
    else:
        token = sys.stdin.read().strip()
    if not token:
        eprint("empty token, nothing saved.")
        sys.exit(2)
    fd = os.open(TOKEN_FILE, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        f.write(token)
    os.chmod(TOKEN_FILE, 0o600)
    print("saved to ~/.concat-token (0600)")


def parse_address():
    addr = os.environ.get("CONCAT_API_ADDRESS", "").strip()
    if not addr:
        return DEFAULT_HOST, DEFAULT_PORT
    if ":" in addr:
        host, _, port = addr.rpartition(":")
        return host or DEFAULT_HOST, int(port)
    return addr, DEFAULT_PORT


def parse_params(args):
    params = {}
    for arg in args:
        if "=" not in arg:
            eprint(f"bad param (want key=value): {arg}")
            sys.exit(2)
        key, _, value = arg.partition("=")
        try:
            params[key] = json.loads(value)
        except (json.JSONDecodeError, ValueError):
            params[key] = value
    return params


class Concat:
    def __init__(self, host, port, token, on_event=None):
        self.on_event = on_event or (lambda e: None)
        self.ids = itertools.count(1)
        try:
            self.sock = socket.create_connection((host, port), timeout=10)
        except (ConnectionRefusedError, TimeoutError, OSError) as exc:
            eprint(f"could not reach {host}:{port} ({exc}).")
            eprint("Is the Concat fork app open on screen with Settings > Automation ON?")
            eprint("The API only serves while the app is open -- a backgrounded app times out.")
            sys.exit(2)
        self.reader = self.sock.makefile("r", encoding="utf-8")
        self._send({"jsonrpc": "2.0", "id": 0, "method": "auth",
                    "params": {"token": token}})
        try:
            self._wait(0)
        except ApiError as exc:
            if exc.code == "unauthorized":
                eprint("auth failed: unauthorized -- the token is wrong.")
                eprint("Ask the user for the token again (Settings > Automation > Show the token)")
                eprint("and re-save it with: python3 concat_client.py set-token")
            raise

    def call(self, method, **params):
        rid = next(self.ids)
        self._send({"jsonrpc": "2.0", "id": rid, "method": method, "params": params})
        return self._wait(rid)

    def wait_for_job(self, job):
        while True:
            msg = self._read()
            if "id" in msg:
                continue
            self.on_event(msg)
            if (msg.get("params", {}).get("job") == job
                    and msg.get("method") in ("export.done", "export.failed")):
                return msg

    def _send(self, obj):
        self.sock.sendall((json.dumps(obj) + "\n").encode("utf-8"))

    def _read(self):
        line = self.reader.readline()
        if not line:
            raise ConnectionError("server closed the connection")
        return json.loads(line)

    def _wait(self, rid):
        while True:
            msg = self._read()
            if "id" not in msg:
                self.on_event(msg)
                continue
            if msg["id"] != rid:
                continue
            if "error" in msg:
                err = msg["error"]
                code = (err.get("data") or {}).get("code", "")
                raise ApiError(code, err.get("message", ""), msg)
            return msg


def main(argv):
    if len(argv) < 2 or argv[1] in ("-h", "--help", "help"):
        print(__doc__.strip())
        return 0
    if argv[1] == "set-token":
        save_token()
        return 0

    method = argv[1]
    args = argv[2:]
    no_wait = False
    if "--no-wait" in args:
        args = [a for a in args if a != "--no-wait"]
        no_wait = True
    params = parse_params(args)
    host, port = parse_address()
    token = load_token()

    def on_event(msg):
        m = msg.get("method", "")
        p = msg.get("params", {})
        if m == "export.progress":
            eprint(f"export.progress job={p.get('job')} "
                   f"frame={p.get('frame')}/{p.get('total')} stage={p.get('stage')}")

    try:
        c = Concat(host, port, token, on_event=on_event)
    except ApiError as exc:
        eprint(f"auth error: {exc}")
        print(json.dumps(exc.raw))
        return 1
    except ConnectionError as exc:
        eprint(str(exc))
        return 2
    try:
        reply = c.call(method, **params)
    except ApiError as exc:
        eprint(f"API error: {exc}")
        print(json.dumps(exc.raw))
        return 1
    except ConnectionError as exc:
        eprint(str(exc))
        return 2
    print(json.dumps(reply))
    if method == "export.run" and not no_wait:
        job = (reply.get("result") or {}).get("job")
        if not job:
            eprint("export.run answered without a job; nothing to wait for.")
            return 0
        try:
            done = c.wait_for_job(job)
        except ConnectionError as exc:
            eprint(str(exc))
            return 2
        print(json.dumps(done))
        if done.get("method") == "export.failed":
            return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
