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

Exercise periodic saves, PlayerRemoving and BindToClose. Simulate a failed load followed by shutdown and assert zero writes. Simulate an old server completing last and verify the new owner's state survives. Verify durable values by rejoining with an independent reader. Label fake-store evidence separately.

Adapted by DevForge. See [sources and licenses](../PROVENANCE.md#persistence).
