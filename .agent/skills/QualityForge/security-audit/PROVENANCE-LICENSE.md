# Security-audit provenance

## Cloudflare security-audit-skill (MIT)

Source: [cloudflare/security-audit-skill at ff8913ca](https://github.com/cloudflare/security-audit-skill/tree/ff8913caf8fbc0be2ab7de3d2fc0b4da9c32fd16/skills/security-audit), Copyright (c) 2025-2026 Cloudflare, Inc. The MIT license is in [LICENSE-cloudflare-security-audit.txt](LICENSE-cloudflare-security-audit.txt). Hashes are upstream Git blob SHAs; check a file with `git hash-object <file>`.

Unchanged files:

- `AI-AND-LLM.md` — `a2071c3d5e528454ad62490367a880aa56777aa1`
- `ATTACK-CLASSES.md` — `470a07255ff18b4f102e2096c7b05f890fcfebc7`
- `CLIENT-SIDE.md` — `5c0a3db8e274bad9e4d05bee281969a4fd07c109`
- `CLOUD-AND-DEPLOYMENT.md` — `5e58e68079a952b7d7bdf880263715ebbc6ff5fc`
- `DATA-ISOLATION-AND-LIFECYCLE.md` — `acf89b2209c60f5151e51317752324dca4c35448`
- `DESKTOP-MOBILE-AND-LOCAL-IPC.md` — `da75ef881826ba4eb773d1b1e0b7a9ae0cc53a51`
- `MEMORY-SAFETY-AND-BINARY.md` — `ded747153a1dab0fadb269af4e1032dc584253c8`
- `PROTOCOLS-RPC-AND-MESSAGING.md` — `c635e466a5b942284638c1526feefdd640b70e37`
- `RESOURCE-EXHAUSTION-AND-AVAILABILITY.md` — `0e151553a7b014dde9e87a9daac17a2a60294a55`
- `SUPPLY-CHAIN-AND-RELEASE.md` — `b58abcb65668809637029ef1a8ba35d3028dd8c8`
- `WEB-PROTOCOL-AND-AUTH.md` — `2353a21f056890d307534475a2279657c09895db`
- `report-schema.json` — `55815a3687a45fff63d8ebf20068611bd6ad6d9a`
- `safe-open.cjs` — `a2ecbcd11c9a1f791e29e02b13a9675bbe2b09b7`
- `safe-open.test.cjs` — `d01aedce663a57c6f1c513b4e91b2a49afdd70ab`
- `validate-coverage-ledger.cjs` — `8e60fd8c5377f6df75770e26e81bfdbabf8b9239`
- `validate-coverage-ledger.test.cjs` — `bdec33cecdedce1210781024e91fcf58f09a1962`
- `validate-findings.cjs` — `7c6677017bba82198a51bb12ad7c542526860d42`

Changed by DevForge (the hash is the upstream file the change starts from):

- `HUNTING.md` — `509c4e0e6b27d07fe3500d7dd0a8addba27ddfda`: links to upstream `SKILL.md` point to `FULL-AUDIT.md`.
- `RECONNAISSANCE.md` — `00e1f74d3627075dcb3ced277c6873f8615de3c3`: the same links; the threat-model rules are in `FULL-AUDIT.md`; the dependency check does not need upstream's unit-review tools.
- `VALIDATION-AND-REPORTING.md` — `dc82559c3485563f61a11efb8b1556436a07b5cd`: the same links; the secret rule is in `FULL-AUDIT.md`.
- `validate-findings.test.cjs` — `1f4ec52d539f16e8edf0758129a4729687a26ac1`: longer command timeout and the spawn error in failure output.
- `FULL-AUDIT.md` — DevForge adaptation of the six-phase parts of upstream `SKILL.md`; takes the promotion procedure and the `DATA_RULE` and `SECRET_RULE` prompt parts verbatim.
- `DIFF-REVIEW.md` — DevForge adaptation of upstream `diff-review/instructions.md`, without its pipeline scripts.
- `SKILL.md` — DevForge composite (this source and Never-Get-Hacked).

Not imported: upstream's `DELEGATION.md` and `delegate/` (they start agent processes and drive a run from scripts, while DevForge leaves delegation to the host's authorization and to AgentForge), and the `diff-review/`, `unit-review/` and `deps/` tools.

## Earlier source

DevForge first took these playbooks from [Tracecat at d10d919d](https://github.com/TracecatHQ/tracecat/tree/d10d919d93c5ecb80929512e3181e02104bfae8c/tracecat/agent/skill/library/skills/security-audit), which carried this directory under a [specific MIT license](https://github.com/TracecatHQ/tracecat/blob/d10d919d93c5ecb80929512e3181e02104bfae8c/tracecat/agent/skill/library/skills/security-audit/LICENSE) of Cloudflare, Inc., preserved in [LICENSE-TRACEcat-MIT](LICENSE-TRACEcat-MIT). The parent repository's AGPL license is not the grant for those files. Parts of `SKILL.md` and `FULL-AUDIT.md` still derive from that copy.

## Never-Get-Hacked

[Never-Get-Hacked](https://github.com/ItsRealAJ/Never-Get-Hacked-Skill/tree/1d933416ff5817b77f5bd8da82bfc568019b6762) has a separate [MIT notice](../../../../docs/license-evidence/never-get-hacked-MIT.txt). Remaining files, other sources and changes require independent provenance review. This notice does not assert a blanket license over the whole directory.
