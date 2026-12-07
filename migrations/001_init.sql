-- Applied to production on 2026-01-15. Never edit this file: add a new migration instead.
CREATE TABLE items (
    sku          TEXT PRIMARY KEY,
    name         TEXT    NOT NULL,
    price_cents  INTEGER NOT NULL,
    quantity     INTEGER NOT NULL DEFAULT 0
);
