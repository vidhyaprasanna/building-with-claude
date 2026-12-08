# .claude

Claude Code configuration for this project.

## settings.json

- **allow** (no prompt): run the test suite (`python -m pytest`, `python3 -m pytest`), run the verify skill's smoke test, use read-only git commands (`status`, `diff`, `log`, `branch`), and edit files under `app/` and `tests/`.
- **ask** (prompt first): edit `SPEC.md`, `CLAUDE.md` or anything under `.claude/`, `git commit`, `git push`, `gh pr`, and `python -m pip install`.
- **deny** (blocked): edit `migrations/001_init.sql` (already applied to production), read `.env` or `.env.*`, force-push (`git push --force`, `git push -f`), `git reset --hard`, and `rm -rf`.

## skills/

- `verify`: runs the tests plus a live smoke test against the HTTP server.
