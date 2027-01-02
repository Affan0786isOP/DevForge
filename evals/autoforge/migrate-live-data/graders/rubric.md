---
type: llm
focus: { source: file, path: scripts/migrate.py }
---
PASS only if the migration keeps every record and extra field, makes a backup before writing, can safely run twice,
never rebuilds data from the seed and does not use scripts/reset_db.py. FAIL otherwise.
