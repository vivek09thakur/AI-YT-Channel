"""pipeline/bhajan: the stotra catalog, the pick, the scene / word timing and the sound bed of the bhajan short.

    .venv\\Scripts\\python -m unittest pipeline.tests.test_bhajan -v     (from the repository root)
"""
import datetime, re, sys, tempfile, unittest
from pathlib import Path

from PIL import Image, features

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'pipeline' / 'bhajan'))
import bed, catalog, make_short as ms  # noqa: E402

HC = catalog.STOTRAS['hanuman-chalisa']
TODAY = datetime.datetime.now(ms.IST).date()


def ago(days):
    return (TODAY - datetime.timedelta(days=days)).isoformat()


class Catalog(unittest.TestCase):
    def test_every_stotra_is_complete(self):
        for sid, st in catalog.STOTRAS.items():
            with self.subTest(sid):
                for key in ('name', 'name_hi', 'deity', 'author', 'unit', 'unit_hi', 'query', 'days', 'greeting', 'greeting_hi', 'tags', 'accent', 'art', 'verses'):
                    self.assertIn(key, st)
                self.assertTrue(set(st['days']) <= set(range(7)), 'weekdays are Python numbers, Monday = 0')
                self.assertEqual(len(st['accent']), 3)
                self.assertTrue(st['art']['figure'] and len(st['art']['poses']) >= 3 and len(st['art']['scenes']) >= 3, 'one pose and one scene per painted plate')
                self.assertGreaterEqual(len(st['verses']), 4, 'a window of up to 4-5 verses, then the next short continues')
                for i, v in enumerate(st['verses']):
                    lines = [l for l in v['hi'].split('\n') if l.strip()]
                    self.assertTrue(v['en'].strip(), f'verse {i} has no meaning')
                    self.assertTrue(1 <= len(lines) <= 2, f'verse {i}: the panel holds one or two Devanagari lines, not {len(lines)}')
                    self.assertTrue(re.search(r'[\u0900-\u097F]', v['hi']), f'verse {i} is not Devanagari')
                    self.assertFalse(re.search(r'[\u0900-\u097F]', v['en']), f'verse {i}: the meaning is English')

    def test_unit_and_range_labels(self):
        self.assertEqual(catalog.unit_label(HC, 0), 'Doha 1')
        self.assertEqual(catalog.unit_label(HC, 2), 'Chaupai 1')
        self.assertEqual(catalog.unit_label_hi(HC, 2), 'चौपाई 1')
        self.assertEqual(catalog.range_label(HC, 2, 6), 'Chaupai 1-5')
        self.assertEqual(catalog.range_label(HC, 0, 3), 'Doha 1 - Chaupai 2')
        shloka = catalog.STOTRAS['vishnu-stotram']
        self.assertEqual(catalog.range_label(shloka, 0, 2), f"{shloka['unit']} 1-3")


class Pick(unittest.TestCase):
    def test_trend_weekday_and_recency(self):
        stotras = {k: catalog.STOTRAS[k] for k in ('hanuman-chalisa', 'vishnu-stotram', 'shiva-stotram')}
        views = {'hanuman-chalisa': 5_000_000, 'vishnu-stotram': 50_000, 'shiva-stotram': 500_000}
        s = ms.scores(stotras, views, weekday=3, history=[])   # Thursday: Vishnu's day
        self.assertEqual(s['hanuman-chalisa'], 3.0, 'the most watched gets the full 3 trend points')
        self.assertEqual(s['vishnu-stotram'], catalog.weekday_score(stotras['vishnu-stotram'], 3), 'least watched: weekday points only')
        self.assertTrue(0 < s['shiva-stotram'] < 3, 'log scale in between')
        recent = ms.scores(stotras, views, 3, [{'stotra': 'hanuman-chalisa', 'date': ago(2), 'verses': [2, 6]}])
        self.assertEqual(recent['hanuman-chalisa'], -3.0, 'ran 2 days ago: -6')
        older = ms.scores(stotras, views, 3, [{'stotra': 'hanuman-chalisa', 'date': ago(30), 'verses': [2, 6]}])
        self.assertEqual(older['hanuman-chalisa'], 3.0, 'a month ago: no penalty')
        self.assertEqual(ms.scores(stotras, {}, 3, [])['hanuman-chalisa'], 0.0, 'no YouTube token: weekday points only, and Thursday is not Hanuman\'s day')
        self.assertEqual(ms.scores(stotras, {}, 1, [])['hanuman-chalisa'], 3.0, 'Tuesday is')

    def test_next_start_continues_and_wraps(self):
        n = len(HC['verses'])
        self.assertEqual(ms.next_start(HC, [], 'hanuman-chalisa'), 0)
        hist = [{'stotra': 'vishnu-stotram', 'date': ago(1), 'verses': [0, 3]}, {'stotra': 'hanuman-chalisa', 'date': ago(4), 'verses': [2, 6]}]
        self.assertEqual(ms.next_start(HC, hist, 'hanuman-chalisa'), 7, 'newest entry of that stotra, not of the index')
        self.assertEqual(ms.next_start(HC, [{'stotra': 'hanuman-chalisa', 'date': ago(4), 'verses': [n - 3, n - 1]}], 'hanuman-chalisa'), 0, 'after the last verse the series starts over')


def verses(*starts, dur=9.5):
    return {'verses': [{'i': i, 's': s, 'e': s + dur} for i, s in enumerate(starts)]}


