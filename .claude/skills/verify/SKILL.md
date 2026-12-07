---
# The three-dash line above opens the YAML frontmatter. It must be the very first line of the file.
# Lines starting with "#" inside the frontmatter are YAML comments: Claude Code ignores them.
name: verify
# "name" is the skill's id. It must match the folder name (.claude/skills/verify), and you run it by typing /verify.
description: Proves a change to the inventory app really works by running the tests and a live smoke test against the HTTP server. Use after any change under app/ or tests/, and before saying a task is done or committing.
# "description" is what Claude reads to decide when to load the skill on its own.
# It says WHAT the skill does (tests + live smoke test) and WHEN to use it (after changes, before "done" or a commit).
allowed-tools:
  # "allowed-tools" pre-approves these tool calls while the skill is active, so they run without a permission prompt.
  # It does not block other tools: anything not listed still goes through the normal permission prompts.
  # Each entry is Tool(pattern); "*" matches any arguments after the command.
  - Bash(python3 -m pytest *)
  # Runs the test suite with any pytest flags (e.g. -q, or a single test path).
  - Bash("${CLAUDE_SKILL_DIR}/scripts/smoke_test.py" *)
  # Runs the bundled smoke-test script. ${CLAUDE_SKILL_DIR} expands to this skill's folder,
  # so the path works no matter which directory Claude is in.
  - Bash(git status *)
  # Lets the skill see which files changed, so it knows what needs verifying.
---
<!-- The "---" above closes the frontmatter. Everything below is the instructions Claude follows once the skill loads. -->

## What changed
<!-- Section 1: context. Shows Claude which files are modified before it starts checking anything. -->
!`git status --short || true`
<!-- The "!`...`" line is dynamic context: Claude Code runs the command when the skill loads and pastes its output here,
     so Claude starts with the list of changed files already in front of it.
     "|| true" keeps the skill loading even if git fails (e.g. outside a repository). -->

## Steps. Stop at the first failure and fix it.
<!-- Section 2: the procedure. The steps run in order, cheapest and most objective first.
     "Stop at the first failure" means there's no point smoke-testing a build whose unit tests already fail. -->
1. Run `python3 -m pytest -q`. Every test must pass.
<!-- Step 1: unit tests. "python -m" is used because bare `pytest` may not be on PATH. -q keeps the output short. -->
2. Run `"${CLAUDE_SKILL_DIR}/scripts/smoke_test.py"`.
<!-- Step 2: live check. The script starts the real HTTP server and calls its endpoints,
     catching problems unit tests miss (routing, status codes, JSON bodies). -->
3. If you changed an endpoint the smoke test doesn't cover, say so. Don't claim it was verified.
<!-- Step 3: honesty rule. A passing smoke test proves only the endpoints it calls,
     so an untested endpoint (e.g. a new POST /items/{sku}/sell) must be reported as unverified, not as passing. -->

## Report format
<!-- Section 3: output shape. A fixed table makes every run report the same way, so results are easy to compare. -->
| Check | Command | Result |
<!-- One row per check: what was checked, the exact command run, and pass/fail with key output. -->
Then `Not verified:` with anything you skipped and why.
<!-- Closing line: lists gaps explicitly, so "nothing was skipped" is a statement rather than an assumption. -->
