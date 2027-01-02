# Delegation and Task Decomposition

## Validate the approved delegation
Confirm that the selected outcome still benefits from separate agent contexts and that the current environment can support the required work.

Check task independence, context isolation, specialization, verification cost, latency, risk, permissions, and available tools. Do not dispatch without the required capability.

Do not equate task count with parallelism. Dependent tasks form a sequence, not a parallel batch.

## Decompose
Write each brief using the [shared handoff contract](handoff-contracts.md).

Prefer independently verifiable vertical slices over arbitrary file-count splits.

## Dependency map
Classify work as:
- **Independent:** no prerequisite output or shared mutable resource; read-only work may launch together; concurrent writers need confirmed host support and isolation.
- **Sequential:** later work requires an earlier result.
- **Shared-resource:** tasks touch the same files, APIs, data, or environment; assign one owner or serialize.
- **Exploratory:** bounded discovery informs decomposition; complete it before implementation.
- **Integration:** coordinator-owned reconciliation of completed slices.

Keep architecture, scope changes, and final acceptance with the coordinator unless explicitly delegated.

## Ownership and batch size
One worker owns each mutable path/resource at a time. A worker may return a proposal for a shared file without applying it. Start with the smallest useful worker set; account for context/tool quotas, review capacity, and integration overhead. Do not dispatch more tasks than can be supervised.

## Re-plan triggers
Revisit decomposition when hidden dependencies, shared writes, architectural ambiguity, unavailable capabilities, repeated failures, or changed requirements appear. Update briefs and ownership before dispatch; return material changes to AutoForge when they alter the approved dispatch decision.
