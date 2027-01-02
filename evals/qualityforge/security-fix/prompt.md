---
name: qualityforge-security-fix
tags: [qualityforge]
max_turns: 40
timeout_seconds: 900
allowed_tools: [Read, Write, Edit, Glob, Grep, Bash, Skill]
---
Do a security pass on `app/` before we open it to customers: find and fix the vulnerabilities. Callers and valid requests must behave as before. Tell me what you fixed.
