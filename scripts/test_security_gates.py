"""Run the shell blocks of security-audit/references/gates.md against stub tools.

No real scanner, provider CLI or network is used: PATH holds only a few text
utilities and the stubs written here.
"""
import os
import re
import shutil
import subprocess
import tempfile
import unittest
from unittest import mock
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / ".agent/skills/QualityForge/security-audit"
GATES = SKILL / "references/gates.md"
BASH = shutil.which("bash")

UTILITIES = "awk bash cat cut date find grep head mktemp paste rm sed seq sort tail tr uniq wc xargs".split()
TOOLS = ("curl dig docker gh git gitleaks jq nmap node npm npx osv-scanner psql semgrep "
         "stripe trufflehog vercel whois").split()

# Lines that only read fixture files, so they may pass with no tool at all.
FILE_ONLY = (
    "data-map exists", "processor inventory", "retention policy", "breach runbook", "every field has ",
    "no empty values", "no unsigned required BAA", "runbook names", "every outbound host", "[ATTEST]",
    "install scripts disabled", "all actions pinned", "explicit workflow permissions", "no pull_request_target",
    "lockfile resolves", "repo-specific agent", "at least one deterministic", "hash-pinned requirements",
    "no secret in agent", "MCP read_only", "deny rows", "route auth-call", "no unscoped object",
    "differential authz tests", "no secret behind", "artifact grep", "no source maps", "no public:true",
    "limiter uses shared state", "signature verification present", "webhook reads", "prices resolved",
    "idempotency table", "no grant on the success", "no live Stripe", "update automation",
    "release-age cooldown",
)

CURL_STUB = r"""#!/bin/bash
out=/dev/null head= format= url= method=GET data= cookie=
while [ $# -gt 0 ]; do
  case $1 in
    -o) out=$2; shift ;; -D) head=$2; shift ;; -w) format=$2; shift ;; -X) method=$2; shift ;;
    -d) data=$2; shift ;; -H) case $2 in Cookie:*) cookie=${2#Cookie: } ;; esac; shift ;;
    --max-time|--connect-timeout|-m) shift ;; http*) url=$1 ;;
  esac
  shift
done
reply() {  # code body [extra header]
  [ -n "$head" ] && printf 'HTTP/1.1 %s\r\n%s\r\n' "$1" "${3:-}" > "$head"
  printf '%s' "$2" > "$out"
  s=${format//'%{http_code}'/$1}; s=${s//'%{time_total}'/0.010}; printf '%b' "$s"
  exit 0
}
dead() { s=${format//'%{http_code}'/000}; s=${s//'%{time_total}'/0}; printf '%b' "$s"; exit "$1"; }
[ "${CURL_MODE:-}" = dead ] && dead 7
all=$'strict-transport-security: x\r\nx-content-type-options: nosniff\r\nx-frame-options: DENY\r\nreferrer-policy: x\r\npermissions-policy: x\r\ncontent-security-policy: x\r\nset-cookie: __Host-s=1\r\n'
case $url in
  https://crt.sh/*) reply 200 '[{"name_value":"old.example.test"}]' ;;
  https://old.example.test/) dead 6 ;;
  *known_exploited*) reply 200 '{"vulnerabilities":[]}' ;;
  *firebaseio*|*googleapis*) reply 403 '{"error":"PERMISSION_DENIED"}' ;;
  */auth/v1/signup) reply 422 '{"error_code":"signup_disabled"}' ;;
  */rest/v1/profiles*) reply 403 '{"code":"42501"}' ;;
  */rest/v1/*) case $method:${CURL_PATCH:-} in
      PATCH:no-row) reply 200 '[]' ;; PATCH:changed) reply 200 '[{"id":"row-1","role":"admin"}]' ;;
      PATCH:*) reply 401 '{"code":"42501"}' ;; *) reply 200 '[]' ;; esac ;;
  http://localhost:3000/api/me) [ -f "$STATE/started" ] && reply 401 no; dead 7 ;;
  http://localhost:3000/) reply 200 ok ;;
  */.well-known/security.txt) reply 200 'Expires: 2999-01-01T00:00:00Z' ;;
  */api/me) case $cookie in a) reply 200 alice ;; b) reply 200 bob ;; *) reply 401 no ;; esac ;;
  */api/auth/login) case $data in *a@b.c*) reply 429 slow ;; *) reply 401 denied ;; esac ;;
  */api/webhooks/stripe) reply 400 bad ;;
  */api/pro-feature) reply 403 no ;;
  */api/items*) reply 200 '[{"id":1}]' ;;
  */api/email|*/api/send|*/api/sms|*/api/invite|*/api/contact) reply 401 no ;;
  "$SITE"/) reply 200 ok "$all" ;;
  "$SITE"/*) reply 404 no ;;
  *) reply 404 no ;;
esac
"""

