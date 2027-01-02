# Sloptrim diagnostic integration

Source: https://github.com/seyedehsanhadi/sloptrim at v0.9.10 (`c336e6f`).

The integrated runtime is scripts/detect.py. It is local and uses the Python standard library. Run it against a temporary text file or pass text through stdin. Use scan mode only.

The optional scripts/benchmark_frontier.py helper runs the upstream benchmark against an external dataset supplied separately at the pinned revision. The dataset itself is not included. The aggregate results metadata, which upstream re-measured in 0.9.9, and its offline unit tests are retained. DevForge has not reproduced those figures.

The upstream skill, detector, pattern reference, ethics statement, original license, NOTICE, and relevant offline tests are retained for provenance and maintenance. Plugin hooks, install commands, UI assets, statusline integration, and external benchmark datasets are intentionally excluded. See the composite's references/source-audit.md for the scope and reasons.
