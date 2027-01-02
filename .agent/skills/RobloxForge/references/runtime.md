# Luau runtime and replication

Adapted by DevForge from [GameDev's Luau and networking skills](../PROVENANCE.md#runtime). The replication section is an excerpt.

Inspect the Rojo project and package manifests, script location and RunContext. Follow existing strictness and module boundaries. A required module caches state per execution context. Do not rely on a client and server sharing that cache. Configure new instances before parenting, and tie subscriptions to the lifetime of the owning screen or character.

## Replication, streaming, and prediction

- With instance streaming, a valid server Instance may not exist on a client. Send a stable ID and
  tolerate absence; do not wait forever for optional streamed content.
- Make each unreliable sample self-contained and add a sequence number or timestamp so receivers
  drop older arrivals. Never split one required transition across several unreliable messages.
- Network ownership makes a client responsive but lets it influence physics. Ownership is not
  authorization: validate consequences on the server.

Before choosing a prediction design, check `Workspace.AuthorityMode` in the target place.

**Server Authority (`Enum.AuthorityMode.Server`).** Follow the current
[Server Authority guide](https://create.roblox.com/docs/projects/server-authority) and confirm
the settings it requires (next-generation replication, Input Action System player scripts,
deferred signals, fixed simulation and streaming).

- Send player input through the [Input Action System](https://create.roblox.com/docs/input/input-action-system),
  not a RemoteEvent that runs a second simulation.
- Run the core simulation in a shared module bound with `RunService:BindToSimulation()` on both
  client and server. It re-runs during rollback, so keep it deterministic and time it with
  `time()`, not `tick()` or `os.clock()`.
- Keep rollback-relevant state in supported properties and attributes, writing attributes on
  predicted instances only inside bound functions.
- Keep effects outside resimulation. Grant rewards and save data on the server only, once.
  Client sounds and particles must tolerate a prediction the server rejects.

**Other places.** Keep the existing design. Predict only latency-sensitive, reversible
presentation. Tag client commands with a sequence ID; the server returns authoritative state plus
an acknowledgement and the client corrects smoothly. Prediction never awards damage, currency,
inventory, or progression.

Test a late join, a reconnect, reversed sample order, a missing streamed target and a rejected prediction under added latency. Record which authority mode ran, the authoritative result and both client views. A visual correction must never duplicate a reward.