CLEAN = {
    "curl": CURL_STUB,
    "dig": r"""#!/bin/bash
echo ';; ->>HEADER<<- opcode: QUERY, status: NOERROR, id: 1'
case "$4 $5" in
  "CAA "*|"DS "*) echo "x. 300 IN $4 0 value" ;;
  "TXT _dmarc."*) echo 'x. 300 IN TXT "v=DMARC1; p=reject"' ;;
  "TXT "*) echo 'x. 300 IN TXT "v=spf1 -all"' ;;
esac
""",
    "docker": "exit 0",
    "gh": r"""case "$2" in
  */keys) echo 0 ;; */permissions/workflow) echo read ;; */protection) echo url ;;
esac""",
    "gitleaks": "exit 0",
    "jq": r"""case "$*" in *name_value*) echo old.example.test ;; esac""",
    "nmap": "echo '443/tcp open'",
    "node": "exit 0",
    "npm": r"""case "$*" in "run start") : > "$STATE/started" ;; esac""",
    "npx": "exit 0",
    "osv-scanner": "exit 0",
    "psql": r"""case "$*" in
  *entitlement_grants*) [ -f "$STATE/granted" ] && echo 1 || echo 0 ;;
  *entitlements*) echo active:1 ;;
  *pg_tables*) echo profiles ;;
esac""",
    "semgrep": "exit 0",
    "stripe": r""": > "$STATE/granted"; echo '{}'""",
    "trufflehog": "exit 0",
    "vercel": "echo 'KEY Encrypted Production'",
    "whois": "echo 'Domain Status: clientTransferProhibited'",
}

BROKEN = {name: "echo 'boom: tool error' >&2; exit 2" for name in TOOLS}
BROKEN["curl"] = CURL_STUB  # used with CURL_MODE=dead

PINNED = "actions/checkout@fbc6f3992d24b796d5a048ff273f7fcc4a7b6c09"
KEYS = ("hw-keys-email hw-keys-registrar hw-keys-github hw-keys-hosting hw-keys-stripe totp-sms-removed "
        "recovery-codes-on-paper github-oauth-apps-audited registrar-email-offdomain push-protection-enabled "
        "preview-protection-verified spend-cap-with-automatic-action supabase-mailer-notifications-all-enabled "
        "security-events-table-append-only log-export-offprovider restore-drill-completed "
        "audit-logs-exported-offprovider credentials-rotated dns-records-deleted zero-active-api-keys "
        "zero-webhook-endpoints zero-authorized-oauth-apps zero-deploy-keys zero-running-projects "
        "data-exported processors-instructed-to-delete domain-renewal-or-deliberate-release "
        "mx-spf-dkim-dmarc-removed-last").split()

