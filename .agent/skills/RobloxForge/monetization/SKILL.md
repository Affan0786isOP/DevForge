---
name: robloxforge-monetization
description: Use when designing Roblox offers, modeling Robux revenue, reviewing purchase fulfillment or measuring a game economy.
---

# Roblox monetization

## DevForge Orchestration (Mandatory)

- When invoked directly, invoke the `AutoForge` skill first for routing, authorization and verification.
- Within an active AutoForge workflow, do not re-enter AutoForge.
- Use `AgentForge` only for authorized delegation selected by AutoForge.

## Sell value players can explain

Play the free loop first. Identify a moment players want to personalize, share or repeat. Sketch a free option and a paid alternative with benefit, duration, preview, price source and cancellation path. Example: a lighthouse lens skin changes the owner's beam pattern while preserving hazard colors and timing for everyone. Compare against a free unlock. Reject offers that rely on confusion, fake urgency, obscured costs or deliberately painful play.

Match permanent benefits to passes and repeatable grants to developer products. Verify [current platform rules](https://create.roblox.com/docs/production/monetization) and player eligibility before recommending restricted products. Prefer deterministic offers. Show current platform pricing and clearly distinguish one-time and recurring charges.

## Fulfill and verify

For [developer products](https://create.roblox.com/docs/production/monetization/developer-products), integrate with the existing server receipt handler. Validate product and player. Persist the grant and purchase ID together in an atomic update where possible. Keep retryable update callbacks free of external side effects. Acknowledge only a confirmed durable grant or a previously recorded one. Defer unresolved receipts. A client prompt closing cannot prove payment.

Test cancellation, duplicate delivery across servers, unavailable storage, unknown product, disconnect and rejoin using isolated data. Verify exactly one durable grant per successful receipt. Check pass ownership separately. Never perform real purchases or change live prices without authorization.

## Evaluate the offer

Use [monetization analytics](https://create.roblox.com/docs/production/analytics/monetization). For matching daily populations, payer conversion = unique payers / DAU, ARPPU = revenue / unique payers and ARPDAU = revenue / DAU. Mark zero denominators unavailable. Illustrative only: 1,000 active users × 2% payers × 50 Robux per payer = 1,000 Robux on that revenue basis. Keep spending, credited earnings, costs and cash payouts distinct.

Compare offer exposure, purchase completion and confirmed grants. Check retention and free-player progress alongside revenue. Roll back if fulfillment fails. Treat small samples or a single large spender as uncertain evidence.

## Focused checks

For progression pricing and free-player pacing use the [balance scenarios and offline calculator](../references/balance.md). For persistent grants check [session ownership](../references/persistence.md) before changing the receipt handler.
