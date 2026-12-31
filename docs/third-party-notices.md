# Third-Party Notices

See the [current integration record](../docs/integration-record.md) for revised pins, retained adaptations and exclusions. Earlier migration entries describe their original revisions. The root MIT License covers only DevForge's own material; the material listed here keeps its own terms.

Selected SEO support documents and templates in DevForge were historically restored from AgriciDaniel/claude-seo at commit 468ed5b0d9e3249394783710e54abb02837e326b. Current integration incorporates selected `f599db7b` changes; see [docs/integration-record.md](integration-record.md).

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


## DemoForge — Earshot

DemoForge vendors agent-facing guidance, documentation, templates, and scripts from [Leonxlnx/earshot](https://github.com/Leonxlnx/earshot), pinned to release `v0.4.1` (commit `4ac3d2ac2b151e1c23376f9ce7f3047a17050013`). The upstream project is licensed under the MIT License; the complete upstream notice is retained at `.agent/skills/DemoForge/references/earshot/LICENSE`. The vendored runtime is not bundled as a DevForge dependency and is installed separately only when a user explicitly requests real-recording audio.


## Standalone frontend specialist materials — MIT

The following specialist materials are adapted or restored from [emilkowalski/skills](https://github.com/emilkowalski/skills), earlier pin `a81dbca07f2217b7103e510c0f13f8d5b017afc9` (current integration uses selected `82d613b2` updates per [integration-record.md](integration-record.md)): `UIForge/apple-design`, `UIForge/break-ui`, `UIForge/prototype`, `UIForge/mobile-native`, `UIForge/pick-ui-library`, `UIForge/ui-craft` (component craft), `ask-sonner`, `write-swift`, and the adapted motion skills in `AnimForge` (`emil-design-eng` guidance is integrated into `UIForge/ui-craft`). The upstream `break-ui/CATALOG.md` was restored from the earlier revision. A `prototype/PICKER.md` was also carried under the former `frontend-craft` layout (added in `5b0fd8a`, removed in `81f7540`); the current package is `UIForge/prototype/SKILL.md` with `references/state-workbench.md`. The DevForge failure-signatures reference is locally authored and is not represented as upstream content.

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

The `.agent/skills/UIForge/pixel-perfect` specialist is adapted from [Yu-369/VibeCurb](https://github.com/Yu-369/VibeCurb), pinned to commit `c324ba7695a3f23229cfe9068e4cbab98a3c38f3`. The upstream skill pipeline is retained in its entrypoint and made strictly opt-in. The pinned `skills/pixel-perfect/` source tree contains only `SKILL.md`; the separately linked extraction/build/visual-diff files in the local stub were not present upstream and have been replaced by the corresponding inline upstream workflow.

The same MIT license, copyright notice, and `c324ba7695a3f23229cfe9068e4cbab98a3c38f3` pin cover the other VibeCurb-derived adaptations: `brandkit-gen`, `imagegen-frontend`, `.agent/skills/UIForge/visual-redesign`, `.agent/skills/UIForge/landing-page-design` (combining `awwwards-hero` and `awwwards-sections`), and `.agent/skills/AnimForge/awwwards-motion`.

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


## AgentForge — Superpowers adaptation

The nested `.agent/skills/AgentForge/subagent-driven-development/` specialist is adapted from the Subagent-Driven Development workflow in [obra/superpowers](https://github.com/obra/superpowers), earlier migration baseline `22f0b463e7a5e579904dd6211a520321035526f7` (current integration tracks v7.1.0, `522986da`, per [integration-record.md](integration-record.md)). DevForge's prompts, local references, routing, and runtime-neutral capability/authority constraints are adaptations. The four Bash helpers in `subagent-driven-development/scripts/` (`review-package`, `sdd-repo`, `sdd-workspace` and `task-brief`) are verbatim upstream copies; see [AgentForge provenance](../.agent/skills/AgentForge/PROVENANCE.md).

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

`.agent/skills/UIForge/web-design-guidelines/SKILL.md` is an independently authored reviewer informed by the workflow of [Vercel's web-design-guidelines skill](https://github.com/vercel-labs/agent-skills/tree/main/skills/web-design-guidelines). No upstream skill text or code is vendored. The upstream repository README states MIT, but no root LICENSE file or copyright notice was present when checked; this notice therefore does not assert a license or copyright grant for upstream material. The live [Web Interface Guidelines](https://github.com/vercel-labs/web-interface-guidelines) are fetched at audit time and are not copied into this repository.


## UI UX Pro Max — MIT

`.agent/skills/UIForge/ui-ux-pro-max/` imports the Antigravity-compatible UI UX Pro Max skill and its local datasets, search/design-system scripts, references, fixtures and tests from [nextlevelbuilder/ui-ux-pro-max-skill](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill), pinned to `d18aea91eae076fc7259ac546a4774b6c2f25752`. The upstream MIT license and copyright notice are retained at `.agent/skills/UIForge/ui-ux-pro-max/LICENSE`.

## Impeccable — Apache 2.0

`.agent/skills/UIForge/ui-craft/` imports the Antigravity skill, playbooks, detector launcher, scripts and supporting resources from [pbakaus/impeccable](https://github.com/pbakaus/impeccable), pinned to `d2467a4db581015a38ace64c73ed188ce4e1fd00`. The Apache License 2.0 and required copyright notices are retained at `.agent/skills/UIForge/ui-craft/LICENSE-impeccable.txt`. DevForge's adaptation delegates production motion implementation to AnimForge.

## Unslop — CC BY 4.0

The Unslop adaptation is part of UIForge/ui-craft. Its CC BY 4.0 attribution to Damir Sokolovsky, source, license link and adaptation notes are in `.agent/skills/UIForge/ui-craft/NOTICE.txt`.

## QualityForge — Prune Dead Code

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


## QualityForge — Prune Dependencies, Docs/Comments, and Tests

DevForge imports `prune-dependencies`, `prune-docs-and-comments`, `prune-tests`, and their supporting reference files from [RusticStack/skills](https://github.com/RusticStack/skills), pinned to commit `a67c23eb342bdbc5f93788d06a612cf78eb5f372`, under the MIT License. The complete MIT license text and copyright attribution for RusticStack appear in the Prune Dead Code notice above and apply to these additional files as well.


## AutoForge — ADHD-aware interaction mode (MIT)

DevForge adapts the interaction protocol from [ayghri/i-have-adhd](https://github.com/ayghri/i-have-adhd), specifically `skills/i-have-adhd/SKILL.md`, pinned to commit `bc3cc3caab7f4c296ac1fc8ad6b36797bee03825`. The adapted protocol is integrated inline in `.agent/skills/AutoForge/SKILL.md`; it applies by default, without an activation command, and does not override higher-priority instructions, safety requirements, specialist workflows, or tool/harness constraints.

MIT License

Copyright (c) 2026 Ayoub Ghriss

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


## RustForge — rewrite-rs/skills (BSD-3-Clause)

DevForge's RustForge router and specialist map are integration materials based on [rewrite-rs/skills](https://github.com/rewrite-rs/skills), pinned to commit `3401e9684565e101c8da6c196f66c01160f77c9a`. Upstream specialist files are linked as references and are not vendored. The complete BSD 3-Clause license text is retained at `.agent/skills/RustForge/LICENSE`.

Copyright (c) 2026-Present, rewrite.rs

BSD 3-Clause License

Redistribution and use in source and binary forms, with or without
modification, are permitted provided that the following conditions are met:

1. Redistributions of source code must retain the above copyright notice, this
   list of conditions and the following disclaimer.

2. Redistributions in binary form must reproduce the above copyright notice,
   this list of conditions and the following disclaimer in the documentation
   and/or other materials provided with the distribution.

3. Neither the name of the copyright holder nor the names of its
   contributors may be used to endorse or promote products derived from this
   software without specific prior written permission.

THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND CONTRIBUTORS "AS IS"
AND ANY EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT LIMITED TO, THE
IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS FOR A PARTICULAR PURPOSE
ARE DISCLAIMED. IN NO EVENT SHALL THE COPYRIGHT HOLDER OR CONTRIBUTORS BE
LIABLE FOR ANY DIRECT, INDIRECT, INCIDENTAL, SPECIAL, EXEMPLARY, OR
CONSEQUENTIAL DAMAGES (INCLUDING, BUT NOT LIMITED TO, PROCUREMENT OF
SUBSTITUTE GOODS OR SERVICES; LOSS OF USE, DATA, OR PROFITS; OR BUSINESS
INTERRUPTION) HOWEVER CAUSED AND ON ANY THEORY OF LIABILITY, WHETHER IN
CONTRACT, STRICT LIABILITY, OR TORT (INCLUDING NEGLIGENCE OR OTHERWISE)
ARISING IN ANY WAY OUT OF THE USE OF THIS SOFTWARE, EVEN IF ADVISED OF THE
POSSIBILITY OF SUCH DAMAGE.


## REAForge — REA (MIT)

DevForge adapts the six skill entrypoints and supporting references from [morluto/rea](https://github.com/morluto/rea), pinned to commit `9258370c14e8dd5ea11b4c9aa57843e65bd72dd9`. The upstream REA-authored material is licensed under the MIT License. Runtime code, npm packages, bundled dependencies, provider binaries, third-party engines, and the upstream runtime's broader third-party dependency inventory are not included in this skill integration.

MIT License

Copyright (c) 2026 morluto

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


## Reanimate — REAForge motion evidence (MIT)

DevForge adapts [NiazMorshed2007/reanimate](https://github.com/NiazMorshed2007/reanimate/tree/3f7a55a2986a84ca2173e86ee9127eefe31d046d) at commit `3f7a55a2986a84ca2173e86ee9127eefe31d046d` for authorized reference-motion investigation. See [the adaptation record](../.agent/skills/REAForge/reanimate/PROVENANCE.md) and [retained license](../.agent/skills/REAForge/reanimate/LICENSE). The MIT grant covers upstream-authored code and documentation, not third-party reference designs, recordings, assets or separately installed dependency distributions.

MIT License

Copyright (c) 2026 Niaz Morshed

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


## Historical 3DForge — selected 3D and game-development guidance (superseded)

The former composite contained condensed, selectively adapted guidance attributed to the upstream sources below. No upstream runtime, binaries, or full compiled reference guides were vendored. Consult each pinned source for its complete provenance and original notice.

| Upstream | Adapted material | License stated in upstream review |
|---|---|---|
| [Jeffallan/claude-skills](https://github.com/Jeffallan/claude-skills/tree/111c923e6f2dd4ce293265af55662f1c36deb823) | Game-engine development concepts | MIT |
| [emalorenzo/three-agent-skills](https://github.com/emalorenzo/three-agent-skills/tree/f950f95ae3b13581546e6d6d8b2f88a08eb3e577) | Three.js and React Three Fiber specialist guidance | MIT |
| [MonumentalSystems/Atlas-Agent-Teams](https://github.com/MonumentalSystems/Atlas-Agent-Teams/tree/826a409e23fde79a322d8e7680d0a23ff5cad9d5) | Selected 3D asset workflow/role concepts | MIT |
| [omer-metin/skills-for-antigravity](https://github.com/omer-metin/skills-for-antigravity/tree/e8dcf4e8737921a10088bd5c9eb65e81f74c051f) | Modeling, topology, UV, retopology | Apache-2.0 |
| [TheMystic07/OpenWalc](https://github.com/TheMystic07/OpenWalc/tree/40398699ec16c1cd66c35bc1232fe8a0448472de) | Shader engineering and optimization concepts | MIT |

### Upstream copyright notices

- Jeffallan/claude-skills: Copyright (c) 2025.
- emalorenzo/three-agent-skills: pinned package metadata identifies `emalorenzo` as author and declares MIT; the pinned README also states MIT. The copyright notice is recorded in the MIT attribution block below.
- MonumentalSystems/Atlas-Agent-Teams: Copyright (c) 2026 Monumental Systems.
- TheMystic07/OpenWalc: Copyright (c) 2025 OpenClaw Contributors.
- omer-metin/skills-for-antigravity: its README identifies the original source copyright as Vibeship (vibeforge1111); see the Apache-2.0 attribution below.

## MIT License attribution

The MIT-licensed upstream materials listed above retain their upstream copyright and permission notices. The following copyright notices apply to the selected 3DForge material; the shared MIT permission terms follow.

MIT License

Copyright (c) 2025
Copyright (c) emalorenzo
Copyright (c) 2026 Monumental Systems
Copyright (c) 2025 OpenClaw Contributors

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


## Apache License 2.0

The modeling material from omer-metin/skills-for-antigravity is Apache-2.0 licensed. Its README identifies the original source copyright as Vibeship (vibeforge1111). The complete Apache License 2.0 text is reproduced from the pinned modeling source's upstream license file below and applies only to that adapted modeling material.

                                 Apache License
                           Version 2.0, January 2004
                        http://www.apache.org/licenses/

   TERMS AND CONDITIONS FOR USE, REPRODUCTION, AND DISTRIBUTION

   1. Definitions.

      "License" shall mean the terms and conditions for use, reproduction,
      and distribution as defined by Sections 1 through 9 of this document.

      "Licensor" shall mean the copyright owner or entity authorized by
      the copyright owner that is granting the License.

      "Legal Entity" shall mean the union of the acting entity and all
      other entities that control, are controlled by, or are under common
      control with that entity. For the purposes of this definition,
      "control" means (i) the power, direct or indirect, to cause the
      direction or management of such entity, whether by contract or
      otherwise, or (ii) ownership of fifty percent (50%) or more of the
      outstanding shares, or (iii) beneficial ownership of such entity.

      "You" (or "Your") shall mean an individual or Legal Entity
      exercising permissions granted by this License.

      "Source" form shall mean the preferred form for making modifications,
      including but not limited to software source code, documentation
      source, and configuration files.

      "Object" form shall mean any form resulting from mechanical
      transformation or translation of a Source form, including but
      not limited to compiled object code, generated documentation,
      and conversions to other media types.

      "Work" shall mean the work of authorship, whether in Source or
      Object form, made available under the License, as indicated by a
      copyright notice that is included in or attached to the work
      (an example is provided in the Appendix below).

      "Derivative Works" shall mean any work, whether in Source or Object
      form, that is based on (or derived from) the Work and for which the
      editorial revisions, annotations, elaborations, or other modifications
      represent, as a whole, an original work of authorship. For the purposes
      of this License, Derivative Works shall not include works that remain
      separable from, or merely link (or bind by name) to the interfaces of,
      the Work and Derivative Works thereof.

      "Contribution" shall mean any work of authorship, including
      the original version of the Work and any modifications or additions
      to that Work or Derivative Works thereof, that is intentionally
      submitted to Licensor for inclusion in the Work by the copyright owner
      or by an individual or Legal Entity authorized to submit on behalf of
      the copyright owner. For the purposes of this definition, "submitted"
      means any form of electronic, verbal, or written communication sent
      to the Licensor or its representatives, including but not limited to
      communication on electronic mailing lists, source code control systems,
      and issue tracking systems that are managed by, or on behalf of, the
      Licensor for the purpose of discussing and improving the Work, but
      excluding communication that is conspicuously marked or otherwise
      designated in writing by the copyright owner as "Not a Contribution."

      "Contributor" shall mean Licensor and any individual or Legal Entity
      on behalf of whom a Contribution has been received by Licensor and
      subsequently incorporated within the Work.

   2. Grant of Copyright License. Subject to the terms and conditions of
      this License, each Contributor hereby grants to You a perpetual,
      worldwide, non-exclusive, no-charge, royalty-free, irrevocable
      copyright license to reproduce, prepare Derivative Works of,
      publicly display, publicly perform, sublicense, and distribute the
      Work and such Derivative Works in Source or Object form.

   3. Grant of Patent License. Subject to the terms and conditions of
      this License, each Contributor hereby grants to You a perpetual,
      worldwide, non-exclusive, no-charge, royalty-free, irrevocable
      (except as stated in this section) patent license to make, have made,
      use, offer to sell, sell, import, and otherwise transfer the Work,
      where such license applies only to those patent claims licensable
      by such Contributor that are necessarily infringed by their
      Contribution(s) alone or by combination of their Contribution(s)
      with the Work to which such Contribution(s) was submitted. If You
      institute patent litigation against any entity (including a
      cross-claim or counterclaim in a lawsuit) alleging that the Work
      or a Contribution incorporated within the Work constitutes direct
      or contributory patent infringement, then any patent licenses
      granted to You under this License for that Work shall terminate
      as of the date such litigation is filed.

   4. Redistribution. You may reproduce and distribute copies of the
      Work or Derivative Works thereof in any medium, with or without
      modifications, and in Source or Object form, provided that You
      meet the following conditions:

      (a) You must give any other recipients of the Work or Derivative
          Works a copy of this License; and

      (b) You must cause any modified files to carry prominent notices
          stating that You changed the files; and

      (c) You must retain, in the Source form of any Derivative Works
          that You distribute, all copyright, patent, trademark, and
          attribution notices from the Source form of the Work,
          excluding those notices that do not pertain to any part of
          the Derivative Works; and

      (d) If the Work includes a "NOTICE" text file as part of its
          distribution, then any Derivative Works that You distribute must
          include a readable copy of the attribution notices contained
          within such NOTICE file, excluding those notices that do not
          pertain to any part of the Derivative Works, in at least one
          of the following places: within a NOTICE text file distributed
          as part of the Derivative Works; within the Source form or
          documentation, if provided along with the Derivative Works; or,
          within a display generated by the Derivative Works, if and
          wherever such third-party notices normally appear. The contents
          of the NOTICE file are for informational purposes only and
          do not modify the License. You may add Your own attribution
          notices within Derivative Works that You distribute, alongside
          or as an addendum to the NOTICE text from the Work, provided
          that such additional attribution notices cannot be construed
          as modifying the License.

      You may add Your own copyright statement to Your modifications and
      may provide additional or different license terms and conditions
      for use, reproduction, or distribution of Your modifications, or
      for any such Derivative Works as a whole, provided Your use,
      reproduction, and distribution of the Work otherwise complies with
      the conditions stated in this License.

   5. Submission of Contributions. Unless You explicitly state otherwise,
      any Contribution intentionally submitted for inclusion in the Work
      by You to the Licensor shall be under the terms and conditions of
      this License, without any additional terms or conditions.
      Notwithstanding the above, nothing herein shall supersede or modify
      the terms of any separate license agreement you may have executed
      with Licensor regarding such Contributions.

   6. Trademarks. This License does not grant permission to use the trade
      names, trademarks, service marks, or product names of the Licensor,
      except as required for reasonable and customary use in describing the
      origin of the Work and reproducing the content of the NOTICE file.

   7. Disclaimer of Warranty. Unless required by applicable law or
      agreed to in writing, Licensor provides the Work (and each
      Contributor provides its Contributions) on an "AS IS" BASIS,
      WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or
      implied, including, without limitation, any warranties or conditions
      of TITLE, NON-INFRINGEMENT, MERCHANTABILITY, or FITNESS FOR A
      PARTICULAR PURPOSE. You are solely responsible for determining the
      appropriateness of using or redistributing the Work and assume any
      risks associated with Your exercise of permissions under this License.

   8. Limitation of Liability. In no event and under no legal theory,
      whether in tort (including negligence), contract, or otherwise,
      unless required by applicable law (such as deliberate and grossly
      negligent acts) or agreed to in writing, shall any Contributor be
      liable to You for damages, including any direct, indirect, special,
      incidental, or consequential damages of any character arising as a
      result of this License or out of the use or inability to use the
      Work (including but not limited to damages for loss of goodwill,
      work stoppage, computer failure or malfunction, or any and all
      other commercial damages or losses), even if such Contributor
      has been advised of the possibility of such damages.

   9. Accepting Warranty or Additional Liability. While redistributing
      the Work or Derivative Works thereof, You may choose to offer,
      and charge a fee for, acceptance of support, warranty, indemnity,
      or other liability obligations and/or rights consistent with this
      License. However, in accepting such obligations, You may act only
      on Your own behalf and on Your sole responsibility, not on behalf
      of any other Contributor, and only if You agree to indemnify,
      defend, and hold each Contributor harmless for any liability
      incurred by, or claims asserted against, such Contributor by reason
      of your accepting any such warranty or additional liability.

   END OF TERMS AND CONDITIONS



## DemoForge SFX — Kenney CC0

DemoForge's SFX manifest inventories 260 recordings attributed to Kenney by the pinned upstream SFX analysis and Kenney asset catalogue. The snapshot is sourced from [latent-spaces/brag](https://github.com/latent-spaces/brag/tree/06379432a9243c951dfcc051153be18d2d261044/skills/brag/assets/sfx), pinned to commit `06379432a9243c951dfcc051153be18d2d261044`. The source records these Kenney asset packs as CC0/public domain; see [Casino Audio](https://kenney.nl/assets/casino-audio), [Impact Sounds](https://kenney.nl/assets/impact-sounds), [Interface Sounds](https://kenney.nl/assets/interface-sounds), [UI Audio](https://kenney.nl/assets/ui-audio), and Kenney's [licence FAQ](https://kenney.nl/support).

The complete source/hash/size inventory is `.agent/skills/DemoForge/assets/sfx/source-manifest.json`. Nine casino recordings are included as repository assets. The other 251 are retrieved only when needed into an isolated workspace by `.agent/skills/DemoForge/scripts/sync_sfx_assets.py`; the script verifies the Git blob SHA-1 and expected byte count before accepting each file and performs a final full-inventory verification. No claim is made that all 260 binary assets are stored in this repository.


## DemoForge — FFmpeg Skill — MIT

DemoForge vendors the local media-tool runtime and reference documentation from [kajisho5/ffmpeg-skill](https://github.com/kajisho5/ffmpeg-skill), pinned to commit `6e452fe4f3f1d15787a02c061e4a7736bf1fa2b6` (v4.40.44). The upstream `SKILL.md`, `scripts/`, `references/`, and complete MIT license are retained under `.agent/skills/DemoForge/references/ffmpeg/upstream/`. The integration is an optional source-media preparation and read-only final-MP4 QA module; HyperFrames remains DemoForge's sole composition, audio-mix, and final-render system. Upstream source files are retained verbatim; DemoForge-specific routing and boundaries are documented in `.agent/skills/DemoForge/references/ffmpeg/SKILL.md`.

MIT License

Copyright (c) 2026 kajisho5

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

## UIForge, QualityForge, and AnimForge — selected interface workflows — MIT

DevForge adapts the state workbench, change-scoped interface review, and frame-by-frame motion diagnostics from [jakubkrehel/skills](https://github.com/jakubkrehel/skills/tree/672ae44ace6aaed65b86cbb1e2fd6fbea0e79578). The exact inputs are [state-machine](https://github.com/jakubkrehel/skills/blob/672ae44ace6aaed65b86cbb1e2fd6fbea0e79578/skills/state-machine/SKILL.md), [interface-review](https://github.com/jakubkrehel/skills/blob/672ae44ace6aaed65b86cbb1e2fd6fbea0e79578/skills/interface-review/SKILL.md), [review-format](https://github.com/jakubkrehel/skills/blob/672ae44ace6aaed65b86cbb1e2fd6fbea0e79578/skills/better-interface/review-format.md), and [slow-motion](https://github.com/jakubkrehel/skills/blob/672ae44ace6aaed65b86cbb1e2fd6fbea0e79578/skills/better-motion/slow-motion.md). These are adaptations in existing skills, not an upstream plugin or library install. The complete [upstream MIT license](https://github.com/jakubkrehel/skills/blob/672ae44ace6aaed65b86cbb1e2fd6fbea0e79578/LICENSE) accompanies each adapted reference in both canonical and packaged skills.

MIT License

Copyright (c) 2026 Jakub Krehel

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

## RustForge — fast-anything (MIT option)

Adapted workflow and documentation from [EL4CTEO/fast-anything](https://github.com/EL4CTEO/fast-anything) at release v3.2.0, commit `632f1fbcca5edff8f648c0db286e7555765ccf95`. Upstream is dual-licensed MIT OR Apache-2.0; DevForge elects MIT for this adaptation. Runtime binaries and sources are not vendored. The complete notice is also retained at `.agent/skills/RustForge/references/fast-anything/LICENSE-MIT`.

MIT License

Copyright (c) 2026 EL4CTEO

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

## 3JSForge — CloudAI-X/threejs-skills

The 12 native Three.js specialist references are adapted from [CloudAI-X/threejs-skills](https://github.com/cloudai-x/threejs-skills/tree/0e181866f095b5f06d005133876e926515390d95), commit `0e181866f095b5f06d005133876e926515390d95`, MIT, Copyright (c) 2026 CloudAI-X. The complete upstream copyright and permission notice is retained at [3JSForge/LICENSE](../.agent/skills/3JSForge/LICENSE). React Three Fiber and related tooling are excluded; no runtime binaries or packages are vendored. Historical notices above remain applicable to retained legacy guidance.

## Scrolltide AI Studio (MIT portion only)

Copyright (c) 2026 Scrolltide. MIT applies to skill instructions, patterns, checks and scripts incorporated or adapted in AnimForge scroll-animations. Full [MIT notice](../.agent/skills/AnimForge/scroll-animations/LICENSE-MIT); [upstream dual license](https://github.com/scrolltide/ai-studio-skill/blob/c8f31ea93ee21ffc1531f7acdcc9a76d9775f062/LICENSE). No restricted library builds or downloaded media are redistributed.

## CreativeForge — AntiAlgorithm

Source: https://github.com/mankidev/antialgorithm, pinned to `8e00a8ef02820454e02553e4af3f2ab597122455` (plugin 1.1.0). MIT; Copyright (c) 2026 mankidev. Complete upstream notice retained in [.agent/skills/CreativeForge/LICENSE](../.agent/skills/CreativeForge/LICENSE) and its Claude mirror. Guidance and scripts are adapted; see CreativeForge's upstream-provenance reference for changes.

## UIForge color-expert — CC BY 4.0

UI colour guidance is adapted from [Color Expert by @meodai](https://github.com/meodai/skill.color-expert/tree/5bf7c7704d56bccc6aeea38c36bcf449abe56a6c), under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). DevForge narrows routing to UI colour decisions, condenses guidance and adds local Python tools and tests. Third-party transcripts, scrapes, books and source-derived references are excluded; see the [adaptation source record](../.agent/skills/UIForge/color-expert/references/sources.md). No endorsement implied.

## Additional local package notices

### DemoForge music and Brag

Happy Beats / Business Moves volumes 1, 9, 10, 11 and 12 by Sascha Ende (https://ende.app/en) are licensed under CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). Credit the exact volume, artist and license, and disclose edits on delivery.

The DemoForge adaptation of https://github.com/latent-spaces/brag retains this notice.

MIT License

Copyright (c) 2026 Shunit Haviv Hakimi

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

### UIForge

The typography guide adapts WondelAI web-typography 1.5.0. Reference revision 0dea03f507c913801c94516e352e6859116a02d5.
The modern-screenshot 4.7.0 bundle is MIT licensed, Copyright (c) 2021-present wxm. The complete notice is in UIForge/ui-craft/NOTICE.txt.

MIT License

Copyright (c) 2025 Wondel.ai sp. z o.o.

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in
all copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN
THE SOFTWARE.

### Project Intelligence: Repowise (AGPL-3.0-only)

Four unmodified guides from [repowise-dev/repowise](https://github.com/repowise-dev/repowise) are in `.agent/skills/project-intelligence/references/`: `exploration.md`, `architecture.md`, `code-health.md` and `modification-risk.md`. They stay under AGPL-3.0-only and are not covered by DevForge's MIT license. The full license text is in `.agent/skills/project-intelligence/references/LICENSE`. Exact source revisions are in `.agent/skills/project-intelligence/PROVENANCE.md`.

### Notices kept beside their files

| Source | License | Copyright | Local notice |
|---|---|---|---|
| [blader/humanizer](https://github.com/blader/humanizer) | MIT | Copyright (c) 2025 Siqi Chen | [VoiceForge/blader-rewrite/LICENSE](../.agent/skills/VoiceForge/blader-rewrite/LICENSE), [VoiceForge/legacy-humanizer/LICENSE](../.agent/skills/VoiceForge/legacy-humanizer/LICENSE) |
| [shir-danishyar/humanize](https://github.com/shir-danishyar/humanize) | MIT | Copyright (c) 2026 Shirhussain Danishyar | [VoiceForge/shir-validation/LICENSE](../.agent/skills/VoiceForge/shir-validation/LICENSE) |
| [seyedehsanhadi/sloptrim](https://github.com/seyedehsanhadi/sloptrim) | Apache-2.0 | Copyright 2026 Seyed Ehsan Hadi | [VoiceForge/sloptrim-validation/LICENSE.txt](../.agent/skills/VoiceForge/sloptrim-validation/LICENSE.txt), [VoiceForge/sloptrim-validation/NOTICE](../.agent/skills/VoiceForge/sloptrim-validation/NOTICE) |
| [udaysharmadev/Gravitas](https://github.com/udaysharmadev/Gravitas) | MIT | Copyright (c) 2026 GRAVITAS Contributors | [gravitas/LICENSE](../.agent/skills/gravitas/LICENSE) |
| [heygen-com/hyperframes](https://github.com/heygen-com/hyperframes) | Apache-2.0 | Copyright 2026 HeyGen, Inc. | [DemoForge/references/hyperframes/LICENSE](../.agent/skills/DemoForge/references/hyperframes/LICENSE), [media-use/LICENSE](../.agent/skills/media-use/LICENSE) |
| [ehmo/platform-design-skills](https://github.com/ehmo/platform-design-skills) | MIT | Copyright (c) 2026 | [UIForge/ui-craft/NOTICE.txt](../.agent/skills/UIForge/ui-craft/NOTICE.txt) |
| [curiositech/some_claude_skills](https://github.com/curiositech/some_claude_skills) | MIT | Copyright (c) 2025 Erich Owens | [UIForge/dark-mode-engineering/references/curiositech-MIT.txt](../.agent/skills/UIForge/dark-mode-engineering/references/curiositech-MIT.txt) |
| [ItsRealAJ/Never-Get-Hacked-Skill](https://github.com/ItsRealAJ/Never-Get-Hacked-Skill) | MIT | Copyright (c) 2026 ItsRealAJ | [QualityForge/security-audit/references/never-get-hacked-MIT.txt](../.agent/skills/QualityForge/security-audit/references/never-get-hacked-MIT.txt) |
| [cloudflare/security-audit-skill](https://github.com/cloudflare/security-audit-skill) | MIT | Copyright (c) 2025-2026 Cloudflare, Inc. | [QualityForge/security-audit/LICENSE-cloudflare-security-audit.txt](../.agent/skills/QualityForge/security-audit/LICENSE-cloudflare-security-audit.txt) |
| [derHaken/SuperAntigravity](https://github.com/derHaken/SuperAntigravity) | MIT | Copyright (c) 2026 SuperAntigravity Contributors | [writing-skills/LICENSE](../.agent/skills/writing-skills/LICENSE) |

The FLOW SEO method summary by Daniel Agrici is adapted under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/); see [seo-flow](../.agent/skills/RankForge/seo-flow/SKILL.md).

Bundled EB Garamond, Inter and JetBrains Mono fonts use the SIL Open Font License 1.1. Their notices sit beside the fonts: [DemoForge/references/hyperframes/hyperframes-creative/frame-presets/code-editorial/fonts/OFL-eb-garamond.txt](../.agent/skills/DemoForge/references/hyperframes/hyperframes-creative/frame-presets/code-editorial/fonts/OFL-eb-garamond.txt), [DemoForge/references/hyperframes/hyperframes-creative/frame-presets/code-editorial/fonts/OFL-inter.txt](../.agent/skills/DemoForge/references/hyperframes/hyperframes-creative/frame-presets/code-editorial/fonts/OFL-inter.txt), [DemoForge/references/hyperframes/hyperframes-creative/frame-presets/code-editorial/fonts/OFL-jetbrains-mono.txt](../.agent/skills/DemoForge/references/hyperframes/hyperframes-creative/frame-presets/code-editorial/fonts/OFL-jetbrains-mono.txt), [DemoForge/references/hyperframes/hyperframes/assets/frame-presets/code-editorial/fonts/OFL-eb-garamond.txt](../.agent/skills/DemoForge/references/hyperframes/hyperframes/assets/frame-presets/code-editorial/fonts/OFL-eb-garamond.txt), [DemoForge/references/hyperframes/hyperframes/assets/frame-presets/code-editorial/fonts/OFL-inter.txt](../.agent/skills/DemoForge/references/hyperframes/hyperframes/assets/frame-presets/code-editorial/fonts/OFL-inter.txt), [DemoForge/references/hyperframes/hyperframes/assets/frame-presets/code-editorial/fonts/OFL-jetbrains-mono.txt](../.agent/skills/DemoForge/references/hyperframes/hyperframes/assets/frame-presets/code-editorial/fonts/OFL-jetbrains-mono.txt).

## Supplemental pinned-license evidence (2026-12-22)

See [license evidence](license-evidence/README.md) for unmodified root texts retrieved from the recorded HyperFrames, Impeccable, brag, Gravitas and Never-Get-Hacked revisions. The [licensing audit](licensing-audit.md) identified unresolved imports and stale notice paths; no blanket MIT grant or compliance assertion is made. Preserve all prior copyright and permission notices.

## QualityForge — Tracecat security-audit (skill-specific MIT)

Copyright (c) 2025-2026 Cloudflare, Inc. The pinned [skill-specific MIT license](https://github.com/TracecatHQ/tracecat/blob/d10d919d93c5ecb80929512e3181e02104bfae8c/tracecat/agent/skill/library/skills/security-audit/LICENSE) is preserved at [LICENSE-TRACEcat-MIT](../.agent/skills/QualityForge/security-audit/LICENSE-TRACEcat-MIT). On the audit baseline, seventeen supporting files matched the upstream blobs; the adapted entrypoint and other sources are distinguished in the [provenance inventory](../.agent/skills/QualityForge/security-audit/PROVENANCE-LICENSE.md).

HyperFrames' pinned Apache-2.0 text is also retained in its [embedded reference directory](../.agent/skills/DemoForge/references/hyperframes/LICENSE-APACHE-2.0). See the [UI Craft notice record](../.agent/skills/UIForge/ui-craft/PROVENANCE-LICENSE.md) for Impeccable and Unslop source-specific license and modification status.

## RobloxForge

RobloxForge incorporates MIT material from JoCoding-Inc, Roblox Dev Skills contributors and Roblox Corporation, plus Apache-2.0 material from GameDev. UI and Studio adapt BetterDesigns Game UI Design, copyright (c) 2026 Atomic Design Inc, under the [MIT license](../.agent/skills/RobloxForge/licenses/betterdesigns/LICENSE). See [commit pins, license texts, notices and adaptation details](../.agent/skills/RobloxForge/PROVENANCE.md).

## Catalogue website — ComponentForge and Magic UI

The website's copy buttons, notices, loading indicators and recovery pages use ComponentForge Animated state icons, Copyright (c) 2026 Affan, under the [MIT license](../website/components/animated-icons/LICENSE-MIT.txt). Its routing graph adapts the travelling gradient of Magic UI's Animated beam, Copyright (c) Magic UI, under the [MIT license](../website/components/animated-beam/LICENSE.txt). See the [pins and changes](../website/components/README.md). Both notices ship with the built site.

## AnimForge choreography and GSAP guidance

Additional Emil Kowalski adaptations retain the [Emil MIT notice](../.agent/skills/AnimForge/LICENSE-Emil-MIT). GreenSock skill guidance retains the [GreenSock MIT notice](../.agent/skills/AnimForge/animation-engineering/references/gsap/LICENSE-MIT), copyright (c) 2026 GreenSock. See [revision and distribution boundaries](../.agent/skills/AnimForge/PROVENANCE.md) for the exact scope. No runtime, premium source or Transitions.dev collection is included.
