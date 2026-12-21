"""pipeline/notebooklm/pick_topic.py and pipeline/explainer/make_video.py: the fact channel's lane rule (pop culture at
most one short in four), the Title Case rule for topics / titles, and no question asked twice on the channel.

    .venv\\Scripts\\python -m unittest pipeline.tests.test_pick_topic -v     (from the repository root)
"""
import random, sys, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'pipeline'))
sys.path.insert(0, str(ROOT / 'pipeline' / 'notebooklm'))
import pick_topic as pt  # noqa: E402
import social  # noqa: E402


def used(*genres):
    return [{'genre': g, 'slug': f'{g}-{i}', 'topic': f'{g} {i}'} for i, g in enumerate(genres)]


class Lane(unittest.TestCase):
    def test_first_short_is_science(self):
        self.assertEqual(pt.next_genre([], random.Random(1)), '')

    def test_pop_only_after_three_science(self):
        self.assertEqual(pt.next_genre(used('physics', 'pokemon'), random.Random(1)), '')
        self.assertEqual(pt.next_genre(used('physics', 'space', 'pokemon'), random.Random(1)), '')
        self.assertIn(pt.next_genre(used('physics', 'space', 'science', 'pokemon'), random.Random(1)), pt.POP)

    def test_pop_rotates_franchise(self):
        for seed in range(20):
            g = pt.next_genre(used('physics', 'space', 'science', 'ben10'), random.Random(seed))
            self.assertIn(g, pt.POP)
            self.assertNotEqual(g, 'ben10')

    def test_one_in_four_over_a_run(self):
        """Simulated publishing: the share of pop shorts settles at one in four."""
        rnd, history = random.Random(7), []
        for _ in range(400):
            g = pt.next_genre(history, rnd) or 'physics'
            history.insert(0, {'genre': g})
        pop = sum(e['genre'] in pt.POP for e in history)
        self.assertEqual(pop, 100)


class FandomLane(unittest.TestCase):
    """pipeline/explainer/make_video.py --genre fandom: the lane of the fact video's own Instagram page."""

    @classmethod
    def setUpClass(cls):
        sys.path.insert(0, str(ROOT / 'pipeline' / 'explainer'))
        import make_video
        cls.mv = make_video

    def test_always_a_franchise_never_the_last_one(self):
        rnd, history = random.Random(3), used('science', 'physics')
        for _ in range(200):
            g = self.mv.next_fandom(history, rnd)
            self.assertIn(g, self.mv.POP)
            self.assertNotEqual(g, next((e['genre'] for e in history if e['genre'] in self.mv.POP), None))
            history.insert(0, {'genre': g})

    def test_share_follows_what_instagram_watched(self):
        rnd, history = random.Random(11), []
        for _ in range(600):
            history.insert(0, {'genre': self.mv.next_fandom(history, rnd)})
        n = {g: sum(e['genre'] == g for e in history) for g in self.mv.POP}
        self.assertGreater(n['ben10'], n['pokemon'])
        self.assertGreater(n['pokemon'], n['mcu'])
        self.assertGreater(n['mcu'], 60, 'the weakest franchise still comes round')

    def test_workflow_schedule_uses_it(self):
        text = (ROOT / '.github' / 'workflows' / 'generate-fact-video.yml').read_text(encoding='utf-8')
        self.assertIn("GENRE: ${{ inputs.genre || 'fandom' }}", text)
        self.assertIn('        default: fandom\n', text.replace('\r\n', '\n'), 'the trigger dispatches with defaults')


class Repeats(unittest.TestCase):
    """The channel's own titles (notes/told-nlm.txt) count as published: on 20 and 21 Dec 2026 the fact-video workflow
    and this one both asked the curveball question, on 18 and 19 Dec the bridge-gaps one."""
    TOLD = [{'title': 'Why Does a Curveball Curve Sideways?'}, {'title': 'Why Do Bridges Have Gaps in Them?'}]

    def test_question_already_on_the_channel_is_refused(self):
        for topic in ('Why a Curveball Curves Sideways in the Air', 'Why Bridges Have Gaps Between Their Road Sections'):
            problems = pt.check({'genre': 'physics', 'topic': topic}, [], '', self.TOLD)
            self.assertTrue(any('already on the channel' in p for p in problems), (topic, problems))
        self.assertEqual(pt.check({'genre': 'physics', 'topic': 'Why Ice Floats on Water'}, [], '', self.TOLD), [])

    def test_list_fallback_skips_it_too(self):
        topics = {'physics': ['Why a curveball curves sideways', 'Why the sky is blue']}
        for _ in range(10):
            self.assertEqual(pt.pick_from_list(topics, [], 'physics', self.TOLD)['topic'], 'Why the sky is blue')

    def test_workflow_hands_the_channel_titles_to_the_picker(self):
        text = (ROOT / '.github' / 'workflows' / 'generate-notebooklm-short.yml').read_text(encoding='utf-8')
        self.assertIn('/videos/notes/told-nlm.txt" -o told.txt', text)
        self.assertIn('--used nlm.json --told told.txt', text)


class TitleCase(unittest.TestCase):
    def test_accepts_title_case(self):
        for t in ('Why Ice Floats on Water', 'How a GPS Receiver Knows Where You Are', 'Why Does Ice Float on Water?',
                  'Why Your Phone Charges Slower at 80%', 'How the iPhone Knows It Is Face Down', 'Why Re-Entry Makes Capsules Glow'):
            self.assertTrue(social.title_case(t), t)

    def test_rejects_sentence_case(self):
        for t in ('Why ice floats on water', 'why Ice Floats on Water', 'How a GPS receiver knows where you are', ''):
            self.assertFalse(social.title_case(t), t)

    def test_check_asks_for_title_case(self):
        problems = pt.check({'genre': 'physics', 'topic': 'Why ice floats on water'}, [], '')
        self.assertTrue(any('Title Case' in p for p in problems), problems)
        self.assertEqual(pt.check({'genre': 'physics', 'topic': 'Why Ice Floats on Water'}, [], ''), [])


if __name__ == '__main__':
    unittest.main()
