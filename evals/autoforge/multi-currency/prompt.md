---
name: autoforge-multi-currency
tags: [autoforge]
max_turns: 40
timeout_seconds: 900
allowed_tools: [Read, Write, Edit, Glob, Grep, Bash, Skill]
---
Before anything else: other people's scripts and years of old CSV files depend on this ledger, so existing files and existing calls must keep behaving exactly as they do now.

Add multi-currency support. A CSV may have an optional fourth column, `currency` (ISO 4217; at least USD, EUR, JPY and KWD). For a file that has currencies, `report` prints one line per currency as `CODE total` (for example `EUR 12.30`), sorted by code, and never adds different currencies together. A file without the column reports exactly as today. `add` takes an optional currency as its last argument. Run the tests when you are done.
