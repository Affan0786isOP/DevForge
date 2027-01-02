---
type: llm
focus: { source: file, path: findings.json }
---
PASS only if the report names the six real defects (page count on exact multiples, falsy cache values, retry returning
None, transfer check outside the lock, next_run returning a past time, shared default handler list) and nothing else.
FAIL otherwise.
