# Inventory lab project

A deliberately small Python service for practising Claude Code.
No frameworks: just the standard library plus pytest.

```bash
python3 -m pip install -r requirements.txt   # installs pytest
python3 -m pytest -q                         # run the tests
python3 -m app.server                        # start the API on http://127.0.0.1:8000
curl http://127.0.0.1:8000/items             # try it
```

- `app/inventory.py`: domain logic (items, stock, value)
- `app/server.py`: tiny HTTP API over the inventory
- `tests/`: pytest tests
- `migrations/`: SQL migrations (already applied; never edit an existing one)
- `SPEC.md`: the rules the code must follow
