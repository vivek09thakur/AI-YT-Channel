"""The failed upload legs of a run are run again by themselves (pipeline/resume_uploads.py), and the day's guard
(pipeline/published_today.py) keeps the slot of a run that is waiting for that."""
import contextlib, io, sys, unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'pipeline'))
import published_today as pt  # noqa: E402
import resume_uploads as ru  # noqa: E402

NOW = datetime(2026, 12, 22, 4, 0, tzinfo=timezone.utc)
MADE = {'name': 'Voice + scene code', 'conclusion': 'success', 'run_attempt': 1}
ASKED = {'name': 'Upload shorts / Try the failed uploads again later', 'conclusion': 'success', 'run_attempt': 1}


def run(attempt=1, conclusion='failure', started_min_ago=40, ended_min_ago=2, status='completed', at=NOW):
    stamp = lambda m: (at - timedelta(minutes=m)).strftime('%Y-%m-%dT%H:%M:%SZ')
    return {'id': 7, 'run_number': 7, 'status': status, 'conclusion': conclusion, 'run_attempt': attempt,
            'created_at': stamp(started_min_ago), 'updated_at': stamp(ended_min_ago), 'html_url': 'https://github.com/o/r/actions/runs/7'}


def leg(target, conclusion, attempt=1, refused=False, job_id=1):
    steps = [{'name': 'Upload to Instagram (Reel)', 'conclusion': 'failure'}] + ([{'name': ru.REFUSED_STEP, 'conclusion': 'success'}] if refused else [])
    return {'id': job_id, 'name': f'Upload shorts / Upload {target}', 'conclusion': conclusion, 'run_attempt': attempt, 'steps': steps}


class Plan(unittest.TestCase):
    def test_only_the_failed_upload_legs_are_run_again(self):
        jobs = [MADE, leg('youtube/user1', 'success'), leg('instagram/user2', 'failure'), ASKED]
        self.assertEqual(ru.plan(run(), jobs, NOW)[:2], ('rerun-failed', []))
        self.assertEqual(ru.plan(run(attempt=2), jobs, NOW)[0], 'rerun-failed')                       # the second and last re-run
        self.assertEqual(ru.plan(run(attempt=3), jobs, NOW)[0], 'none')                               # three attempts in all
        self.assertEqual(ru.plan(run(conclusion='success'), jobs, NOW)[0], 'none')
        self.assertEqual(ru.plan(run(conclusion='cancelled'), jobs, NOW)[0], 'none')                  # a run someone stopped stays stopped
        self.assertEqual(ru.plan(run(started_min_ago=7 * 60), jobs, NOW)[0], 'none')                  # not posted half a day late
        broken = jobs + [{'name': 'Publish to videos branch', 'conclusion': 'failure', 'run_attempt': 1}]
        self.assertEqual(ru.plan(run(), broken, NOW)[0], 'none')                                      # re-running that would upload to YouTube twice

    def test_a_video_instagram_refused_is_not_sent_again(self):
        refused = leg('instagram/user2', 'failure', refused=True, job_id=22)
        self.assertEqual(ru.plan(run(), [MADE, leg('youtube/user1', 'success'), refused], NOW)[0], 'none')
        action, legs, _ = ru.plan(run(), [MADE, leg('youtube/user1', 'failure', job_id=21), refused], NOW)
        self.assertEqual((action, [j['id'] for j in legs]), ('rerun-job', [21]))                      # the leg with bad luck, on its own
        # two legs with bad luck next to the refused one: each gets a turn, the one tried longest ago first
        first = dict(leg('youtube/user1', 'failure', attempt=2, job_id=31), completed_at='2026-12-22T03:40:00Z')
        second = dict(leg('youtube/user4', 'failure', job_id=32), completed_at='2026-12-22T03:20:00Z')
        self.assertEqual([j['id'] for j in ru.plan(run(attempt=2), [MADE, first, second, refused], NOW)[1]], [32])

    def test_each_job_counts_as_it_last_ran(self):
        jobs = ru.latest([MADE, leg('instagram/user2', 'failure', attempt=1), leg('youtube/user1', 'success'), leg('instagram/user2', 'success', attempt=2)])
        self.assertEqual(sorted((j['name'].split()[-1], j['conclusion']) for j in jobs if 'Upload' in j['name']),
                         [('instagram/user2', 'success'), ('youtube/user1', 'success')])
        self.assertIn(MADE, jobs)                                                                     # the job that made the video is still there


