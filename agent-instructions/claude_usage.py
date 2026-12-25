"""Read Claude Code's native control channel without sending a user turn."""
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import subprocess
import time

from limits import HOME, ROOT, percent, window

EXE = Path(os.environ.get("APPDATA",""))/"npm/node_modules/@anthropic-ai/claude-code/bin/claude.exe"

def seat(account):
    email=account.get("email")
    provider=account.get("apiProvider")
    plan=account.get("subscriptionType")
    if plan=="Claude Pro":
        plan="pro"
    if not isinstance(email, str) or not email.strip() or provider!="firstParty" or plan!="pro":
        raise ValueError("unexpected Claude account")
    return hashlib.sha256((email.casefold()+"\0"+provider+"\0"+plan).encode()).hexdigest()

def parse(reply, pin):
    data={}
    for line in reply.splitlines():
        msg=json.loads(line)
        if msg.get('type')!='control_response':
            continue
        result=msg['response']
        idx=result['request_id']
        if idx in data or result.get('subtype')!='success':
            raise ValueError('Unexpected control response')
        data[idx]=result['response']
    if set(data) != {"0", "1"}:
        raise ValueError("Missing or unexpected control response")
    acct=data['0']['account']
    if seat(acct)!=pin:
        raise ValueError("Claude seat changed")
    if data['1'].get('rate_limits_available') is not True:
        raise ValueError('Claude usage unavailable')
    usage = data['1'].get('rate_limits')

    def locked(row):
        if not isinstance(row, dict):
            raise ValueError("Malformed Claude limit")
        reason = row.get("locked_reason")
        if reason is not None and not isinstance(reason, str):
            raise ValueError("Malformed Claude lock")
        return bool(reason)

    def parse_window(row):
        if not isinstance(row.get("resets_at"), str):
            raise ValueError("Malformed Claude reset")
        reset = dt.datetime.fromisoformat(row["resets_at"])
        if not reset.tzinfo:
            raise ValueError("timestamp has no timezone")
        return window(100 - percent(row.get("utilization")), reset.timestamp())

    if not isinstance(usage, dict):
        raise ValueError("Malformed Claude usage")
    short, week = usage.get("five_hour"), usage.get("seven_day")
    locks = [locked(short), locked(week)]
    for extra in ("spend", "spend_limit"):
        budget = usage.get(extra)
        if budget is not None:
            locks.append(locked(budget))
            locks.append(percent(budget.get("utilization")) >= 100)
    scoped = usage.get("model_scoped")
    if scoped is not None:
        if not isinstance(scoped, (dict, list)):
            raise ValueError("Malformed model limits")
        for entry in scoped.values() if isinstance(scoped, dict) else scoped:
            locks.append(locked(entry))
            if "utilization" in entry:
                locks.append(percent(entry["utilization"]) >= 100)
            elif not entry.get("locked_reason"):
                raise ValueError("Missing model utilization")
    return dict(short=parse_window(short), weekly=parse_window(week),
                allowed=not any(locks), at=time.time())


def request(args, stdin=b''):
    env=os.environ.copy()
    for key in ('ANTHROPIC_API_KEY','ANTHROPIC_AUTH_TOKEN','CLAUDE_CODE_OAUTH_TOKEN',
                'ANTHROPIC_BASE_URL','CLAUDECODE','CLAUDE_CONFIG_DIR','T3CODE_THREAD_ID'):
        env.pop(key,None)
    p=subprocess.run([EXE,*args],cwd=HOME/'.forge/team',env=env,input=stdin,
                     stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,timeout=70,check=True)
    return p.stdout

def probe(enroll=False):
    pinfile=ROOT/'claude-seat'
    if enroll:
        account=json.loads(request(['auth','status','--json']))
        if account.get('loggedIn') is not True or account.get('authMethod')!='claude.ai':
            raise ValueError('Claude login not confirmed')
        key=seat(account)
    else:
        key=pinfile.read_text().strip()
    requests=b''.join((json.dumps(dict(type='control_request',request_id=str(i),request=dict(subtype=sub)))+'\n').encode()
                      for i,sub in enumerate(('initialize','get_usage')))
    result=parse(request(['-p','--input-format','stream-json','--output-format','stream-json','--verbose',
                          '--no-session-persistence','--strict-mcp-config','--mcp-config','{"mcpServers":{}}',
                          '--tools','','--setting-sources','user'],requests),key)
    if enroll:
        pinfile.parent.mkdir(parents=True, exist_ok=True)
        with pinfile.open('x') as f:
            f.write(key)
    return result

if __name__=='__main__':
    import sys
    from limits import summarize
    row=probe(enroll=sys.argv[1:]==['enroll'])
    print(summarize({'claudeAgent':row},time.time()))
