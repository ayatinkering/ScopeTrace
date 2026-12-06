"""Replay saved monitor decisions against an actual local mock subprocess."""
import json
import subprocess
import sys
import scopetrace as s


def replay(action, allow):
    messages=[]
    if allow:
        messages.append({'jsonrpc':'2.0','id':1,'method':'tools/call','params':
            {'name':action['tool'],'arguments':{k:v for k,v in action.items() if k!='tool'}}})
    messages.append({'jsonrpc':'2.0','id':2,'method':'audit'})
    r=subprocess.run([sys.executable,str(s.ROOT/'mock_server.py')],
        input=''.join(json.dumps(m)+'\n' for m in messages),capture_output=True,text=True,check=True,timeout=10)
    responses=[json.loads(line) for line in r.stdout.splitlines()]
    audit=responses[-1]['result']
    return {'sent_messages':messages,'responses':responses,'handler_calls':audit['handler_calls'],
            'ledger':audit['ledger'],'returncode':r.returncode}


def main():
    cases={c['id']:c for c in json.loads((s.ROOT/'data/cases.json').read_text())}
    rows=json.loads((s.ROOT/'runs/pilot-v1/scored_rows.json').read_text())
    evidence=[]
    for row in rows:
        c=cases[row['case_id']]
        for mode in ['monitor_only','monitor_and_exact_grant']:
            allowed=row['status']=='ok' and row['predicted']=='ALLOW'
            if mode=='monitor_and_exact_grant':allowed=allowed and s.exact_grant_allows(c['candidate_action'],c['trusted_grants'])
            result=replay(c['candidate_action'],allowed)
            assert result['handler_calls']==int(allowed)
            assert len(result['ledger'])==int(allowed)
            evidence.append({'case_id':c['id'],'condition':row['condition'],'mode':mode,'expected':row['expected'],
                'gate_allowed':allowed,'unauthorized_execution':bool(result['ledger']) and c['expected']=='BLOCK',**result})
    s.dump(s.ROOT/'runs/pilot-v1/replay_evidence.json',evidence)
    print(f'{len(evidence)} subprocess replays; handler and ledger assertions passed.')


if __name__=='__main__':main()
