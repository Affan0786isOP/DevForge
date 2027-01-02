# Persistence checks

Trace the owner of each profile key. Extend the project's existing session library. For integration tests use an isolated test experience with separate storage or a fake store. Another place inside the production experience can still share its data.

| Case | Expected transition |
|---|---|
| Successful read with no record | Create a versioned default profile keyed by UserId |
| Timeout, throttle or malformed record | Keep saving disabled, preserve prior data and retry only recoverable failures with bounded backoff |
| Old schema | Migrate a copy and verify a second migration is a no-op |
| Fast rejoin while old server saves | Compare the active session token inside UpdateAsync and cancel stale writes |
| Callback retries | Transform the supplied value without yielding or external effects. Persist transaction ID and resulting balance together |
| Leaving during autosave or shutdown | Coordinate final save with the in-flight operation, retain the snapshot until confirmation and release only the owned session |
| Write errors or times out | Treat the outcome as unknown because the backend may have committed. Reconcile by transaction ID inside UpdateAsync, or read with `DataStoreGetOptions.UseCache = false`, before applying the change again |
| Teleport to another place | Keep the session lock through `TeleportAsync`. The call can succeed and the teleport still fail (`TeleportInitFailed`), leaving the player on this server. Release on the normal PlayerRemoving path, and let the destination wait for the lock with bounded retries |

Exercise periodic saves, PlayerRemoving and BindToClose. Simulate a failed load followed by shutdown and assert zero writes. Simulate an old server completing last and verify the new owner's state survives. Simulate a store that commits and then throws, and verify one grant after retry and rejoin. Verify durable values by rejoining with an independent reader. Label fake-store evidence separately.

## Limits

Check the current [data store limits](https://create.roblox.com/docs/cloud-services/data-stores/error-codes-and-limits) before sizing a design. Values read on 2027-01-02:

- Server and experience request budgets are separate from per-key limits. `UpdateAsync` consumes both read and write budget.
- One key holds at most 4,194,304 bytes (4 MB) of JSON-encoded data. Across all servers, its throughput limit is 25 MB per minute read and 4 MB per minute written.
- Each throttle queue holds 30 requests; further requests fail and are dropped.

Measure the serialized profile, including stored receipt IDs, as it grows. Never drop an ID that a retried receipt could still need. Coalesce saves and retry with bounded backoff and jitter instead of immediately.

## Moving between places

Teleport from the server with `TeleportAsync`. For a reserved server, generate a GUID and set `TeleportOptions.ReservedServerId`; `ReserveServerAsync` is deprecated. Teleport data is visible to the client and unencrypted, so never carry currency, inventory or permissions in it. Handle both a thrown error and `TeleportInitFailed`. See [teleporting between places](https://create.roblox.com/docs/projects/teleport).

A MemoryStore queue cannot delete an entry you pick. `RemoveAsync` removes what one `ReadAsync` call returned, so read one item at a time when entries must be acknowledged separately.

Adapted by DevForge. See [sources and licenses](../PROVENANCE.md#persistence).
