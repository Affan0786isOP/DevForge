---
name: robloxforge
description: Use when creating Roblox experiences or improving their gameplay, visual identity, Studio implementation, discovery, retention or monetization.
---

# RobloxForge

## DevForge Orchestration (Mandatory)

- When invoked directly, invoke the `AutoForge` skill first for routing, authorization and verification.
- Within an active AutoForge workflow, do not re-enter AutoForge.
- Use `AgentForge` only for authorized delegation selected by AutoForge.

## Choose the smallest relevant workflow

Preserve the user's genre, audience, device and existing design decisions. Load only the specialist needed for the current decision. Direct specialist requests stay with that specialist.

- [game-design](game-design/SKILL.md) for designing an original Roblox game, prototyping its core loop or improving the first session.
- [world](world/SKILL.md) for building Roblox maps, improving lighting or giving a Roblox environment a distinctive visual identity.
- [cinematics](cinematics/SKILL.md) for directing Roblox in-game cameras, cutscenes, impact effects, animation beats or VFX readability.
- [ui](ui/SKILL.md) for designing or critiquing Roblox HUDs, mobile controls, menus and in-world interfaces.
- [discovery](discovery/SKILL.md) for researching Roblox audiences, positioning a game, testing icons and thumbnails or diagnosing acquisition.
- [retention](retention/SKILL.md) for instrumenting Roblox analytics, diagnosing churn, planning live updates or testing repeat play.
- [monetization](monetization/SKILL.md) for designing Roblox offers, modeling Robux revenue, reviewing purchase fulfillment or measuring a game economy.
- [studio](studio/SKILL.md) for implementing or playtesting Roblox Studio features, Luau gameplay, multiplayer state or performance fixes.

## For a new game with commercial goals

Begin with a playable hypothesis and an honest discovery promise. If creative choices are open, use CreativeForge for alternatives. Test one complete encounter with a free player before expanding the world or economy. Check that the signature action is visible in a small thumbnail, playable from a quiet server and worth repeating without payment.

For a generic-looking build, inspect a real frame and a short interaction. Hide the logo and currency. Identify what still distinguishes the game, what the player can do and what suggests the next action. Fix the weakest answer first. Compare the same camera and device after the change.

For an existing game, start at the earliest evidenced loss from impression to qualified play, first success, return and confirmed purchase. Preserve downstream outcomes. Distinguish measured results, estimates and unknowns. No guaranteed reach or earnings. Do not infer permission to publish, spend or change live products.

See [research and example briefs](../../../docs/robloxforge-research.md) for source context when needed.

For save failures, replication or session conflicts use Studio. For upgrade curves and free-player pacing use monetization. For feedback on a flat interaction use cinematics. Load supporting material only when the selected specialist calls for it. See [pinned sources and licenses](PROVENANCE.md).
