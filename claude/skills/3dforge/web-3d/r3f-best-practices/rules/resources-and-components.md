# R3F resources and component patterns

Keep expensive resource identities stable and respect R3F disposal semantics. Shared objects may require explicit ownership/dispose handling. Use JSX for managed scene objects and primitives only when integrating externally created objects. Keep component boundaries aligned with update frequency; memoize only where measured. Validate Suspense, loading/error behavior, and canvas sizing.
