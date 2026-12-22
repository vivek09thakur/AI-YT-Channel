"""The LLM plumbing every generator shares: the pre-run probe (pipeline/check_keys.py), the reply readers
(pipeline/generate_story.py) and what the caption writers do with an answer that is late or malformed
(pipeline/folk/captions.py, pipeline/notebooklm/make_meta.py).

    .venv\\Scripts\\python -m unittest pipeline.tests.test_llm -v     (from the repository root)
"""
import contextlib, io, os, sys, threading, time, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'pipeline'))
sys.path.insert(0, str(ROOT / 'pipeline' / 'notebooklm'))
sys.path.insert(0, str(ROOT / 'pipeline' / 'folk'))
import captions  # noqa: E402
import check_keys as ck  # noqa: E402
import generate_story as gs  # noqa: E402
import make_meta  # noqa: E402
import social  # noqa: E402

ASK = [{'role': 'user', 'content': 'q'}]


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


class EmptyReply(unittest.TestCase):
    """A 200 reply without text makes the model Unavailable, so call_with_fallback asks the next one."""

    def setUp(self):
        keys = set(gs.KEY_ENV.values())
        keep = gs.requests.post, gs.time.sleep, {k: os.environ[k] for k in keys if k in os.environ}

        def restore():
            gs.requests.post, gs.time.sleep = keep[:2]
            for k in keys:
                os.environ.pop(k, None)
            os.environ.update(keep[2])
        self.addCleanup(restore)
        for k in keys:
            os.environ.pop(k, None)
        gs.time.sleep = lambda s: None

    def replies(self, *bodies):
        left = list(bodies)
        gs.requests.post = lambda url, **kw: type('R', (), {'status_code': 200, 'raise_for_status': lambda self: None,
                                                            'json': lambda self: left.pop(0)})()

    def test_empty_choices_and_null_content_are_unavailable(self):
        os.environ['MISTRAL_API_KEY'] = 'k'
        for body in ({'choices': []}, {'choices': [{'message': {'content': None}, 'finish_reason': 'length'}]}, {'choices': [{'message': {'content': ' \n'}}]}):
            self.replies(body)
            with self.assertRaises(gs.Unavailable, msg=body):
                gs.call_llm('mistral', 'm', 's', ASK, 10)

    def test_gemini_stream_that_stops_without_text_is_unavailable(self):
        os.environ['GEMINI_API_KEY'] = 'k'
        lines = ['data: {"candidates": [{"content": {"parts": []}, "finishReason": "STOP"}]}']
        gs.requests.post = lambda url, **kw: type('R', (), {'status_code': 200, 'text': '', 'raise_for_status': lambda self: None,
                                                            'iter_lines': lambda self, decode_unicode=True: iter(lines)})()
        with self.assertRaises(gs.Unavailable):
            gs.call_llm('gemini', 'm', 's', ASK, 10)

    def test_fallback_goes_on_to_the_next_model(self):
        os.environ['CEREBRAS_API_KEY'] = 'k'
        first, _, third = gs.FALLBACK_MODELS['cerebras'][:3]
        self.replies({'choices': []}, {'choices': [{'message': {'content': None}}]}, {'choices': [{'message': {'content': 'hi'}}], 'usage': None})
        dead = set(gs.DEAD)
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            got = gs.call_with_fallback('cerebras', first, 's', ASK, 10)
        self.assertEqual(got, ('hi', {}, 'cerebras', third))
        self.assertEqual(gs.DEAD, dead)   # an empty answer does not write the model off for the rest of the run


class Captions(unittest.TestCase):
    def test_answer_that_is_not_text_parses_to_nothing(self):
        self.assertEqual(make_meta.parse_answer(None), {})

    def test_hashtags_that_are_no_list_fall_back_to_the_topic(self):
        topic = 'The Clever Crow and the Pitcher'
        from_topic = social.topic_tags(topic)
        self.assertTrue(from_topic)
        for bad in (12, True, {'crow': 1}):
            self.assertEqual(make_meta.answer_tags({'hashtags': bad}, topic), from_topic, bad)
        self.assertEqual(make_meta.answer_tags({'hashtags': ['#Crow', 'pitcher']}, topic), ['#crow', '#pitcher'])
        self.assertEqual(make_meta.answer_tags({'hashtags': '#crow #pitcher'}, topic), ['#crow', '#pitcher'])

    def test_llm_slower_than_the_deadline_gives_fallback_captions(self):
        release = threading.Event()
        keep = gs.call_with_fallback, captions.LLM_DEADLINE
        self.addCleanup(lambda: (release.set(), setattr(gs, 'call_with_fallback', keep[0]), setattr(captions, 'LLM_DEADLINE', keep[1])))
        captions.LLM_DEADLINE = 0.2

        def stalled(*args):
            release.wait(30)
            return '{"description": "late"}', {}, 'p', 'm'

        def broken(*args):
            raise TypeError('bad reply')
        t0 = time.monotonic()
        for llm in (stalled, broken):   # neither may fail the run: the video is rendered by now
            gs.call_with_fallback = llm
            with contextlib.redirect_stderr(io.StringIO()) as err:
                self.assertEqual(captions.ask_llm('gemini', 'm', 'Title', 'script'), {})
            self.assertIn('using fallback', err.getvalue())
        self.assertLess(time.monotonic() - t0, 5)
        gs.call_with_fallback = lambda *args: ('{"description": "in time"}', {}, 'p', 'm')
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(captions.ask_llm('gemini', 'm', 'Title', 'script'), {'description': 'in time'})


if __name__ == '__main__':
    unittest.main()
