#!/usr/bin/env python3
"""Lab 5 guardrail hook (PreToolUse on Edit|Write).

Blocks two things, whatever Claude decides:
  1. Editing an EXISTING migration in migrations/ (creating a NEW one is fine).
  2. Writing to any .env file.

How blocking works: exit code 2 + a message on stderr.
Claude Code cancels the tool call and shows the stderr text to Claude,
so the message should tell Claude what to do instead.

Test it by hand (no Claude needed):
  echo '{"tool_name":"Edit","tool_input":{"file_path":"migrations/001_init.sql"}}' \
    | python3 .claude/hooks/protect_files.py ; echo "exit=$?"
"""

import json
import os
import sys


def main() -> int:
    event = json.load(sys.stdin)
    raw_path = event.get("tool_input", {}).get("file_path", "")
    if not raw_path:
        return 0

    project = os.environ.get("CLAUDE_PROJECT_DIR", os.getcwd())
    abs_path = raw_path if os.path.isabs(raw_path) else os.path.join(project, raw_path)
    rel_path = os.path.relpath(abs_path, project).replace("\\", "/")
    name = os.path.basename(rel_path)

    if name == ".env" or name.startswith(".env."):
        print(f"Blocked: {rel_path} holds secrets and must not be edited by Claude. "
              "Ask the user to change it themselves.", file=sys.stderr)
        return 2

    if rel_path.startswith("migrations/") and os.path.exists(abs_path):
        print(f"Blocked: {rel_path} is an already-applied migration and must never be edited. "
              "Create a NEW file instead, e.g. migrations/002_<what_changes>.sql.", file=sys.stderr)
        return 2

    return 0  # no objection: the normal permission flow continues


if __name__ == "__main__":
    sys.exit(main())
