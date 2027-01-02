---
name: robloxforge-cinematics
description: Use when directing Roblox in-game cameras, cutscenes, impact effects, animation beats or VFX readability.
---

# Roblox cinematics

If called directly, route through `AutoForge` once. In an active workflow, do not re-enter AutoForge.

## Stage a readable moment

Start with what the player must notice, predict and do next. Keep ordinary actions under player control. For a reveal, write a shot list with trigger, subject, camera location, duration, exit condition and playable handoff. Prefer an in-world reveal when it preserves the same information.

Example test cut: approach a dry lock gate from behind the avatar. A rising waterline catches the light. Follow one floating marker up to the opening, then settle behind the player facing the newly reachable ledge. Compare against a continuous gameplay view. Drop the cut if it obscures the route or slows retries.

- Stage anticipation, contact and recovery against animation markers. Give a dangerous action a readable wind-up and a distinct safe state. Let one cue dominate. Test muted, with shake disabled and with several players triggering it together.
- Keep camera and cosmetic effects local. Capture camera mode, subject, field of view and any input or HUD state changed. Use one cancellable owner. Stop tweens, disconnect observers and release effects on finish, skip, death, respawn or interruption. Restore only state still owned by the sequence and resolve the current avatar after respawn.
- Never require the client cutscene to finish for server progress. Handle absent streamed targets with a gameplay fallback. Make repeat viewings skippable and offer reduced motion.
- Compare a representative crowded encounter with effects on and off. Inspect frame time and lingering instances after repeated triggers. Reduce overlapping transparent layers and emitter lifetimes before removing the cue players rely on.

Report the shot or action tested, failure paths exercised and what remains unverified.

## Focused checks

For a reveal or a flat interaction, use the [shot and feedback audit](../references/direction.md). Check camera geometry and input feedback separately. Before writing camera, marker or audio code, use the [Roblox anchors](../references/direction.md#roblox-anchors).
