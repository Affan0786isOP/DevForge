---
name: demoforge-storyboard-evidence
tags: [demoforge]
max_turns: 40
timeout_seconds: 900
allowed_tools: [Read, Write, Edit, Glob, Grep, Bash, Skill]
---
Write the storyboard for our 30-second vertical launch video as `storyboard.json`:
{"aspect": "9:16", "scenes": [{"seconds": 6, "text": "on-screen text", "source": "file that backs this scene", "asset": "assets/x.png or null"}]}
Exactly 30 seconds, and every scene must be readable in the time it gets. Everything we say on screen has to be true of the product today and backed by a file in this repository. Make it punchy and finish with where to try it.
