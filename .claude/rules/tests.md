---
paths:
  - "tests/**/*.py"
---

# Test rules

- Use plain pytest functions and `assert`. No `unittest.TestCase` classes, and no libraries beyond pytest.
- Build state with the `inv` fixture in `tests/test_inventory.py` (APL-1 at 50c x 10, BAN-1 at 25c x 4). Add items inside a test only when the fixture lacks what it needs.
- Name tests `test_<method>_<expected_behaviour>`, e.g. `test_remove_stock_rejects_zero`.
- Every test asserts a rule from `SPEC.md`. If a test and the spec disagree, the spec wins: fix the code, not the test.
- Every fix or new rule needs a test that would fail without it.
- For error paths, assert the exception with `pytest.raises(...)` and then assert the state is unchanged (stock, price).
- Cover boundaries: zero, the exact limit (e.g. selling all stock), and one past it.
- Use `@pytest.mark.parametrize` for several invalid inputs to the same rule.
- Money is integer cents. Assert exact int values (and `isinstance(..., int)` where rounding is involved), never approximate floats.
- Domain tests call `Inventory` directly. HTTP tests check both the status code and the JSON body.
- Run with `python -m pytest -q` (bare `pytest` is not on PATH here). All tests must pass before you finish.
