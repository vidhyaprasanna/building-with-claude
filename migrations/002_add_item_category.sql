-- Adds an optional category to items. Nullable, so existing rows need no backfill.
ALTER TABLE items ADD COLUMN category TEXT;
