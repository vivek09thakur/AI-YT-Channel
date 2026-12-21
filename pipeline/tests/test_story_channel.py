"""The story channel's rules: the hook and length of a picked story, never retelling what is on the channel
(pipeline/folk/pick_story.py, pipeline/dedupe.py, pipeline/told.py), the guard's reading of notes/slots.json after
a schedule change (pipeline/published_today.py), the portrait fill and the close-ups of the folk-art engine
(folk2d/fit.py), and the opening rules of a story (pipeline/folk/_probe.py, check_story.py, generate_folk.py).

    .venv\\Scripts\\python -m unittest pipeline.tests.test_story_channel -v     (from the repository root)
"""
import contextlib, io, json, sys, tempfile, unittest
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'pipeline'))
sys.path.insert(0, str(ROOT / 'pipeline' / 'folk'))
sys.path.insert(0, str(ROOT / '.github' / 'skills' / 'folk-art-video' / 'engine'))
import check_story  # noqa: E402
import dedupe  # noqa: E402
import generate_folk as gf  # noqa: E402
import pick_story as ps  # noqa: E402
import published_today as pt  # noqa: E402
import told  # noqa: E402
from folk2d import fit  # noqa: E402

BODY = ('He grips it with twenty hands and pulls until the earth cracks.\n\n'
        'The bow does not move. Kings laugh behind their sleeves. Sita watches in silence.\n\n'
        'Then a young prince steps forward, calm, barefoot, unknown to the court of Janaka.\n\n'
        'Rama lifts it with one hand and it snaps like a reed. Strength bows to grace. '
        'That day pride loses and a quiet prince wins a queen.')


def answer(hook, topic='Why Ravana Could Not Lift the Bow of Janaka'):
    return {'topic': topic, 'script': f'{hook} {BODY}'}


class Hook(unittest.TestCase):
    def test_short_hook_and_budget_pass(self):
        self.assertEqual(ps.check(answer('Ravana lifts mountains but not this bow.')), [])

    def test_long_or_trailing_hook_is_sent_back(self):
        long = ps.check(answer('Ten heads, twenty arms and the strength to shake every mountain cannot lift it.'))
        self.assertTrue(any('first sentence is the hook' in p for p in long), long)
        trailing = ps.check(answer('Ten heads, twenty arms... yet he fails.'))
        self.assertTrue(any('first sentence is the hook' in p for p in trailing), trailing)

    def test_scene_setting_opening_is_sent_back(self):
        problems = ps.check(answer('In the court of Janaka lies a bow.'))
        self.assertTrue(any('sets a scene' in p for p in problems), problems)

    def test_old_length_is_too_long(self):
        problems = ps.check({'topic': 'Why Ravana Could Not Lift the Bow of Janaka', 'script': 'Ravana cannot lift this bow. ' + BODY + '\n\n' + BODY})
        self.assertTrue(any(f'need {ps.WORDS[0]}-{ps.WORDS[1]}' in p for p in problems), problems)


