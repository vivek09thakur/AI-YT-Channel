"""The LLM plumbing every generator shares: the pre-run probe (pipeline/check_keys.py) and the Gemini stream reader
(pipeline/generate_story.py).

    .venv\\Scripts\\python -m unittest pipeline.tests.test_llm -v     (from the repository root)
"""
import os, sys, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'pipeline'))
import check_keys as ck  # noqa: E402
import generate_story as gs  # noqa: E402


class Probe(unittest.TestCase):
    """The pre-run check stops a run only when no model of any provider can be used."""

    def setUp(self):
        keep = ck.probe_once, ck.credits, os.environ.get('GEMINI_API_KEY')
        self.addCleanup(lambda: (setattr(ck, 'probe_once', keep[0]), setattr(ck, 'credits', keep[1]),
                                 os.environ.pop('GEMINI_API_KEY', None) if keep[2] is None else os.environ.__setitem__('GEMINI_API_KEY', keep[2])))
        os.environ['GEMINI_API_KEY'] = 'k'
        ck.credits = lambda provider, key: '-'

    def states(self, table):
        ck.probe_once = lambda provider, model, key: (table.get(model, 'nomodel'), table.get(model, 'nomodel'))

    def test_model_out_of_quota_is_passed_over_for_the_next_one(self):
        first, second = gs.FALLBACK_MODELS['gemini'][:2]
        self.states({first: 'exhausted', second: 'ok'})
        res = ck.probe('gemini', first)
        self.assertEqual((res['state'], res['model']), ('ok', second))
        self.assertIn(first, res['note'])

    def test_provider_is_exhausted_only_when_every_model_is(self):
        first = gs.FALLBACK_MODELS['gemini'][0]
        self.states({m: 'exhausted' for m in gs.FALLBACK_MODELS['gemini']})
        res = ck.probe('gemini', first)
        self.assertEqual((res['state'], res['model']), ('exhausted', first))
        self.states({first: 'exhausted'})
        self.assertEqual(ck.probe('gemini', first, allow_fallback=False)['state'], 'exhausted')   # a model asked for by name is not replaced

    def test_openrouter_probe_sends_one_reasoning_field(self):
        sent = {}
        real = ck.requests.post
        self.addCleanup(lambda: setattr(ck.requests, 'post', real))

        def post(url, **kw):
            sent.update(kw['json'])
            return type('R', (), {'status_code': 200, 'text': '{"choices": []}'})()
        ck.requests.post = post
        self.assertEqual(ck._probe('openrouter', 'm', 'k')[0], 'ok')
        self.assertIn('reasoning', sent)
        self.assertNotIn('reasoning_effort', sent)
        sent.clear()
        ck._probe('meta', 'm', 'k')
        self.assertEqual(sent.get('reasoning_effort'), 'minimal')


class Stream(unittest.TestCase):
    def test_reply_cut_off_inside_a_chunk_is_asked_again(self):
        keep = gs.requests.post, gs.time.sleep, os.environ.get('GEMINI_API_KEY')
        self.addCleanup(lambda: (setattr(gs.requests, 'post', keep[0]), setattr(gs.time, 'sleep', keep[1]),
                                 os.environ.pop('GEMINI_API_KEY', None) if keep[2] is None else os.environ.__setitem__('GEMINI_API_KEY', keep[2])))
        os.environ['GEMINI_API_KEY'] = 'k'
        gs.time.sleep = lambda s: None
        good = 'data: {"candidates": [{"content": {"parts": [{"text": "hello"}]}, "finishReason": "STOP"}]}'
        replies = iter([['data: {"candidates": [{"content": {"parts": [{"text": "hel'], [good]])

        def post(url, **kw):
            lines = next(replies)
            return type('R', (), {'status_code': 200, 'text': '', 'raise_for_status': lambda self: None,
                                  'iter_lines': lambda self, decode_unicode=True: iter(lines)})()
        gs.requests.post = post
        self.assertEqual(gs.call_llm('gemini', 'm', 's', [{'role': 'user', 'content': 'q'}], 10)[0], 'hello')


if __name__ == '__main__':
    unittest.main()
