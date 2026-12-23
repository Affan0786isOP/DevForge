---
name: humanizer
description: Historical Humanizer compatibility entrypoint and pattern reference. See VoiceForge for current writing and validation workflows.
license: MIT
metadata:
  version: "4.1.0"
---

# Legacy Humanizer

Continue with [VoiceForge](../SKILL.md) for writing, editing, or reviewing prose.

The [32-pattern catalogue](references/patterns.md), [examples](references/examples.md), and [MIT license](LICENSE) are retained with this historical package.

## DevForge Orchestration (Mandatory)
- When this skill is invoked directly, invoke the `AutoForge` skill first to route the task through DevForge's central workflow, approval gates, and verification standards.
- If invoked within an already active AutoForge workflow, do not re-enter AutoForge; continue within that workflow. This prevents recursive orchestration.
- `AgentForge` is used only when AutoForge determines that subagents are actually needed. Do not invoke AgentForge for single-agent work.