class NeverTwice(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        (self.tmp / 'told.txt').write_text('Why Garuda Stole the Amrita from the Gods\nWhy Hanuman Forgot His Divine Powers\n', encoding='utf-8')
        self.used = ps.load_used([], [self.tmp / 'told.txt'])

    def test_channel_titles_count_as_published(self):
        problems = ps.check(answer('Hanuman forgets he can fly.', 'Why Hanuman Forgot His Own Divine Powers'), self.used)
        self.assertTrue(any('already on the channel' in p for p in problems), problems)
        self.assertEqual(ps.history_lines(self.used), ['- Why Garuda Stole the Amrita from the Gods', '- Why Hanuman Forgot His Divine Powers'])

    def test_retelling_in_other_words_needs_the_llm_and_a_real_line(self):
        topic = 'Why Garuda Stole the Nectar of Immortality'
        self.assertEqual(dedupe.find_duplicate(self.used, '', topic), '', 'word overlap alone misses it')
        real = ps.call_with_fallback
        try:
            ps.call_with_fallback = lambda *a, **k: ('{"same_as": "Why Garuda Stole the Amrita from the Gods"}', {}, 'p', 'm')
            self.assertEqual(ps.retold(topic, self.used, 'p', 'm'), 'Why Garuda Stole the Amrita from the Gods')
            ps.call_with_fallback = lambda *a, **k: ('{"same_as": "Why Garuda Fought Indra"}', {}, 'p', 'm')
            self.assertEqual(ps.retold(topic, self.used, 'p', 'm'), '', 'a line that is not on the list is no match')

            def down(*a, **k):
                raise SystemExit('no LLM could answer')
            ps.call_with_fallback = down
            self.assertEqual(ps.retold(topic, self.used, 'p', 'm'), '')
        finally:
            ps.call_with_fallback = real

    def test_upload_titles_become_story_titles(self):
        titles = ['Why Shiva Trapped Ganga in His Hair | Indian Folk Tales #Shorts', 'Why Yama Rides a Buffalo | Indian Folk Tales #Shorts',
                  'Why Indra Hid in a Lotus | Indian Folk Tales #Shorts', 'How a Dwarf Conquered the Three Worlds | Vamana and Bali',
                  '#thesanatanilegend #history', 'Why Shiva Trapped Ganga in His Hair #Shorts']
        self.assertEqual(told.story_titles(titles), ['Why Shiva Trapped Ganga in His Hair', 'Why Yama Rides a Buffalo', 'Why Indra Hid in a Lotus',
                                                     'How a Dwarf Conquered the Three Worlds | Vamana and Bali'])


class Guard(unittest.TestCase):
    def test_slots_file_written_for_other_due_times_is_ignored(self):
        now = datetime(2026, 12, 20, 3, 0, tzinfo=timezone.utc)
        doc = {'generated': '2026-12-19T22:53:00+00:00', 'workflows': {'story': {'active': ['02:00', '10:00'], 'phase': 'watch'}}}
        real = pt.api
        try:
            pt.api = lambda *a, **k: doc
            due, why = pt.tuned_due('o/r', 'videos', 'story', '', ['10:00'], now)
            self.assertEqual(due, ['10:00'], why)
            doc['workflows']['story']['active'] = ['07:30']
            self.assertEqual(pt.tuned_due('o/r', 'videos', 'story', '', ['10:00'], now)[0], ['07:30'])
            # same number of slots, but the file's tuning started from 3:30 pm and the workflow now says 3:00 pm
            doc['workflows']['story'] = {'configured': ['02:00', '10:00'], 'active': ['02:00', '10:00'], 'phase': 'watch'}
            self.assertEqual(pt.tuned_due('o/r', 'videos', 'story', '', ['02:00', '09:30'], now)[0], ['02:00', '09:30'])
            doc['workflows']['story'] = {'configured': ['02:00', '09:30'], 'active': ['02:00', '07:30'], 'phase': 'trial'}
            self.assertEqual(pt.tuned_due('o/r', 'videos', 'story', '', ['02:00', '09:30'], now)[0], ['02:00', '07:30'])
        finally:
            pt.api = real


class Fill(unittest.TestCase):
    def test_small_cast_is_zoomed_and_stays_in_frame(self):
        k, tx, ty = fit.fit_for([(380, 800, 700, 1480, 830)], kmax=1.5)
        self.assertEqual(k, 1.5)
        x0, x1 = 540 + (370 - 540) * k + tx, 540 + (710 - 540) * k + tx
        head, feet = 960 + (820 - 960) * k + ty, 960 + (1490 - 960) * k + ty
        self.assertTrue(0 <= x0 and x1 <= 1080 and fit.HEAD_TOP <= head and feet <= fit.FEET, (x0, x1, head, feet))
        self.assertLessEqual(abs(tx), (k - 1) * 540)
        self.assertLessEqual(abs(ty), (k - 1) * 960)

    def test_cast_across_the_frame_is_left_alone(self):
        self.assertIsNone(fit.fit_for([(40, 760, 380, 1480, 800), (700, 760, 1050, 1480, 800)]))

    def test_figure_walking_in_does_not_hold_the_zoom_back(self):
        walking_in = (-300, 800, 20, 1480, 830)
        self.assertEqual(fit.fit_for([(380, 800, 700, 1480, 830), walking_in], kmax=1.5), fit.fit_for([(380, 800, 700, 1480, 830)], kmax=1.5))


def figure(x0, top, x1, feet, head_h=400):
    """One measured figure as draw.Canvas.fig_end records it: its box, the top of its head box, the head box, its peak."""
    mid = (x0 + x1) / 2
    return (x0, top, x1, feet, top, mid - 60, top, mid + 60, top + head_h, top + 20)


class CloseUp(unittest.TestCase):
    """A lone figure that stays in place in an opening shot is framed on its head; anything else keeps the full figure."""

    def test_lone_still_figure_gets_its_head_at_45_percent_of_the_frame(self):
        k, tx, ty = fit.close_for([[figure(380, 800, 700, 1480)]] * 5)
        self.assertGreaterEqual(k, fit.CLOSE_MIN)
        self.assertAlmostEqual(400 * k, fit.HEAD_SHARE * 1920, delta=2)
        peak = 960 + (820 - 960) * k + ty
        self.assertAlmostEqual(peak, fit.HEAD_TOP + 20, delta=2)                  # the top of the figure sits just under the caption plate
        self.assertLessEqual(abs(tx), (k - 1) * 540)
        self.assertLessEqual(abs(ty), (k - 1) * 960)

    def test_two_figures_or_a_travelling_head_are_not_close_ups(self):
        self.assertIsNone(fit.close_for([[figure(200, 800, 500, 1480), figure(600, 800, 900, 1480)]]))
        self.assertIsNone(fit.close_for([[figure(100 + 60 * i, 800, 420 + 60 * i, 1480)] for i in range(8)]))   # walks across the frame
        self.assertIsNone(fit.close_for([[(380, 800, 700, 1480, 800)]]))                                         # an animal: no head box
        self.assertIsNone(fit.close_for([[figure(380, 300, 700, 1480, head_h=700)]]))                            # already that large
        self.assertEqual(fit.close_for([[figure(380, 800, 700, 1480, head_h=150)]])[0], fit.CLOSE_MAX)           # a small figure: the zoom stops at CLOSE_MAX

    def test_opening_alternates_close_and_full_and_stops_after_ten_seconds(self):
        shots = [('a', 0, 90), ('b', 90, 180), ('c', 180, 270), ('d', 330, 420)]
        r = fit.Renderer(type('S', (), {'SHOTS': shots})); r.on = True
        real = fit.measure
        self.addCleanup(lambda: setattr(fit, 'measure', real))
        fit.measure = lambda S, a, b: [[figure(380, 800, 700, 1480)]]
        for i in range(len(shots)): r.shot_fit(i)
        self.assertEqual([r.close[i] for i in range(len(shots))], [True, False, True, False])
        self.assertEqual(r.fits[1], fit.fit_for([figure(380, 800, 700, 1480)]))


STORY = '''import math
from folk2d import *
from folk2d.timeline import Timeline
T = Timeline(); GY = 1560
SHOT_DEFS = %(shots)r
_starts = [0] + [T.start(s) for _, s in SHOT_DEFS[1:]]
SHOTS = [(n, _starts[i], _starts[i + 1] if i + 1 < len(_starts) else T.total) for i, (n, _) in enumerate(SHOT_DEFS)]
POSES = ["raise", "point", "bless", "namaste", "hips"]
def shot(c, f, i):
    sky(c, ["dawn", "day", "dusk", "fire", "heaven"][i]); ground(c, GY, (150, 110, 70))
    draw_char(c, 540, GY, 1.6, "rama", act(f, POSES[i] if %(lively)r else "stand", 1, hold="bow"))
    if f >= %(title)d: c.text("THE BOW", 540, 620, 110, GOLD)
FN = {n: (lambda c, f, lf, n_, i=i: shot(c, f, i)) for i, (n, _) in enumerate(SHOT_DEFS)}
def render_frame(f):
    c = Canvas(); i = max(k for k, (n, a, b) in enumerate(SHOTS) if a <= f)
    FN[SHOTS[i][0]](c, f, f - SHOTS[i][1], 1)
    s, t = T.sub(f)
    if s: c.subtitle(s, t)
    return c.finish()
CUES = [(0, "pop", 0.8), (60, "chime", 0.8), (120, "bell", 0.8), (200, "pop", 0.8)]
MUSIC = dict(style="bells")
'''
PHRASES = ['Rama lifts the bow nobody could.', 'Kings laugh behind their sleeves.', 'He bends it with one hand.',
           'It snaps like a dry reed.', 'Sita smiles at the stranger.']


class Opening(unittest.TestCase):
    """The first 10 seconds of a story: a title on frame 0, four shots, the figures never still for 3 seconds."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = Path(tempfile.mkdtemp())
        starts = [4, 80, 160, 240, 300]
        ph = [{'i': i, 'text': t, 'f0': f0, 'f1': f0 + 60} for i, (t, f0) in enumerate(zip(PHRASES, starts))]
        (cls.tmp / 'phrases.json').write_text(json.dumps({'fps': 30, 'total_frames': 400, 'duration': 13.3, 'phrases': ph}), encoding='utf-8')
        cls.kit = ROOT / '.github' / 'skills' / 'folk-art-video'

    def check(self, name, shots, lively, title, **kw):
        p = self.tmp / f'{name}.py'
        p.write_text(STORY % {'shots': shots, 'lively': lively, 'title': title}, encoding='utf-8')
        return check_story.check(p, self.tmp / 'phrases.json', self.kit, 60, None, ('shorts',), 'Why Rama Lifted the Bow', **kw)

    def test_held_pose_late_title_and_two_shots_are_sent_back(self):
        res = self.check('still', [('a', PHRASES[0]), ('b', PHRASES[2]), ('c', PHRASES[4])], False, 4)
        self.assertEqual(len(res['pacing']), 3, res)
        self.assertEqual(res['problems'], res['pacing'])
        for needle in ('frame 0 shows no title', 'only 2 shot(s) start', 'hold still'):
            self.assertTrue(any(needle in p for p in res['pacing']), (needle, res['pacing']))

    def test_cut_or_pose_change_every_three_seconds_passes(self):
        res = self.check('lively', [(n, t) for n, t in zip('abcde', PHRASES)], True, -4)
        self.assertEqual((res['problems'], res['pacing']), ([], []), res)

    def test_soft_pacing_only_warns(self):
        real = check_story.dynamic_check
        self.addCleanup(lambda: setattr(check_story, 'dynamic_check', real))
        check_story.dynamic_check = lambda *a, **k: {'problems': [], 'warnings': [], 'pacing': ['[shorts] frame 0 shows no title'], 'frames': 9}
        story = self.tmp / 'any.py'
        story.write_text(STORY % {'shots': [('a', PHRASES[0])], 'lively': True, 'title': -4}, encoding='utf-8')
        hard = check_story.check(story, self.tmp / 'phrases.json', self.kit, aspects=('shorts',))
        soft = check_story.check(story, self.tmp / 'phrases.json', self.kit, aspects=('shorts',), soft_pacing=True)
        self.assertEqual(hard['problems'], ['[shorts] frame 0 shows no title'])
        self.assertEqual((soft['problems'], soft['warnings']), ([], ['[shorts] frame 0 shows no title']))


class OpeningNeverCostsTheVideo(unittest.TestCase):
    """generate_folk.py: a story that only misses the opening rules goes out when the model cannot do better."""

    def run_generator(self, results):
        tmp = Path(tempfile.mkdtemp())
        kit = tmp / 'kit'; (kit / 'example').mkdir(parents=True)
        (kit / 'example' / 'story_ramayan.py').write_text('# example\n', encoding='utf-8')
        (tmp / 'narration.json').write_text(json.dumps({'voice': 'v', 'duration': 11.0}), encoding='utf-8')
        (tmp / 'phrases.json').write_text(json.dumps({'total_frames': 330, 'duration': 11.0, 'phrases': [{'i': 0, 'f0': 4, 'f1': 60, 'text': 'x'}]}), encoding='utf-8')
        replies = iter(range(1, 10)); checks = iter(results); self.asked = []
        keep = gf.call_with_fallback, gf.check_story.check, sys.argv
        self.addCleanup(lambda: (setattr(gf, 'call_with_fallback', keep[0]), setattr(gf.check_story, 'check', keep[1]), setattr(sys, 'argv', keep[2])))

        def llm(provider, model, system, messages, max_tokens):
            self.asked.append(messages[-1]['content'])
            return '=== FILE: meta.json ===\n{"title": "T", "description": "D"}\n=== FILE: story.py ===\n# attempt %d\n' % next(replies), {}, 'p', 'm'
        gf.call_with_fallback = llm
        gf.check_story.check = lambda *a, **k: next(checks)
        sys.argv = ['generate_folk.py', '--topic', 'T', '--narration', str(tmp / 'narration.json'), '--phrases', str(tmp / 'phrases.json'),
                    '--kit', str(kit), '--slug', 's', '--attempts', '3']   # the workflow's default is 4
        with contextlib.redirect_stdout(io.StringIO()):
            gf.main()
        return (kit / 'stories' / 's' / 'story.py').read_text(encoding='utf-8'), json.loads((kit / 'stories' / 's' / 'meta.json').read_text(encoding='utf-8'))

    def test_earlier_attempt_is_used_when_later_ones_break(self):
        slow = {'problems': ['[shorts] hold still'], 'warnings': [], 'pacing': ['[shorts] hold still'], 'frames': 9}
        broken = {'problems': ['render_frame raised'], 'warnings': [], 'pacing': [], 'frames': 9}
        ok = {'problems': [], 'warnings': ['[shorts] hold still'], 'pacing': ['[shorts] hold still'], 'frames': 9}
        story, meta = self.run_generator([slow, broken, broken, ok])
        self.assertEqual(story, '# attempt 1\n')
        self.assertEqual(meta['title'], 'T')

    def test_opening_is_only_raised_once_the_story_renders(self):
        both = {'problems': ["unknown outfit 'shani'", '[shorts] hold still'], 'warnings': [], 'pacing': ['[shorts] hold still'], 'frames': 9}
        slow = {'problems': ['[shorts] hold still'], 'warnings': [], 'pacing': ['[shorts] hold still'], 'frames': 9}
        fine = {'problems': [], 'warnings': [], 'pacing': [], 'frames': 9}
        story, _ = self.run_generator([both, slow, fine])
        self.assertEqual(story, '# attempt 3\n')
        self.assertIn("unknown outfit 'shani'", self.asked[1])
        self.assertNotIn('hold still', self.asked[1])                 # a broken story hears about what broke it, nothing else
        self.assertIn('hold still', self.asked[2])
        self.assertIn('keep every other shot', self.asked[2])

    def test_a_broken_story_still_stops_the_run(self):
        broken = {'problems': ['render_frame raised'], 'warnings': [], 'pacing': [], 'frames': 9}
        with self.assertRaises(SystemExit):
            self.run_generator([broken, broken, broken])


if __name__ == '__main__':
    unittest.main()