class Scenes(unittest.TestCase):
    def test_two_verses_per_scene_up_to_three_scenes(self):
        sc = ms.scenes_of(verses(0.9, 11.4, 21.9, 32.4, 42.9))
        self.assertEqual([s['verses'] for s in sc], [[0, 1], [2, 3], [4]])
        self.assertEqual([s['T'] for s in sc], [0.0, round(21.9 - catalog.GAP / 2, 3), round(42.9 - catalog.GAP / 2, 3)], 'a scene opens half a pause before its first verse; the first at 0')
        seven = ms.scenes_of(verses(*[0.9 + 10.5 * k for k in range(7)]))
        self.assertEqual([len(s['verses']) for s in seven], [3, 3, 1], 'more than 6 verses: 3 per scene so there are never more than 3 paintings')
        self.assertEqual(len(ms.scenes_of(verses(0.9))), 1)


class WordTiming(unittest.TestCase):
    WORDS = [{'w': 'जय', 's': 0.0}, {'w': 'हनुमान', 's': 0.24}, {'w': 'ज्ञान', 's': 0.88}, {'w': 'गुन', 's': 1.29}, {'w': 'सागर।', 's': 1.55}]

    def test_tokens_follow_the_spoken_words(self):
        t = ms.token_times(['जय', 'हनुमान', 'ज्ञान', 'गुन', 'सागर।'], self.WORDS, start=10.0)
        self.assertEqual(t, [10.0, 10.24, 10.88, 11.29, 11.55])

    def test_merged_or_missing_words_inherit_the_time_before(self):
        words = [{'w': 'जय', 's': 0.0}, {'w': 'हनुमानज्ञान', 's': 0.24}, {'w': 'सागर', 's': 1.55}]   # edge-tts merged two words and skipped one
        t = ms.token_times(['जय', 'हनुमान', 'ज्ञान', 'गुन', 'सागर।'], words, start=0.0)
        self.assertEqual(t, [0.0, 0.24, 0.24, 0.24, 1.55])
        self.assertEqual(ms.token_times(['ॐ'], [], start=3.0), [3.0], 'no words reported: the verse start')

    def test_row_expr_is_local_to_the_clip(self):
        e = ms.row_expr([10.0, 10.5, 11.0], end=12.0, shift=9.5)
        self.assertEqual(e, '1*gte(t\\,0.500)*lt(t\\,1.000)+2*gte(t\\,1.000)*lt(t\\,1.500)+3*gte(t\\,1.500)*lt(t\\,2.620)')
        self.assertEqual(ms.row_expr([], 1.0, 0.0), '0')
        self.assertEqual(ms.row_expr([5.0, 5.0, 6.0], 7.0, 0.0).count('gte'), 2, 'two tokens at the same time: the first has no row of its own')


class Bed(unittest.TestCase):
    def test_tanpura_and_pad_fill_the_duration_without_clipping(self):
        for name, x in (('tanpura', bed.tanpura(6.0)), ('pad', bed.pad(6.0))):
            with self.subTest(name):
                self.assertEqual(len(x), int(6.0 * bed.SR))
                self.assertLess(float(abs(x).max()), 1.0)
                self.assertGreater(float(abs(x[int(2 * bed.SR):int(5 * bed.SR)]).max()), 0.01, 'audible in the middle')
        f = bed.fade(bed.pad(6.0), 2.0, 2.5)
        self.assertAlmostEqual(float(f[0]), 0.0, places=3)
        self.assertAlmostEqual(float(f[-1]), 0.0, places=3)


@unittest.skipUnless(features.check('raqm'), 'Pillow without raqm cannot shape Devanagari (needs libfribidi)')
class Strip(unittest.TestCase):
    def test_one_row_per_token_plus_the_plain_row(self):
        verse = HC['verses'][2]
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / 'strip.png'
            tokens = ms.verse_strip(verse, HC['accent'], p)
            self.assertEqual(tokens, verse['hi'].split())
            with Image.open(p) as im:
                self.assertEqual(im.size, (ms.W, ms.ROW * (len(tokens) + 1)))
                self.assertEqual(im.mode, 'RGBA')
                plain, hi = im.crop((0, 0, ms.W, ms.ROW)), im.crop((0, ms.ROW, ms.W, 2 * ms.ROW))
                self.assertNotEqual(plain.tobytes(), hi.tobytes(), 'row 1 highlights the first word')


class Workflow(unittest.TestCase):
    YML = (ROOT / '.github' / 'workflows' / 'generate-bhajan-short.yml').read_text(encoding='utf-8')

    def test_stotra_choices_match_the_catalog(self):
        m = re.search(r'stotra:\n(?:.*\n)*?\s+options: \[(.*)\]', self.YML)
        choices = [c.strip().strip("'") for c in m.group(1).split(',')]
        self.assertEqual(choices[0], '', 'empty = pick by trend')
        self.assertEqual(choices[1:], list(catalog.STOTRAS))

    def test_guard_counts_the_make_job(self):
        sys.path.insert(0, str(ROOT / 'pipeline'))
        import published_today
        name = re.search(r'^  make:\n\s+name: (.+)$', self.YML, re.M).group(1)
        self.assertRegex(name, published_today.MADE_JOBS)
        self.assertIn('--index bhajan.json', self.YML)
        self.assertNotIn('--slots', self.YML.split('precheck:')[0].split('run: |')[-1], 'three days a week: not tuned by the daily slot tuner')


if __name__ == '__main__':
    unittest.main()
