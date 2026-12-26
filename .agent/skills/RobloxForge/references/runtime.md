# Luau runtime and replication

Adapted by DevForge from [GameDev's Luau and networking skills](../PROVENANCE.md#runtime). The replication section is an excerpt.

Inspect the Rojo project and package manifests, script location and RunContext. Follow existing strictness and module boundaries. A required module caches state per execution context. Do not rely on a client and server sharing that cache. Configure new instances before parenting, and tie subscriptions to the lifetime of the owning screen or character.

## Replication, streaming, and prediction

- With instance streaming, a valid server Instance may not exist on a client. Send a stable ID and
  tolerate absence; do not wait forever for optional streamed content.
- Make each unreliable sample self-contained and add a sequence number or timestamp so receivers
  drop older arrivals. Never split one required transition across several unreliable messages.
- Without Server Authority, predict only latency-sensitive, reversible presentation. Tag client
  commands with a sequence ID; the server returns authoritative state plus an acknowledgement and
  the client corrects smoothly. Prediction never awards damage, currency, inventory, or progression.
- Network ownership makes a client responsive but lets it influence physics. Ownership is not
  authorization: validate consequences on the server.

Test a late join, reversed sample order, a missing streamed target and a rejected prediction. Record the authoritative result and both client views. A visual correction must never duplicate a reward.
