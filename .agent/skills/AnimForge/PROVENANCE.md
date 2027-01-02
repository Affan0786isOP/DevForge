# AnimForge reference updates

Reviewed 28 December 2026. Existing adaptations and their earlier pins remain recorded in the [source register](../../../SOURCES.md). These additions keep the existing nine specialists and [shared policy](references/motion-policy.md).

| Reviewed source | Local treatment |
| --- | --- |
| [Emil Kowalski](https://github.com/emilkowalski/skills/tree/3ee2f065beba5b627beba0217d79d17b9c2a8423/skills) · [MIT](LICENSE-Emil-MIT) | Selected choreography, gestures, improve-animations interruption checks, Expo recipes and vocabulary. Compared with 82d613b2. Retain separate read-only, explicit review and subtractive routes. |
| [GreenSock](https://github.com/greensock/gsap-skills/tree/aed9cfd3277740755f6bfc1155c7aa645403b760/skills) · [MIT](animation-engineering/references/gsap/LICENSE-MIT) | Adapted core, timeline and performance together, grouped plugins with utils and React with frameworks. ScrollTrigger remains under scroll-animations. Excludes runtime, plugins, assets and automatic library preference. |
| [Motion AI Kit](https://github.com/motiondivision/ai-kit/tree/293de53a125d2f1626a5a315fe33d99b0b5349a6) | Original host and optional service guidance. [Free skill and installer](https://motion.dev/docs/ai-kit-install) identified as MIT. No upstream payload, hosted service, installer or premium material included. |
| [Vercel React View Transitions](https://github.com/vercel-labs/agent-skills/blob/18e8440f8e9eebe072fe1617bf19af957e942a97/skills/react-view-transitions/SKILL.md) | MIT declared in skill metadata. Original browser, React, Next.js and troubleshooting notes with source links. No upstream files or CSS recipes imported. |
| [Jakub Antalik](https://github.com/Jakubantalik/transitions.dev/blob/cc33d357f8b58122b30d722fd08468a16ca30716/LICENSE) | [External lookup only](references/external-providers.md). Custom terms for skills and transitions, MIT for specified tooling. Neither bundled. |

For refreshes, compare only the relevant source paths, check license scope again and preserve project-specific guidance. A public link alone grants no redistribution rights.

## Local routing decisions

- `awwwards-motion` is retained as optional: its choreography, implementation and anti-pattern references serve expressive landing pages and narrative sequences. It stays off the default path; ordinary product UI follows the shared motion policy.
- The former `find-animation-opportunities` entrypoint is folded into `improve-animations` as the read-only [`find` mode](improve-animations/references/find-opportunities.md), with its gate, cap and rejected-candidates list.
