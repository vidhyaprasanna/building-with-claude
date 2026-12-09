#!/usr/bin/env python3
"""Lab 5 learning hook: records exactly what Claude Code sends to a hook.

It appends every event it receives to .claude/hook-log.jsonl so you can open
the file and SEE the JSON contract (event name, tool name, tool input ...).

It always exits 0 and prints nothing to stdout, so it never changes what
Claude does. (On UserPromptSubmit, anything printed to stdout would be added
to Claude's context, which is a feature, but not one we want here.)
"""

import json
import os
import sys
import time


def shorten(value, limit=300):
    """Trim long strings (file contents, big outputs) so the log stays readable."""
    if isinstance(value, str):
        return value if len(value) <= limit else value[:limit] + f"... [{len(value)} chars]"
    if isinstance(value, dict):
        return {k: shorten(v, limit) for k, v in value.items()}
    if isinstance(value, list):
        return [shorten(v, limit) for v in value[:20]]
    return value


def main() -> int:
    try:
        event = json.load(sys.stdin)
    except json.JSONDecodeError:
        return 0
    project = os.environ.get("CLAUDE_PROJECT_DIR", os.getcwd())
    log_path = os.path.join(project, ".claude", "hook-log.jsonl")
    record = {"logged_at": time.strftime("%H:%M:%S"), **shorten(event)}
    with open(log_path, "a", encoding="utf-8") as f:
        f.write(json.dumps(record) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
