# Next.js routes

Identify the router and installed Next.js release. Check bundled documentation and link/router types against the [App Router guide](https://nextjs.org/docs/app/guides/view-transitions). The 16.5.3 guide needs no configuration. Avoid assuming older releases or the Pages Router expose those APIs. Keep plain navigation available instead of silently adding experimental flags or changing React channels.

- Place [React boundaries](react.md) around the changing route content. A persistent layout can keep navigation chrome stable. Avoid a competing boundary around the entire layout when pages handle their own entries.
- Where supported, pass `transitionTypes` to `Link` or the relevant router method for explicit direction. Test untyped browser history separately. Preserve native back behavior even when direction is unknown.
- When a dynamic segment reuses its component, key the changing subtree by record identity if remounting is appropriate. Derive shared names from the same durable identifiers across views. Avoid resetting persistent input state merely to trigger an effect.
- Test a cold route and a prefetched route. If a destination suspends, let navigation proceed with its loading state and use a separate reveal when data arrives. Confirm focus, scroll, reduced motion and back/forward correctness.

[Reviewed Vercel Next.js reference](https://github.com/vercel-labs/agent-skills/blob/18e8440f8e9eebe072fe1617bf19af957e942a97/skills/react-view-transitions/references/nextjs.md)
