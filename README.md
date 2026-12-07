# Inventory lab project

A deliberately small Python inventory service for practising Claude Code.
No frameworks: just the Python standard library, plus pytest for tests.

> **Heads up:** the code does not yet fully match [SPEC.md](SPEC.md), and that is
> on purpose. Some tests fail and some rules have no tests yet. Finding and
> fixing these gaps is what the labs are for.

## Requirements

- Python 3.9 or newer (the code uses `dict[str, Item]`-style type hints)
- pytest (installed from `requirements.txt`)

## Quick start

```bash
python3 -m pip install -r requirements.txt   # install pytest
python3 -m pytest -q                         # run the tests
python3 -m app.server                        # start the API on http://127.0.0.1:8000
```

On Windows, use `python` or `py` instead of `python3`.

Run all commands from this folder (the one containing `pytest.ini`), so that
`app` can be imported.

## Using the API

The server starts with three seeded items:

| SKU | Name | Price (cents) | Quantity |
|---|---|---|---|
| `APL-1` | Apple | 50 | 100 |
| `BAN-1` | Banana | 25 | 40 |
| `CHR-1` | Cherry | 400 | 0 |

Try it:

```bash
curl http://127.0.0.1:8000/health        # {"status": "UP"}
curl http://127.0.0.1:8000/items         # all items, sorted by SKU
curl http://127.0.0.1:8000/items/APL-1   # one item
curl http://127.0.0.1:8000/items/NOPE    # 404 {"error": "unknown sku NOPE"}
```

To use a different port, set `PORT`:

```bash
PORT=9000 python3 -m app.server          # macOS / Linux / Git Bash
$env:PORT=9000; python -m app.server     # PowerShell
```

Data lives in memory only: every restart resets it to the seeded items.
The `POST /items/{sku}/sell` endpoint is described in the spec but is not built
yet (it is the capstone exercise).

## Project layout

| Path | What it is |
|---|---|
| [`app/inventory.py`](app/inventory.py) | Domain logic: items, stock, total value |
| [`app/server.py`](app/server.py) | Small HTTP API over the inventory (`http.server`) |
| [`tests/`](tests/) | pytest tests |
| [`migrations/`](migrations/) | SQL migrations |
| [`SPEC.md`](SPEC.md) | The rules the code must follow |

## Ground rules

- **SPEC.md is the source of truth.** If the code disagrees with it, the code is wrong.
- **Money is integer cents** (`price_cents`). Never use floats for money.
- **Never edit an existing migration.** `migrations/001_init.sql` has already been
  applied to production. To change the schema, add a new numbered file
  (for example `002_add_column.sql`).
- **Add a test with every fix**, so the rule stays enforced.
