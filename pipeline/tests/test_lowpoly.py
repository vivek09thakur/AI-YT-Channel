"""The low-poly fact reel: a stage plan as a writer sends it becomes a reel the stage can play
(pipeline/explainer/lowpoly_plan.py, lowpoly_words.py, lowpoly.py write_plan), the word lists still agree with the engine
(.github/skills/low-poly/engine/web), and a low-poly picture that fails becomes a flat video in the same run
(pipeline/explainer/make_video.py).

    python -B -m unittest pipeline.tests.test_lowpoly -v     (from the repository root)
"""
import contextlib, importlib.util, io, json, os, re, sys, tempfile, unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'pipeline'))
sys.path.insert(0, str(ROOT / 'pipeline' / 'explainer'))
import lowpoly  # noqa: E402
import lowpoly_plan as lp  # noqa: E402
import lowpoly_words as words  # noqa: E402

WEB = ROOT / '.github' / 'skills' / 'low-poly' / 'engine' / 'web'
EXAMPLE = ROOT / '.github' / 'skills' / 'low-poly' / 'example'
LINES = ['Why does the ghost hide inside your shadow tonight?', 'It learned to hunt people quietly after dark.']


def fixture(lines=LINES, dur=6.0):
    """A script and the timing make_voice writes for it: every word 0.4 s after the one before, from 0.5 s into its scene."""
    scenes, tms = [], []
    for i, line in enumerate(lines):
        start = i * dur
        ws = [{'w': w, 's': round(start + 0.5 + k * 0.4, 3), 'e': round(start + 0.8 + k * 0.4, 3)} for k, w in enumerate(line.split())]
        scenes.append({'id': f's{i + 1}', 'part': 'hook' if i == 0 else 'content', 'title': f'Scene {i + 1}', 'narration': line, 'visual_intent': ''})
        tms.append({'id': f's{i + 1}', 'start': start, 'end': start + dur, 'dur': dur, 'voice_start': start + 0.5, 'voice_dur': dur - 1, 'words': ws})
    return {'title': 'Why Does the Ghost Hide?', 'scenes': scenes}, {'total': len(lines) * dur, 'scenes': tms}


def plan():
    return {'cast': {'boy': {'kind': 'person', 'top': '#3a6ee0'}, 'ghost': {'kind': 'creature', 'body': 'ball', 'color': '#7a54c0'}},
            'scenes': [{'id': 's1', 'place': 'street', 'light': 'night', 'effect': 'none', 'camera': ['wide', 'close'], 'cast': {'boy': 'left', 'ghost': 'right'},
                        'beats': [{'at': 'Why', 'who': 'boy', 'do': 'enter'}, {'at': 'shadow', 'who': 'ghost', 'do': 'appear'},
                                  {'at': 'tonight', 'who': 'boy', 'do': 'scared'}]},
                       {'id': 's2', 'place': 'room', 'light': 'night', 'camera': ['low'], 'cast': {'ghost': 'center', 'boy': 'far-left'},
                        'beats': [{'at': 'learned', 'who': 'ghost', 'do': 'melt'}, {'at': 'hunt', 'who': 'ghost', 'do': 'dash', 'to': 'boy'},
                                  {'at': 'dark', 'who': 'boy', 'do': 'surprise'}]}]}


def reel_of(p, lines=LINES, dur=6.0):
    script, timing = fixture(lines, dur)
    reel, notes = lp.normalise(p, script, timing)
    return reel, notes, script


def bad(notes):
    return [text for level, text in notes if level == 'bad']


