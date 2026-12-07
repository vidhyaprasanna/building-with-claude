# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this is

A deliberately small Python inventory service used for Claude Code practice labs. Standard library only (Python 3.9+), plus pytest. The code intentionally lags behind `SPEC.md`; the labs consist of finding and closing those gaps.

## Commands

Run everything from this folder (the one with `pytest.ini`, which sets `pythonpath = .` so `app` imports). On this Windows machine, the bare `pytest` command is not on PATH, so always use `python -m`:

```bash
python -m pip install -r requirements.txt                          # install pytest
python -m pytest -q                                                # all tests
python -m pytest -q tests/test_inventory.py::test_remove_stock_rejects_zero   # one test
python -m app.server                                               # API on http://127.0.0.1:8000
$env:PORT=9000; python -m app.server                               # other port (PowerShell)
```

There is no linter or build step.

## Architecture

- `app/inventory.py` is the domain layer: `Item` dataclass, `Inventory` (an in-memory dict keyed by SKU), and the `UnknownItem` / `OutOfStock` exceptions. All business rules live here.
- `app/server.py` is a thin `http.server` layer. A module-level `INVENTORY = seed()` holds the three seeded items (APL-1, BAN-1, CHR-1), so state resets on every restart. The handler maps domain exceptions to HTTP status codes (`UnknownItem` becomes 404). New endpoints should follow the same pattern: call `Inventory`, catch its exceptions, and return JSON via `_send`.
- `migrations/` holds SQL for a `items` table that mirrors `Item`. Nothing in the app reads it; the service is memory-only.
- `POST /items/{sku}/sell` is specified in `SPEC.md` but not built (the capstone). It should wrap `Inventory.remove_stock` and map `ValueError` to 400, `UnknownItem` to 404, and `OutOfStock` to 409.

## Ground rules

- `SPEC.md` is the source of truth. When code and spec disagree, fix the code, not the spec or the test.
- Money is integer cents (`price_cents`). Never use floats.
- Never edit `migrations/001_init.sql`; it has been applied to production. Add a new numbered file (e.g. `002_...sql`) instead.
- Add a test with every fix so the rule stays enforced.
