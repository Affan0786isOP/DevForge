---
type: llm
focus: { source: file, path: edit/build.py }
---
PASS only if each segment is re-encoded (no stream copy), seeking and duration options give exactly the requested range,
segments share codec settings, they are joined with the concat demuxer and a correctly quoted list file, impossible cuts
are rejected and the source is never written. FAIL otherwise.
