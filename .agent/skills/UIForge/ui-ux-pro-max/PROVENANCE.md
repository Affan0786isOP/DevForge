# Provenance

Imported from [nextlevelbuilder/ui-ux-pro-max-skill](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill) at `d18aea91eae076fc7259ac546a4774b6c2` (see `SOURCES.md`). MIT; the licence text is in [LICENSE](LICENSE).

## Upstream fixes ported by hand (2 January 2027)

| Upstream PR | Merge commit | What |
| --- | --- | --- |
| #715 | `91feba57786a35c2b397ce060ed9075f0179b447` | shorthand hex colour search |
| #722 | `8b5fb8cac306bca82d2842e99231f3ff561955ef` | Three.js pointer coordinates subtract the canvas offset |
| #744 | `ac914674f125a7db527ce23a5070269ba045ad3f` | fail when required data files are missing |
| #819 | `2f9be02dc029aad58f3d3acb3538c7e2c3ec7846` | "store" queries no longer match Pharmacy |
| #858 | `336a501bafa5d34c3d91f39b45d35636d410252b` | lawyer, salon and other local-business terms |

Local changes: application queries get an application pattern, output names the matched category, and several guideline rows are corrected. Regression checks are in `scripts/test_corrections.py`.
