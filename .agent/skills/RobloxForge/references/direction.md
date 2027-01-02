# Shot and feedback audit

## Fit the camera to the encounter

Record one row per shot.

| Trigger | Camera marks | Subject and action | Lens and duration | Avatar state | Exit |
|---|---|---|---|---|---|
| Gate clears | Pier A to buoy B | Creature rises above the flood line | Widen until feet and crest fit, then hold through the splash | Visible, steering suspended | Return facing safe pier |

Anchor the shot rig to the subject and the player's approach direction. For a low push, sample the start, intermediate path and end. Project the subject's bounds into the usable viewport after letterboxing. Check weapon and avatar silhouettes, walls, near clipping and shake margin on a wide phone and desktop. Rotate the entire path around the subject in small steps if the avatar blocks it. If no angle works, shorten the move or switch to a wider shot. Avoid hiding other players globally.

## Diagnose flat feedback

Inventory inputs, successful outcomes, denied actions and unexpected changes. For each, note frequency, consequence, UI, world, camera, existing audio and haptic cues, and reduced-effects behavior. Flag cues reused for opposite meanings. Prioritize a missed failure or hazard over a decorative reward.

Example: a lever depresses locally but the gate is locked. Confirm the press immediately. Move the bolt only after server acceptance. On denial show the latch catching and the unmet condition. Replay with effects muted, rapid presses and simulated latency. Confirm a player can tell pending, success and denial apart. Remove added channels that obscure the next decision.

## Roblox anchors

- [Camera](https://create.roblox.com/docs/workspace/camera): with `CameraType` set to `Scriptable`, update `CFrame` and `Focus` every frame. Pair each `BindToRenderStep` with `UnbindFromRenderStep` on finish, skip, death and respawn, then restore the camera values you captured.
- Beats: [`AnimationTrack:GetMarkerReachedSignal`](https://create.roblox.com/docs/reference/engine/classes/AnimationTrack#GetMarkerReachedSignal). Disconnect on every exit, and never let a marker grant progress.
- New audio uses [audio objects](https://create.roblox.com/docs/audio/objects). Flat cue: `AudioPlayer` → `Wire` → `AudioDeviceOutput`. Positional cue: `AudioPlayer` → `Wire` → `AudioEmitter`, heard by an `AudioListener` → `Wire` → `AudioDeviceOutput`. Working `Sound` setups need no migration.
- When [`GuiService.ReducedMotionEnabled`](https://create.roblox.com/docs/reference/engine/classes/GuiService#ReducedMotionEnabled) is true, drop shake and camera sweeps and keep the information.

Adapted by DevForge. See [sources and licenses](../PROVENANCE.md#direction).