class WordsAndEngine(unittest.TestCase):
    """What the plan may say is what the engine can play. A place, verb or prop added on one side only would be read as
    something else, or not at all."""

    def src(self, name):
        return (WEB / name).read_text(encoding='utf-8')

    def test_lists_are_the_engines(self):
        quoted = lambda s: re.findall(r"'([^']+)'", s)
        self.assertEqual(quoted(re.search(r'export const PLACES = \[(.*?)\];', self.src('places.js'), re.S).group(1)), words.PLACES)
        self.assertEqual(set(re.findall(r'^  (\w+)\(S, light, ticks\)', self.src('places.js'), re.M)), set(words.PLACES))
        tracks = self.src('tracks.js')
        self.assertEqual(quoted(re.search(r'export const VERBS = \[(.*?)\];', tracks, re.S).group(1)), words.VERBS)
        self.assertEqual(set(re.findall(r'^  (\w+)\(sc, A', tracks, re.M)) | {'idle'}, set(words.VERBS))
        self.assertEqual(set(re.findall(r"'?([a-z-]+)'?: \[", re.search(r'export const MARKS = \{(.*?)\};', tracks, re.S).group(1))), set(words.MARKS))
        self.assertEqual(re.findall(r'^  (\w+): \(g', self.src('props.js'), re.M), words.SHAPES)
        stage = self.src('stage.js')
        self.assertEqual(set(re.findall(r'(\w+): \{ yaw', stage)), set(words.CAMERAS))
        self.assertEqual(re.findall(r'(\w+):', re.search(r'const SIZE = \{(.*?)\}', stage).group(1)), words.SIZES)
        self.assertEqual(set(re.findall(r'(\w+): \[', re.search(r'const WEATHER = \{(.*?)\};', self.src('fx.js')).group(1))) | {'fog'}, set(words.EFFECTS))
        for body in words.CREATURE['body']:
            if body != 'biped':                              # the biped is what a creature is when it is nothing else
                self.assertIn(f"kind === '{body}'", self.src('creatures.js'), body)

    def test_other_words_lead_to_listed_ones(self):
        allowed = {'kind': ['person', 'creature', 'prop'], 'place': words.PLACES, 'light': words.LIGHTS, 'effect': words.EFFECTS, 'mark': words.MARKS,
                   'size': words.SIZES, 'camera': words.CAMERAS, 'verb': words.VERBS, 'shape': words.SHAPES, **words.PERSON, **words.CREATURE}
        self.assertEqual(set(words.SYN), set(allowed))
        for table, syn in words.SYN.items():
            self.assertEqual({v for v in syn.values() if v not in allowed[table]}, set(), table)


