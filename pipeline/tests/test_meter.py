"""pipeline/yt_analytics.py monetization meter: progress toward the Partner Program tiers, pace and days-to-gate maths,
and the public-counts fallback shape; the share of plays that went past the first frame ("Viewed vs swiped away").

    .venv\\Scripts\\python -m unittest pipeline.tests.test_meter -v     (from the repository root)
"""
import sys, unittest
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'pipeline'))
import yt_analytics as ya  # noqa: E402

STORY = {'subscribers': 35, 'uploads_90d': 60, 'shorts_views_90d': 50_000, 'watch_hours_365d': 12.0, 'window_days': 28,
         'shorts_views_28d': 50_400, 'watch_hours_28d': 2.8, 'subs_28d': 28, 'approx': False}


class Meter(unittest.TestCase):
    def test_overall_is_subs_and_uploads_and_the_better_of_views_or_hours(self):
        m = ya.meter(STORY)
        fan = m['tiers'][0]
        self.assertEqual(fan['id'], 'fan')
        self.assertAlmostEqual(fan['progress']['subs'], 35 / 500, places=4)
        self.assertEqual(fan['progress']['uploads'], 1.0)
        self.assertAlmostEqual(fan['progress']['shorts_views'], 50_000 / 3_000_000, places=4)
        self.assertAlmostEqual(fan['overall'], 50_000 / 3_000_000, places=4)   # the views gate is the furthest away
        self.assertFalse(fan['met'])
        self.assertEqual(m['next'], 'fan')
        self.assertIn('35 of 500 subscribers', m['headline'])

    def test_pace_and_days_to_each_gate(self):
        m = ya.meter(STORY)
        self.assertEqual(m['pace']['subs'], 1.0)
        self.assertEqual(m['pace']['shorts_views'], 1800.0)
        fan = m['tiers'][0]
        self.assertEqual(fan['eta_days']['subs'], 465)                 # (500 - 35) / 1 per day
        self.assertIsNone(fan['eta_days']['shorts_views'])             # 1,800 a day never fills a 3M / 90-day window
        self.assertEqual(fan['needed_per_day']['shorts_views'], 33_333)
        fast = dict(STORY, shorts_views_28d=40_000 * 28)
        self.assertEqual(ya.meter(fast)['tiers'][0]['eta_days']['shorts_views'], 74)   # (3M - 50k) / 40k a day

    def test_three_tiers_including_the_2027_rule(self):
        tiers = ya.meter(STORY)['tiers']
        self.assertEqual([t['id'] for t in tiers], ['fan', 'ads', 'ads_2027'])
        self.assertEqual((tiers[2]['shorts_views'], tiers[2]['watch_hours'], tiers[2]['from']), (20_000_000, 8_000, '2027-02-01'))

    def test_met_tier_and_zero_pace(self):
        big = dict(STORY, subscribers=1_200, shorts_views_90d=12_000_000, subs_28d=0, shorts_views_28d=0)
        m = ya.meter(big)
        self.assertTrue(m['tiers'][0]['met'] and m['tiers'][1]['met'])
        self.assertFalse(m['tiers'][2]['met'])
        self.assertEqual(m['next'], 'ads_2027')
        self.assertEqual(m['tiers'][0]['eta_days']['subs'], 0)
        self.assertIsNone(m['tiers'][2]['eta_days']['shorts_views'])   # no growth, no date

    def test_public_fallback_shape(self):
        today = date(2026, 12, 18)
        videos = [{'published': '2026-12-01', 'public_views': 100}, {'published': '2026-11-01', 'public_views': 50},
                  {'published': '2026-09-01', 'public_views': 10}]
        y = ya.ypp_public(videos, 7, '2026-09-01', 'HTTP 403 accessNotConfigured', today=today)
        self.assertTrue(y['approx'])
        self.assertEqual((y['uploads_90d'], y['shorts_views_90d'], y['shorts_views_28d']), (2, 150, 100))
        self.assertIsNone(y['watch_hours_365d'])
        self.assertEqual(y['window_days'], 28)
        m = ya.meter(y)
        self.assertIsNone(m['pace']['subs'])
        self.assertEqual(m['tiers'][0]['progress']['watch_hours'], 0.0)
        self.assertIsNone(m['tiers'][0]['eta_days']['subs'])

    def test_window_is_cut_at_the_first_upload(self):
        start, length = ya._window('2026-12-10', date(2026, 12, 18), 28)
        self.assertEqual((start, length), ('2026-12-10', 8))

    def test_split_trusts_content_types_that_label_shorts(self):
        types = {'SHORTS': {'views': 12_000, 'minutes': 2_400.0}, 'VIDEO_ON_DEMAND': {'views': 300, 'minutes': 600.0}}
        places = {'SHORTS_FEED': {'views': 11_500, 'minutes': 2_300.0}, 'WATCH': {'views': 800, 'minutes': 700.0}}
        self.assertEqual(ya.ypp_split(types, places), (11_500, 10.0, 'content_type'))   # feed views, long-form minutes only

    def test_split_falls_back_to_playback_location_when_no_row_is_labelled_shorts(self):
        types = {'VIDEO_ON_DEMAND': {'views': 13_224, 'minutes': 2_877.0}}        # what the API returned live on 18 Dec 2026
        places = {'SHORTS_FEED': {'views': 12_408, 'minutes': 2_638.0}, 'WATCH': {'views': 816, 'minutes': 239.0}}
        views, hours, method = ya.ypp_split(types, places)
        self.assertEqual((views, method), (12_408, 'playback_location'))
        self.assertAlmostEqual(hours, 239 / 60, places=3)                     # not 48 h of Shorts time

    def test_split_without_feed_views_is_a_long_form_channel(self):
        types = {'VIDEO_ON_DEMAND': {'views': 500, 'minutes': 3_000.0}}
        self.assertEqual(ya.ypp_split(types, {'WATCH': {'views': 500, 'minutes': 3_000.0}}), (0, 50.0, 'content_type'))
        self.assertEqual(ya.ypp_split({}, {}), (0, 0.0, 'content_type'))

    def test_markdown_notes_the_playback_location_fallback(self):
        y = dict(STORY, method='playback_location')
        text = '\n'.join(ya.meter_markdown({'ypp': y, 'meter': ya.meter(y)}))
        self.assertIn('watch time outside the Shorts feed', text)
        self.assertNotIn('outside the Shorts feed', '\n'.join(ya.meter_markdown({'ypp': STORY, 'meter': ya.meter(STORY)})))

    def test_markdown_has_the_meter_table(self):
        info = {'ypp': STORY, 'meter': ya.meter(STORY)}
        text = '\n'.join(ya.meter_markdown(info))
        self.assertIn('### Monetization meter', text)
        self.assertIn('| Subscribers | 35 | 500 (7 %) | 1,000 (4 %) | 1,000 (4 %) |', text)
        self.assertIn('| Shorts views, 90 days | 50,000 | 3.0M (2 %) | 10M (0 %) | 20M (0 %) |', text)
        self.assertIn('33k Shorts views/day', text)


