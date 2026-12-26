# Event selection and reconciliation

Choose the question before the event. Check the current [AnalyticsService API](https://create.roblox.com/docs/reference/engine/classes/AnalyticsService) for availability and signatures.

| Question | Server event | Boundary |
|---|---|---|
| Where do new players abandon a fixed introduction? | LogOnboardingFunnelStepEvent | First completion of each numbered milestone |
| Where does a repeated crafting attempt fail? | LogFunnelStepEvent | Fresh session ID per attempt, stable across its steps |
| Which optional path comes next? | LogJourneyEvent when supported | One journey ID across unordered nodes |
| Where did coins go? | LogEconomyEvent | Confirmed source or sink with positive amount and balance after |
| How long did aiming take? | LogCustomEvent | One numeric duration in a consistent unit |

Example fixture: start at 100 coins, earn 20 and spend 35. Expect a source ending at 120 and a sink ending at 85. Retry the same transaction and expect no second deduction or duplicate success event. Record rejected attempts separately. Keep logging outside retryable storage callbacks.

Check event intent with a local spy, then verify ingestion separately in an authorized published test experience using dashboard events. A Studio trace proves only that the call was attempted. Keep field values bounded and never send private player information.

Adapted by DevForge. See [sources and licenses](../PROVENANCE.md#events).
