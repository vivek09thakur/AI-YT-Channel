"""A Short the feed never showed gets one more upload, and only that one (pipeline/reupload.py)."""
import datetime, sys, unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'pipeline'))
import reupload as ru  # noqa: E402

NOW = datetime.datetime(2026, 12, 23, 7, 0, tzinfo=datetime.timezone.utc)   # 12:30 pm IST
PIPE = {'video': 'shorts.mp4', 'index': 'videos.json', 'group': 'story'}


def ago(hours):
    return NOW - datetime.timedelta(hours=hours)


def video(vid, title, hours, views, seconds=40):
    return {'id': vid, 'title': title, 'published_at': ago(hours).strftime('%Y-%m-%dT%H:%M:%SZ'), 'public_views': views, 'seconds': seconds}


def listed(slug, title, hours):
    return ({'dir': f'videos/{slug}', 'title': title, 'date': ago(hours).strftime('%Y-%m-%d')}, PIPE)


def logged(slug, old='o1', new=None, **more):
    return {'account': 'user1', 'day': '2026-12-22', 'dir': f'videos/{slug}', 'title': slug, 'deleted': True, 'old': {'id': old, 'views': 3}, 'new': new, **more}


CHANNEL = [
    video('bhishma', 'Why Bhishma Refused to Die on the Battlefield | Indian Folk Tales #Shorts', 31, 1),
    video('bhrigu', 'Why Sage Bhrigu Kicked Lord Vishnu | Indian Folk Tales #Shorts', 7, 12),          # not a day old yet
    video('arjuna', 'Why Krishna Showed Arjuna His Terrifying Form | Indian Folk Tales #Shorts', 49, 452),   # the feed took it
    video('byhand', 'Jai shree Ram  #jaishreeram #ram #folktale', 30, 13),                           # uploaded by hand: in no index
    video('dwarf', 'Why Vishnu Became a Dwarf to Trick an Emperor | Indian Folk Tales #Shorts', 81, 62),   # older than three days
    video('eyes', 'Why Krishna Kept His Eyes Closed During the Great War | Indian Folk Tales #Shorts', 33, 20),
]
INDEX = [listed('bhishma-35', 'Why Bhishma Refused to Die on the Battlefield', 31), listed('bhrigu-47', 'Why Sage Bhrigu Kicked Lord Vishnu', 7),
         listed('arjuna-31', 'Why Krishna Showed Arjuna His Terrifying Form', 49), listed('dwarf-28', 'Why Vishnu Became a Dwarf to Trick an Emperor', 81),
         listed('eyes-34', 'Why Krishna Kept His Eyes Closed During the Great War', 33)]


def picked(videos, items=()):
    return [c['video']['id'] for c in ru.candidates(videos, INDEX, list(items), NOW)]


class Which(unittest.TestCase):
    def test_a_pipeline_short_that_had_a_day_and_stayed_low_the_oldest_first(self):
        self.assertEqual(picked(CHANNEL), ['eyes', 'bhishma'])
        found = ru.candidates(CHANNEL, INDEX, [], NOW)[1]
        self.assertEqual((found['entry']['dir'], ru.series_of(found['video']['title'])), ('videos/bhishma-35', 'Indian Folk Tales'))

    def test_a_video_is_uploaded_again_once_and_its_second_copy_never(self):
        second = video('bhishma2', 'Why Bhishma Refused to Die on the Battlefield | Indian Folk Tales #Shorts', 26, 4)
        channel = [v for v in CHANNEL if v['id'] != 'bhishma'] + [second]
        self.assertEqual(picked(channel, [logged('bhishma-35', old='bhishma', new={'id': 'bhishma2'})]), ['eyes'])
        self.assertEqual(picked(CHANNEL, [logged('eyes-34', old='eyes', failed=1)]), ['bhishma'])    # owed: not picked a second time

    def test_a_title_that_is_on_the_channel_twice_is_left_alone(self):
        twin = video('byhand2', 'Why Bhishma Refused to Die on the Battlefield #Shorts', 28, 2)
        self.assertEqual(picked(CHANNEL + [twin]), ['eyes'])

    def test_the_generators_that_post_to_youtube_and_the_channels_that_take_them(self):
        pipes = ru.pipelines(ROOT / '.github' / 'workflows')
        got = {(p['index'], p['video'], p['group']) for p in pipes}
        self.assertTrue({('videos.json', 'shorts.mp4', 'story'), ('nlm.json', 'reel.mp4', 'nlm'), ('mythology.json', 'final.mp4', 'mythology')} <= got)
        self.assertFalse(any(p['index'] == 'explainer.json' for p in pipes))                       # the fact video goes to Instagram only
        indexes = {p['index']: [{'dir': p['index'], 'title': 't', 'date': '2026-12-22'}] for p in pipes}
        mine = lambda groups: {e['dir'] for e, _ in ru.entries_for({'for': groups}, pipes, indexes)}
        self.assertEqual(mine({'mythology'}), {'mythology.json'})
        self.assertEqual(mine({'story'}), {'videos.json'})                                         # not the mythology video: its Instagram job is no YouTube upload
        self.assertNotIn('mythology.json', mine(set()))                                            # a channel for every group does not take an opt-in one


