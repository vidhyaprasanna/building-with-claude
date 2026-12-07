# Inventory service spec

This is the source of truth for how the inventory service must behave.
Code that disagrees with this file is a bug.

## Domain rules (`app/inventory.py`)

1. Prices are integer cents (`price_cents`). Never use floats for money.
2. SKUs are unique. Adding an item whose SKU already exists raises `ValueError`.
3. `get(sku)` for an unknown SKU raises `UnknownItem`.
4. `remove_stock(sku, quantity)`:
   - `quantity` must be greater than 0, otherwise raise `ValueError`.
   - If `quantity` is greater than the current stock, raise `OutOfStock`
     and leave the stock unchanged. Stock can never go negative.
5. `total_value_cents()` returns the sum of `price_cents * quantity` over all items.
6. `apply_discount(sku, percent)`:
   - `percent` must be an integer from 0 to 100, otherwise raise `ValueError`
     and leave the price unchanged.
   - Unknown SKU raises `UnknownItem`.
   - The new price is `price_cents * (100 - percent) / 100`, rounded to the
     nearest cent with halves rounded up, computed in integers (no floats).
7. `average_price_cents()` returns the mean of `price_cents` over all items
   (each SKU counts once; quantity is ignored), rounded to the nearest cent
   with halves rounded up, computed in integers (no floats). An empty
   inventory returns `0`.

## HTTP API (`app/server.py`)

| Method | Path | Success | Errors |
|---|---|---|---|
| GET | `/health` | 200 `{"status": "UP", "items": <number of SKUs>}` | |
| GET | `/items` | 200, list of items sorted by SKU | |
| GET | `/items/{sku}` | 200, the item | 404 `{"error": "..."}` for unknown SKU |
| POST | `/items/{sku}/sell` (capstone, not built yet) | 200, the updated item | 400 invalid quantity, 404 unknown SKU, 409 out of stock |

Request body for `/sell`: `{"quantity": <positive integer>}`.
