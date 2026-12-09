# .claude

Claude Code configuration for this project.

## settings.json

- **allow** (no prompt): run the test suite (`python -m pytest`, `python3 -m pytest`), run the verify skill's smoke test, use read-only git commands (`status`, `diff`, `log`, `branch`), and edit files under `app/` and `tests/`.
- **ask** (prompt first): edit `SPEC.md`, `CLAUDE.md` or anything under `.claude/`, `git commit`, `git push`, `gh pr`, and `python -m pip install`.
- **deny** (blocked): edit `migrations/001_init.sql` (already applied to production), read `.env` or `.env.*`, force-push (`git push --force`, `git push -f`), `git reset --hard`, and `rm -rf`.

## hooks/

- `protect_files.py` (PreToolUse on Edit/Write): blocks edits to any existing file in `migrations/` and writes to `.env` files, exiting 2 with a message telling Claude what to do instead. Creating a new migration is allowed.
- `log_hook.py` (UserPromptSubmit, PreToolUse, PostToolUse, Stop, InstructionsLoaded): appends every hook event to `.claude/hook-log.jsonl` (gitignored) so you can inspect the JSON Claude Code sends. It never blocks anything.

## skills/

- `verify`: runs the tests plus a live smoke test against the HTTP server.