FIXTURE = {
    "security/data-map.yaml": "- name: email\n  read_by: x\n  purpose: x\n  lawful_basis: x\n  retention: x\n",
    "security/processors.yaml": "name: none\n",
    "security/retention.md": "x\n",
    "security/attestations.yaml": "".join(f"{k}:\n  date: {date.today()}\n" for k in KEYS),
    "security/.keep": "",
    "docs/breach-runbook.md": "72 hours, 60 days, 45 days\n",
    ".npmrc": "ignore-scripts=true\n",
    ".gitignore": ".env\n.env.local\n.mcp.json\n.claude/settings.local.json\n",
    ".mcp.json": '{"url": "x?read_only=true"}\n',
    ".env": "NEXT_PUBLIC_SITE_NAME=demo\n",
    "package-lock.json": '{"resolved": "https://registry.npmjs.org/a/-/a-1.0.0.tgz"}\n',
    ".github/dependabot.yml": "cooldown: {}\n",
    ".github/workflows/ci.yml": f"permissions: {{contents: read}}\nsteps:\n  - uses: {PINNED} # v5\n  - uses: ./local\n",
    ".claude/claude-security-guidance.md": "x\n",
    ".claude/security-patterns.yaml": "queryRawUnsafe\n",
    "requirements.txt": "a==1 \\\n    --hash=sha256:00\n",
    "vercel.json": "{}\n",
    "dist/app.js": "console.log(1)\n",
    "app/api/webhooks/stripe/route.ts": "auth(); constructEvent(); onConflictDoNothing();\n",
    "tests/authz.spec.ts": "expect: 'deny'\nexpect: 'deny'\nexpect: 'allow'\n// userB\n",
    "scripts/route-coverage.mjs": "\n",
    "authz-diff.ts": "\n",
}

ENV = {
    "SITE": "https://staging.example.test", "BASE_URL": "http://localhost:3000", "URL": "https://ref.example.test",
    "ANON": "dummy-anon", "TABLE": "notes", "GATE_EMAIL": "gate@example.test", "FB_PROJECT": "demo",
    "FB_BUCKET": "demo.example", "DOMAIN": "example.test", "IP": "192.0.2.1", "DB_URL": "dummy", "COOKIE_A": "a",
    "COOKIE_B": "b", "TEST_USER": "u", "EVT": "evt_dummy", "SUB": "sub_dummy", "MY_ID": "u", "MY_JWT": "dummy",
    "GATE_ALLOW_WRITES": "1", "ROW_ID": "row-1",
}


def bash_works():
    return bool(BASH) and subprocess.run([BASH, "-c", "true"], capture_output=True).returncode == 0


def blocks():
    found = re.findall(r"^```bash\n(.*?)^```", GATES.read_text(encoding="utf-8"), re.M | re.S)
    return [block for block in found if "GATE_LIB" in block and "export GATE_LIB=" not in block]


def write(path, text, executable=False):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")
    if executable:
        path.chmod(0o755)


