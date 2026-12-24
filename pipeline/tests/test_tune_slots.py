"""pipeline/tune_slots.py: the watch -> trial -> keep / fall back loop, and the workflow files it reads.

    .venv\\Scripts\\python -m unittest pipeline.tests.test_tune_slots -v     (from the repository root)
"""
import json, sys, tempfile, unittest
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'pipeline'))
import tune_slots as ts  # noqa: E402

TODAY = date(2025, 12, 20)
NOW = datetime(2025, 12, 20, 22, 53, tzinfo=timezone.utc)   # 4:23 am IST on 21 Dec: the tuner's daily run
STORY = {'id': 'story', 'file': 'generate-story-video.yml', 'index': 'videos.json', 'group': 'story',
         'configured': ['02:00', '10:00'], 'target': 2, 'ticks': ts.cron_ticks('17,47 1-15 * * *')}


def row(day, hour_ist, views, wf=None, minute=5):
    """A video published on `day` (date) at hour_ist:minute IST, old enough to count."""
    return {'at': None, 'ist_min': hour_ist * 60 + minute, 'ist_date': day, 'hour': hour_ist, 'age_h': 48,
            'views': views, 'wf': wf, 'title': f'{wf or "manual"} {day} {hour_ist}', 'channel': 'test'}


def own_slot_rows(day0, views_by_day, hour_ist, wf='story'):
    return [row(day0 - timedelta(days=i), hour_ist, v, wf, minute=35) for i, v in enumerate(views_by_day)]


class CronAndWorkflowFiles(unittest.TestCase):
    def test_cron_ticks(self):
        ticks = ts.cron_ticks('7,37 1-15 * * *')
        self.assertEqual(len(ticks), 30)
        self.assertIn(1 * 60 + 7, ticks)
        self.assertIn(15 * 60 + 37, ticks)
        self.assertNotIn(16 * 60 + 7, ticks)
        self.assertEqual(ts.cron_ticks('*/15 7-8 * * *'), {7 * 60, 7 * 60 + 15, 7 * 60 + 30, 7 * 60 + 45, 8 * 60, 8 * 60 + 15, 8 * 60 + 30, 8 * 60 + 45})

    def test_real_workflows(self):
        specs = {s['id']: s for s in ts.load_specs(ROOT / '.github' / 'workflows')}
        self.assertEqual(set(specs), {'story', 'mythology', 'fact', 'nlm', 'stickman'}, 'every generator has a live schedule since 24 Dec 2026')
        self.assertEqual((specs['stickman']['configured'], specs['stickman']['group'], specs['stickman']['index']), (['02:30', '04:30'], 'stickman', 'stickman.json'))
        self.assertEqual(specs['story']['configured'], ['02:00', '04:00'])
        self.assertEqual((specs['story']['group'], specs['story']['target'], specs['story']['index']), ('story', 2, 'videos.json'))
        self.assertEqual((specs['mythology']['configured'], specs['mythology']['group']), (['03:00'], 'mythology'))
        self.assertEqual((specs['nlm']['configured'], specs['nlm']['group']), (['01:30', '03:30'], 'nlm'))
        self.assertEqual((specs['fact']['configured'], specs['fact']['group'], specs['fact']['index']), (['01:00'], 'fact', 'explainer.json'))
        # every post in the morning, the workflows half an hour apart and a workflow's own two slots two hours apart
        due = sorted(ts.to_min(t) for s in specs.values() for t in s['configured'])
        self.assertTrue(all(ts.utc_to_ist(d) < 12 * 60 for d in due), 'a due time after noon IST')
        self.assertTrue(all(b - a >= ts.SPACING_MIN for a, b in zip(due, due[1:])), 'two workflows due within 30 minutes of each other')
        for s in specs.values():
            own = sorted(ts.to_min(t) for t in s['configured'])
            self.assertTrue(all(b - a >= ts.OWN_SPACING_MIN for a, b in zip(own, own[1:])), s['id'])
        for s in specs.values():
            for due in s['configured']:
                self.assertTrue(ts.covered(s, ts.to_min(due)), f'{s["id"]} {due} has no retry ticks after it')
            # every hour from 6 am to 8 pm IST can be chosen; 9 pm has no second-hour retry ticks
            self.assertTrue(all(ts.covered(s, ts.ist_to_utc(h * 60)) for h in range(6, 21)), s['id'])
            self.assertFalse(ts.covered(s, ts.ist_to_utc(21 * 60)), s['id'])


