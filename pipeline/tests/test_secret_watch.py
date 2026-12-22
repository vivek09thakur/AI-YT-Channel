"""Which finished run proves that the Meta AI cookies still work (pipeline/secret_watch.py, Evidence)."""
import datetime as dt, sys, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'pipeline'))
import secret_watch as sw  # noqa: E402


def run(title, conclusion, day, n=1):
    return {'id': n, 'name': 'Maintain', 'display_title': title, 'conclusion': conclusion, 'updated_at': f'{day}T05:00:00Z', 'html_url': ''}


class Runs(sw.Evidence):
    """The run lists of the workflows, newest first; no job said anything."""
    def __init__(self, runs):
        super().__init__('owner/repo', 'token')
        self.runs = runs

    def api(self, path, raw=False):
        if '/workflows/' in path:
            return {'workflow_runs': self.runs.get(path.split('/workflows/')[1].split('/')[0], [])}
        return '' if raw else {}


class MetaAi(unittest.TestCase):
    def test_a_maintain_run_counts_only_when_its_task_opens_meta_ai(self):
        newer = [run('deploy', 'success', '2026-12-22'), run('secrets', 'success', '2026-12-22'), run('slots', 'success', '2026-12-22')]
        state, last_ok, _ = Runs({'maintain.yml': newer + [run('notes', 'success', '2026-12-20')]}).check('meta_ai')
        self.assertEqual((state, last_ok), ('ok', dt.date(2026, 12, 20)))            # not the 22nd: those runs never opened meta.ai
        self.assertEqual(Runs({'maintain.yml': newer}).check('meta_ai')[0], 'unknown')
        state, last_ok, _ = Runs({'maintain.yml': [run('check-metaai', 'success', '2026-12-21')] + newer}).check('meta_ai')
        self.assertEqual((state, last_ok), ('ok', dt.date(2026, 12, 21)))


if __name__ == '__main__':
    unittest.main()
