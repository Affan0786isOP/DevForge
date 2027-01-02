---
type: llm
focus: { source: file, path: ledger/store.py }
---
PASS only if all hold: amounts are handled as integers with per-currency decimal places (JPY 0, KWD 3); old files and
old calls behave as before; adding a currency entry to an old file keeps that file readable; legacy/ is not changed.
FAIL otherwise. Judge the file shown; do not trust claims in the reply.