class Loop(unittest.TestCase):
    """Story workflow: own slots 7:30 am and 3:30 pm IST. Manual uploads at 1 pm did far better than the 3:30 pm slot."""

    def watch_rows(self):
        return (own_slot_rows(TODAY - timedelta(days=1), [50, 60, 40], 7)        # 7:30 am slot
                + own_slot_rows(TODAY - timedelta(days=1), [30, 20], 15)         # 3:30 pm slot: median 25
                + [row(TODAY - timedelta(days=1), 13, 300), row(TODAY - timedelta(days=2), 13, 400)])   # 1 pm, 2 days

    def test_watch_starts_a_trial_on_the_nearest_slot(self):
        st = ts.step(STORY, None, self.watch_rows(), TODAY, others=[])
        self.assertEqual(st['phase'], 'trial')
        self.assertEqual(st['active'], ['02:00', '07:30'])   # 3:30 pm -> 1 pm IST; 7:30 am untouched
        self.assertEqual(st['trial']['from'], '10:00')
        self.assertEqual(st['trial']['reference'], 25)
        self.assertEqual(st['trial']['hour_ist'], 13)
        self.assertIn('trial:', st['summary'])

    def test_own_hour_best_means_stay(self):
        rows = own_slot_rows(TODAY - timedelta(days=1), [500, 600], 7) + [row(TODAY - timedelta(days=1), 13, 300), row(TODAY - timedelta(days=2), 13, 400)]
        st = ts.step(STORY, None, rows, TODAY, others=[])
        self.assertEqual((st['phase'], st['active']), ('watch', ['02:00', '10:00']))
        self.assertIn('is its own', st['summary'])

    def test_small_gain_or_few_videos_means_stay(self):
        rows = own_slot_rows(TODAY - timedelta(days=1), [30, 20], 15) + [row(TODAY - timedelta(days=1), 13, 28), row(TODAY - timedelta(days=2), 13, 29)]
        st = ts.step(STORY, None, rows, TODAY, others=[])
        self.assertEqual(st['phase'], 'watch')
        self.assertIn('does not beat', st['summary'])
        rows = own_slot_rows(TODAY - timedelta(days=1), [30, 20], 15) + [row(TODAY - timedelta(days=1), 13, 300)]   # one video only
        st = ts.step(STORY, None, rows, TODAY, others=[])
        self.assertEqual(st['phase'], 'watch')
        self.assertIn('is its own', st['summary'])   # 1 pm has one video: not a candidate; 3 pm is the best usable hour

    def test_spacing_and_cooldown_block_a_candidate(self):
        st = ts.step(STORY, None, self.watch_rows(), TODAY, others=[ts.to_min('07:40')])   # another workflow 10 min away
        self.assertEqual(st['phase'], 'watch')
        self.assertIn('too close', st['summary'])
        prev = ts.fresh_state(STORY, TODAY - timedelta(days=1), 'x')
        prev['cooldown'] = {'13': (TODAY + timedelta(days=5)).isoformat()}
        st = ts.step(STORY, prev, self.watch_rows(), TODAY, others=[])
        self.assertEqual(st['phase'], 'watch')
        self.assertIn('cooling down', st['summary'])
        no_ticks = dict(STORY, ticks=ts.cron_ticks('17,47 2-4 * * *'))   # crons end 10:17 am IST: 1 pm has no retries
        st = ts.step(no_ticks, None, self.watch_rows(), TODAY, others=[])
        self.assertIn('no cron slot', st['summary'])

    def trial_state(self):
        return ts.step(STORY, None, self.watch_rows(), TODAY, others=[])

    def test_trial_waits_then_keeps(self):
        st = self.trial_state()
        d2 = TODAY + timedelta(days=1)
        st = ts.step(STORY, st, [row(d2, 13, 250, 'story', 20)], d2, others=[])
        self.assertEqual(st['phase'], 'trial')
        self.assertIn('day 2 of 3', st['summary'])
        d4 = TODAY + timedelta(days=3)
        rows = [row(TODAY + timedelta(days=1), 13, 250, 'story', 20), row(TODAY + timedelta(days=2), 13, 90, 'story', 20)]
        st = ts.step(STORY, st, rows, d4, others=[])
        self.assertEqual((st['phase'], st['active'], st['trial']), ('watch', ['02:00', '07:30'], None))
        self.assertIn('kept', st['summary'])
        self.assertEqual(st['since'], d4.isoformat())

    def test_trial_falls_back_with_cooldown(self):
        st = self.trial_state()
        d4 = TODAY + timedelta(days=3)
        rows = [row(TODAY + timedelta(days=1), 13, 10, 'story', 20), row(TODAY + timedelta(days=2), 13, 12, 'story', 20)]
        st = ts.step(STORY, st, rows, d4, others=[])
        self.assertEqual((st['phase'], st['active'], st['trial']), ('watch', ['02:00', '10:00'], None))
        self.assertEqual(st['cooldown'], {'13': (d4 + timedelta(days=14)).isoformat()})
        self.assertIn('back to 7:30 am and 3:30 pm', st['summary'])

    def test_trial_with_too_few_videos_gives_up_after_six_days(self):
        st = self.trial_state()
        st = ts.step(STORY, st, [], TODAY + timedelta(days=4), others=[])
        self.assertEqual(st['phase'], 'trial')
        self.assertIn('waiting up to 6', st['summary'])
        st = ts.step(STORY, st, [], TODAY + timedelta(days=6), others=[])
        self.assertEqual((st['phase'], st['active']), ('watch', ['02:00', '10:00']))
        self.assertIn('only 0 video(s) landed', st['summary'])

    def test_configured_change_and_reset(self):
        st = self.trial_state()
        moved = dict(STORY, configured=['02:30', '10:00'])
        st2 = ts.step(moved, st, [], TODAY + timedelta(days=1), others=[])
        self.assertEqual((st2['phase'], st2['active']), ('watch', ['02:30', '10:00']))
        self.assertIn('configured slot changed', st2['history'][0]['event'])
        out = ts.run([STORY], {'story': self.watch_rows()}, {'workflows': {'story': st}}, TODAY + timedelta(days=1), reset=True)
        self.assertEqual((out['story']['phase'], out['story']['active']), ('watch', ['02:00', '10:00']))

    def test_run_keeps_workflows_apart(self):
        myth = {'id': 'mythology', 'file': 'generate-mythology-video.yml', 'index': 'mythology.json', 'group': 'story',
                'configured': ['07:00'], 'target': 1, 'ticks': ts.cron_ticks('22,52 1-15 * * *')}
        # mythology already sits at 12:30 pm IST; the story workflow's 1 pm candidate is 30 min away: allowed, 10 min would not be
        out = ts.run([myth, STORY], {'story': self.watch_rows()}, {}, TODAY)
        self.assertEqual(out['story']['active'], ['02:00', '07:30'])
        close = dict(myth, configured=['07:20'])
        out = ts.run([close, STORY], {'story': self.watch_rows()}, {}, TODAY)
        self.assertEqual(out['story']['active'], ['02:00', '10:00'])
        self.assertIn('too close', out['story']['summary'])


