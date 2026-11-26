# Third-Party Notices

Selected SEO support documents and templates in DevForge were restored from AgriciDaniel/claude-seo at commit 468ed5b0d9e3249394783710e54abb02837e326b.

Source: https://github.com/AgriciDaniel/claude-seo  
License: MIT  
Copyright: © 2026 AgriciDaniel, except where a source skill carries a separate copyright notice.

The restored materials cover shared SEO references, Google API authentication and endpoint references, Google report templates, the technical stack/CVE reference, GEO and agentic references, SXO frameworks, cluster methodology and map template, industry planning templates, content-brief references, DataForSEO references, and SEO drift comparison rules. They are used as reference material; DevForge's /seo lifecycle and routing design are local adaptations.

The seo-content-brief reference package carries the source notice for © 2026 puneetindersingh. Its source LICENSE.txt states that it is MIT licensed and refers to the upstream repository's root license.

The upstream root MIT license text:

MIT License

Copyright (c) 2026 agricidaniel

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.


## Brag — Earshot

Brag vendors agent-facing guidance, documentation, templates, and scripts from [Leonxlnx/earshot](https://github.com/Leonxlnx/earshot), pinned to release `v0.4.1` (commit `4ac3d2ac2b151e1c23376f9ce7f3047a17050013`). The upstream project is licensed under the MIT License; the complete upstream notice is retained at `.agent/skills/brag/references/earshot/LICENSE`. The vendored runtime is not bundled as a DevForge dependency and is installed separately only when a user explicitly requests real-recording audio.


## Frontend Craft specialist materials — MIT

The following specialist materials are adapted or restored from [emilkowalski/skills](https://github.com/emilkowalski/skills), pinned to commit `a81dbca07f2217b7103e510c0f13f8d5b017afc9`: `apple-design`, `emil-design-eng`, `break-ui`, and `prototype`. The upstream `break-ui/CATALOG.md` and `prototype/PICKER.md` are restored from that revision. The DevForge failure-signatures reference is locally authored and is not represented as upstream content.

MIT License

Copyright (c) 2026 Emil Kowalski

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.

## Pixel Perfect — MIT

The `frontend-craft/pixel-perfect` specialist is adapted from [Yu-369/VibeCurb](https://github.com/Yu-369/VibeCurb), pinned to commit `c324ba7695a3f23229cfe9068e4cbab98a3c38f3`. The upstream skill pipeline is retained in its entrypoint and made strictly opt-in. The pinned `skills/pixel-perfect/` source tree contains only `SKILL.md`; the separately linked extraction/build/visual-diff files in the local stub were not present upstream and have been replaced by the corresponding inline upstream workflow.

MIT License

Copyright (c) 2026 Yu-369

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.


## Subagent Systems — Superpowers adaptation

The nested `.agent/skills/subagent-systems/subagent-driven-development/` specialist is adapted from the Subagent-Driven Development workflow in [obra/superpowers](https://github.com/obra/superpowers), pinned to commit `22f0b463e7a5e579904dd6211a520321035526f7`. DevForge's prompts, local references, routing, and runtime-neutral capability/authority constraints are adaptations. Upstream scripts were inspected but not copied.

MIT License

Copyright (c) 2025 Jesse Vincent

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.

## Web Design Guidelines reviewer — independently authored

`.agent/skills/frontend-craft/web-design-guidelines.md` is an independently authored reviewer informed by the workflow of [Vercel's web-design-guidelines skill](https://github.com/vercel-labs/agent-skills/tree/main/skills/web-design-guidelines). No upstream skill text or code is vendored. The upstream repository README states MIT, but no root LICENSE file or copyright notice was present when checked; this notice therefore does not assert a license or copyright grant for upstream material. The live [Web Interface Guidelines](https://github.com/vercel-labs/web-interface-guidelines) are fetched at audit time and are not copied into this repository.


## Engineering Quality — Prune Dead Code

DevForge imports the `prune-dead-code` skill and its `references/hidden-uses.md` from [RusticStack/skills](https://github.com/RusticStack/skills), pinned to commit `a67c23eb342bdbc5f93788d06a612cf78eb5f372`, under the MIT License.

MIT License

Copyright (c) 2026 RusticStack

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.


## Engineering Quality — Prune Dependencies, Docs/Comments, and Tests

DevForge imports `prune-dependencies`, `prune-docs-and-comments`, `prune-tests`, and their supporting reference files from [RusticStack/skills](https://github.com/RusticStack/skills), pinned to commit `a67c23eb342bdbc5f93788d06a612cf78eb5f372`, under the MIT License. The complete MIT license text and copyright attribution for RusticStack appear in the Prune Dead Code notice above and apply to these additional files as well.
