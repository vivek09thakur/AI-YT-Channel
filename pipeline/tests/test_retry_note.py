"""A closed retry window opens once more when what stopped the earlier tries has ended (pipeline/retry_note.py)."""
import base64, contextlib, io, json, sys, unittest, urllib.error
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'pipeline'))
import published_today as pt  # noqa: E402
import retry_note as rn  # noqa: E402


def at(hhmm, day='2026-12-22'):
    return datetime.fromisoformat(f'{day}T{hhmm}:00+00:00')


NOTE = {'nlm': {'seen': '2026-12-22T03:35:44+00:00', 'after': '2026-12-22T08:04:19+00:00', 'why': 'the NotebookLM quota stop'}}


class Reset(unittest.TestCase):
    def test_the_allowance_that_is_used_up_decides(self):
        usage = {'status': 'ready', 'is_exhausted': True, 'windows': [
            {'kind': 'five_hour', 'used_percent': 100.0, 'resets_at': '2026-12-22T08:04:19.795695+00:00'},
            {'kind': 'weekly', 'used_percent': 8.9, 'resets_at': '2026-12-26T07:04:19.795751+00:00'}]}
        self.assertEqual(rn.quota_reset(usage), '2026-12-22T08:04:19+00:00')
        usage['windows'][1]['used_percent'] = 100.0                                   # the week is used up too: nothing before Saturday
        self.assertEqual(rn.quota_reset(usage), '2026-12-26T07:04:19+00:00')
        self.assertEqual(rn.quota_reset({'windows': [{'kind': 'five_hour', 'resets_at': 'soon'}]}), '')


class Write(unittest.TestCase):
    def test_entry_joins_the_others_and_a_file_changed_meanwhile_is_read_again(self):
        real = rn._call
        self.addCleanup(lambda: setattr(rn, '_call', real))
        calls, put = [], {}
        on_branch = {'story': {'seen': 'a', 'after': 'b', 'why': ''}}

        def call(url, token, method='GET', body=None):
            calls.append(method)
            if method == 'GET':
                return {'sha': f'sha{len(calls)}', 'content': base64.encodebytes(json.dumps(on_branch).encode()).decode()}
            if calls.count('PUT') == 1:
                raise urllib.error.HTTPError(url, 409, 'the file changed', {}, None)   # another workflow published in between
            put.update(body)
            return {}
        rn._call = call
        rn.write('o/r', 'videos', 'nlm', '2026-12-22T08:04:19+00:00', 'the NotebookLM quota stop', '', at('03:35'))
        self.assertEqual(calls, ['GET', 'PUT', 'GET', 'PUT'])
        saved = json.loads(base64.b64decode(put['content']))
        self.assertEqual(saved['nlm'], {'seen': '2026-12-22T03:35:00+00:00', 'after': '2026-12-22T08:04:19+00:00', 'why': 'the NotebookLM quota stop'})
        self.assertEqual(saved['story'], on_branch['story'])
        self.assertEqual((put['sha'], put['branch']), ('sha3', 'videos'))
        self.assertTrue(rn.reopened(saved, 'nlm', at('08:05'), 150))


class Reopened(unittest.TestCase):
    def test_window_opens_from_the_reset_for_as_long_as_a_due_time_gives(self):
        self.assertFalse(rn.reopened(NOTE, 'nlm', at('07:50'), 150))                  # the allowance is not back yet
        self.assertTrue(rn.reopened(NOTE, 'nlm', at('08:05'), 150))
        self.assertTrue(rn.reopened(NOTE, 'nlm', at('10:30'), 150))
        self.assertFalse(rn.reopened(NOTE, 'nlm', at('10:40'), 150))                  # 150 minutes later it is over again
        self.assertFalse(rn.reopened(NOTE, 'story', at('08:05'), 150))                # another workflow's note opens nothing
        self.assertFalse(rn.reopened(NOTE, 'nlm', at('08:05', '2026-12-23'), 150))    # yesterday's note
        weekly = {'nlm': {'seen': '2026-12-22T03:35:44+00:00', 'after': '2026-12-26T07:04:19+00:00'}}
        self.assertFalse(rn.reopened(weekly, 'nlm', at('08:05'), 150))                # comes back on another day
        late = {'nlm': {'seen': '2026-12-22T12:00:00+00:00', 'after': '2026-12-22T15:10:00+00:00'}}
        self.assertTrue(rn.reopened(late, 'nlm', at('15:20'), 150))
        self.assertFalse(rn.reopened(late, 'nlm', at('15:40'), 150))                  # nothing after 9 pm IST
        self.assertFalse(rn.reopened({'nlm': 'broken'}, 'nlm', at('08:05'), 150))

    def guard(self, note, hhmm, retry=True):
        """The guard's last line at that UTC time, with one of two videos published and the due times long past."""
        keep = pt.api, rn.read, sys.argv, pt.datetime
        self.addCleanup(lambda: (setattr(pt, 'api', keep[0]), setattr(rn, 'read', keep[1]), setattr(sys, 'argv', keep[2]), setattr(pt, 'datetime', keep[3])))

        class Clock(datetime):
            @classmethod
            def now(cls, tz=None): return at(hhmm)
        pt.datetime = type('M', (), {'datetime': Clock, 'timezone': timezone})
        pt.api = lambda url, token, raw=False: [{'date': '2026-12-22', 'run': '1', 'title': 'T'}] if raw else {'workflow_runs': []}
        if isinstance(note, Exception):
            def read(*a): raise note
        else:
            read = lambda *a: note
        rn.read = read
        sys.argv = ['published_today.py', '--repo', 'o/r', '--index', 'nlm.json', '--max', '2', '--due', '01:30 03:30',
                    '--workflow', 'generate-notebooklm-short.yml'] + (['--retry', 'nlm'] if retry else [])
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            pt.main()
        return out.getvalue().strip().splitlines()[-1]

    def test_guard_makes_the_missing_video_after_the_quota_is_back(self):
        self.assertIn('window - skip', self.guard(NOTE, '07:00'))                     # 3.5 hours after the due time, quota not back
        self.assertEqual(self.guard(NOTE, '08:10'), '1/2 -> go')
        self.assertIn('window - skip', self.guard(NOTE, '08:10', retry=False))        # the other workflows do not read the note
        self.assertIn('window - skip', self.guard({}, '08:10'))
        self.assertIn('window - skip', self.guard(OSError('no network'), '08:10'))    # an unreadable note leaves the window closed


if __name__ == '__main__':
    unittest.main()
