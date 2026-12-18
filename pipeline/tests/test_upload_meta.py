"""pipeline/notebooklm/upload_youtube.py title building (series tag + #Shorts within 100 characters) and
pipeline/notebooklm/make_meta.py owner_comment (the channel's first comment under its own upload).

    .venv\\Scripts\\python -m unittest pipeline.tests.test_upload_meta -v     (from the repository root)
"""
import sys, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'pipeline'))
sys.path.insert(0, str(ROOT / 'pipeline' / 'notebooklm'))
import make_meta  # noqa: E402

try:
    import upload_youtube  # noqa: E402  (needs google-api-python-client; the runner installs it)
except ImportError:
    upload_youtube = None


@unittest.skipUnless(upload_youtube, 'google-api-python-client not installed')
class Title(unittest.TestCase):
    def test_series_and_shorts(self):
        self.assertEqual(upload_youtube.make_title("Why Rama's Arrow Could Not Kill Ravana", 'short', 'Indian Folk Tales'),
                         "Why Rama's Arrow Could Not Kill Ravana | Indian Folk Tales #Shorts")

    def test_video_kind_has_no_shorts(self):
        self.assertEqual(upload_youtube.make_title('Best Folk Tales of the Week', 'video', 'Indian Folk Tales'),
                         'Best Folk Tales of the Week | Indian Folk Tales')

    def test_series_dropped_before_title(self):
        long = 'W' * 90
        self.assertEqual(upload_youtube.make_title(long, 'short', 'Indian Folk Tales'), long + ' #Shorts')
        self.assertEqual(upload_youtube.make_title('W' * 95, 'short', 'Indian Folk Tales'), 'W' * 95)
        self.assertEqual(len(upload_youtube.make_title('W' * 120, 'short', 'X')), 100)

    def test_no_double_tags(self):
        self.assertEqual(upload_youtube.make_title('Why Ice Floats | Explained in 60 Seconds #shorts', 'short', 'Explained in 60 Seconds'),
                         'Why Ice Floats | Explained in 60 Seconds #shorts')
        self.assertEqual(upload_youtube.make_title('Why Ice Floats', 'short', ''), 'Why Ice Floats #Shorts')


class OwnerComment(unittest.TestCase):
    def test_question_plus_cta(self):
        self.assertEqual(make_meta.owner_comment('Was Ravana right to refuse', 'Subscribe for a new story every day.', 'fallback?'),
                         'Was Ravana right to refuse? Subscribe for a new story every day.')

    def test_fallback_when_missing_or_bad(self):
        for q in ('', None, '#tag question', 'x' * 300):
            self.assertEqual(make_meta.owner_comment(q, 'Subscribe.', 'What should we explain next? Tell us below.'),
                             'What should we explain next? Tell us below. Subscribe.')

    def test_cta_not_repeated(self):
        self.assertEqual(make_meta.owner_comment('Did you know this? Subscribe for more.', 'Subscribe for more.', 'f?'),
                         'Did you know this? Subscribe for more.')
        self.assertEqual(make_meta.owner_comment('Which side are you on?', '', 'f?'), 'Which side are you on?')


if __name__ == '__main__':
    unittest.main()
