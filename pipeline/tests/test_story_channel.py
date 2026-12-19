"""The story channel's rules: the hook and length of a picked story, never retelling what is on the channel
(pipeline/folk/pick_story.py, pipeline/dedupe.py, pipeline/told.py), the guard's latest start and its reading of
notes/slots.json after a schedule change (pipeline/published_today.py) and the portrait fill of the folk-art engine
(folk2d/fit.py).

    .venv\\Scripts\\python -m unittest pipeline.tests.test_story_channel -v     (from the repository root)
"""
import sys, tempfile, unittest
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'pipeline'))
sys.path.insert(0, str(ROOT / 'pipeline' / 'folk'))
sys.path.insert(0, str(ROOT / '.github' / 'skills' / 'folk-art-video' / 'engine'))
import dedupe  # noqa: E402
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
    def test_no_start_after_the_latest_start(self):
        self.assertEqual(pt.past_latest_start('10:30', '10:17'), '')
        self.assertIn('latest start', pt.past_latest_start('10:30', '10:47'))
        self.assertEqual(pt.past_latest_start('', '15:47'), '', 'a workflow without --not-after has no limit')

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


if __name__ == '__main__':
    unittest.main()
