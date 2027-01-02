#!/usr/bin/env bash
# Compatibility entry point for verify.py, the only verifier.
# Usage: bash run-checks.sh [project-root]
# Exit codes: 0 = PASS, 1 = FAIL, 2 = UNVERIFIED
exec "${BASH:-bash}" "$(dirname -- "$0")/verify.sh" --root "${1:-.}"
