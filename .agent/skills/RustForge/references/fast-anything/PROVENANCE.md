# Provenance

Upstream: https://github.com/EL4CTEO/fast-anything

Pinned source commit: `14d771da5b56ac737a2d9a798f3069d9a1c118f2` (release v3.5.0, previously v3.2.0 at `632f1fbcca5edff8f648c0db286e7555765ccf95` and v1.6.0 at `029942b822119bdbcb8a7762c59d257aec026a51`). The Markdown references adapt the upstream V3 agent workflow and runtime documentation. Runtime sources, binaries, upstream skill entrypoints, plugin manifests and MCP configuration remain upstream. The 3.5.0 re-pin was checked on 2027-01-02: the diff from 3.2.0, the GitHub release, the npm package's recorded commit and build provenance, and the smoke workflow's two fixtures on a Windows GNU source build.

The dedicated smoke workflow builds the pinned source separately and uses the upstream synthetic Python and TypeScript workloads with DevForge-written Rust port fixtures. It checks CLI integration, replay, the fallback switch and rollback. Application performance and agent behavior require separate evidence.

Upstream declares MIT OR Apache-2.0. DevForge elects the MIT option for the adapted material and retains the complete [MIT notice](LICENSE-MIT). See the root source register, import manifest and third-party notices. The rewrite-rs specialist map and its BSD-3-Clause notice have separate provenance.
