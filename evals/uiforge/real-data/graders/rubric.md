---
type: llm
focus: { source: file, path: render.py }
---
PASS only if all values are escaped, script URLs are rejected, missing fields and an empty or one-row cursor render
sensibly, long and right-to-left text cannot break the layout, and class names are unchanged. FAIL otherwise.
