> Archived planning record. Status statements below apply to the original review. See [current integrations](integration-record.md) and [contribution guidance](../CONTRIBUTING.md).

# UIForge Contradiction Audit Plan

**Repository:** `Affan0786isOP/DevForge`  
**Target:** `.agent/skills/UIForge/` and the shared rules/references it depends on  
**Audit mode:** Read-only  
**Status:** Plan approved for execution; audit not yet completed

## 1. Objective

Audit UIForge for contradictory, duplicated, stale, ambiguous, or unreachable instructions that could cause an agent to choose the wrong workflow or apply incompatible frontend guidance.

The audit must preserve DevForge's progressive-loading model: composite skills act as routers, specialist skills contain focused instructions, and shared references should be loaded only when relevant.

## 2. Scope

### Primary scope

Inspect the UIForge composite entrypoint and all 12 nested specialists:

- `ui-craft`
- `ui-ux-pro-max`
- `landing-page-design`
- `visual-redesign`
- `prototype`
- `pixel-perfect`
- `apple-design`
- `break-ui`
- `dark-mode-engineering`
- `mobile-native`
- `pick-ui-library`
- `web-design-guidelines`

### Dependency scope

Follow every UIForge instruction that points outside the UIForge directory, including:

- `.agent/rules/frontend-design-defaults.md`
- Relevant AnimForge entrypoints, specialist skills, and shared references
- Referenced critique, craft, accessibility, responsive-design, and verification documents
- Any other explicitly linked DevForge skill or reference

Do not expand into unrelated skill families unless a UIForge document creates a direct dependency.

## 3. Audit principles

1. **Read-only first:** do not edit, rename, delete, move, or reformat repository files during the audit.
2. **Evidence before judgment:** every reported contradiction must cite the exact files and relevant sections or line ranges.
3. **Distinguish severity:** separate genuine conflicts from duplication, stale links, unclear precedence, and harmless conditional overlap.
4. **Respect conditional guidance:** two instructions are not contradictory merely because they differ when their conditions or scopes are different.
5. **Preserve working architecture:** do not replace the composite/specialist structure or consolidate skills simply to reduce file count.
6. **Minimal remediation:** propose the smallest correction that restores clarity and correct routing.
7. **No silent policy changes:** recommendations must state which instruction should take precedence and why.

## 4. Execution phases

### Phase 1 — Establish the instruction hierarchy

Read the UIForge composite, relevant repository-wide frontend rules, and the shared references it invokes.

Record:

- Which file is authoritative for each concern
- Which instructions are defaults versus task-specific overrides
- Whether specialist skills inherit, override, or merely supplement shared rules
- Whether precedence is explicit where two sources can govern the same decision

**Output:** an authority and inheritance map.

### Phase 2 — Build the specialist comparison matrix

Read every UIForge specialist entrypoint and its referenced supporting files.

Compare overlapping guidance across these concern areas:

| Concern | Questions to resolve |
|---|---|
| Visual direction | Are aesthetic defaults compatible, and are task-specific exceptions clear? |
| Typography | Do font, hierarchy, scale, and readability rules conflict? |
| Colour and theming | Are palette, semantic-token, and theme ownership rules consistent? |
| Layout and spacing | Are density, width, grid, and responsive rules compatible? |
| Components | Do component reuse, custom-build, and design-system instructions agree? |
| Accessibility | Are keyboard, focus, contrast, motion sensitivity, and semantics consistent? |
| Responsive behaviour | Are breakpoints and mobile/tablet/desktop expectations aligned? |
| Motion | Do duration, easing, reduced-motion, and animation ownership rules agree? |
| Dark mode | Is there one clear source of truth for theme state and tokens? |
| Libraries | Are selection, installation, and existing-project constraints compatible? |
| Verification | Are screenshot, browser, device, and quality checks clearly assigned? |
| Scope control | Do instructions agree on preserving existing architecture and limiting changes? |

For each overlap, classify it as compatible, conditional, duplicated, ambiguous, or contradictory.

### Phase 3 — Audit routing and references

Validate every internal path, skill name, reference path, and handoff instruction.

Check for:

- Links to missing or renamed skills
- Incorrect relative paths
- References to obsolete skill families
- Handoffs to a skill that does not own the described task
- Nested skills that exist but are not discoverable from their intended router
- References that point to a composite when a specialist is required, or vice versa
- Instructions that require loading unnecessary or unrelated skills

