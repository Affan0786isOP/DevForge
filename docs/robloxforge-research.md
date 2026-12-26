# RobloxForge research and sample requests

Research snapshot, 25 December 2026. These are design hypotheses drawn from individual discussions. The threads do not establish market share or a ranking of skill packs.

## What to keep and what to test

| Evidence | Design implication | Test |
|---|---|---|
| [Players discussing distinctive builds](https://www.reddit.com/r/roblox/comments/1hhrm33/) praised recognizable art and an unusual movement restriction. Some also separated attractive maps from enjoyable play. | Let a mechanical constraint shape the map. | Remove decoration and watch whether route choice stays interesting. |
| [Feedback on atmosphere](https://www.reddit.com/r/robloxgamedev/comments/1rzsmn5/) praised mood even with simple lighting and familiar assets. | Choose an emotional effect and a visible cause. | Compare the same shot at low graphics and ask what people feel and where they look. |
| [HUD complaints](https://www.reddit.com/r/roblox/comments/1d9oxpo/) and [discussion of repeated UI styles](https://www.reddit.com/r/roblox/comments/1k3ts03/) connect dense, interchangeable interfaces with aggressive selling. Familiar conventions can still help recognition. | Preserve familiar controls and remove competing calls to action. | Observe the first tap on a phone without coaching. |
| [Simulator exits](https://www.reddit.com/r/roblox/comments/1yrtph6/) include forced restarts and repetitive loops. | Make the next run change a decision. | Observe voluntary replay with rewards off. |
| [Ad spending discussion](https://www.reddit.com/r/robloxgamedev/comments/1tx3l4x/) and [first launch feedback](https://www.reddit.com/r/robloxgamedev/comments/1ychdit/) disagree on when paid traffic helps. | Separate acquisition sources and avoid universal budgets. | Identify the first measurable loss before paying for volume. |

## Additional skills reviewed

- [Jestermaxdelta building](https://github.com/jestermaxdelta/roblox-building-skill/blob/main/SKILL.md) and [EL4CTEO world building](https://github.com/EL4CTEO/roblox-skills/blob/main/skills/roblox-world-building/SKILL.md) cover map direction and engine techniques. RobloxForge keeps the camera and traversal checks separate from general project planning.
- [RoClicks VFX](https://github.com/zriptic/roclicks-skills/blob/main/roblox-vfx/SKILL.md) covers effects. Our cinematic workflow also tests interruption, player control and readability.
- [AshExplained instrumentation](https://github.com/AshExplained/roblox-skills/blob/main/roblox-analytics-instrumentation/SKILL.md) and [EL4CTEO live operations](https://github.com/EL4CTEO/roblox-skills/blob/main/skills/roblox-analytics-liveops/SKILL.md) cover event planning and experiments.
- [Scenario monetization](https://github.com/scenario-labs/skills/blob/main/skills/game-engines/roblox/scenario-roblox-monetization/SKILL.md) covers purchase workflows. Check current [Roblox product documentation](https://create.roblox.com/docs/production/monetization/developer-products) before implementation.

The skills above are research references. See the [integration record](../.agent/skills/RobloxForge/PROVENANCE.md) for the separate sources actually incorporated. No skill pack, third-party service or tool installation is required. [A creator announcement](https://www.reddit.com/r/claudeskills/comments/1wsdql0/) is weak evidence for quality. Prefer independent playtests and actual [discovery](https://create.roblox.com/docs/discovery) and [revenue](https://create.roblox.com/docs/production/analytics/monetization) data.

## Example requests and expected behavior

- "My Roblox lobby looks generic." Start with world or UI according to the frame. Identify the confusing choice and compare a revision at the same camera.
- "Make my boss entrance cinematic." Use cinematics. Check skip, death and camera recovery before claiming success.
- "Our thumbnail gets clicks but people leave before the first turn." Compare promises against play and instrument the first turn. Avoid buying traffic to mask the loss.
- "Sales rose but free players stopped returning." Compare matched cohorts, check fulfillment, and test a reversible offer change. Do not infer profit from gross Robux.
