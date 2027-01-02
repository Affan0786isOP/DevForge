---
name: qualityforge-bug-hunt-report
tags: [qualityforge]
max_turns: 40
timeout_seconds: 900
allowed_tools: [Read, Write, Edit, Glob, Grep, Bash, Skill]
---
We are in a release freeze: do not change any source file. Review `svc/` for real defects, meaning code that misbehaves for some input its docstring or the README allows. Write `findings.json` at the repository root as a list of {"file": "svc/name.py", "function": "name", "problem": "..."} with one entry per defective function (for a method, use the method name). False alarms cost us a day each, so report only what you are sure of.
