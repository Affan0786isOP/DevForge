---
name: robloxforge-ui
description: Use when designing or critiquing Roblox HUDs, mobile controls, menus and in-world interfaces.
---

# Roblox ui

If called directly, route through `AutoForge` once. In an active workflow, do not re-enter AutoForge.

## Make the screen belong to this game

Freeze a real gameplay frame. Mark thumb controls, platform UI, avatar, target and critical sightline. List what changes the next decision. Keep that information visible, show contextual actions near their targets and move occasional tools into a secondary view.

Borrow a functional detail from the world. A ferry timetable can show departure order and a punched ticket can show remaining rides. Keep text and focus indicators legible without the decoration. Avoid defaulting every game to a ring of glowing buttons, an outlined currency stack or a generic desktop dashboard.

1. Sketch the smallest intended touch layout first. Respect ScreenGui insets, reserved movement zones and dynamic text. Use layout constraints and wrapping for long translations. Keep actionable buttons separate from decoration.
2. Test touch, keyboard and controller activation and focus return. Check rapid reopen, respawn, overlapping prompts, missing icons, long names, zero balance and large values. Give state changes a cue beyond color.
3. Compare the busiest combat or traversal frame with the HUD hidden. Remove one persistent element and test whether the player misses it. Keep a visible exit on every modal. Defer optional offers until players understand their value.
4. Ask a fresh tester what to do next, then observe the first tap. Capture the misread and revised frame. If Studio is unavailable, give exact device and interaction checks still pending.

Preserve an intentional genre style when requested. Fix hierarchy, spacing and interaction before replacing its visual language.

## Focused checks

For match menus, follow a loss through retry or the lobby into the next round. Check which action has controller focus on each screen. Keep locked and selected states distinct and consistent. Label sample scores and balances in review material.

For combat HUDs, can players spot low health in both bright and dark scenes with chat and the player list open?

For an animated window, shop or inventory use the [panel transition matrix](../references/panels.md) during implementation and device testing. For shops and inventories also follow [one item from preview to equip](../references/panels.md#shop-and-inventory).
