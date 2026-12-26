"""The Thumbnail stage: a video leaves with a designed poster that carries a catchy title, never with a bare frame.

pipeline/thumbnail.py (the title, the note that tells a poster from a frame grab, the poster of last resort),
pipeline/folk/make_thumb.py (which shot of a story and how it is framed) and pipeline/stick/make_thumb.py (which words
and which object would give a reel's answer away). No network and no renderer: the LLM is mocked, the engines are not run.

    python -m unittest pipeline.tests.test_thumbnail -v     (from the repository root)
"""
import contextlib, importlib.util, io, shutil, sys, tempfile, unittest
from pathlib import Path
from unittest import mock

from PIL import Image, ImageChops

ROOT = Path(__file__).resolve().parents[2]
for p in ('pipeline', 'pipeline/stick'):
    sys.path.insert(0, str(ROOT / p))
import thumbnail as th  # noqa: E402
import generate_story  # noqa: E402
import generate_stick_reel as g  # noqa: E402


def load(name, path):
    """The two poster makers are both called make_thumb.py: each is loaded from its file under a name of its own."""
    spec = importlib.util.spec_from_file_location(name, ROOT / path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


folk = load('folk_make_thumb', 'pipeline/folk/make_thumb.py')
stick = load('stick_make_thumb', 'pipeline/stick/make_thumb.py')


class Title(unittest.TestCase):
    def test_what_may_stand_on_a_poster(self):
        self.assertEqual(th.title_problems('The Mountains Had Wings'), [])
        self.assertTrue(th.title_problems('Clouds'), 'one word is a label, not a title')
        self.assertTrue(th.title_problems('Why Do You See Lightning First'), 'six words')
        self.assertTrue(th.title_problems('Extraordinarily Heavy Cumulonimbus'), 'more than 26 characters')

    def test_a_fact_reel_carries_its_whole_question(self):
        # the first cover read "Never Goes Bad?": it did not say what never goes bad
        self.assertEqual(th.title_problems('Which Food Never Goes Bad?', kind='fact'), [])
        self.assertEqual(th.title_problems('Which animal has fingerprints like humans?', kind='fact'), [])
        for piece in ('Never Goes Bad?', 'Sleeps Standing Up?', 'Which Food Never Goes Bad'):
            self.assertIn('not a whole question', ' '.join(th.title_problems(piece, kind='fact')), piece)
        # the words of the answer stay off the cover, in the plural as well
        self.assertEqual(th.title_problems('Which Animal Sleeps Standing Up?', avoid={'horse'}, kind='fact'), [])
        self.assertIn('gives the answer away (horse)', ' '.join(th.title_problems('Do Horses Sleep Standing Up?', avoid={'horse'}, kind='fact')))

    def test_a_question_loses_its_lead_in(self):
        self.assertEqual(th.plain_question('Did you know which animal has fingerprints?'), 'Which animal has fingerprints?')
        self.assertEqual(th.plain_question('Can you guess which planet rains liquid glass?'), 'Which planet rains liquid glass?')
        self.assertEqual(th.plain_question('Which food never goes bad?'), 'Which food never goes bad?')
        self.assertEqual(th.plain_question('Did you know honey never spoils?'), 'Did you know honey never spoils?', 'what follows is no question')

    def test_a_reply_is_cleaned_to_one_plain_line(self):
        self.assertEqual(th.clean_title('  "Shani\u2019s  Curse \U0001F525" #shorts. '), "Shani's Curse")
        self.assertEqual(th.clean_title('It Rains\nGlass Here?'), 'It Rains Glass Here?')

    def ask(self, replies, **kw):
        answers = iter(replies)

        def llm(provider, model, system, messages, max_tokens):
            self.asked.append(messages[-1]['content'])
            reply = next(answers)
            if isinstance(reply, BaseException):
                raise reply
            return reply, {}, 'gemini', 'flash'
        self.asked = []
        with mock.patch.object(generate_story, 'call_with_fallback', llm), contextlib.redirect_stdout(io.StringIO()):
            return th.catchy_title('Which country has the most time zones?', 'France has twelve time zones!', 'fact', **kw)

    def test_a_title_that_tells_the_answer_is_sent_back_once(self):
        got = self.ask(['{"title": "Does France Have Twelve Zones?"}', '{"title": "Which Country Has Most Time Zones?"}'], avoid={'france', 'twelve'})
        self.assertEqual(got, ('Which Country Has Most Time Zones?', 'gemini flash'))
        self.assertIn('none of these words: france, twelve', self.asked[0])
        self.assertIn('gives the answer away', self.asked[1])

    def test_a_piece_of_the_question_is_sent_back(self):
        got = self.ask(['{"title": "Most Time Zones?"}', '{"title": "Which Country Has Most Time Zones?"}'])
        self.assertEqual(got[0], 'Which Country Has Most Time Zones?')
        self.assertIn('not a whole question', self.asked[1])

    def test_without_a_usable_answer_the_video_title_goes_on_the_poster(self):
        for replies in (['{"title": "Time Zones"}', 'not json at all'], [SystemExit('no LLM could answer')], [RuntimeError('boom')]):
            self.assertEqual(self.ask(replies), ('Which country has the most time zones?', 'video title'), replies)


class Poster(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        self.thumb = self.tmp / 'thumb.jpg'

    def test_the_title_stays_in_the_part_of_a_cover_that_is_always_shown(self):
        for title in ('A Cloud Weighs What?', 'Which Country Has More Time Zones Than Any Other on Earth?'):
            blank = Image.new('RGBA', (1080, 1920), (90, 90, 90, 255))
            img = blank.copy()
            th.put_title(img, title, (th.SAFE_TOP, 0.42))
            x0, y0, x1, y1 = ImageChops.difference(img.convert('RGB'), blank.convert('RGB')).getbbox()
            self.assertGreaterEqual(y0, 1920 * th.SAFE_TOP - 4, title)
            self.assertLessEqual(y1, 1920 * 0.42 + 40, title)      # the soft shadow may run a little under the band
            self.assertTrue(x0 >= 30 and x1 <= 1050, f'{title}: {x0}..{x1}')

    def test_a_frame_grab_is_turned_into_a_title_poster_and_a_poster_is_left_alone(self):
        Image.new('RGB', (1080, 1920), (120, 60, 160)).save(self.thumb)          # what a fallback's ffmpeg wrote
        note, built = th.ensure(self.thumb, 'Sleeps Standing Up?')
        self.assertTrue(built)
        self.assertEqual((note['kind'], note['title'], note['size']), ('poster', 'Sleeps Standing Up?', [1080, 1920]))
        made = self.thumb.read_bytes()
        self.assertEqual(th.ensure(self.thumb, 'Another Title')[1], False)
        self.assertEqual(self.thumb.read_bytes(), made)
        # a frame written over the poster later is a frame again, whatever the note next to it says
        Image.new('RGB', (1080, 1920), (10, 200, 10)).save(self.thumb)
        self.assertIsNone(th.read_note(self.thumb))
        self.assertTrue(th.ensure(self.thumb, 'Another Title')[1])

    def test_no_frame_and_no_video_is_an_error_for_the_caller(self):
        with self.assertRaises(FileNotFoundError):
            th.ensure(self.thumb, 'Title', video=self.tmp / 'missing.mp4')


def on_poster(fit, y, H=1920):
    k, _tx, ty = fit
    return (H / 2 + (y - H / 2) * k + ty) / H


class StoryPicture(unittest.TestCase):
    def check(self, head):
        fit, band = folk.framing(head)
        k, tx, ty = fit
        self.assertTrue(1.0 <= k <= folk.KMAX)
        # the window stays inside the frame the story composed: nothing unpainted shows
        self.assertLessEqual(abs(tx), (k - 1) * 540 + 0.1)
        self.assertLessEqual(abs(ty), (k - 1) * 960 + 0.1)
        self.assertTrue(th.SAFE_TOP <= band[0] < band[1] <= th.SAFE_BOTTOM, band)
        top, bottom = on_poster(fit, head[1]), on_poster(fit, head[3])
        self.assertTrue(band[1] <= top + 0.001 or band[0] >= bottom - 0.001, f'title band {band} lies on the head {top:.2f}..{bottom:.2f}')
        return fit, band

    def test_a_small_head_is_brought_close_with_the_title_above_it(self):
        fit, band = self.check((440, 640, 640, 900))
        self.assertGreater(fit[0], 2.0)
        self.assertEqual(band[0], th.SAFE_TOP)
        self.assertGreaterEqual(band[1] - band[0], folk.BAND)

    def test_a_head_that_already_fills_the_frame_gets_the_title_under_the_face(self):
        fit, band = self.check((250, 330, 830, 1000))
        self.assertLess(fit[0], 1.4)
        self.assertEqual(band[1], th.SAFE_BOTTOM)

    def test_the_first_steady_shot_of_one_figure_is_the_poster(self):
        def figure(x, y=600, w=200, h=260):   # fit.measure's row: the box, the top of the head, the head box, the peak
            return (x, y, x + w, y + 900, y, x, y, x + w, y + h, y)
        walker = [[figure(-150)], [figure(300)], [figure(700)]]            # one figure, walking in: its head travels
        pair = [[figure(100), figure(700)]] * 3
        hero = [[figure(440)]] * 3
        shots = [(0, 0, 11, pair), (1, 11, 22, walker), (2, 22, 33, hero)]
        order = folk.rank(shots, steady={2})
        self.assertEqual([row[0] for row in order], [2, 1, 0])
        self.assertEqual(order[0][2], (440, 600, 640, 860))
        self.assertEqual(order[1][1], 16, 'the walker is drawn where its head is inside the frame, not where it enters')
        self.assertEqual(folk.rank([(0, 0, 11, [[(0, 0, 500, 500, 0)]] * 3)], steady=set()), [], 'an animal has no head box')


NARR = {'duration': 30.0, 'lines': [
    {'i': 0, 'text': 'Have you ever wondered how many time zones a single country can span?', 't0': 0.6, 't1': 4.0, 'para': True},
    {'i': 1, 'text': 'Do you know which country has more time zones than any other?', 't0': 4.9, 't1': 7.9, 'para': True},
    {'i': 2, 'text': 'France has twelve time zones!', 't0': 8.8, 't1': 10.8, 'para': True},
    {'i': 3, 'text': 'Its overseas territories spread across the globe.', 't0': 11.7, 't1': 18.0, 'para': True}]}
DECLARED = [{'name': 'france-map', 'draw': 'a cartoon outline map of France with a star over Paris'},
            {'name': 'globe', 'draw': 'a round blue and green globe'}, {'name': 'clock', 'draw': 'a round wall clock'}]


def scenes(*rows):
    """A scenes.tsx: one scene per (start second, body)."""
    comps = ''.join(f'const S{i}: React.FC<SP> = ({{ t0, dur }}) => (\n  <Stage dur={{dur}}>{b}</Stage>\n);\n' for i, (_, b) in enumerate(rows))
    ends = [s for s, _ in rows[1:]] + [30.0]
    table = ''.join(f'  {{ s: {s}, e: {e}, C: S{i} }},\n' for i, ((s, _), e) in enumerate(zip(rows, ends)))
    return "import React from 'react';\n" + comps + 'export const SCENES: { s: number; e: number; C: React.FC<SP> }[] = [\n' + table + '];\n'


class ReelCover(unittest.TestCase):
    AVOID = {'france', 'twelve'}

    def test_the_words_of_the_answer_are_those_the_questions_did_not_say(self):
        self.assertEqual(stick.answer_words(g, NARR), self.AVOID)
        by_hand = {'lines': [{'text': 'A fact.', 't0': 0, 't1': 2, 'para': True}]}
        self.assertEqual(stick.answer_words(g, by_hand), set(), 'not in the picker\'s shape: nothing is known to be the answer')

    def test_what_answers_the_reels_question_is_kept_off_even_when_the_intro_said_it(self):
        meta = {'title': 'Which animal sleeps standing up?', 'fact': 'Horses sleep standing up thanks to a stay apparatus in their legs.'}
        self.assertEqual(stick.fact_words(g, meta), {'horse', 'thank', 'stay', 'apparatu', 'leg'})
        self.assertEqual(stick.fact_words(g, {'title': 'Which food never goes bad?'}), set(), 'a reel without a fact line')

    def test_the_cover_stands_on_the_reels_own_background(self):
        obj = lambda name: f'<Obj name="{name}" x={{385}} y={{400}} />'
        src = scenes((0.0, '<Spot color={C.yellow} y={420} /><Ground color={C.orange} />' + obj('clock')),
                     (8.8, '<Sky f={f} sky={C.sky} ground={C.blue} clouds={false} sun />' + obj('globe')),
                     (11.7, '<Space f={f} />'))
        self.assertEqual(stick.backdrop(g, src, 'globe'),
                         {'kind': 'Sky', 'colors': {'sky': 'sky', 'ground': 'blue'}, 'flags': {'clouds': False, 'sun': True}, 'floor': False})
        # no object on the cover: the first scene; a colour worked out while the reel runs is left to the kit's default
        self.assertEqual(stick.backdrop(g, src, ''), {'kind': 'Spot', 'colors': {'color': 'yellow'}, 'flags': {}, 'floor': True, 'ground': 'orange'})
        moving = scenes((0.0, '<Flat color={t > 2 ? C.red : C.blue} dots={false} /><Ground />'))
        self.assertEqual(stick.backdrop(g, moving), {'kind': 'Flat', 'colors': {}, 'flags': {'dots': False}, 'floor': True})
        self.assertIsNone(stick.backdrop(g, scenes((0.0, '<rect width={540} height={960} fill="#123456" />'))), 'the spotlight then')

    def test_the_object_on_the_cover_does_not_show_the_answer(self):
        obj = lambda name: f'<Obj name="{name}" x={{385}} y={{400}} />'
        drawn = {'france-map', 'globe', 'clock'}
        answer_first = scenes((0.0, '<QMark x={400} y={400} />'), (8.8, obj('france-map')), (11.7, obj('globe') + obj('clock')))
        self.assertEqual(stick.poster_object(g, answer_first, NARR, DECLARED, drawn, self.AVOID), 'globe')
        intro_has_one = scenes((0.0, obj('clock')), (8.8, obj('france-map')), (11.7, obj('globe')))
        self.assertEqual(stick.poster_object(g, intro_has_one, NARR, DECLARED, drawn, self.AVOID), 'clock')
        self.assertEqual(stick.poster_object(g, answer_first, NARR, DECLARED, {'france-map'}, self.AVOID), '', 'a question mark instead')

    def test_the_reels_own_question_goes_on_the_cover(self):
        meta = {'title': 'Which food never goes bad?', 'question': 'Did you know which food never goes bad?', 'topic': 'Honey never spoils'}
        self.assertEqual(stick.own_question(meta, {'honey'}), ('Which food never goes bad?', True))
        # too long for a cover: an LLM is asked to say it shorter, starting from the question without its lead-in
        long = {'question': "Did you know how long your body's blood vessels would stretch if laid end to end?"}
        self.assertEqual(stick.own_question(long, set()), ("How long your body's blood vessels would stretch if laid end to end?", False))
        # a title that tells the fact is never the cover
        self.assertEqual(stick.own_question({'title': 'Does honey ever go bad?', 'question': 'Which food never goes bad?'}, {'honey'}),
                         ('Which food never goes bad?', True))
        self.assertEqual(stick.own_question({'title': 'Honey never spoils'}, {'honey'}), ('Did You Know?', False))

    def test_the_title_is_broken_into_sticker_lines(self):
        lines, mark = stick.title_lines('Which food never goes bad?')
        self.assertEqual(' '.join(lines), 'WHICH FOOD NEVER GOES BAD?')
        self.assertLessEqual(len(lines), 3)
        self.assertEqual('WHICH FOOD NEVER GOES BAD?'.split()[mark], 'NEVER')
        self.assertLessEqual(len(stick.title_lines('Which animal has fingerprints like humans?')[0]), 4)


if __name__ == '__main__':
    unittest.main()
