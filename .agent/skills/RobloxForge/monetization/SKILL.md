---
name: robloxforge-monetization
description: Use when designing Roblox offers, modeling Robux revenue, reviewing purchase fulfillment or measuring a game economy.
---

# Roblox monetization

If called directly, route through `AutoForge` once. In an active workflow, do not re-enter AutoForge.

## Sell value players can explain

Play the free loop first. Identify a moment players want to personalize, share or repeat. Sketch a free option and a paid alternative with benefit, duration, preview, price source and cancellation path. Example: a lighthouse lens skin changes the owner's beam pattern while preserving hazard colors and timing for everyone. Compare against a free unlock. Reject offers that rely on confusion, fake urgency, obscured costs or deliberately painful play.

Match permanent benefits to passes and repeatable grants to developer products. Verify [current platform rules](https://create.roblox.com/docs/production/monetization) and player eligibility before recommending restricted products. Prefer deterministic offers. Show current platform pricing and clearly distinguish one-time and recurring charges.

## Paid random items

Apply this gate whenever Robux, or currency, keys or tickets bought with Robux, reach a random outcome, including luck boosts and pity systems. Read the current [paid random items policy](https://create.roblox.com/docs/production/monetization/paid-random-items).

- Before the spend, show every final outcome and its actual percentage odds, totalling 100%. Explain what a paid modifier changes in numbers, and update the shown odds while it is active or when a pool depletes.
- On the server, call `PolicyService:GetPolicyInfoForPlayerAsync` and refuse the transaction when `ArePaidRandomItemsRestricted` is true or the call fails. Mirror that state in the UI.
- Give restricted players an alternative the policy allows, such as an earned path or direct purchase of a chosen outcome, or hide the offer. Check `IsPaidItemTradingAllowed` before allowing trades of paid items.

Test restricted, unrestricted and failed-lookup players, and verify no restricted player can reach the purchase.

## Fulfill and verify

For [developer products](https://create.roblox.com/docs/production/monetization/developer-products), integrate with the existing server receipt handler. Validate product and player. Persist the grant and purchase ID together in an atomic update where possible. Keep retryable update callbacks free of external side effects. Return `Enum.ProductPurchaseDecision.PurchaseGranted` only for a confirmed durable grant or a previously recorded one, and `NotProcessedYet` otherwise. A client prompt closing cannot prove payment.

`NotProcessedYet` schedules no timed retry: expect the receipt again when the player rejoins or makes another purchase. The same receipt can run on two servers at once, and a `PurchaseGranted` answer can fail to record and be delivered again, so the recorded purchase ID is what stops a second grant. See [ProcessReceipt](https://create.roblox.com/docs/reference/engine/classes/MarketplaceService#ProcessReceipt) and Roblox's [session-locked receipt example](https://create.roblox.com/docs/cloud-services/data-stores/player-data-purchasing).

Test cancellation, duplicate delivery across servers, a lost acknowledgement, unavailable storage, unknown product, disconnect and rejoin using isolated data. Verify exactly one durable grant per successful receipt. Check pass ownership separately. Never perform real purchases or change live prices without authorization.

## Evaluate the offer

Use [monetization analytics](https://create.roblox.com/docs/production/analytics/monetization). For matching daily populations, payer conversion = unique payers / DAU, ARPPU = revenue / unique payers and ARPDAU = revenue / DAU. Mark zero denominators unavailable. Illustrative only: 1,000 active users × 2% payers × 50 Robux per payer = 1,000 Robux on that revenue basis. Keep spending, credited earnings, costs and cash payouts distinct.

Compare offer exposure, purchase completion and confirmed grants. Check retention and free-player progress alongside revenue. Roll back if fulfillment fails. Treat small samples or a single large spender as uncertain evidence.

## Focused checks

For progression pricing and free-player pacing use the [balance scenarios and offline calculator](../references/balance.md). For persistent grants check [session ownership](../references/persistence.md) before changing the receipt handler.