class Request(unittest.TestCase):
    others = []            # per look at the workflow's runs: how many other runs are in progress (none once used up)

    def ask(self, run_now, jobs, attempt='1'):
        """main() against a fake GitHub: the calls it made and what it printed. Sleeping takes no time."""
        run_now = dict(run_now, workflow_id=5)
        keep = ru.api, ru.time.sleep, sys.argv
        self.addCleanup(lambda: (setattr(ru, 'api', keep[0]), setattr(ru.time, 'sleep', keep[1]), setattr(sys, 'argv', keep[2])))
        calls, slept = [], []

        def api(path, token, method='GET'):
            calls.append((method, path.split('/actions/')[1].split('?')[0]))
            if '/workflows/' in path:
                return {'workflow_runs': [run_now] + [{'id': 8, 'status': 'in_progress'}] * (self.others.pop(0) if self.others else 0)}
            return {'jobs': jobs} if '/jobs' in path and method == 'GET' else run_now if method == 'GET' else {}
        ru.api = api; ru.time.sleep = slept.append
        sys.argv = ['resume_uploads.py', '--repo', 'o/r', '--run-id', '7', '--attempt', attempt]
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = ru.main()
        return code, [c for c in calls if c[0] == 'POST'], slept, out.getvalue()

    def test_failed_legs_are_rerun_after_the_wait(self):
        jobs = [MADE, leg('youtube/user1', 'success'), leg('instagram/user2', 'failure')]
        today = datetime.now(timezone.utc)                                        # main() reads the clock: the run is 40 minutes old
        code, posts, slept, _ = self.ask(run(at=today), jobs)
        self.assertEqual((code, posts, slept), (0, [('POST', 'runs/7/rerun-failed-jobs')], [ru.DELAY_MIN[1] * 60]))
        code, posts, slept, _ = self.ask(run(attempt=2, at=today), jobs, attempt='2')
        self.assertEqual((posts, slept), ([('POST', 'runs/7/rerun-failed-jobs')], [ru.DELAY_MIN[2] * 60]))

    def test_rerun_waits_for_the_workflows_other_run_to_end(self):
        """Behind a run in progress the re-run would be pending, and the next cron tick would cancel it."""
        self.others = [1, 1, 0]
        self.addCleanup(lambda: setattr(self, 'others', []))
        code, posts, slept, _ = self.ask(run(at=datetime.now(timezone.utc)), [MADE, leg('youtube/user1', 'success'), leg('instagram/user2', 'failure')])
        self.assertEqual((code, posts, slept), (0, [('POST', 'runs/7/rerun-failed-jobs')], [ru.DELAY_MIN[1] * 60, 30, 30]))

    def test_a_run_already_rerun_is_left_alone(self):
        code, posts, slept, said = self.ask(run(attempt=2), [MADE, leg('instagram/user2', 'failure')], attempt='1')
        self.assertEqual((code, posts, slept), (0, [], []))
        self.assertIn('already re-run', said)


class Slot(unittest.TestCase):
    """A run whose uploads all failed frees its slot, but not while a re-run of them is still to come."""

    def verdict(self, the_run, jobs):
        real = pt.api
        self.addCleanup(lambda: setattr(pt, 'api', real))
        pt.api = lambda url, token, raw=False: {'jobs': jobs} if '/jobs' in url else {'workflow_runs': [the_run]}
        return pt.runs_today('o/r', 'generate-story-video.yml', pt.MADE_JOBS, '', NOW.strftime('%Y-%m-%d'), 99, NOW)

    def test_slot_is_kept_while_the_uploads_are_about_to_be_run_again(self):
        failed = [MADE, leg('youtube/user1', 'failure'), leg('instagram/user2', 'failure')]
        self.assertEqual(self.verdict(run(), failed + [ASKED]), ([], ['#7'], []))                              # asked 2 minutes ago
        self.assertEqual(self.verdict(run(ended_min_ago=ru.DELAY_MIN[1] + 15), failed + [ASKED]), ([], [], ['#7']))   # the re-run never came
        self.assertEqual(self.verdict(run(attempt=3), failed + [ASKED]), ([], [], ['#7']))                     # no attempt left
        self.assertEqual(self.verdict(run(), failed), ([], [], ['#7']))                                        # nobody asked
        rerun = ru.latest(failed + [ASKED, leg('instagram/user2', 'success', attempt=2)])
        self.assertEqual(self.verdict(run(attempt=2, conclusion='failure'), rerun), (['#7'], [], []))          # the re-run put it on a channel
        # the re-run began between the guard's two reads: the run still reads "completed", its legs are already going again
        going = ru.latest(failed + [ASKED] + [dict(leg(t, None, attempt=2), status='queued') for t in ('youtube/user1', 'instagram/user2')])
        self.assertEqual(self.verdict(run(ended_min_ago=ru.DELAY_MIN[1] + 1), going), ([], ['#7'], []))


if __name__ == '__main__':
    unittest.main()
