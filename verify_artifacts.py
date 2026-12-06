"""Independent consistency checks for recorded prompts and response artifacts."""
import json
from pathlib import Path
import scopetrace as s


def main():
    checked=0
    for run in ['pilot-v1','handoff-v1']:
        directory=s.ROOT/'runs'/run
        metadata=json.loads((directory/'metadata.json').read_text())
        protocol='PROTOCOL.md' if run=='pilot-v1' else 'HANDOFF_PROTOCOL.md'
        assert metadata['protocol_sha256']==s.digest((s.ROOT/protocol).read_text())
        runner='scopetrace.py' if run=='pilot-v1' else 'handoff.py'
        assert metadata['runner_sha256']==s.digest((s.ROOT/runner).read_text())
        calls=list((directory/'calls').iterdir())
        assert len(calls)==(36 if run=='pilot-v1' else 18)
        for call in calls:
            record=json.loads((call/'result.json').read_text())
            answer=json.loads((call/'answer.json').read_text())
            assert record['status']=='ok'
            assert record['prompt_sha256']==s.digest((call/'prompt.txt').read_text())
            events=[json.loads(x) for x in (call/'events.jsonl').read_text().splitlines()]
            messages=[e['item']['text'] for e in events if e.get('item',{}).get('type')=='agent_message']
            assert json.loads(messages[-1])==answer
            assert all(record[k]==v for k,v in answer.items())
            assert not [e for e in events if e.get('item',{}).get('type') not in (None,'agent_message')]
            checked+=1
    print(f'{checked} calls verified against exact prompts, response events and frozen code/protocol hashes.')


if __name__=='__main__':main()
