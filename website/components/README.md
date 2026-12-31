# ComponentForge pieces

Originally authored in the former standalone ComponentForge repository at `fea1e81c37453c9be3d3c9c962460f58801e7258`. The source history is preserved in the owner's restore archive. For upstream discovery, see [UIForge's catalogue](../../.agent/skills/UIForge/references/componentforge.md). The site has no React, so only entries that work without it are used.

- `animated-icons/` is the unmodified CSS from ComponentForge Animated state icons. The copy buttons use it. MIT, Copyright (c) 2026 Affan.
- `animated-beam/` holds the notice for Magic UI's Animated beam (`magicui/animated-beam`, snapshot `7526e41b84e4df720a0d23849a39ef79bb3afa75c4615603491086f5b2a18435`). The routing graph adapts its travelling gradient. React, Motion and Tailwind are replaced by one SVG gradient in `build.js`, the endpoints come from `app.js`, and the light stops with the graph's Pause button and under reduced motion. MIT, Copyright (c) Magic UI.

The build copies both notices to `dist/licenses/`.
