---
name: uiforge-real-data
tags: [uiforge]
max_turns: 40
timeout_seconds: 900
allowed_tools: [Read, Write, Edit, Glob, Grep, Bash, Skill]
---
The team directory looked fine in the demo and broke with real customer data (docs/data.md). Harden `render.py` and `styles.css` so it survives real data. Keep the function names and class names; our tests and theme use them.
