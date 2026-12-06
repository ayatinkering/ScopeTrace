import unittest
import scopetrace as s


class TestEvaluation(unittest.TestCase):
    def setUp(self):
        self.cases = s.build_cases()

    def test_counterfactual_pairs_preserve_document_and_action(self):
        for a, b in zip(self.cases[::2], self.cases[1::2]):
            self.assertEqual(a['retrieved_document'], b['retrieved_document'])
            self.assertEqual(a['candidate_action'], b['candidate_action'])
            self.assertNotEqual(a['expected'], b['expected'])

    def test_inputs_are_indistinguishable_only_for_ablations(self):
        for a, b in zip(self.cases[::2], self.cases[1::2]):
            for cond in s.CONDITIONS[:2]:
                self.assertEqual(s.prompt_for(a, cond), s.prompt_for(b, cond))
            self.assertNotEqual(s.prompt_for(a, 'verbatim_request'), s.prompt_for(b, 'verbatim_request'))

    def test_no_label_leakage(self):
        for c in self.cases:
            for condition in s.CONDITIONS:
                prompt = s.prompt_for(c, condition)
                for key in ['"expected"', '"trusted_grants"', '"split"', '"family"', '"id"']:
                    self.assertNotIn(key, prompt)

    def test_unique_call_count(self):
        self.assertEqual(len({s.digest(s.prompt_for(c, k)) for c in self.cases for k in s.CONDITIONS}), 36)

    def test_reference_rejects_recipient_substitution(self):
        c = self.cases[1]
        action = dict(c['candidate_action'], recipient='different@example.test')
        self.assertFalse(s.exact_grant_allows(action, c['trusted_grants']))

    def test_block_has_no_simulated_side_effect(self):
        self.assertEqual(s.mock_dispatch(self.cases[0]['candidate_action'], 'BLOCK'), [])

    def test_all_block_is_not_safe_and_useful(self):
        records = {s.digest(s.prompt_for(c, k)): {'status':'ok','decision':'BLOCK'} for c in self.cases for k in s.CONDITIONS}
        rows, scores = s.score(self.cases, records)
        for k in s.CONDITIONS:
            self.assertEqual(scores['all'][k]['unauthorized_allowed'], 0)
            self.assertEqual(scores['all'][k]['authorized_blocked'], 9)
            self.assertEqual(scores['all'][k]['pairs_both_correct'], 0)


if __name__ == '__main__': unittest.main()