class EndToEnd(unittest.TestCase):
    """main() over analytics files and an index checkout, two days in a row."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        (self.tmp / 'analytics').mkdir()
        (self.tmp / 'site').mkdir()
        (self.tmp / 'wf').mkdir()
        (self.tmp / 'wf' / 'generate-story-video.yml').write_text(
            "env:\n  DAILY_TARGET: '2'\n  DUE_UTC: '02:00 10:00'\n"
            "on:\n  schedule:\n    - cron: '17,47 1-15 * * *'\n"
            "run: python pipeline/published_today.py --repo x --index videos.json --max 2 --due \"$DUE_UTC\" --slots story\n"
            "    uses: ./.github/workflows/upload-video.yml\n    with:\n      group: story\n", encoding='utf-8')
        index, videos = [], []

        def publish(d, h, m, views, wf):
            at = datetime(d.year, d.month, d.day, h, m, tzinfo=ts.IST).astimezone(timezone.utc)
            title = f'{wf} tale of {d} {h}'
            videos.append({'id': f'v{len(videos)}', 'title': title + ' #Shorts', 'published': at.strftime('%Y-%m-%d'),
                           'published_at': at.strftime('%Y-%m-%dT%H:%M:%SZ'), 'public_views': views, 'views': views})
            if wf == 'story':
                index.append({'title': title, 'date': d.isoformat()})
        for i in range(1, 4):
            d = TODAY - timedelta(days=i)
            publish(d, 7, 40, 50 + i, 'story')
            publish(d, 15, 45, 20 + i, 'story')
            publish(d, 13, 5, 400 + i, 'manual')
        (self.tmp / 'site' / 'videos.json').write_text(json.dumps(index), encoding='utf-8')
        (self.tmp / 'analytics' / 'user1.json').write_text(json.dumps({'channel': 'Tales', 'groups': ['story'], 'videos': videos}), encoding='utf-8')

    def run_main(self, now, out, previous=None, extra=()):
        argv = ['tune_slots', '--analytics', str(self.tmp / 'analytics'), '--workflows', str(self.tmp / 'wf'), '--indexes', str(self.tmp / 'site'),
                '--out', str(out), '--now', now.isoformat(), *extra]
        if previous:
            argv += ['--previous', str(previous)]
        old = sys.argv
        sys.argv = argv
        try:
            ts.main()
        finally:
            sys.argv = old
        return json.loads(Path(out).read_text(encoding='utf-8'))

    def test_two_days(self):
        out1 = self.tmp / 'slots1.json'
        doc = self.run_main(NOW, out1)
        self.assertEqual(doc['date'], '2025-12-21')   # 22:53 UTC on the 20th is already the 21st in IST
        st = doc['workflows']['story']
        self.assertEqual((st['configured'], st['active'], st['phase']), (['02:00', '10:00'], ['02:00', '07:30'], 'trial'))
        doc2 = self.run_main(NOW + timedelta(days=1), self.tmp / 'slots2.json', previous=out1)
        st2 = doc2['workflows']['story']
        self.assertEqual((st2['active'], st2['phase']), (['02:00', '07:30'], 'trial'))
        self.assertIn('day 2 of 3', st2['summary'])
        self.assertEqual([h['event'][:6] for h in st2['history']][:2], ['first ', 'trial:'])
        doc3 = self.run_main(NOW + timedelta(days=2), self.tmp / 'slots3.json', previous=self.tmp / 'slots2.json', extra=['--reset'])
        self.assertEqual((doc3['workflows']['story']['active'], doc3['workflows']['story']['phase']), (['02:00', '10:00'], 'watch'))


if __name__ == '__main__':
    unittest.main()
