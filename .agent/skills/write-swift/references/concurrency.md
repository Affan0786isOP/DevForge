# Swift 6 Concurrency & Sendable

## 3. Concurrency: stay single-threaded until profiling says otherwise

This is the section agents get wrong most often, because the model changed in Swift 6.2.

Start every app entirely on the main thread. Single-threaded code goes a long way, and most apps never need to leave it.

**Check the target first.** These rules depend on the compiler version, the language mode, the module's default actor isolation and its upcoming features. See the preflight in the skill entry.

**Prefer this order, and move down only with a reason.**

1. **Single-threaded on the main actor.** No concurrency at all. Fine for most apps.
2. **`async`/`await`** to hide latency (network, disk). Still no concurrency of your own — SDK APIs like `URLSession.data(from:)` offload on your behalf.
3. **`@concurrent`** (Swift 6.2+) when your work should leave the caller's actor, usually after Instruments or another profiler shows a hang.
4. **`actor`** when shared mutable state needs its own owner, or when main-actor state forces tasks to hop back constantly.

**Settings are per target, and changing them changes behavior.** Keep an existing project's settings unless the change is intended. For a new app or UI module, Xcode's **Approachable Concurrency** and **Default Actor Isolation = MainActor** are reasonable choices; in a package, `swiftSettings: [.defaultIsolation(MainActor.self)]` (tools 6.2+). Changing default isolation is [source incompatible](https://github.com/swiftlang/swift-evolution/blob/main/proposals/0466-control-default-actor-isolation.md#source-compatibility), and **a general-purpose library should stay `nonisolated`** so clients decide where work runs.

### Where an async function runs

| Declaration | `NonisolatedNonsendingByDefault` off | on (part of Approachable Concurrency) |
| --- | --- | --- |
| `nonisolated func f() async` | Leaves the caller's actor | Stays on the caller's actor |
| `nonisolated(nonsending)` (6.2+) | Stays on the caller's actor | Stays on the caller's actor |
| `@concurrent` (6.2+) | Leaves the caller's actor | Leaves the caller's actor |
| Isolated to an actor, explicitly or by inference | Runs on that actor | Runs on that actor |

Before Swift 6.2, a `nonisolated async` function always leaves the caller's actor. With default isolation `MainActor`, an unannotated declaration is usually inferred `@MainActor`, so it runs on the main actor even when called from elsewhere.

- **`@concurrent`** runs on the global concurrent executor, off any actor. It does not promise a particular thread or core.
- **`nonisolated`** is the right default for library APIs under the feature above, because the caller decides. `nonisolated` on a type applies to all its members (Swift 6.1+).

```swift
nonisolated struct PhotoProcessor {          // decoupled from the main actor
  @concurrent                                // leaves the caller's actor
  func process(_ data: Data) async -> ProcessedPhoto {
    async let sticker = extractSticker(data)  // two independent jobs, in parallel
    async let colors  = extractColors(data)
    return await ProcessedPhoto(sticker: sticker, colors: colors)
  }
}
```

- **Profile before you offload.** Use Instruments (Time Profiler, hangs). If the code can be made faster without concurrency, always do that first. Concurrency has real cost — task allocation, scheduling, and reasoning.
- **Don't spawn a task for trivial work.** A child task to read a `UserDefaults` value costs more than it saves.
- **One task per end-to-end operation.** Work that must happen in order goes in _one_ task; independent operations get separate tasks so the runtime can interleave them.
- **`await` is a suspension point, and it breaks atomicity.** State can change while you're suspended, and you may resume on a different thread. Re-check assumptions after every `await`. Never hold a lock across one. Never rely on thread-local storage across one.

### Actor reentrancy

Actors guarantee mutual exclusion, not transactions. Between two `await`s on the same actor, other work runs.

- **Mutate actor state in synchronous methods.** Synchronous code on an actor runs to completion uninterrupted — that's your transaction boundary.
- **Keep async actor methods thin**, composed of synchronous transactional operations, and leave the actor in a consistent state at every `await`.
- The classic bug: check cache → `await` download → write cache. Two tasks both miss, both download, the second clobbers the first. Re-check after the `await`, or dedupe the in-flight work.
- **Actors are not FIFO.** Nothing promises arrival order, and priority can change which job runs next. If you need ordering, use a task (which runs start to finish) or an `AsyncStream`, not an actor.

---

## 4. Sendable and sharing data

`Sendable` marks a type safe to share across isolation domains. The compiler checks it at every task and actor boundary.

- **Value types are `Sendable` when their storage is** — inferred for non-public types (unless `@usableFromInline`) and for `@frozen` public ones. A public non-frozen type gets no inferred conformance: writing `: Sendable` is a promise to clients.
- **Actors are `Sendable`, and global-actor classes such as `@MainActor` classes usually are.** A [global-actor subclass of a non-`Sendable` class](https://github.com/swiftlang/swift-evolution/blob/main/proposals/0434-global-actor-isolated-types-usability.md) is not.
- **Most model classes should be neither `@MainActor` nor `Sendable`.** Keep them non-`Sendable` on purpose — it prevents half the model being mutated on the main thread while the other half is mutated in the background. Marking one `nonisolated` removes actor isolation; it does not make it safe to pass across.
- **You can still _send_ a non-`Sendable` value to another domain** when the compiler can see it is disconnected and the sender stops using it (`sending` parameters make that explicit). Finish mutating before the handoff. State that must be used from both sides again needs a `Sendable` value type or an actor.

```swift
final class Draft { var text = "" }            // not Sendable
actor Publisher { func publish(_ draft: sending Draft) {} }

func handOff(to publisher: Publisher) async {
  let draft = Draft()
  draft.text = "ready"
  await publisher.publish(draft)               // ownership moves
  // draft.text = "again"                      // error: used after sending
}
```

- Closures capture state too. Only mark a function type `@Sendable` if it genuinely crosses domains.
- **`@unchecked Sendable` is a promise the compiler can't check.** Reserve it for types with real internal synchronization (a `Mutex`, a lock). Same for `nonisolated(unsafe)` on a global — last resort, not a warning silencer.

**When you hit a data-race error, work down this list:**

1. **Don't share it.** Move the shared object into a local so each concurrent job gets its own instance. (This is the fix for the overwhelming majority of real errors.)
2. **Make it a `Sendable` value type**, so "sharing" is really copying.
3. **Isolate it to an actor** — the main actor, or your own.
4. Only then reach for `Mutex`/`Atomic` from the `Synchronization` module (store them in `let` properties), or `@unchecked Sendable`.

**Global and static variables are the most common source of errors.** In order of preference: make it a `let`; put it on `@MainActor`; wrap it in a `Mutex`; `nonisolated(unsafe)`. Note globals in Swift are initialized lazily _and_ atomically — unlike C.

**Bridging old callback APIs:** if you own the delegate protocol, annotate it `@MainActor`. If you don't, first find which thread or queue the API documents for the callback.

- **Documented as main:** mark the method `nonisolated` and use `MainActor.assumeIsolated { }`, or declare a `@preconcurrency` conformance. Both check at run time and **trap** when the callback arrives off the main actor, so never use them to silence an unknown executor.
- **Unknown or background:** keep the method `nonisolated`, copy out `Sendable` values, then hop (`Task { @MainActor in … }`, which does not preserve callback order). If the callback must return a value synchronously, protect that state with a `Mutex` as the API's contract allows.

Use `@preconcurrency import` to temporarily silence sendability warnings from a module that hasn't migrated; the warnings come back — correctly — once it does.

---

## 5. Structured concurrency

Always prefer structured tasks.

Structured tasks (`async let`, task groups) are scoped like local variables: they can't outlive the block and are awaited automatically.

| Task kind | Actor isolation | Priority and task-local values | Cancelled with its creator |
| --- | --- | --- | --- |
| `async let`, group child | Not inherited | Inherited | Yes |
| `Task { }` | Inherited | Inherited (task locals copied) | No |
| `Task.detached` | None | Not inherited | No |

Priority affects scheduling; never rely on it for ordering. For unstructured tasks, keep the handle and call `cancel()` yourself.

- **`async let`** for a fixed, statically known number of concurrent children.
- **`withTaskGroup`** when the number is dynamic. Task groups conform to `AsyncSequence` — iterate results as they land. Use **`withDiscardingTaskGroup`** when children return nothing: it frees each child's resources immediately. **`withThrowingDiscardingTaskGroup`** also cancels the siblings on the first error.
- **`Task { }`** only when the work's lifetime doesn't fit a scope — reacting to a delegate callback, a button tap, a view appearing.
- **`Task.detached`** almost never. If you need a detached root, put a task group _inside_ it rather than detaching repeatedly.

**Cancellation is cooperative.** Cancelling sets a flag; it stops nothing. Check `Task.isCancelled` or `try Task.checkCancellation()` **before starting expensive work**, and in synchronous helpers too. For work that's suspended rather than running (an `AsyncSequence`'s `next()`), use `withTaskCancellationHandler` — and remember the handler runs immediately and concurrently with the body, so the state it touches needs real synchronization (an atomic or a lock, not an actor — you can't guarantee ordering on an actor).

**Bound your concurrency.** Don't fan out one child per item over an unbounded list. Start N children, then add a new one each time one finishes.

**Task-local values** (`@TaskLocal`) propagate context — a request ID, a trace span — down the task tree without threading a parameter through every signature. Make them optional so unbound reads have a sensible default.

**Bridging callbacks:** `withCheckedContinuation` / `withCheckedThrowingContinuation`. The contract is **resume exactly once on every path** — never resuming hangs the caller forever; resuming twice is a fatal error. For delegate APIs that fire later, give the pending continuation and the cancelled flag **one owner** (a `Mutex`-protected value or a lock). Whichever of callback and cancellation arrives first takes the continuation under the lock and resumes it **outside** the lock; the other finds nothing. `onCancel` can run before the operation has stored the continuation, so record cancellation and check it when registering. Test cancel-before-start, callback then cancel, and cancel then callback. Swift 6.4 adds a noncopyable [`Continuation`](https://github.com/swiftlang/swift-evolution/blob/main/proposals/0528-noncopyable-continuation.md): a second resume fails to compile and dropping it unresumed traps. It does not make a callback fire or replace this lifecycle.

**`AsyncSequence`:** iterate with `for await` / `for try await`. Adapt an existing handler- or delegate-based API with `AsyncStream` / `AsyncThrowingStream` — construct the source inside the closure, `yield` from the handler, and clean up in `onTermination`.

---

## 6. Concurrency in SwiftUI

- **`View` is `@MainActor`-isolated**, and so is everything it contains, including your `@State`. You almost never need to write `@MainActor` on a view or a view model — and with main-actor-by-default you can delete the ones you have.
- **SwiftUI deliberately runs some of your code off the main thread** to keep frames cheap. The signal is `@Sendable` in the API's signature: `visualEffect`, `Shape.path(in:)`, `Layout` requirements, `onGeometryChange`. When you hit an isolation error inside one of those closures, **don't send `self` — copy the one value you need into the closure's capture list.**

```swift
.visualEffect { [pulse] effect, proxy in    // copy the Bool, don't capture self
  effect.blur(radius: pulse ? 2 : 0)
}
```

- **SwiftUI's action callbacks are synchronous on purpose.** Time-sensitive UI updates — starting an animation in response to a gesture or a scroll event — must happen on the same frame as the event. Put the `withAnimation` state change in the synchronous callback; open a `Task` only for the long-running work that follows.
- **Put a piece of state on the seam between UI and async work.** The view kicks off a task; the async layer does a synchronous mutation when it finishes; the UI reacts. That keeps view logic synchronous and makes the async logic testable without importing SwiftUI.

---
