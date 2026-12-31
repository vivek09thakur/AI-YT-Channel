"""The Instagram accounts in short for the dashboard (ig_analytics.py --digest -> notes/instagram.json)."""
import sys, unittest
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import ig_analytics  # noqa: E402


def post(day, hour, public_likes=0, likes=0, views=0, public_comments=0):
    return {'id': f'{day}-{hour}', 'title': f'Reel of {day}', 'permalink': f'https://www.instagram.com/reel/{day}{hour}/', 'kind': 'REELS',
            'published': day, 'published_at': f'{day}T{hour:02d}:10+05:30', 'hour_ist': hour, 'public_likes': public_likes,
            'public_comments': public_comments, 'views': views, 'reach': 0, 'likes': likes, 'comments': 0, 'saves': 0, 'shares': 0,
            'interactions': 0, 'avg_watch': 0.0}


def account(videos, **more):
    return {'account': 'user3', 'label': 'daily fact challenge', 'username': 'daily.facts.challenge', 'groups': ['stickman'], 'followers': 40,
            'media_count': 17, 'start': '2026-12-02', 'end': '2026-12-29', 'videos': videos, **more}


class Summary(unittest.TestCase):
    TODAY = date(2026, 12, 30)

    def test_public_counts_stand_in_when_the_token_reads_no_insights(self):
        info = account([post('2026-12-20', 8, public_likes=5, public_comments=2), post('2026-12-21', 8, public_likes=2)],
                       insights_error='HTTP 400 code 10: (#10) Application does not have permission for this action')
        s = ig_analytics.summary(info, today=self.TODAY)
        self.assertFalse(s['insights'])
        self.assertEqual((s['totals']['likes'], s['totals']['comments'], s['totals']['views']), (7, 2, 0))
        self.assertEqual(s['median'], {'likes': 3.5, 'views': 0})
        self.assertEqual([p['published'] for p in s['posts']], ['2026-12-21', '2026-12-20'])   # newest first

    def test_insight_counts_win_and_views_have_their_median(self):
        s = ig_analytics.summary(account([post('2026-12-20', 8, public_likes=1, likes=9, views=300), post('2026-12-21', 8, likes=4, views=100),
                                          post('2026-12-22', 8, likes=2)]), today=self.TODAY)
        self.assertTrue(s['insights'])
        self.assertEqual(s['posts'][-1]['likes'], 9)
        self.assertEqual(s['median'], {'likes': 4, 'views': 200})   # a post without a view count is not a post with none

    def test_hours_leave_out_posts_younger_than_two_days(self):
        s = ig_analytics.summary(account([post('2026-12-27', 8, public_likes=4), post('2026-12-28', 10, public_likes=6), post('2026-12-29', 8, public_likes=50),
                                          post('2026-12-30', 8, public_likes=90)]), today=self.TODAY)
        self.assertEqual(s['hours'], [{'hour': 8, 'n': 1, 'median_likes': 4, 'median_views': 0}, {'hour': 10, 'n': 1, 'median_likes': 6, 'median_views': 0}])
        self.assertEqual(len(s['posts']), 4)   # the young posts are still listed

    def test_a_published_message_carries_no_account_id(self):
        self.assertEqual(ig_analytics.scrub('HTTP 400 code 2500: Unknown path components: /17841480811877209/media'),
                         'HTTP 400 code 2500: Unknown path components: /<id>/media')


class Pages(unittest.TestCase):
    """An account with more posts than one page holds: the second page is asked for at the address of the first."""

    def media(self, version):
        asked = []
        first = {'data': [{'id': '1', 'timestamp': '2026-12-20T02:40:00+0000'}],
                 'paging': {'next': f'https://graph.facebook.com{version}/123456789012/media?access_token=T&fields=id&limit=50&after=XYZ'}}
        second = {'data': [{'id': '2', 'timestamp': '2026-12-19T02:40:00+0000'}]}

        def get(host, path, params):
            asked.append((path, params.get('after')))
            return {'username': 'a.page'} if path == '123456789012' else second if params.get('after') else first

        real, ig_analytics.get = ig_analytics.get, get
        try:
            info = ig_analytics.account_media('graph.facebook.com', {'user_id': '123456789012', 'access_token': 'T'}, 60)
        finally:
            ig_analytics.get = real
        return asked, [v['id'] for v in info['videos']]

    def test_the_second_page_is_read_whatever_version_its_link_names(self):
        for version in ('/v21.0', '/v24.0', ''):
            asked, ids = self.media(version)
            self.assertEqual(asked[1:], [('123456789012/media', None), ('123456789012/media', 'XYZ')], version)
            self.assertEqual(ids, ['1', '2'], version)


if __name__ == '__main__':
    unittest.main()