class Plan(unittest.TestCase):
    def test_a_good_plan_is_played_as_written(self):
        reel, notes, _ = reel_of(plan())
        self.assertEqual(notes, [])
        s1, s2 = reel['scenes']
        self.assertEqual((s1['place'], s1['light'], s1['effect'], s2['place']), ('street', 'night', None, 'room'))
        self.assertEqual(s1['cast'], [{'id': 'boy', 'mark': 'left'}, {'id': 'ghost', 'mark': 'right'}])
        self.assertEqual([(b['who'], b['do']) for b in s1['beats']], [('boy', 'enter'), ('ghost', 'appear'), ('boy', 'scared')])
        self.assertEqual(s2['beats'][1]['to'], 'boy')
        self.assertEqual(reel['duration'], 12.0)

    def test_a_beat_starts_on_its_word(self):
        reel, _, _ = reel_of(plan())
        t = {b['do']: b['t'] for b in reel['scenes'][0]['beats']}
        self.assertAlmostEqual(t['enter'], 0.38, places=2)      # "Why" is spoken at 0.5 s; the action starts just before it
        self.assertAlmostEqual(t['appear'], 3.18, places=2)     # "shadow" at 3.3 s
        self.assertAlmostEqual(reel['scenes'][1]['beats'][0]['t'], 0.78, places=2)   # times are seconds into the beat's own scene

    def test_a_share_or_no_word_still_gives_a_time_inside_the_scene(self):
        p = plan()
        p['scenes'][0]['beats'] = [{'at': 0.5, 'who': 'boy', 'do': 'jump'}, {'who': 'ghost', 'do': 'spin'}, {'at': 'nosuchword', 'who': 'boy', 'do': 'wave'},
                                   {'at': 'tonight', 'who': 'boy', 'do': 'cheer'}, {'at': 'tonight', 'who': 'boy', 'do': 'nod'}]
        beats = reel_of(p)[0]['scenes'][0]['beats']
        self.assertEqual(len(beats), 5)
        self.assertEqual([b['t'] for b in beats], sorted(b['t'] for b in beats))
        self.assertTrue(all(0.1 <= b['t'] <= 6.0 - 0.9 for b in beats), beats)
        mine = [b['t'] for b in beats if b['who'] == 'boy']
        self.assertTrue(all(b - a >= 0.29 for a, b in zip(mine, mine[1:])), mine)   # one actor never starts two things at once

    def test_other_words_are_understood(self):
        p = plan()
        p['cast']['boy'].update({'top': 'dark blue', 'hairStyle': 'ponytail', 'extras': 'cloak, sunglasses, jetpack'})
        p['cast']['ball'] = {'kind': 'item', 'shape': 'pokeball', 'color': 'red'}
        p['scenes'][0].update({'place': 'a dark jungle', 'light': 'evening', 'effect': 'storm', 'camera': 'closeup', 'cast': {'Boy': 'middle', 'ghost': 'right', 'ball': 'left'}})
        p['scenes'][0]['beats'] = [{'at': 'Why', 'who': 'BOY', 'do': 'arrive'}, {'at': 'ghost', 'who': 'ghost', 'do': 'attack', 'to': 'boy', 'colour': 'purple'},
                                   {'at': 'hide', 'who': 'boy', 'do': 'grab', 'to': 'ball'}]
        reel, notes, _ = reel_of(p)
        s1 = reel['scenes'][0]
        self.assertEqual((s1['place'], s1['light'], s1['effect'], s1['camera'][0]['kind']), ('forest', 'dusk', 'rain', 'close'))
        self.assertEqual(s1['cast'][0], {'id': 'boy', 'mark': 'center'})
        self.assertEqual([(b['who'], b['do'], b.get('to')) for b in s1['beats']], [('boy', 'enter', None), ('ghost', 'hit', 'boy'), ('boy', 'hold', 'ball')])
        self.assertEqual(s1['beats'][1]['color'], words.COLOURS['purple'])
        self.assertEqual(reel['cast']['boy']['top'], words.COLOURS['blue'])
        self.assertEqual((reel['cast']['boy']['hairStyle'], reel['cast']['boy']['extras']), ('bun', ['cape', 'glasses']))
        self.assertEqual(reel['cast']['ball'], {'kind': 'prop', 'shape': 'capsule', 'color': words.COLOURS['red']})
        self.assertEqual(bad(notes), [])

    def test_what_cannot_be_played_is_left_out_and_noted(self):
        p = plan()
        p['scenes'][0]['beats'] += [{'at': 'hide', 'who': 'dragon', 'do': 'fly'}, {'at': 'hide', 'who': 'boy', 'do': 'yodel'}, {'at': 'hide', 'who': 'boy', 'do': 'label'}]
        p['scenes'][0]['cast']['wizard'] = 'back'
        reel, notes, _ = reel_of(p)
        self.assertEqual(len(reel['scenes'][0]['beats']), 3)
        self.assertEqual([c['id'] for c in reel['scenes'][0]['cast']], ['boy', 'ghost'])
        self.assertEqual(len(bad(notes)), 3)                     # the dragon, the yodel, the wizard; a label without text is only a fix

    def test_a_scene_with_nothing_in_it_still_moves(self):
        p = plan()
        p['scenes'][0]['beats'] = []
        p['scenes'][1] = {'id': 's2'}
        reel, notes, _ = reel_of(p)
        s1, s2 = reel['scenes']
        self.assertEqual(s1['beats'][0]['do'], 'enter')          # the video opens with someone coming on
        self.assertGreaterEqual(len(s1['beats']), 2)
        self.assertEqual((s2['place'], s2['light']), ('street', 'night'))   # no place: the one before
        self.assertTrue(s2['cast'] and all(c['id'] in reel['cast'] for c in s2['cast']))
        self.assertGreaterEqual(len(s2['beats']), 2)
        self.assertTrue(bad(notes))

    def test_a_scene_the_plan_left_out_is_filled_and_the_writer_is_told(self):
        p = plan()
        del p['scenes'][1]
        reel, notes, script = reel_of(p)
        self.assertEqual(len(reel['scenes']), 2)
        self.assertIn('1 scenes in the plan, the script has 2', lp.problems(p, script, notes))
        self.assertIsNone(lp.problems(plan(), script, []))
        self.assertIn('cast', lp.problems({'scenes': []}, script, []))

    def test_a_plan_that_lost_too_much_is_sent_back(self):
        p = plan()
        for s in p['scenes']:
            s['beats'] = [{'at': 'x', 'who': 'nobody', 'do': 'jump'}, {'at': 'x', 'who': 'noone', 'do': 'run'}]
        reel, notes, script = reel_of(p)
        self.assertIn('could not be played', lp.problems(p, script, notes))
        self.assertTrue(all(len(s['beats']) >= 2 for s in reel['scenes']))   # and still it could be played

    def test_swap(self):
        p = plan()
        p['cast']['wolf'] = {'kind': 'creature', 'body': 'quad'}
        p['scenes'][0]['beats'] = [{'at': 'Why', 'who': 'wolf', 'do': 'jump'}, {'at': 'ghost', 'who': 'boy', 'do': 'transform', 'to': 'wolf'},
                                   {'at': 'tonight', 'who': 'wolf', 'do': 'cheer'}]
        s1 = reel_of(p)[0]['scenes'][0]
        self.assertEqual([(b['who'], b['do']) for b in s1['beats']], [('boy', 'swap'), ('wolf', 'cheer')])   # the wolf is not seen before the change
        self.assertIn('wolf', [c['id'] for c in s1['cast']])                                                # and is on stage without being listed
        p['scenes'][0]['beats'] = [{'at': 'ghost', 'who': 'boy', 'do': 'swap'}, {'at': 'tonight', 'who': 'ghost', 'do': 'beam', 'to': 'boy'}]
        self.assertEqual([b['do'] for b in reel_of(p)[0]['scenes'][0]['beats']][0], 'flash')                # nothing to turn into: a flash

    def test_wear_needs_a_thing(self):
        p = plan()
        p['cast']['skull'] = {'kind': 'prop', 'shape': 'skull'}
        p['scenes'][0]['beats'] = [{'at': 'Why', 'who': 'boy', 'do': 'enter'}, {'at': 'ghost', 'who': 'boy', 'do': 'put on', 'to': 'skull'},
                                   {'at': 'tonight', 'who': 'ghost', 'do': 'wear'}]
        s1 = reel_of(p)[0]['scenes'][0]
        self.assertEqual([(b['who'], b['do'], b.get('to')) for b in s1['beats']], [('boy', 'enter', None), ('boy', 'wear', 'skull'), ('ghost', 'wear', 'skull')])
        self.assertIn('skull', [c['id'] for c in s1['cast']])     # what is worn is on stage without being listed
        del p['cast']['skull']
        p['scenes'][0]['beats'][1]['to'] = None
        self.assertNotIn('wear', [b['do'] for b in reel_of(p)[0]['scenes'][0]['beats']])      # nothing to wear: the beats are left out

    def test_everyone_has_a_mark_of_their_own(self):
        p = plan()
        p['cast'].update({'earth': {'kind': 'prop', 'shape': 'planet'}, 'orb': {'kind': 'prop', 'shape': 'orb'}})
        p['scenes'][0]['cast'] = {'boy': 'center', 'ghost': 'center', 'earth': 'left', 'orb': None}
        marks = {c['id']: c['mark'] for c in reel_of(p)[0]['scenes'][0]['cast']}
        self.assertEqual(len(set(marks.values())), 4)
        self.assertTrue(all(m in words.MARKS for m in marks.values()))
        self.assertEqual(marks['boy'], 'center')
        self.assertTrue(marks['earth'].startswith('back'))       # what hangs in the sky hangs behind the cast

    def test_a_crowd_is_cut_to_those_who_act(self):
        p = plan()
        for k in range(6):
            p['cast'][f'extra{k}'] = {'kind': 'person'}
        p['scenes'][0]['cast'] = {**{f'extra{k}': None for k in range(6)}, 'boy': 'left', 'ghost': 'right'}
        s1 = reel_of(p)[0]['scenes'][0]
        on = [c['id'] for c in s1['cast']]
        self.assertEqual(len(on), lp.MAX_ON_STAGE)
        self.assertTrue({'boy', 'ghost'} <= set(on))
        self.assertEqual(len(s1['beats']), 3)

    def test_a_cast_of_things_gets_a_host(self):
        p = plan()
        p['cast'] = {'orb': {'kind': 'prop', 'shape': 'orb'}}
        p['scenes'] = [{'id': 's1', 'place': 'void', 'cast': {'orb': 'center'}, 'beats': [{'at': 'ghost', 'who': 'orb', 'do': 'glow'}]}, {'id': 's2'}]
        reel, _, _ = reel_of(p)
        self.assertEqual(reel['cast']['host']['kind'], 'person')
        self.assertIn('host', [c['id'] for c in reel['scenes'][0]['cast']])

    def test_whoever_never_comes_on_is_not_built(self):
        p = plan()
        p['cast']['spare'] = {'kind': 'prop', 'shape': 'rocket'}
        self.assertNotIn('spare', reel_of(p)[0]['cast'])

    def test_camera_shots_cover_the_scene(self):
        cast = {'boy': {'kind': 'person'}, 'ghost': {'kind': 'creature'}, 'orb': {'kind': 'prop'}}
        on = {'boy': 'left', 'ghost': 'right', 'orb': 'center'}
        for dur, n in ((4.0, 1), (6.0, 2), (10.0, 3)):
            shots = lp.shots(['wide'], [], on, cast, dur)
            self.assertEqual(len(shots), n, dur)
            self.assertEqual((shots[0]['t0'], shots[-1]['t1']), (0.0, dur))
            self.assertTrue(all(a['t1'] == b['t0'] and a['kind'] != b['kind'] for a, b in zip(shots, shots[1:])))
        # a cut lands just before the beat nearest to it; the close shot is on who is still there, a character before a thing
        beats = [{'t': 3.5, 'who': 'ghost', 'do': 'vanish'}, {'t': 4.0, 'who': 'orb', 'do': 'glow'}, {'t': 4.6, 'who': 'boy', 'do': 'wave'}]
        wide, close = lp.shots(['wide', 'close'], beats, on, cast, 6.0)
        self.assertAlmostEqual(close['t0'], 3.3)
        self.assertEqual((wide.get('focus'), close['focus']), (None, 'boy'))

    def test_the_example_is_a_plan_nothing_is_lost_of(self):
        p, script, timing = (json.loads((EXAMPLE / f'{k}.json').read_text(encoding='utf-8')) for k in ('plan', 'script', 'timing'))
        reel, notes = lowpoly.make_reel(p, script, timing)
        self.assertEqual(bad(notes), [])
        self.assertIsNone(lp.problems(p, script, notes))
        self.assertEqual(len(reel['scenes']), len(script['scenes']))
        self.assertTrue(all(len(s['beats']) >= 3 and s['camera'] for s in reel['scenes']))
        said = ' '.join(w['w'] for c in reel['captions'] for w in c['words'])
        self.assertEqual(said.split(), ' '.join(s['narration'] for s in script['scenes']).split())   # the captions are the narration, word for word


