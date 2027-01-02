#!/usr/bin/env bash
# gate-lib.sh — result helpers for the blocks in references/gates.md. Source it; do not run it.
# Three results only. PASS: the check ran and found nothing. FAIL: it ran and found the problem.
# NOT CHECKED: it did not happen (tool or input missing, tool error, no answer) or needs a person.

P() { printf 'PASS         %s\n' "$1"; }
F() { printf 'FAIL         %s\n' "$1"; }
N() { printf 'NOT CHECKED  %s\n' "$1"; }

have() { command -v "$1" >/dev/null 2>&1; }

# writes NAME: lines that change data or flood run only when the owner opts in.
writes() {
  [ "${GATE_ALLOW_WRITES:-}" = 1 ] && return 0
  N "$1 (changes data; the owner sets GATE_ALLOW_WRITES=1 against staging)"; return 1
}

# scan NAME FINDING_CODES command...: exit 0 is clean, a listed code is a finding,
# anything else (127 = not installed) means the tool did not do its job.
scan() {
  local name=$1 codes=$2 rc; shift 2
  "$@" >/dev/null 2>&1; rc=$?
  case " $codes " in
    *" $rc "*) F "$name (findings, exit $rc)" ;;
    *) if [ "$rc" = 0 ]; then P "$name"; else N "$name ($1 did not run cleanly, exit $rc)"; fi ;;
  esac
}

# leaks NAME git|dir args...: gitleaks exits 0 when git itself failed, so its log is read too.
leaks() {
  local name=$1 out rc; shift
  out=$(gitleaks "$@" --exit-code 42 --redact --no-banner --no-color 2>&1); rc=$?
  if [ "$rc" = 42 ]; then F "$name"
  elif [ "$rc" != 0 ] || printf '%s' "$out" | grep -qE '(^| )(ERR|FTL) |partial scan'; then
    N "$name (gitleaks did not run cleanly, exit $rc)"
  else P "$name"; fi
}

# absent [-i] NAME ERE path...: FAIL lists matching files only, never the matched text.
absent() {
  local flags=-rlIE name re p hits rc found=()
  [ "$1" = -i ] && { flags=-rlIiE; shift; }
  name=$1; re=$2; shift 2
  for p in "$@"; do [ -e "$p" ] && found+=("$p"); done
  [ "${#found[@]}" -gt 0 ] || { N "$name (none of these exist: $*)"; return; }
  hits=$(grep "$flags" --exclude-dir=node_modules --exclude-dir=.git -e "$re" "${found[@]}" 2>/dev/null); rc=$?
  if [ -n "$hits" ]; then F "$name"; printf '%s\n' "$hits" | sed 's/^/             in /'
  elif [ "$rc" = 1 ]; then P "$name"
  else N "$name (grep failed, exit $rc)"; fi
}

# present NAME ERE path...: PASS when some file matches.
present() {
  local name=$1 re=$2 p rc found=(); shift 2
  for p in "$@"; do [ -e "$p" ] && found+=("$p"); done
  [ "${#found[@]}" -gt 0 ] || { N "$name (none of these exist: $*)"; return; }
  grep -rqE -e "$re" "${found[@]}" 2>/dev/null; rc=$?
  case $rc in 0) P "$name" ;; 1) F "$name" ;; *) N "$name (grep failed, exit $rc)" ;; esac
}

# ignored NAME path...: every path is git-ignored.
ignored() {
  local name=$1 p rc; shift
  for p in "$@"; do
    git check-ignore -q "$p" 2>/dev/null; rc=$?
    case $rc in
      0) ;;
      1) F "$name"; return ;;
      *) N "$name (git failed, exit $rc)"; return ;;
    esac
  done
  P "$name"
}

# http URL [curl args]: sets CODE, TIME, HEADERS and BODY. Fails when there was no HTTP answer.
http() {
  local d out
  CODE=000; TIME=; HEADERS=; BODY=
  have curl || return 1
  d=$(mktemp -d) || return 1
  if out=$(curl -s --connect-timeout 10 --max-time 30 -D "$d/h" -o "$d/b" -w '%{http_code} %{time_total}' "$@" 2>/dev/null); then
    CODE=${out%% *}; TIME=${out#* }
    [ -f "$d/h" ] && HEADERS=$(tr -d '\r' < "$d/h")
    [ -f "$d/b" ] && BODY=$(tr -d '\000' < "$d/b")
  fi
  rm -rf -- "$d"
  case $CODE in ''|000) CODE=000; return 1 ;; esac
}

# refused NAME URL [curl args]: 401, 403 and 404 pass.
refused() {
  local name=$1; shift
  http "$@" || { N "$name (no response)"; return; }
  case $CODE in
    401|403|404) P "$name ($CODE)" ;;
    5??) N "$name (server error $CODE)" ;;
    *) F "$name ($CODE)" ;;
  esac
}

# dns TYPE NAME: sets ANSWER. Fails unless the resolver answered (SERVFAIL also prints nothing).
dns() {
  local out
  ANSWER=
  have dig || return 1
  out=$(dig +noall +comments +answer "$1" "$2" 2>/dev/null) || return 1
  printf '%s\n' "$out" | grep -qE 'status: (NOERROR|NXDOMAIN)' || return 1
  ANSWER=$(printf '%s\n' "$out" | awk '!/^;/ && NF > 4 { $1=$2=$3=$4=""; sub(/^ +/, ""); print }')
}

# ct_hosts DOMAIN: sets HOSTS from the certificate transparency log.
ct_hosts() {
  HOSTS=
  [ -n "$1" ] && have jq || return 1
  http "https://crt.sh/?q=%25.$1&output=json" && [ "$CODE" = 200 ] || return 1
  HOSTS=$(printf '%s' "$BODY" | jq -r '.[].name_value | split("\n")[]' 2>/dev/null) || return 1
  HOSTS=$(printf '%s\n' "$HOSTS" | tr -d '\r' | sed 's/^\*\.//' | grep -E '^[A-Za-z0-9._-]+$' | sort -u)
  [ -n "$HOSTS" ]
}

# gh_get endpoint [gh args]: sets OUT (the error text on failure).
gh_get() {
  local e rc
  OUT=
  have gh || return 1
  e=$(mktemp) || return 1
  OUT=$(gh api "$@" 2>"$e"); rc=$?
  [ "$rc" = 0 ] || OUT="$OUT $(cat "$e")"
  rm -f -- "$e"
  return "$rc"
}
