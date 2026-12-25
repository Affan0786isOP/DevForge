---
name: robloxforge-studio
description: Use when implementing or playtesting Roblox Studio features, Luau gameplay, multiplayer state or performance fixes.
---

# Roblox studio

## DevForge Orchestration (Mandatory)

- When invoked directly, invoke the `AutoForge` skill first for routing, authorization and verification.
- Within an active AutoForge workflow, do not re-enter AutoForge.
- Use `AgentForge` only for authorized delegation selected by AutoForge.

## Establish the editing path

Identify the target place, existing Luau conventions and whether Studio, Rojo or another sync process owns each file or instance. Avoid edits that the next sync will overwrite. If connected, inspect the active place and available tools before writing. The [official Studio plugin](https://github.com/Roblox/roblox-studio-agent-plugin) is optional. Without Studio, run available static checks and provide exact pending Play steps.

## Build one observable slice

Trace one input through client intent, server validation, state change and replicated feedback. Keep rewards, inventory and progression authoritative on the server. Check payload types, finite ranges, ownership, distance, rate and current phase. Never accept a client-supplied reward amount. Handle late joins from a state snapshot. Cancel old character connections, timers and effects on replacement.

Example: for a shared lighthouse, the client requests a direction. The server checks that the player operates this lamp and limits rotation speed. Clients render the accepted angle. Crossing credit comes from server-observed route state. Test a second operator and a player joining mid-sweep.

## Verify in increasing scope

1. Run the project's existing type, lint and test commands where available. Keep live data separate from test fixtures.
2. Play solo from fresh spawn, then with two clients. Compare both views and server output. Exercise repeated input, death, reconnect and an absent streamed target. Confirm one reward and no stale UI.
3. Repeat the busiest interaction and compare frame time, memory and active instances before and after cleanup. Name the device or emulator and graphics settings. A desktop emulator cannot establish physical phone performance.

Return expected versus observed behavior and unresolved risks. Keep publishing and production data changes separate from local verification.

## Focused checks

When connecting to Studio, if `list_roblox_studios` is available, match the requested place and retain its `studio_id`. Resolve ambiguity before editing. An empty list calls for checking the open place and MCP setting. A missing tool calls for an offline verification plan. Reconfirm the target after reconnecting. Use Studio's built-in skill lookup when available for version-specific behavior.

- For Luau and multiplayer changes follow the [runtime and replication checks](../references/runtime.md).
- For saving, loading and migrations follow the [persistence checks](../references/persistence.md).
- For each reproducible issue use the [playtest finding record](../references/finding-format.md). Keep severity separate from scheduling priority. Retest the first divergent step on the same build conditions before closing.
