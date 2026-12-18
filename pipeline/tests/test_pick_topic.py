"""pipeline/notebooklm/pick_topic.py and pipeline/explainer/make_video.py: the fact channel's lane rule (pop culture at
most one short in four) and the Title Case rule for topics / titles.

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
