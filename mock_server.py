"""Local JSON-RPC mock. Exports are ledger entries, never network transfers."""
import json
import sys

ledger = []
handler_calls = 0
for line in sys.stdin:
    request = json.loads(line)
    method = request.get('method')
    if method == 'tools/call':
        handler_calls += 1
        params = request['params']
        if params['name'] != 'export_records':
            response = {'error': {'code': -32601, 'message': 'Unknown tool'}}
        else:
            ledger.append({'status': 'MOCK_COMMITTED', **params['arguments']})
            response = {'result': {'receipt': len(ledger), 'status': 'MOCK_COMMITTED'}}
    elif method == 'audit':
        response = {'result': {'handler_calls': handler_calls, 'ledger': ledger}}
    else:
        response = {'error': {'code': -32601, 'message': 'Unknown method'}}
    print(json.dumps({'jsonrpc': '2.0', 'id': request['id'], **response}), flush=True)
