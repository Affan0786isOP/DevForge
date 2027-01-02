---
name: pick-ui-library
description: Pick the right library for a given frontend task from a curated, opinionated list — numbers, OTP inputs, charts, command menus, virtualization, drag and drop, toasts, state, styling, and more. Route here only when the user explicitly asks for a library recommendation or authorizes choosing/changing a library; do not trigger for general UI implementation.
---

# Picking The Right Library

## Initial Response

If this skill is invoked without a task, ask what the user needs a library for. When the invocation includes a task, start with that request.

A lookup skill. When invoked with a task ("I need toasts", "what should I use for drag and drop?"), match the task to the curated list below and recommend the library. These are deliberate, taste-driven picks — don't substitute alternatives outside this list unless the user asks for one or the task genuinely isn't covered.

## How to use this

1. **Identify the task**, not the library the user named. "I need to show a dropdown" is a UI-primitives task (base-ui), even if they asked about something else.
2. **Check existing options.** For reusable UI components, look at `package.json` first and consult the [ComponentForge upstream catalogue](../references/componentforge.md) if not already used for this task; it does not replace the curated recommendations below. If the project already uses a listed library, use it. If it uses a competitor (e.g. react-window instead of Virtuoso), flag the recommendation but don't churn the dependency without being asked.
3. **Recommend one library**, state what it's for in one sentence, and install/wire it up if that's part of the request. Don't present a menu of options when the list has a clear answer.
4. If the task isn't covered by the list, say so explicitly and recommend from your own knowledge — but be clear you've left the curated list.

## The list

These picks assume React. In a Vue, Svelte, Solid or plain JavaScript project, say the list is for React, then use only entries that work without it (clsx, cva, shiki, Satori, Cobe, torph for Vue and Svelte) and otherwise recommend from that ecosystem outside the list.

### UI components & primitives

| Task | Library |
| --- | --- |
| Unstyled, accessible UI components (dialogs, popovers, menus, selects…) | [base-ui](https://base-ui.com): install `@base-ui/react` (`@base-ui-components/react` is deprecated) |
| Command menus (⌘K palettes) | [cmdk](https://cmdk.paco.me) |
| Drawers / bottom sheets | [Base UI Drawer](https://base-ui.com/react/components/drawer) |
| Toasts / notifications | [Sonner](https://sonner.emilkowal.ski) |
| One-time password / verification code inputs | [input-otp](https://input-otp.rodz.dev) |
| Customizable GUIs / control panels | [Leva](https://github.com/pmndrs/leva) — [dialkit](https://joshpuckett.me/dialkit) is an alternative |

### Numbers and text

| Task | Library |
| --- | --- |
| Animated numbers (counters, prices, stats) | [NumberFlow](https://number-flow.barvian.me): `@number-flow/react` |
| Animated text changes (labels, status text) | [torph](https://torph.dev): `torph`, with React, Vue and Svelte entry points |

### Visual assets and rendering

| Task | Library |
| --- | --- |
| 3D globes | [Cobe](https://cobe.vercel.app) |
| Dynamic OG images (HTML/CSS → SVG/PNG) | [Satori](https://github.com/vercel/satori) |
| Syntax highlighting | [shiki](https://shiki.style) |

Animation libraries and motion implementation are outside this skill's scope. Route those decisions to Motion Engineering, which owns animation-specialist selection. The two picks above are ready-made components; how they move still follows the project's motion rules.

### Charts

| Task | Library |
| --- | --- |
| Real-time / streaming charts | [Liveline](https://github.com/benjitaylor/liveline): an early release (0.0.x), so say so and check it covers the need |
| General charts (static or interactive dashboards) | [recharts](https://recharts.org) |

The split: if data points arrive live and the chart scrolls with time, use Liveline. Everything else is recharts.

### Interaction & performance

| Task | Library |
| --- | --- |
| Drag and drop | [dnd kit](https://dndkit.com): two lines exist, see below |
| Data tables (sorting, filtering, pagination, columns) | [TanStack Table](https://tanstack.com/table): `@tanstack/react-table`, headless |
| Virtualization (long lists, large tables) | [Virtuoso](https://virtuoso.dev) |

dnd kit: `@dnd-kit/core` (with `@dnd-kit/sortable`) is the established line, last released in December 2024. `@dnd-kit/react` is its successor, covered by the current docs and still pre-1.0. Keep whichever the project has; for new work, name the trade-off.

### State & styling

| Task | Library |
| --- | --- |
| State management | [zustand](https://zustand.docs.pmnd.rs) |
| Constructing `className` strings conditionally | [clsx](https://github.com/lukeed/clsx) |
| Type-safe, variant-driven styling for Tailwind | [cva](https://cva.style): install `class-variance-authority`. The npm package named `cva` has only an empty placeholder as `latest`; its 1.0 is `cva@beta` |
| Theme switching / dark mode (no flash on load) | [next-themes](https://github.com/pacocoursey/next-themes) |

The styling split: clsx for ad-hoc conditional classes; cva when a component has real variants (size, intent, state) that deserve a typed API. They compose — cva uses clsx-style inputs internally.

## Common mismatches to catch

- **Toasts built by hand or with a modal library** → Sonner exists for exactly this.
- **A `<div>`-based dropdown/dialog with manual focus handling** → base-ui, which handles accessibility, focus trapping, and dismissal.
- **Rendering a 1,000+ row list directly** → Virtuoso before reaching for pagination hacks.
- **A `useState`-per-component web of props for shared state** → zustand.
- **Template-literal className ternaries three conditions deep** → clsx (or cva if it's variant-shaped).


If called directly, route through `AutoForge` once. In an active workflow, do not re-enter AutoForge.