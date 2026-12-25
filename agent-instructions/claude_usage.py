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
    if not email or provider!="firstParty" or plan!="pro":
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
    acct=data['0']['account']
    if seat(acct)!=pin:
        raise ValueError("Claude seat changed")
    if data['1']['rate_limits_available'] is not True:
        raise ValueError('Claude usage unavailable')
    usage=data['1']['rate_limits']
    def parse_window(row):
        reset=dt.datetime.fromisoformat(row['resets_at'])
        if not reset.tzinfo:
            raise ValueError('timestamp has no timezone')
        used=percent(row['utilization'])
        return window(100-used,reset.timestamp())
    short,week=usage['five_hour'],usage['seven_day']
    allowed=not (short.get('locked_reason') or week.get('locked_reason'))
    for extra in ('spend','spend_limit'):
        budget=usage.get(extra)
        if isinstance(budget,dict) and budget.get('utilization') is not None:
            allowed=allowed and percent(budget['utilization'])<100
    scoped=usage.get('model_scoped') or []
    if isinstance(scoped,dict):
        scoped=list(scoped.values())
    for entry in scoped:
        if isinstance(entry,dict) and entry.get('utilization') is not None and percent(entry['utilization'])>=100:
            allowed=False
    return dict(short=parse_window(short),weekly=parse_window(week),allowed=allowed,at=time.time())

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
        with pinfile.open('x') as f:
            f.write(key)
    return result

if __name__=='__main__':
    import sys
    from limits import summarize
    row=probe(enroll=sys.argv[1:]==['enroll'])
    print(summarize({'claudeAgent':row},time.time()))
