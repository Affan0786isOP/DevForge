#!/usr/bin/env bash
# Local fixture checks for audit-repo.sh. The fake Git never inspects a repository.
set -euo pipefail

HERE=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)
TEMP=$(mktemp -d)
trap 'rm -rf -- "$TEMP"' EXIT
TARGET="$TEMP/fixture repository"
mkdir -p -- "$TARGET/.git" "$TARGET/app" "$TEMP/tools"
export AUDIT_GIT_MARKER="$TEMP/git-called"
cat > "$TEMP/tools/git" <<'EOF'
#!/usr/bin/env bash
printf 'called\n' > "$AUDIT_GIT_MARKER"
exit 99
EOF
chmod +x -- "$TEMP/tools/git"
printf '[core]\n\tbare = false\n' > "$TARGET/.git/config"
export PATH="$TEMP/tools:$PATH"

# The test data is synthetic and never valid for a real provider.
SYNTHETIC='sk_live_fixtureSecretOnly001'
PASS='dummy-database-password'
PROJECT_KEY='sk-proj-Dummy_Fixture-Dummy_Fixture-Dummy_Fixture'
printf 'VITE_PRIVATE_KEY=%s\nDATABASE_URL=postgres://dev:%s@db.local/dev\n' "$SYNTHETIC" "$PASS" > "$TARGET/app/config file.ts"
printf 'VITE_PUBLIC_SECRET=fixtures-value\n' >> "$TARGET/app/config file.ts"
printf 'TOKEN_VALUE=fixture_env_dummy\n' > "$TARGET/.env"
printf 'const k = "%s";\n' "$PROJECT_KEY" > "$TARGET/app/llm.ts"
printf 'SECRET=sk_live_skippedLinkedBlob001\n' > "$TEMP/outside"
# Hard links are supported by the normal Windows and POSIX fixture filesystems.
ln -- "$TEMP/outside" "$TARGET/linked.ts"

check_report() {
  local report=$1
  grep -q 'SECRET-01' "$report"
  grep -Fq './app/config file.ts:1' "$report"
  grep -q 'working tree only' "$report"
  grep -Fq './app/llm.ts:1' "$report"
  if grep -Eq "$SYNTHETIC|$PROJECT_KEY|$PASS|fixtures-value|skippedLinkedBlob001|linked\.ts" "$report"; then
    printf 'Audit report contained source text or a skipped path.\n' >&2
    exit 1
  fi
  test ! -e "$AUDIT_GIT_MARKER"
}

for mode in default --brief --all; do
  if [ "$mode" = default ]; then
    bash "$HERE/audit-repo.sh" "$TARGET" > "$TEMP/report"
  else
    bash "$HERE/audit-repo.sh" "$mode" "$TARGET" > "$TEMP/report"
  fi
  check_report "$TEMP/report"
done

if TMPDIR="$TARGET" bash "$HERE/audit-repo.sh" "$TARGET" >/dev/null 2>&1; then
  printf 'Audit accepted a scratch directory inside the target.\n' >&2
  exit 1
fi
# A Python service with no manifest, and one below a Node project, still get the Python checks.
mkdir -p -- "$TEMP/python only" "$TEMP/mixed/services/api"
printf 'from flask import Flask\napp = Flask(__name__)\napp.run(debug=True)\n' > "$TEMP/python only/app.py"
cp -- "$TEMP/python only/app.py" "$TEMP/mixed/services/api/app.py"
printf '{"dependencies":{"react":"1"}}\n' > "$TEMP/mixed/package.json"
for target in "$TEMP/python only" "$TEMP/mixed"; do
  bash "$HERE/audit-repo.sh" "$target" > "$TEMP/report"
  grep -q 'PY-01' "$TEMP/report"
  grep -q 'python backend' "$TEMP/report"
done
printf 'Audit scanner fixtures passed.\n'