class ChoseToView(unittest.TestCase):
    """engagedViews / views per video, and a report that does not offer engagedViews still returns the other numbers."""

    def setUp(self):
        self.real = ya.query
        self.addCleanup(lambda: setattr(ya, 'query', self.real))

    def test_share_of_plays_past_the_first_frame(self):
        ya.query = lambda token, start, end, **p: [{'video': 'a', 'views': 1000, 'engagedViews': 620}, {'video': 'b', 'views': 0, 'engagedViews': 0}]
        stats = ya.video_stats('t', '2026-12-01', '2026-12-20', ['a', 'b'])
        self.assertEqual(ya.chose_to_view(stats['a']['views'], stats['a']['engagedViews']), 62.0)
        self.assertIsNone(ya.chose_to_view(stats['b']['views'], stats['b']['engagedViews']))

    def test_report_without_the_metric_keeps_the_rest(self):
        asked = []
        def query(token, start, end, **p):
            asked.append(p['metrics'])
            if 'engagedViews' in p['metrics']:
                raise ya.ApiError('HTTP 400 INVALID_ARGUMENT: Unknown identifier (engagedViews) given in field parameters.metrics.')
            return [{'video': 'a', 'views': 1000}]
        ya.query = query
        stats = ya.video_stats('t', '2026-12-01', '2026-12-20', ['a'])
        self.assertEqual(stats['a']['views'], 1000)
        self.assertEqual(asked, [ya.VIDEO_METRICS + ',engagedViews', ya.VIDEO_METRICS])
        self.assertIsNone(ya.chose_to_view(1000, stats['a'].get('engagedViews')))


if __name__ == '__main__':
    unittest.main()