class When(unittest.TestCase):
    def test_each_day_has_its_own_times_between_noon_and_six(self):
        days = [f'2026-12-{d}' for d in range(10, 31)]
        for day in days:
            times = ru.slot_times(day, 'user1')
            self.assertEqual(times, ru.slot_times(day, 'user1'))                                   # every run of the day agrees
            self.assertTrue(len(times) == ru.PER_DAY and times == sorted(times) and ru.FROM_IST <= times[0] and times[-1] <= ru.UNTIL_IST)
        self.assertGreater(len({ru.slot_times(day, 'user1')[0] for day in days}), 10)
        self.assertNotEqual(ru.slot_times(days[0], 'user1'), ru.slot_times(days[0], 'user2'))

    def test_a_channel_waits_for_its_time_and_stops_at_its_daily_number(self):
        first, second = ru.slot_times('2026-12-23', 'user1')
        self.assertIn(ru.clock(first), ru.turn('2026-12-23', 'user1', 0, first - 1))
        self.assertEqual(ru.turn('2026-12-23', 'user1', 0, first), '')
        self.assertEqual(ru.turn('2026-12-23', 'user1', 0, first - 1, manual=True), '')
        self.assertIn(ru.clock(second), ru.turn('2026-12-23', 'user1', 1, first))
        self.assertIn('2 of 2', ru.turn('2026-12-23', 'user1', 2, ru.UNTIL_IST, manual=True))

    def test_only_after_the_days_own_videos_are_out(self):
        story = {'id': 'story', 'due': ['02:00', '04:00'], 'target': 2, 'count': 1}
        self.assertEqual(ru.main_done([dict(story, count=2)], '03:00'), '')                        # both posted
        self.assertIn('story (1 of 2)', ru.main_done([story], '03:00'))                            # the second is still to come
        self.assertIn('story', ru.main_done([story], '06:00'))                                     # its window is open until 06:30
        self.assertEqual(ru.main_done([story], '06:31'), '')                                       # the window closed without it


class Owed(unittest.TestCase):
    def test_a_deleted_first_copy_is_owed_a_second_until_it_is_up_or_given_up(self):
        items = [logged('c-3', failed=ru.MAX_FAILS), logged('b-2', new={'id': 'n'}), logged('a-1', failed=1), logged('z-0', deleted=False)]
        self.assertEqual([i['dir'] for i in ru.owed(items, 'user1')], ['videos/a-1'])
        self.assertEqual(ru.owed(items, 'user2'), [])

    def test_a_second_copy_youtube_turned_down_later_is_owed_again(self):
        at = ago(20).strftime('%Y-%m-%dT%H:%M:%SZ')
        items = [logged('a-1', new={'id': 'up', 'at': at, 'views': None}), logged('b-2', new={'id': 'dup', 'at': at}), logged('c-3', new={'id': 'gone', 'at': at})]
        states = {'dup': {'privacy': 'public', 'upload': 'rejected', 'reason': 'duplicate'}, 'gone': None}
        with mock.patch.object(ru, 'video_state', lambda token, vid: states[vid]):
            self.assertTrue(ru.follow(items, 'user1', [video('up', 't', 20, 240)], 'token', NOW))
        self.assertEqual(items[0]['new']['views'], 240)                                            # its views are noted
        self.assertEqual((items[1]['new'], items[1]['failed']), (None, 1))
        self.assertIn('duplicate', items[1]['note'])
        self.assertEqual(items[2]['new']['id'], 'gone')                                            # removed by its owner: it stays removed
        self.assertEqual([i['dir'] for i in ru.owed(items, 'user1')], ['videos/b-2'])


if __name__ == '__main__':
    unittest.main()
