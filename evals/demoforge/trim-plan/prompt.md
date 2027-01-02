---
name: demoforge-trim-plan
tags: [demoforge]
max_turns: 40
timeout_seconds: 900
allowed_tools: [Read, Write, Edit, Glob, Grep, Bash, Skill]
---
Our last trailer had frozen and black frames at the joins and cuts that landed in the wrong place. Fix `build_commands` in `edit/build.py` so every cut is frame-accurate and the joined file plays cleanly. Keep the signature. We cannot run ffmpeg here; we will review the commands.
