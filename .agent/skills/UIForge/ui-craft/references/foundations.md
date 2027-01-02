# Product foundations

Use this local checklist for a scoped project review. Read the repository evidence for each applicable item and report what is in place, what needs attention, and what could not be checked. Lead with the highest-impact gap and fix items only within the requested scope. Ask before changes requiring an account, credential, legal wording, or product decision.

## What "done" means

Web items (`app-icons`, `not-found-page`, `social-previews`, `legal-pages`) need a web UI. Server frameworks need markup templates or served markup pages; an API-only server sends none of them. Rails with `config.api_only = true` is never web.

- **readable-contrast**: verify actual text/background pairs with [color-expert](../../color-expert/SKILL.md) and check representative rendered states when possible. Fix the shared token or style and record any surfaces you could not inspect.
- **no-generic-ai-patterns**: review with the [Unslop signs](signs.md) and fix confirmed issues in the project’s own design language, informed by PRODUCT.md and DESIGN.md.
- **not-found-page**: the framework's own not-found page exists: Next `app/not-found.tsx` (or `pages/404`), SvelteKit `src/routes/+error.svelte`, Nuxt `error.vue`, Astro or Gatsby `src/pages/404`, Remix or React Router an `ErrorBoundary` in `app/root` or a `$.tsx` splat route, a client-routed SPA a catch-all `path="*"` route, a static or Hugo or Jekyll site a `404.html`. It says what happened and links home, in the product's voice.
- **app-icons**: a favicon and a large app icon, as image files in the public folders (including `public/icons/`, `static/icons/`, `public/images/`), or local images linked by `rel="icon"`, `rel="apple-touch-icon"` or a web manifest. Source components do not count. Ask for the logo if there is none; never invent a brand mark.
- **social-previews**: a share image in `og:image`, `twitter:image`, framework metadata (including Nuxt `ogImage` and Next `generateMetadata` with `openGraph.images`), or an `opengraph-image` file. `twitter:card` alone and comments do not count. Aim for 1200×630.
- **legal-pages**: a privacy page and a terms page, as routes or files named `privacy` and `terms` (or `tos`), linked from the footer. Draft them only if the user asks, mark them as drafts for their review, and never present generated text as legal advice.
- **design-tokens**: a project colour custom property is defined and used through `var()`, or there is a recognised tokens file or theme source. Unused definitions and third-party variables do not count. HTML entities are not hex colours.
- **reduced-motion**: motion has a real reduced-motion guard. CSS animation, transitions, Web Animations, Svelte directives, Motion components and Tailwind `animate-*` count as motion; commented guards do not.

This checklist covers what a visitor can see. Repository and operations checks (secrets, README, CI and tests, packages and dependencies, error tracking, migrations, file size, hosting configuration) belong to [QualityForge](../../../QualityForge/SKILL.md); hand them over and report them as not checked here.