class WritePlan(unittest.TestCase):
    def ask(self, replies):
        seen = []

        def ask(system, user):
            seen.append(user)
            r = replies[min(len(seen), len(replies)) - 1]
            if isinstance(r, Exception):
                raise r
            return r
        return ask, seen

    def test_a_poor_plan_is_sent_back_with_the_reason(self):
        script, timing = fixture()
        short = plan(); del short['scenes'][1]
        ask, seen = self.ask([short, plan()])
        with contextlib.redirect_stderr(io.StringIO()):
            got, reel, notes = lowpoly.write_plan(script, timing, 'Why does the ghost hide?', ask)
        self.assertEqual(len(seen), 2)
        self.assertIn('1 scenes in the plan, the script has 2', seen[1])
        self.assertEqual((len(got['scenes']), notes), (2, []))
        self.assertIn('s1 (hook): "Why does the ghost hide', seen[0])
        ask, seen = self.ask([ValueError('no JSON object in reply'), plan()])
        with contextlib.redirect_stderr(io.StringIO()):
            lowpoly.write_plan(script, timing, 'x', ask)
        self.assertIn('no JSON object', seen[1])

    def test_a_good_plan_costs_one_prompt(self):
        script, timing = fixture()
        ask, seen = self.ask([plan()])
        lowpoly.write_plan(script, timing, 'x', ask)
        self.assertEqual(len(seen), 1)
        self.assertLess(len(lowpoly.plan_prompt(script, 'x')[0]) + len(seen[0]), 14000)    # the endpoint takes 27,000 characters

    def test_the_plan_that_lost_least_is_played_or_none(self):
        script, timing = fixture()
        short = plan(); del short['scenes'][1]
        with contextlib.redirect_stderr(io.StringIO()):
            got, reel, _ = lowpoly.write_plan(script, timing, 'x', self.ask([short])[0])
            self.assertEqual(len(reel['scenes']), 2)             # two poor plans: the better of them, completed
            with self.assertRaises(RuntimeError):
                lowpoly.write_plan(script, timing, 'x', self.ask([{'nothing': 1}])[0])