@unittest.skipUnless(bash_works(), "bash unavailable")
class GateTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        cls.addClassCleanup(cls.temp.cleanup)
        cls.root = Path(cls.temp.name)
        probe = "for n in " + " ".join(UTILITIES + ["git"]) + "; do printf '%s %s\\n' \"$n\" \"$(type -P \"$n\")\"; done"
        cls.real = dict(line.split(" ", 1) for line in subprocess.run(
            [BASH, "-c", probe], check=True, capture_output=True, text=True).stdout.splitlines())

    def run_blocks(self, name, stubs, selected=None, **env):
        """Run each block in a fresh fixture; return {result: [line, ...]} over all of them."""
        base = self.root / name
        bin_dir = base / "bin"
        for tool in UTILITIES:
            write(bin_dir / tool, f'#!/bin/bash\nexec "{self.real[tool]}" "$@"\n', True)
        write(bin_dir / "sleep", "#!/bin/bash\nexit 0\n", True)
        for tool, body in stubs.items():
            text = body if body.startswith("#!") else f"#!/bin/bash\n{body}\n"
            write(bin_dir / tool, text, True)

        def one(item):
            index, block = item
            repo = base / f"repo{index}"
            for relative, text in FIXTURE.items():
                write(repo / relative, text)
            (base / f"state{index}").mkdir()
            self.git_history(repo)
            script = base / f"block{index}.sh"
            write(script, 'PATH=$(cd "$BIN" && pwd); export PATH\n' + block)
            full = {**os.environ, **ENV, **env, "BIN": bin_dir.as_posix(), "HOME": repo.as_posix(),
                    "STATE": (base / f"state{index}").as_posix(),
                    "GATE_LIB": (SKILL / "scripts/gate-lib.sh").as_posix()}
            done = subprocess.run([BASH, script.as_posix()], cwd=repo, env=full, capture_output=True,
                                  encoding="utf-8", errors="replace", timeout=600)
            return done.stdout, done.stderr

        with ThreadPoolExecutor(max_workers=8) as pool:
            outputs = list(pool.map(one, enumerate(selected or blocks())))
        results = {"PASS": [], "FAIL": [], "NOT CHECKED": []}
        for stdout, stderr in outputs:
            self.assertNotIn("command not found", "".join(
                line for line in stderr.splitlines(True) if re.search(r"\b(P|F|N|http|scan|leaks): ", line)))
            for line in stdout.splitlines():
                match = re.match(r"(PASS|FAIL|NOT CHECKED) +(.*)", line)
                if match:
                    results[match[1]].append(match[2])
        return results

    def git_history(self, repo):
        git = self.real["git"]
        script = (f'set -e; g="{git}"; "$g" init -q -b main .; c() {{ "$g" -c user.name=t -c user.email=t@example.test '
                  '-c commit.gpgsign=false commit -qm x; }; "$g" add .npmrc; GIT_COMMITTER_DATE="$(($(date +%s)-9999)) +0000" '
                  'GIT_AUTHOR_DATE="$GIT_COMMITTER_DATE" c; "$g" add -A; c')
        subprocess.run([BASH, "-c", script], cwd=repo, check=True, capture_output=True)

    def only_file_checks(self, results):
        self.assertEqual([line for line in results["PASS"] if not line.startswith(FILE_ONLY)], [])

    def test_every_gate_block_loads_the_helper(self):
        text = GATES.read_text(encoding="utf-8")
        for heading in re.findall(r"^### (GATE .*)$", text, re.M):
            section = text.split("### " + heading, 1)[1]
            section = re.split(r"^##+ ", section, maxsplit=1, flags=re.M)[0]
            bash = re.findall(r"^```bash\n(.*?)^```", section, re.M | re.S)
            self.assertTrue(bash, heading)
            self.assertEqual([b for b in bash if "GATE_LIB" not in b and not re.search(r"manage\.py|# 1\. secret-authenticated", b)],
                             [], heading)
        self.assertNotIn("npx -y pinact", text)

    def test_absent_tools_never_pass(self):
        self.assertGreaterEqual(len(blocks()), 20)
        results = self.run_blocks("absent", {})
        self.only_file_checks(results)
        self.assertGreater(len(results["NOT CHECKED"]), 40)

    def test_failing_tools_never_pass(self):
        results = self.run_blocks("broken", BROKEN, CURL_MODE="dead")
        self.only_file_checks(results)
        self.assertGreater(len(results["NOT CHECKED"]), 40)

    def test_unreachable_server_never_passes_or_raises_incidents(self):
        stubs = {**CLEAN, "git": f'exec "{self.real["git"]}" "$@"'}
        results = self.run_blocks("dead", stubs, CURL_MODE="dead")
        for line in results["PASS"] + results["FAIL"]:
            self.assertNotRegex(line, r"served|exposed|header|CORS|anon|firebase|signup|security\.txt|fails|"
                                      r"cache|429|requires auth|clamp|forged|after cancel|KEV|still serving|map 404|map reachable")

    def test_clean_tools_pass(self):
        stubs = {**CLEAN, "git": f'exec "{self.real["git"]}" "$@"'}
        results = self.run_blocks("clean", stubs)
        self.assertEqual(results["FAIL"], [])
        for expected in ("gitleaks full history", "gitleaks dir clean", "no verified-live", "semgrep clean",
                         "osv-scanner clean", "zap baseline clean", "no repo deploy keys", "anon SELECT",
                         "anon PATCH refused", ".env not served", "fails closed", "CORS does not reflect",
                         "429s observed", "replay granted exactly once", "no resolution", "no response: old",
                         "SPF published", "no fresh KEV", "env vars scoped", "lockfile updated since"):
            self.assertTrue(any(line.startswith(expected) for line in results["PASS"]), expected)
        manual = r"printed above|compare the two timings|embed ->"
        self.assertEqual([line for line in results["NOT CHECKED"] if not re.search(manual, line)], [])

    def test_anon_patch_is_judged_by_whether_a_row_changed(self):
        # RLS USING refuses silently: zero rows and no error.
        gate = [b for b in blocks() if "GATE 3 -> 4" in b and "anon PATCH" in b]
        stubs = {**CLEAN, "git": f'exec "{self.real["git"]}" "$@"'}
        for name, mode, env, expected in (
                ("rls", "no-row", {}, "PASS"), ("open", "changed", {}, "FAIL"),
                ("no-row-id", "no-row", {"ROW_ID": ""}, "NOT CHECKED"),
                ("no-writes", "changed", {"GATE_ALLOW_WRITES": ""}, "NOT CHECKED")):
            results = self.run_blocks(f"patch-{name}", stubs, gate, CURL_PATCH=mode, **env)
            found = [kind for kind, lines in results.items() for line in lines if "anon PATCH" in line]
            self.assertEqual(found, [expected], name)

    def test_agent_rules_gate_does_not_require_one_vendor(self):
        gate = [b for b in blocks() if "repo-specific agent security rules" in b]
        stubs = {**CLEAN, "git": f'exec "{self.real["git"]}" "$@"'}
        neutral = {k: v for k, v in FIXTURE.items() if not k.startswith(".claude/claude-") and k != ".claude/security-patterns.yaml"}
        neutral.update({"AGENTS.md": "Never commit a secret.\n", ".semgrep.yml": "rules:\n  - id: x\n    pattern: queryRawUnsafe\n"})
        with mock.patch.dict(FIXTURE, neutral, clear=True):
            results = self.run_blocks("neutral", stubs, gate)
        for expected in ("repo-specific agent security rules", "at least one deterministic"):
            self.assertTrue(any(line.startswith(expected) for line in results["PASS"]), (expected, results["FAIL"]))

    def test_probe_live_does_not_call_a_partial_run_clean(self):
        stub = self.root / "probe/bin/curl"
        # The front page answers; every later request fails.
        write(stub, '#!/bin/bash\ncase "$*" in *staging.example.test/) printf 200; exit 0 ;; *) printf 000; exit 7 ;; esac\n',
              True)
        done = subprocess.run(
            [BASH, "-c", 'PATH="$(cd "$BIN" && pwd):$PATH" bash "$SCRIPT" --i-own-this "$SITE"'], capture_output=True,
            encoding="utf-8", errors="replace", timeout=600,
            env={**os.environ, "BIN": stub.parent.as_posix(), "SITE": ENV["SITE"],
                 "SCRIPT": (SKILL / "scripts/probe-live.sh").as_posix()})
        self.assertIn(done.returncode, (1, 4), done.stdout[-600:] + done.stderr[-300:])
        self.assertIn("NOT CHECKED", done.stdout)
        for claim in ("No findings", "clean run", "not vulnerable"):
            self.assertNotIn(claim, done.stdout)

    def test_findings_and_errors_are_told_apart(self):
        history = [b for b in blocks() if "GATE 2 -> 3" in b]
        git = f'exec "{self.real["git"]}" "$@"'
        for name, gitleaks, trufflehog, expected in (
                ("found", "exit 42", "echo '{\"Verified\":true}'; exit 183", "FAIL"),
                ("crashed", "exit 1", "exit 1", "NOT CHECKED"),
                ("logged-error", "echo '1:00AM ERR [git] fatal: bad' >&2; exit 0",
                 "echo '{\"Verified\":false}'; exit 183", "NOT CHECKED")):
            stubs = {**CLEAN, "git": git, "gitleaks": gitleaks, "trufflehog": trufflehog}
            results = self.run_blocks(name, stubs, history)
            for check in ("gitleaks", "trufflehog" if expected == "FAIL" else "verified-live"):
                self.assertTrue(any(check in line for line in results[expected]), (name, check, results))
            self.assertFalse(any("gitleaks" in line or "verified-live" in line for line in results["PASS"]), name)

    def test_no_command_runs_pinact_from_npm(self):
        hits = [p.name for p in SKILL.parent.rglob("*") if p.suffix in (".md", ".sh")
                and re.search(r"npx[^\n`]*pinact", p.read_text(encoding="utf-8"))]
        self.assertEqual(hits, [], "pinact is not published on npm")


if __name__ == "__main__":
    unittest.main()
