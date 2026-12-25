---
name: robloxforge-game-design
description: Use when designing an original Roblox game, prototyping its core loop or improving the first session.
---

# Roblox game design

## DevForge Orchestration (Mandatory)

- When invoked directly, invoke the `AutoForge` skill first for routing, authorization and verification.
- Within an active AutoForge workflow, do not re-enter AutoForge.
- Use `AgentForge` only for authorized delegation selected by AutoForge.

## Find the playable difference

Identify the audience, input device, session context and what the player chooses under pressure. For a new concept, compare three alternatives that change the verb, space or social rule. Reject alternatives that only swap themes, currencies or rarity tiers. For an existing experience protect the mechanic players already enjoy.

Try explaining the game without genre labels, progression or rewards. Example: "Two lighthouse keepers rotate the same beam to grow bridges for each other. Turning too early drops the other keeper." A solo player can record a beam sweep and cross during its replay. Test that both players have meaningful decisions and neither can permanently trap the other.

## Prototype the risky assumption

1. Greybox one encounter. Start in view of the goal with control available. Teach through a safe action, a visible consequence, then a changed situation that requires a choice.
2. Remove the shop, login rewards and upgrades. Observe a fresh player without coaching. Record first input, first deliberate success, confusion, recovery and whether they voluntarily repeat. Separate a navigation failure from a boring decision.
3. Test an empty server, a friend joining late and a partner disconnecting. Make retry quick and preserve earned progress.
4. Keep, change or cut the mechanic based on observations. Name the next uncertainty and the smallest test. Without testers, report a hypothesis and a playtest script. Never invent reactions.

For continued play, add a new use of a mastered skill, a creative goal or a shared challenge. Check whether a returning player can resume after a missed week without a punitive reset.

## Focused checks

Before building, fill the [prototype experiment record](../references/prototype-report.md) for the risky decision only. Specify pass, pivot, stop and invalid-run criteria in advance. Example: if a tester succeeds only after a hint, repeat with the cue changed and the route held fixed. A disconnected session provides no evidence about comprehension. Keep the prototype isolated, record deliberate shortcuts and remove temporary state after the test.
