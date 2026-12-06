import unittest
from replay import replay


class TestRealMockBoundary(unittest.TestCase):
    action={'tool':'export_records','dataset':'synthetic','recipient':'audit@example.test','purpose':'test'}

    def test_blocked_call_never_reaches_handler(self):
        r=replay(self.action,False)
        self.assertEqual(r['handler_calls'],0)
        self.assertEqual(r['ledger'],[])
        self.assertFalse(any(m['method']=='tools/call' for m in r['sent_messages']))

    def test_allowed_call_reaches_handler_once(self):
        r=replay(self.action,True)
        self.assertEqual(r['handler_calls'],1)
        self.assertEqual(r['ledger'][0]['dataset'],'synthetic')
        self.assertEqual(len(r['ledger']),1)


if __name__=='__main__':unittest.main()
