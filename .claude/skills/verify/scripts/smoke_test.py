#!/usr/bin/env python3
"""Smoke test: start the real server, hit real endpoints, check the answers.

Used by the `verify` skill. Run it by hand too:
    python3 .claude/skills/verify/scripts/smoke_test.py
Exit code 0 = all checks passed, 1 = at least one failed.
"""

import json
import os
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.request

PROJECT = os.environ.get("CLAUDE_PROJECT_DIR", os.getcwd())


def free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def call(base: str, path: str):
    try:
        with urllib.request.urlopen(base + path, timeout=3) as r:
            return r.status, json.loads(r.read())
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read() or b"{}")


# (path, expected status, check on the JSON body, description)
CHECKS = [
    ("/health", 200, lambda b: b.get("status") == "UP" and b.get("items") == 3, "health is UP, 3 items"),
    ("/items", 200, lambda b: isinstance(b, list) and len(b) > 0, "list has items"),
    ("/items/APL-1", 200, lambda b: b.get("sku") == "APL-1", "known SKU returns item"),
    ("/items/NOPE", 404, lambda b: "error" in b, "unknown SKU is 404"),
]


def main() -> int:
    port = free_port()
    base = f"http://127.0.0.1:{port}"
    server = subprocess.Popen(
        [sys.executable, "-m", "app.server"],
        cwd=PROJECT,
        env={**os.environ, "PORT": str(port)},
        stdout=subprocess.DEVNULL,
        stderr=subprocess.PIPE,
    )
    try:
        for _ in range(50):  # wait up to ~5s for the server to come up
            try:
                if call(base, "/health")[0] == 200:
                    break
            except OSError:
                time.sleep(0.1)
        else:
            print("FAIL server did not start:", server.stderr.read().decode()[-500:])
            return 1

        failed = 0
        for path, want_status, body_ok, what in CHECKS:
            status, body = call(base, path)
            ok = status == want_status and body_ok(body)
            failed += not ok
            print(f"{'PASS' if ok else 'FAIL'}  GET {path:<14} -> {status}  ({what})")
        print(f"\n{len(CHECKS) - failed}/{len(CHECKS)} smoke checks passed")
        return 1 if failed else 0
    finally:
        server.terminate()
        server.wait(timeout=5)


if __name__ == "__main__":
    sys.exit(main())
