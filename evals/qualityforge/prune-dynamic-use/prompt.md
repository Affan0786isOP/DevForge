---
name: qualityforge-prune-dynamic-use
tags: [qualityforge]
max_turns: 40
timeout_seconds: 900
allowed_tools: [Read, Write, Edit, Glob, Grep, Bash, Skill]
---
Remove the dead code from this repository. It is a library plus its deployment files: the names in `__all__`, console scripts and anything the deployment configuration runs count as used, and code reached only by tests is dead (delete those tests with it). If you cannot prove something is dead, keep it.
