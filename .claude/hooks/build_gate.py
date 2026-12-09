#!/usr/bin/env python3
"""Lab 6 Stop hook: Claude is not allowed to say "done" while tests fail.

Claude Code runs this every time Claude tries to end its turn.
  - exit 0 -> Claude may stop.
  - exit 2 -> Claude must keep working; our stderr text is the reason it sees.

Two details that matter in real projects:
  * Stop fires after EVERY reply, even "what does this file do?". So we skip
    the test run when git says nothing changed.
  * We send back only the last 30 lines of output. Enough to fix the problem,
    without flooding Claude's context window.
"""

import os
import subprocess
import sys


def nothing_changed(project: str) -> bool:
    try:
        st = subprocess.run(["git", "status", "--porcelain"], cwd=project,
                            capture_output=True, text=True, timeout=30)
        return st.returncode == 0 and not st.stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return False  # not a git repo or git missing: run the tests to be safe


def main() -> int:
    sys.stdin.read()  # we don't need the event payload, but always drain stdin
    project = os.environ.get("CLAUDE_PROJECT_DIR", os.getcwd())
    if nothing_changed(project):
        return 0

    result = subprocess.run([sys.executable, "-m", "pytest", "-q"], cwd=project,
                            capture_output=True, text=True, timeout=280)
    if result.returncode == 0:
        return 0

    tail = "\n".join((result.stdout + result.stderr).strip().splitlines()[-30:])
    print("Tests are failing, so you are not done. Fix the code until "
          "`python3 -m pytest -q` passes. Do not delete, skip or weaken tests.\n\n" + tail,
          file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main())
