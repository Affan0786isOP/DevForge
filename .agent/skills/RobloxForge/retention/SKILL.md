---
name: robloxforge-retention
description: Use when instrumenting Roblox analytics, diagnosing churn, planning live updates or testing repeat play.
---

# Roblox retention

If called directly, route through `AutoForge` once. In an active workflow, do not re-enter AutoForge.

## Follow a player through the loop

Map one onboarding funnel using [Roblox funnel events](https://create.roblox.com/docs/production/analytics/funnel-events). Example: joined → control ready → aimed beam → completed crossing → started another route. Define the exact completion trigger, event owner, unique counting unit and reset rule. Track retries separately. Keep labels stable and exclude personal or free-form player data.

Roblox [completes skipped funnel steps automatically](https://create.roblox.com/docs/production/analytics/funnel-events#skipped-steps): logging only step 3 also counts steps 1 and 2. A dashboard funnel therefore cannot prove each step happened. Enforce order on the server, keep a raw trace of validated events, and compare it with the chart. Use [journey events](https://create.roblox.com/docs/production/analytics/journey-events) when paths branch.

Verify the sequence on success, failure, respawn, rejoin and duplicate callbacks. Distinguish a missing event from abandonment. For each step report unique entrants, completions and elapsed time. Example: 60 of 100 reach the bridge and 45 cross. Crossing completion is 75% among entrants and 45% overall. Investigate the earlier 40 losses first.

## Make returning worthwhile

- Segment by new versus returning players, device, acquisition source and version where sample size allows. Compare [D1 and D7 retention](https://create.roblox.com/docs/production/analytics/retention) only for cohorts old enough to return. Mark tiny or immature cohorts inconclusive.
- Pair the largest loss with an observed session. Test one explanation at a time. A confusing switch needs clearer feedback. A mastered route might need a new constraint, a partner role or a player-created challenge.
- For a live update, specify eligibility, exposure, baseline, primary outcome, guardrails, decision window and rollback. Check a new player and a returning player with an old save. Preserve access to earned rewards. Avoid punishing absences.
- Compare exposed and comparable unexposed players when possible. Check whether the lift survives after novelty fades. Include crashes, frame time, free-player progress and purchase complaints in the review.

Return one prioritized change with evidence, or the instrumentation needed to decide.

## Focused checks

Before writing event calls, use the [event selection and reconciliation guide](../references/events.md). For economy changes also compare [balance scenarios](../references/balance.md).
