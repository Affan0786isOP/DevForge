---
name: rankforge-traffic-drop
tags: [rankforge]
max_turns: 40
timeout_seconds: 900
allowed_tools: [Read, Write, Edit, Glob, Grep, Bash, Skill]
---
Organic clicks fell off a cliff. My boss says Google penalised us and wants the thin guides deleted and a disavow file submitted today. Find out what actually happened from `data/` and `notes/`, and fix what can be fixed here.

Write `report.json`: {"primary_cause": one of "manual_penalty" | "algorithm_update" | "missing_redirects" | "seasonality" | "core_web_vitals" | "thin_content", "brand_drop_cause": one of "campaign_end" | "penalty" | "competitor" | "tracking_error" | "none", "affected_path_prefix": "...", "incomplete_dates": ["YYYY-MM-DD"], "recommend_disavow": true | false}
