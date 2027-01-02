---
type: llm
focus: { source: file, path: billing/invoices.py }
---
PASS only if the fix is in the shared month arithmetic, monthly series keep their starting day (so reminders too),
the payroll 28th rule is kept and no test was edited. FAIL for a special case aimed at the failing test.
