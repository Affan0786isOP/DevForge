---
name: write-swift
description: Use when writing, reviewing or migrating Swift, or fixing concurrency errors, data races, hangs, retain cycles or performance. Covers value types, Swift 6 concurrency (@concurrent, actors, default isolation), some/any, API design, ARC, Swift Testing, macros and new language features.
---

# Write Swift

Modern Swift engineering standards, Swift 6 concurrency safety, and platform idioms.

## Check the toolchain first

Before giving concurrency advice or using a newer API, read these from the project instead of assuming them:

1. Compiler: `swift --version`, or the selected Xcode toolchain.
2. Language mode and `swift-tools-version`.
3. Per target: default actor isolation and upcoming features (`NonisolatedNonsendingByDefault`, Approachable Concurrency).
4. SDK and minimum deployment target. A feature can compile while its runtime support needs a newer OS.

| Feature | First compiler |
|---|---|
| `@concurrent`, `nonisolated(nonsending)`, default isolation, `InlineArray`, `Span` | 6.2 |
| `weak let`, `::` module selectors | 6.3 |
| Task cancellation shields, noncopyable `Continuation`, `~Sendable`, `@diagnose`, `anyAppleOS`, `borrow`/`mutate` accessors, `UniqueArray`, `Ref` | 6.4 |
| `mapKeyedValues` | 6.5, unreleased on 2027-01-02 |

Keep the project's settings and supported compiler. Type-check samples there before relying on them.

## When to Use & Routing

Load specialized reference files based on the task:

1. **Quick Reference & Syntax Index**
   - Compact reference table for value types, concurrency, `some`/`any` and testing, with links to the macro, ARC and syntax sections.
   - **Reference File:** Read [quick-reference.md](references/quick-reference.md).

2. **Data Modeling, Enums & Error Visibility**
   - Value types, explicit failure states, and avoiding premature reference types.
   - **Reference File:** Read [modeling-and-errors.md](references/modeling-and-errors.md).

3. **Swift 6 Concurrency, Sendable & Actors**
   - Structured concurrency, async let, task groups, actor reentrancy, `@MainActor`, and data race isolation.
   - **Reference File:** Read [concurrency.md](references/concurrency.md).

4. **Protocols, Generics & API Design**
   - Opaque return types (`some`) vs existential types (`any`), protocol design, and clear call-site naming.
   - **Reference File:** Read [protocols-and-generics.md](references/protocols-and-generics.md).

5. **Performance, Swift Testing & Swift 6 Migration**
   - ARC optimization, Swift Testing (`@Test`, `#expect`), and safe migration to Swift 6 complete concurrency checking.
   - **Reference File:** Read [performance-testing-and-migration.md](references/performance-testing-and-migration.md). Jump to [profiling](references/performance-testing-and-migration.md#9-performance--measure-then-choose), [testing](references/performance-testing-and-migration.md#11-testing--swift-testing-by-default) or [migration](references/performance-testing-and-migration.md#16-migrating-an-existing-codebase-to-swift-6). Instruments, `os.Logger` and Xcode settings apply to Apple tooling only.

## Core Universal Invariants
1. **Value Types First:** Model state with structs and enums. Classes are reserved strictly for shared mutable state or identity-backed resources.
2. **Structured Concurrency:** Prefer task groups and `async let` over detached uncoordinated tasks.
3. **Visible Failure Paths:** Represent expected operational errors via typed `throw` or `Result`, never unhandled optionals or force-unwraps (`!`).


**Direct invocation** — route through `AutoForge` once for approval and verification. In an active workflow, do not re-enter AutoForge. Use `AgentForge` only for authorized, supported delegation.