class FlatWhenLowPolyFails(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        spec = importlib.util.spec_from_file_location('explainer_make_video_lowpoly', ROOT / 'pipeline' / 'explainer' / 'make_video.py')
        cls.mv = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(cls.mv)

    def run_main(self, style, fmt='short', fails=None):
        script, timing = fixture()
        calls = []

        def low(a, script_, out, genre):
            calls.append('lowpoly')
            if fails:
                raise fails
            return timing

        def flat(a, script_, out, genre):
            calls.append('flat')
            return timing
        with tempfile.TemporaryDirectory() as tmp, mock.patch.object(self.mv, 'phase_script', lambda *a, **k: script), \
                mock.patch.object(self.mv, 'lowpoly_video', low), mock.patch.object(self.mv, 'flat_video', flat), \
                mock.patch.object(sys, 'argv', ['make_video.py', '--topic', 'Why does the ghost hide?', '--format', fmt, '--style', style, '--out', tmp]), \
                mock.patch.dict(os.environ, {'GITHUB_OUTPUT': str(Path(tmp) / 'out.txt')}), contextlib.redirect_stdout(io.StringIO()) as said:
            self.mv.main()
            return calls, (Path(tmp) / 'out.txt').read_text(encoding='utf-8'), said.getvalue()

    def test_styles(self):
        self.assertEqual(self.run_main('flat')[0], ['flat'])
        calls, out, _ = self.run_main('lowpoly')
        self.assertEqual(calls, ['lowpoly'])
        self.assertIn('style=lowpoly', out)

    def test_a_failed_low_poly_picture_becomes_a_flat_video(self):
        for err in (RuntimeError('the low-poly picture is not right: s3: nobody in the picture'), SystemExit('stage plan: no usable answer'), OSError('chromium')):
            calls, out, said = self.run_main('lowpoly', fails=err)
            self.assertEqual(calls, ['lowpoly', 'flat'])
            self.assertIn('style=flat', out)
            self.assertIn('::warning::low-poly picture failed', said)

    def test_a_landscape_video_is_flat(self):
        self.assertEqual(self.run_main('lowpoly', fmt='landscape')[0], ['flat'])


if __name__ == '__main__':
    unittest.main()
