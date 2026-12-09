#!/usr/bin/env python3
"""Lab 6 "redact instead of block" hook (PreToolUse on Bash).

If a shell command contains something that looks like a live API key
(sk_live_...), we don't block the work. We REWRITE the command to use an
environment variable instead, and ask the user to approve the new version.

This uses JSON output instead of exit codes:
  - permissionDecision "ask"  -> show the user the (rewritten) command
  - updatedInput              -> replaces the tool's whole input object,
                                 so we copy every field and change only `command`.
"""

import json
import re
import sys

LIVE_KEY = re.compile(r"sk_live_[A-Za-z0-9]+")


def main() -> int:
    event = json.load(sys.stdin)
    tool_input = event.get("tool_input", {})
    command = tool_input.get("command", "")
    if not LIVE_KEY.search(command):
        return 0

    new_input = dict(tool_input)
    new_input["command"] = LIVE_KEY.sub("$LAB_API_KEY", command)
    print(json.dumps({
        "hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "ask",
            "permissionDecisionReason": "Replaced a live-looking API key with $LAB_API_KEY",
            "updatedInput": new_input,
        }
    }))
    return 0


if __name__ == "__main__":
    sys.exit(main())