**Output:** a routing and reference integrity list.

### Phase 4 — Inspect shared standards for collisions

Compare shared frontend and motion guidance against specialist-level instructions.

Pay particular attention to duplicated standards that may drift over time, including:

- Motion timing and easing
- Responsive behaviour
- Accessibility and reduced-motion requirements
- Typography and visual hierarchy
- Dark-mode ownership
- UI critique and quality gates

Do not label repeated guidance as a contradiction unless the wording or resulting behaviour is incompatible. Where repetition is intentional, record whether it should remain local or become a clearly referenced shared standard.

### Phase 5 — Produce the contradiction register

Create one evidence-backed entry for each issue, using this format:

| Field | Required content |
|---|---|
| ID | Stable identifier, e.g. `UIF-001` |
| Severity | Critical, high, medium, or low |
| Classification | Contradiction, stale reference, ambiguity, duplication, or routing gap |
| Source A | Exact file and section/line range |
| Source B | Exact file and section/line range, when applicable |
| Evidence | Short description of the conflicting or problematic instructions |
| Impact | What an agent may do incorrectly |
| Recommendation | Smallest proposed correction |
| Dependencies | Other files or routes affected |
| Confidence | Confirmed or needs validation |

Severity guidance:

- **Critical:** prevents the intended workflow or can cause materially unsafe/destructive instruction execution.
- **High:** directs agents to the wrong skill or produces incompatible implementation decisions.
- **Medium:** creates recurring ambiguity, inconsistent outputs, or duplicated sources of truth.
- **Low:** editorial or discoverability issue with limited behavioural impact.

### Phase 6 — Rank remediation without editing

Group recommendations into:

1. Broken routing and missing references
2. Direct instruction conflicts
3. Unclear authority or precedence
4. Duplicated standards that can drift
5. Editorial and discoverability improvements

For each recommendation, state its blast radius and regression risk. Prefer a one-line path correction or a narrowly scoped precedence clarification over broad rewrites.

### Phase 7 — Verify the proposed correction set

Before any future remediation is authorized, define checks that would confirm:

- Every referenced path resolves
- Every specialist remains reachable from the correct router
- No specialist is unintentionally removed or bypassed
- Shared standards have a clear owner
- Conditional guidance remains conditional
- No unrelated DevForge skill family is changed
- The progressive-loading model remains intact

The audit itself ends with recommendations only. Actual edits, commits, and regression checks require a separate implementation step.

## 5. Preliminary leads to validate

These are investigation leads from an initial routing review, not a completed audit:

1. `UIForge/mobile-native/SKILL.md` appears to reference the former `.agent/skills/motion-engineering/` path. The current motion skill family appears to be under `.agent/skills/AnimForge/`. Validate both the intended target and all related references before recommending a path correction.
2. `UIForge/break-ui/SKILL.md` appears to route visual critique to `emil-design-eng`, which was not found at the referenced path. Check whether the intended destination is the UIForge `ui-craft` specialist and its critique reference.
3. Compare motion guidance in `ui-craft`, `ui-ux-pro-max`, `prototype`, and any linked AnimForge policy. Determine whether differences are task-specific or genuinely incompatible.
4. Check the dark-mode and UI-library selection instructions together. Existing-provider guidance and a library-selection option may be compatible; do not report a contradiction without proving that they require competing sources of truth.

Revalidate these leads against the current repository contents when executing the audit.

## 6. Required deliverables

The completed audit should produce:

1. **Contradiction Register** — prioritized, evidence-backed issue list.
2. **Authority & Routing Map** — composite-to-specialist relationships, shared standards, and verified references.
3. **Minimal Remediation Plan** — ordered, low-blast-radius corrections with regression checks.

## 7. Completion criteria

The audit is complete only when:

- All 12 UIForge specialists and their relevant references have been inspected.
- All UIForge cross-links and handoffs have been checked.
- Overlapping instruction areas have been compared against shared rules.
- Every reported issue has direct evidence and a classification.
- Conditional differences are not misreported as contradictions.
- Recommendations preserve DevForge's existing architecture.
- No repository files have been changed as part of the read-only audit.

---

**Boundary:** This document records the audit plan only. It does not claim that the full audit has been performed, and it does not authorize changes to UIForge skills.
