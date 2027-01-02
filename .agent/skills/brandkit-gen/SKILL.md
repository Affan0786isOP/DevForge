---
name: brandkit-gen
description: >-
  Generate brand kits, logo concepts, visual identity systems, color palettes, brand boards, and brand guidelines presentations. Use for identity imagery or prompt blueprints across 14 visual modes, multi-panel layouts, originality checks, and single-panel repair. Images and prompts only. No code.
---

# Brand-Kit Image Generation

Studio-grade identity system and visual brand board generation pipeline.

## Workflow (Load References Only for the Active Phase)

0. **Reference acquisition** — If supplied, analyze reference DNA and set mode (**Inspiration** vs **Asset** to preserve the user's own mark). Read [foundations-and-strategy.md](references/foundations-and-strategy.md).
1. **Brand strategy** — Write a 3–5 line Brand Strategy Brief (category, audience, core metaphor, emotional promise).
2. **Identity architecture** — Choose ONE visual mode, layout, canvas treatment, logo method, typography, and tagline energy. Read only the chosen mode and needed sections from [visual-modes.md](references/visual-modes.md). Run the logo reduction ladder if generating a new mark.
3. **Composition & prompt blueprint** — Assign panel roles, anchors, rhythm, and frozen logo description using [composition-and-mockups.md](references/composition-and-mockups.md). Include explicit anti-patterns (`WHAT THIS IS NOT`).
4. **Pre-render prompt check** — Run the prompt-side checks in [anti-slop-and-checklists.md](references/anti-slop-and-checklists.md) (28-point split checklist) before generating.
5. **Generate or deliver prompts** — If an image-generation tool is available, generate the board and run the post-render image checks. **If no image generator is available, output the complete structured prompt blueprint(s) and state that no image was generated.**
6. **Panel surgery (if 1–2 panels fail)** — Regenerate weak panels standalone using [surgery-and-originality.md](references/surgery-and-originality.md).
7. **Originality & favicon verification** —
   - **Favicon check:** downsample the rendered/exported mark to `16×16` pixels and inspect it directly when tools allow; otherwise report it as unverified.
   - **Originality check (Inspiration mode with reference):** run the geometry-difference audit in [surgery-and-originality.md](references/surgery-and-originality.md). State explicitly in delivery that this compares only against the supplied reference and **no trademark or prior-art search was performed**.
8. **Deliver** — Share the final board (or prompt blueprints) with a 2–3 line direction summary and any unverified checks.

## Defaults (User Brief & Approved Palette Always Win)
1. **Never Clone Reference Images:** In Inspiration mode, extract atmosphere, layout rhythm, and palette DNA; never copy reference names, logos, or symbols. In Asset mode, preserve the user's own mark verbatim.
2. **Palette Discipline (Default):** Start with up to 3 hues and off-black/off-white bases to curb clutter. Override freely whenever the user's brief, approved palette, or chosen mode (e.g., Mode 14) specifies pure `#000000`/`#FFFFFF` or additional colors.
3. **Favicon Legibility:** Keep newly designed marks simple enough to remain distinct when downscaled to 16×16 pixels.

## Optional creative direction

CreativeForge may help generate open identity concepts rooted in the actual brand, without overriding approved marks, constraints, reference rights, originality checks or favicon legibility. This specialist retains its image-generation and QA workflow.

**Direct invocation** — route through `AutoForge` once for approval and verification. In an active workflow, do not re-enter AutoForge. Use `AgentForge` only for authorized, supported delegation.
