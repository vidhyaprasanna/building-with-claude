#!/usr/bin/env python3
"""Lab 8: Claude in headless mode as a typed function inside a script.

What it does, in 4 parts:
  1. Collect the input:  your uncommitted changes (`git diff HEAD`).
  2. Call Claude:        `claude -p` with the diff on stdin and a JSON Schema,
                         so the answer comes back as data with fixed fields.
  3. Read the answer:    a Python dict like {"safe": false, "summary": ..., "issues": [...]}.
  4. Decide:             exit 0 if safe, 1 if not. In CI, exit 1 fails the build.

Run from the project folder:
  macOS / Linux / Git Bash:  python3 tools/review_gate.py ; echo "exit=$?"
  Windows PowerShell:        python tools\\review_gate.py ; echo "exit=$LASTEXITCODE"
"""

import json
import shutil
import subprocess
import sys
from pathlib import Path

# Load the schema and squeeze it onto ONE line with no spaces between tokens.
# Why: on Windows, an npm-installed Claude Code is `claude.cmd`, which runs through
# cmd.exe. A line break inside an argument ends the command there, so a multi-line
# schema arrives cut off ("--json-schema is not valid JSON"). One line avoids that.
SCHEMA = json.dumps(
    json.loads(Path(__file__).with_name("review_schema.json").read_text(encoding="utf-8")),
    separators=(",", ":"),
)

PROMPT = (
    "You are a CI review gate. The diff on stdin changes a small Python inventory "
    "service. Read SPEC.md and judge the diff against it. Flag only real correctness "
    "problems: violated SPEC rules, missing error handling, tests deleted or weakened. "
    "Skip style. Set safe=false if any high-severity issue exists."
)


def main() -> int:
    # Work from the repository root, wherever this script is run from,
    # so `git diff` sees the whole project and Claude can find SPEC.md.
    top = subprocess.run(["git", "rev-parse", "--show-toplevel"], capture_output=True,
                         text=True, encoding="utf-8", errors="replace")
    if top.returncode != 0:
        print("Not inside a git repository. Run this from the project folder.")
        return 2
    root = top.stdout.strip()

    # ---- Part 1: collect the input -------------------------------------------------
    diff = subprocess.run(["git", "diff", "HEAD"], cwd=root, capture_output=True,
                          text=True, encoding="utf-8", errors="replace").stdout
    if not diff.strip():
        print("No uncommitted changes to review.")
        return 0

    # Find the claude program (on Windows it can be claude.exe or claude.cmd).
    claude = shutil.which("claude")
    if claude is None:
        print("Can't find the `claude` command. Check `claude --version` works in this terminal.")
        return 2
    print(f"Project root: {root}")
    print(f"Using claude: {claude}")

    # ---- Part 2: call Claude headless ------------------------------------------------
    cmd = [
        claude, "-p", PROMPT,
        "--output-format", "json",          # one JSON object: result + cost + session id
        "--json-schema", SCHEMA,            # force the answer into our shape
        "--allowedTools", "Read,Grep,Glob", # read-only: it may open SPEC.md, nothing else
        "--max-turns", "8",                 # hard cap on how long it can work
    ]
    print("Asking Claude to review the diff (takes 20-60 seconds)...")
    proc = subprocess.run(cmd, input=diff, cwd=root, capture_output=True,
                          text=True, encoding="utf-8", errors="replace")
    if proc.returncode != 0:
        print("claude failed:\n", proc.stderr or proc.stdout)
        return 2

    # ---- Part 3: read the typed answer ----------------------------------------------
    response = json.loads(proc.stdout)
    review = response.get("structured_output")
    if review is None:  # Claude refused, or the run ended without valid output
        print("No structured output. Raw result:\n", response.get("result"))
        return 2

    print(f"\nSummary: {review['summary']}")
    for issue in review["issues"]:
        rule = f" [{issue['spec_rule']}]" if issue.get("spec_rule") else ""
        print(f"  - {issue['severity'].upper():4} {issue['file']}: {issue['problem']}{rule}")
    print(f"\nsafe={review['safe']}   cost=${response.get('total_cost_usd', 0):.4f}"
          f"   session={response.get('session_id')}")
    
    # ---- Part 4: decide ----------------------------------------------------------------
    return 0 if review["safe"] else 1


if __name__ == "__main__":
    sys.exit(main())
