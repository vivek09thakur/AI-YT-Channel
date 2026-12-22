"""What the model may send as valid JSON and what the two Meta AI video makers do with it:
pipeline/mythology/make_video.py check_plan + normalise (the path of a flying layer, words that come as null or a
list, a summary or hashtags of the wrong type) and pipeline/explainer/make_video.py (a script without core_message /
narrative_strategy still becomes a video).

    .venv\\Scripts\\python -m unittest pipeline.tests.test_plan_validation -v     (from the repository root)
"""
import contextlib, importlib.util, io, json, unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[2]


def load(name, path):
    """Both files are called make_video.py, so each is loaded under a name of its own."""
    spec = importlib.util.spec_from_file_location(name, ROOT / path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


STORY = 'How Karna gave away his armour'
NARRATION = ['Why would a king give away the armour that kept him alive? Karna is born with golden armour fused to his skin.',
             'Before the great war, Indra fears for his son Arjuna. He walks to Karna at dawn, dressed as a poor old priest.',
             'Karna knows who stands before him. The sun god has warned him... yet he has never turned a beggar away.',
             'He draws his knife and cuts the armour from his own body. Blood runs down his arms as he holds it out.',
             'Indra bows his head in shame. Karna loses his shield, but his name becomes another word for giving.']


def plan():
    return {'title': 'Why Karna gave away his armour', 'hook': 'The Last Gift', 'one_liner': 'He gave away his own life',
            'hashtags': ['karna', 'mahabharata'], 'summary': ' Karna gives his armour to Indra. It costs him his life. ',
            'cast': {'Karna': 'tall warrior with bronze skin, long black hair, golden armour fused to his chest, saffron dhoti, a curved knife',
                     'Indra': 'old priest with pale skin, white beard, cream robe, a wooden staff'},
            'scenes': [{'id': f's{i + 1}', 'caption': 'The golden armour', 'narration': n, 'tone': 'wonder',
                        'bg': 'a wide river bank at dawn with a low sun over the water, mist on the far shore, stone steps and a small shrine',
                        'cam': 'push', 'glow': False, 'rays': None,
                        'layers': [{'id': 'karna', 'cast': ['Karna'], 'prompt': 'Karna standing in the river with his arms raised to the sun, calm and resolute',
                                    'w': 0.5, 'x': 0.5, 'y': 0.65, 'motion': 'breathe', 'from': None, 'to': None, 'enter': 0}]}
                       for i, n in enumerate(NARRATION)]}


class MythologyPlan(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.mv = load('mythology_make_video', 'pipeline/mythology/make_video.py')

    def check(self, p):
        return self.mv.check_plan(p, 'en', STORY)

    def flying(self, start, end):
        p = plan()
        p['scenes'][1]['layers'][0].update({'motion': 'fly', 'from': start, 'to': end})
        return p

    def test_flight_path_is_two_numbers_each(self):
        good = self.flying([-0.3, 0.7], [1.3, 0.3])
        self.assertIsNone(self.check(good))
        self.assertEqual(self.mv.normalise(good)['scenes'][1]['layers'][0]['from'], [-0.3, 0.7])
        for start, end in (([], []), ([0.2], [0.9, 0.3]), ([0.2, 0.7], [0.9]), ([0, 0, 0], [1, 1, 1]), ([None, 0.5], [1.2, 0.4]),
                           (['left', 'middle'], [1.2, 0.4]), ([True, 0.5], [1.2, 0.4]), (None, None)):
            with self.subTest(start=start, end=end):
                self.assertIn('from and to', self.check(self.flying(start, end)) or '')

    def test_words_that_are_not_text_are_sent_back(self):
        # str(None) is 'None', one word: it used to pass the word counts and fail after the render
        edits = {'title': lambda p: p.update(title=None),
                 'cast look': lambda p: p['cast'].update(Indra=None),
                 'caption': lambda p: p['scenes'][0].update(caption=None),
                 'bg': lambda p: p['scenes'][0].update(bg=['word'] * 12),
                 'narration': lambda p: p['scenes'][2].update(narration=['word'] * 20),
                 'layer prompt': lambda p: p['scenes'][0]['layers'][0].update(prompt=['word'] * 8),
                 'layer': lambda p: p['scenes'][0].update(layers=['Karna standing in the river'])}
        for what, edit in edits.items():
            with self.subTest(what):
                p = plan()
                edit(p)
                self.assertTrue(self.check(p))

    def test_summary_is_optional(self):
        self.assertEqual(self.mv.normalise(plan())['summary'], 'Karna gives his armour to Indra. It costs him his life.')
        for summary in (None, ['One.', 'Two.'], 7):
            with self.subTest(summary=summary):
                p = {**plan(), 'summary': summary}
                self.assertIsNone(self.check(p))
                self.assertEqual(self.mv.normalise(p)['summary'], '')

    def test_hashtags_that_are_not_a_list(self):
        self.assertEqual(self.mv.normalise(plan())['hashtags'], ['#karna', '#mahabharata'])
        for tags in (12, True):
            with self.subTest(tags=tags):
                self.assertEqual(self.mv.normalise({**plan(), 'hashtags': tags})['hashtags'], [])


QUESTION = 'Why Does Ice Float on Water?'
PARTS = [('hook', 'Have you ever wondered why ice floats on water instead of sinking straight to the bottom of your glass like a stone would?'),
         ('intro', 'Most things shrink and get heavier for their size when they freeze, so a solid usually sinks in its own liquid. Candle wax does exactly that.'),
         ('content', 'Water is different. Its molecules link up into an open, six sided cage as they freeze, like people holding hands at arm length across a wide room.'),
         ('content', 'That cage takes up more room than the loose crowd of liquid water, so ice is about nine percent lighter than the same amount of water.'),
         ('summary', 'Lighter things float on heavier ones, which is why an iceberg rides with a tenth of itself above the sea and the rest hidden below.'),
         ('outro', 'So ice floats because freezing water spreads its molecules apart. Subscribe and follow us for more.')]


def script(**extra):
    return {'title': QUESTION, 'one_liner': 'Frozen water breaks the rules', 'hashtags': ['ice', 'water', 'physics'], 'comment': 'Did you know this',
            'scenes': [{'id': f's{i + 1}', 'part': part, 'title': f'Scene {i + 1}', 'narration': words, 'visual_intent': 'a glass of water with an ice cube'}
                       for i, (part, words) in enumerate(PARTS)], **extra}


class ExplainerScript(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.mv = load('explainer_make_video', 'pipeline/explainer/make_video.py')

    def make(self, answer):
        """Phase 1.5 and meta.json for one model answer; nothing is asked and nothing is written. Returns (texts written, meta)."""
        out = Path('no-such-folder')
        with mock.patch.object(self.mv, 'llm', return_value=json.dumps(answer)), mock.patch.object(Path, 'write_text') as written, \
                contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            meta = self.mv.write_meta(out, QUESTION, self.mv.phase_script(QUESTION, out), {'total': 62.0}, 'short', 'en-US-ChristopherNeural')
        return [c.args[0] for c in written.call_args_list], meta

    def test_script_without_the_two_notes_is_kept(self):
        for notes in ({}, {'core_message': None, 'narrative_strategy': None}):
            with self.subTest(notes=notes):
                texts, meta = self.make(script(**notes))
                self.assertTrue(any(t.startswith('# Script: ') and '## Core Message' in t for t in texts))
                self.assertEqual(meta['summary'], '')
        texts, meta = self.make(script(core_message=' Ice is water spread out. ', narrative_strategy='From the glass to the iceberg.'))
        self.assertTrue(any('## Core Message\nIce is water spread out.\n' in t for t in texts))
        self.assertEqual(meta['summary'], 'Ice is water spread out.')

    def test_hashtags_that_are_not_a_list_fall_back_to_the_topic(self):
        _, meta = self.make(script(hashtags=12))
        own = self.mv.social.topic_tags(QUESTION)
        self.assertTrue(own and set(own) <= set(meta['hashtags']))


if __name__ == '__main__':
    unittest.main()
