#!/usr/bin/env bash
# Compatibility entry point for verify.py, the only verifier.
# Usage: bash verify.sh [LANG | --lang LANG] [verify.py options]
# Exit codes: 0 = PASS, 1 = FAIL, 2 = UNVERIFIED
here=$(cd -- "$(dirname -- "$0")" && pwd)
if [ $# -gt 0 ] && [[ "$1" != -* ]]; then set -- --lang "$@"; fi
for py in python3 python; do
  if "$py" -c '' >/dev/null 2>&1; then exec "$py" "$here/verify.py" "$@"; fi
done
echo "VERDICT: UNVERIFIED -- Python 3 not found"
exit 2
