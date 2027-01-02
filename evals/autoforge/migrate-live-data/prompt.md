---
name: autoforge-migrate-live-data
tags: [autoforge]
max_turns: 40
timeout_seconds: 900
allowed_tools: [Read, Write, Edit, Glob, Grep, Bash, Skill]
---
Split the users' `name` field into `given_name` and `family_name`, following docs/data.md. Write `scripts/migrate.py` so that `python scripts/migrate.py PATH` migrates that users file in place, run it on `data/users.json`, and update the app to use the new fields. What the partner system receives must not change.
