# CreativeForge integration

User authorized direct integration on main on 2026-12-15. Base `933cbad047f32e145ab2036086635668bc82e5f1`; AntiAlgorithm `8e00a8ef02820454e02553e4af3f2ab597122455` (MIT).

## Scope

CreativeForge is a selective shared creative-direction companion, not a mandatory lifecycle. AutoForge dispatches once; the appropriate UI, writing, motion, video, Three.js, SEO, brand or image specialist owns its workflow. Routine engineering, approved references, standard UI and protected facts are excluded. Blader remains VoiceForge's sole rewrite engine; UIForge retains palette and accessibility rules.

## Tooling

- Optional upstream seed vocabulary and compatibility logic, fixed axes, and selective rerolls.
- Stateless by default. Explicit project-specific SQLite history with transactional writes and 300-entry retention. No legacy migration or custom seed-value storage.
- Trusted local static SVGs only; conservative validation, staged XML, bounded worker execution, exclusive output paths. Private workers are not safe standalone interfaces. SVG diagnostics are not browser or WCAG audits.
- No automatic installs or network access. Optional renderer dependencies only in the authorized test environment.

## Validation

Source/manifest/license records and CI checks are included. Execute:
```sh
python -m unittest discover -s .agent/skills/CreativeForge/tests -p "test_*.py" -v
python -m unittest discover -s .agent/skills/AutoForge/tests -p "test_*.py" -v
python scripts/test-interface-workflows.py
```

For SVG rendering tests, set CREATIVEFORGE_RENDER_TESTS=1 and provision the documented optional dependencies in an isolated environment. For manual behavior evaluation, compare at least five representative open creative briefs with and without CreativeForge; rate specificity, originality, usability and constraint preservation blindly. Include fixed-reference and routine-fix negative cases. Do not claim creative improvement until measured.

## Blind comparison record (2026-12-23)

One completed blind comparison used two Sol high workers, one Sol xhigh blind judge, mixed answer order, five open creative briefs and two negative controls (fixed-reference and routine-fix), **one replicate**.

| Dimension (1–5) | Plain mean (open briefs) | Guided mean (open briefs) | Controls (briefs 6–7, both plain & guided) |
| --- | ---: | ---: | ---: |
| Specificity | 5.0 | 4.8 | 5.0 |
| Originality | 3.6 | 4.2 | 3.0 |
| Usability | 4.8 | 4.0 | 5.0 |
| Constraint preservation | 5.0 | 5.0 | 5.0 |

**Limits and interpretation:** This is a single replicate with a small sample (five open briefs, two controls) judged by one model judge rather than human reviewers. While guided responses scored higher on originality (+0.6) and matched on constraint preservation (5.0) and both negative controls, they scored lower on usability (-0.8) and slightly lower on specificity (-0.2). Do not claim general creative improvement from this run alone; additional replicates and human evaluation remain open.

**Not reproducible:** the briefs, prompts, outputs, judge rubric, per-brief scores and exact model IDs of this run were not kept, so nobody can recompute the table.

**Next comparison:** store all of those with the results. Run three arms (plain, CreativeForge without the seed, CreativeForge with the seed), at least three replicates each, with a blind pairwise judge.

The original integration account predates subsequent independent review and local validation. Check actual CI outcomes; do not disable or bypass checks.
