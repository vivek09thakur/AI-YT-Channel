"""pipeline/explainer/brainrot.py and beat.py: the brainrot lane of the fact reel (a made-up hero, a rhyme with a
catchword, a beat), and its wiring in make_video.py and generate-fact-video.yml.

    python -B -m unittest pipeline.tests.test_brainrot -v     (from the repository root)
"""
import contextlib, io, json, os, sys, tempfile, unittest, wave
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'pipeline'))
sys.path.insert(0, str(ROOT / 'pipeline' / 'explainer'))
import brainrot as br  # noqa: E402
import social  # noqa: E402

try:
    import numpy as np
    import beat
except ImportError:      # the lane needs numpy; where it is not installed its sound is not tested
    np = beat = None

ROT = {'name': 'Plonko', 'catchword': 'PLONK', 'shape': 'outcast', 'look': 'a small round green blob with big eyes who wears a white bowl on his head',
       'power': 'whatever he looks at turns into a giant apple',
       'premise': 'Nobody lets Plonko join the football game, so he shouts PLONK and the ball turns into a giant apple, until the whole town shouts it with him.',
       'topic': 'Plonko (PLONK): nobody lets him play'}
LINES = [['A bowl on my head and a grin so wide.', 'I shout PLONK and the big kids hide!'],
         ['They play football down my street.', "Go away, Plonko, you've got no feet!"],
         ['They laugh so hard they roll on the floor.', 'So I take a breath and I count to four.'],
         ['PLONK! PLONK! PLONK!', 'The ball is an apple that goes ka-donk!'],
         ['The goal is a tree, the coach is a frog.', 'PLONK goes the bus, and now it is a log!'],
         ['The whole town shakes, the sky turns pink.', 'PLONK again, before you blink!'],
         ['Now every kid wears a bowl like me.', 'Follow for more. PLONK! PLONK! PLONK!']]


def re_last(line):
    return line.split()[-1]


def rhyme(lines=LINES):
    return {'one_liner': 'He plonked the whole town', 'hashtags': ['plonko', 'plonk'], 'comment': 'What would you plonk?',
            'scenes': [{'id': f's{i + 1}', 'title': 'x', 'lines': list(ls), 'visual_intent': 'a street, the hero jumps'} for i, ls in enumerate(lines)]}


class Hero(unittest.TestCase):
    def good(self, **over):
        return {'name': 'Plonko', 'catchword': 'plonk', 'look': ROT['look'], 'power': ROT['power'], 'premise': ROT['premise'], **over}

    def test_a_new_hero_passes(self):
        self.assertIsNone(br.check_premise(self.good(), ['Why Does Gengar Hide in Your Shadow?']))

    def test_what_belongs_to_somebody_else_is_sent_back(self):
        for over in ({'catchword': 'huss', 'name': 'Hussy'}, {'catchword': 'skibidi'}, {'name': 'Lego Plonk'}, {'catchword': 'zoop', 'name': 'Zoopy'}):
            self.assertIn('invent a new word', br.check_premise(self.good(**over)) or '', over)

    def test_a_hero_or_catchword_of_an_earlier_video_is_sent_back(self):
        earlier = ['Why Can Only the Worthy Lift Thor\'s Hammer?', 'Plonko (PLONK): nobody lets him play', 'Plonko: Plonk Plonk Plonk!', 'Sir Wibbo: Wibb Wibb Wibb!']
        self.assertEqual(br.heroes_of(earlier), [('Plonko', 'PLONK'), ('Sir Wibbo', 'WIBB')])
        self.assertIn('earlier video', br.check_premise(self.good(), earlier))
        self.assertIn('earlier video', br.check_premise(self.good(name='Captain Zimm'), earlier), 'the catchword alone is enough')
        self.assertIn('earlier video', br.check_premise(self.good(name='Plonko Two', catchword='zimm'), earlier))
        self.assertIn('earlier video', br.check_premise(self.good(name='Zimmo', catchword='plon'), earlier), 'a catchword that sounds like one')
        self.assertIsNone(br.check_premise(self.good(name='Captain Zimm', catchword='zimm'), earlier), 'a word of a fact video is free')

    def test_a_catchword_is_one_short_word(self):
        for bad in ('plonk plonk', 'pl', 'plonkityplonk', 'pl0nk', ''):
            self.assertIn('catchword', br.check_premise(self.good(catchword=bad)), bad)

    def test_the_story_shape_takes_turns(self):
        made = []
        for _ in range(len(br.SHAPES) * 2):
            made.insert(0, {'genre': 'brainrot', 'shape': br.shape_for(made)[0]})
        names = [e['shape'] for e in reversed(made)]
        self.assertEqual(names[:len(br.SHAPES)], [s[0] for s in br.SHAPES])
        self.assertEqual(names[len(br.SHAPES):], names[:len(br.SHAPES)])
        self.assertEqual(br.shape_for([{'genre': 'ben10'}, {'genre': 'mcu'}])[0], br.SHAPES[0][0], 'the fandom videos before the trial do not count')

    def test_no_two_days_have_the_same_kind_of_hero_thing_or_power(self):
        days = [br.mix_for([{'genre': 'brainrot'}] * n) for n in range(60)]
        for a, b in zip(days, days[1:]):
            self.assertFalse([k for k in a if a[k] == b[k]], (a, b))
        for key, pool in (('kind', br.KINDS), ('item', br.ITEMS), ('power', br.POWERS)):
            self.assertEqual({d[key] for d in days[:len(pool)]}, set(pool), f'every {key} comes up before one comes twice')
        import lowpoly_words
        self.assertFalse([i for i in br.ITEMS if i not in lowpoly_words.SHAPES], 'the stage has a prop for every item')

    def test_the_hero_carries_the_thing_of_the_day_and_an_idea_by_hand_comes_first(self):
        self.assertIn('must name the clock', br.check_premise(self.good(), item='clock'))
        self.assertIsNone(br.check_premise(self.good(look=ROT['look'] + ' and a clock'), item='clock'))
        asked = []

        def ask(system, user, check, what):
            asked.append(user)
            return self.good(look='a small green robot with a clock on his head and a tail')
        with contextlib.redirect_stdout(io.StringIO()):
            rot = br.premise('', [], [], ask)
            br.premise('a penguin who freezes everything he sneezes at', [], [], ask)
        mix = br.mix_for([])
        self.assertIn(f'This time he is {mix["kind"]}', asked[0])
        self.assertIn(f'a {mix["item"]}', asked[0]); self.assertIn(mix['power'], asked[0])
        self.assertIn('The idea of this video is given', asked[1]); self.assertIn('a penguin who freezes everything he sneezes at', asked[1])
        self.assertNotIn('This time he is', asked[1])
        self.assertEqual((rot['catchword'], rot['shape'], rot['topic'][:15]), ('PLONK', 'outcast', 'Plonko (PLONK):'))


class Rhyme(unittest.TestCase):
    def test_a_rhyme_of_seven_couplets_passes(self):
        self.assertIsNone(br.check_script(rhyme(), ROT))

    def test_what_is_sent_back(self):
        short = [ls[:1] if i == 2 else ls for i, ls in enumerate(LINES)]
        no_chant = [['PLONK is what I say.', ls[1]] if i == 3 else ls for i, ls in enumerate(LINES)]
        no_follow = LINES[:-1] + [['Now every kid wears a bowl like me.', 'PLONK! PLONK! PLONK!']]
        brand = [['They play Roblox down my street.', ls[1]] if i == 1 else ls for i, ls in enumerate(LINES)]
        long = [['A bowl on my head and a grin so very wide for you all.', ls[1]] if i == 0 else ls for i, ls in enumerate(LINES)]
        for lines, part in ((short, 'exactly 2 lines'), (no_chant, 'three times in a row'), (no_follow, 'Follow for more'), (brand, 'does not belong'),
                            (long, 'words, a line is'), (LINES[:4], 'scenes, need 7')):
            self.assertIn(part, br.check_script(rhyme(lines), ROT) or '', part)

    def test_the_script_has_the_shape_the_stage_and_the_captions_read(self):
        with tempfile.TemporaryDirectory() as d:
            script = br.phase_script(ROT, d, lambda system, user, check, what: self.assertIsNone(check(rhyme())) or rhyme())
            self.assertTrue((Path(d) / 'phase1_script.json').is_file())
        self.assertEqual(script['title'], 'Plonko: Plonk Plonk Plonk!')
        self.assertEqual([s['id'] for s in script['scenes']], [f's{i}' for i in range(1, 8)])
        self.assertEqual((script['scenes'][0]['part'], script['scenes'][-1]['part']), ('hook', 'outro'))
        self.assertEqual(script['scenes'][3]['narration'], 'PLONK! PLONK! PLONK! The ball is an apple that goes ka-donk!')
        self.assertTrue(all(s['visual_intent'] and s['title'] and len(s['lines']) == 2 for s in script['scenes']))
        note = br.stage_note(script)
        self.assertIn('"PLONK!"', note)
        self.assertIn(ROT['look'], note)
        self.assertEqual(br.stage_note({'title': 'Why Ice Floats', 'scenes': []}), '', 'an explainer gets no note')


class OnTheBeat(unittest.TestCase):
    def test_a_run_of_catchwords_is_a_chant_and_the_rest_is_spoken(self):
        self.assertEqual(br.pieces('PLONK! PLONK! PLONK!', 'plonk'), [('chant', ['PLONK!', 'PLONK!', 'PLONK!'])])
        self.assertEqual(br.pieces('Follow for more. PLONK! PLONK! PLONK!', 'plonk'), [('say', 'Follow for more.'), ('chant', ['PLONK!', 'PLONK!', 'PLONK!'])])
        self.assertEqual(br.pieces('I shout PLONK and the big kids hide!', 'plonk'), [('say', 'I shout PLONK and the big kids hide!')])

    def test_every_line_starts_on_a_beat_and_a_chant_falls_on_beat_after_beat(self):
        beat_s = 0.5
        step = br.chant_step(0.4, beat_s)
        self.assertEqual(step, 0.5)
        self.assertEqual(br.chant_step(0.2, beat_s), 0.25, 'a short word is shouted twice a beat')
        clips = [[(2.3, None), (1.9, None)], [(0.4, None), (0.38, step), (0.36, step), (2.1, None)]]
        spots, end, total = br.lay_out(clips, beat_s)
        flat = [x for row in spots for x in row]
        said = [flat[i] for i in (0, 1, 2, 5)]
        for s, _ in said:
            self.assertAlmostEqual(s / beat_s, round(s / beat_s), 6, f'{s} is not on a beat')
        self.assertEqual(flat[0][0], beat_s, 'the first beat is the opening hit')
        self.assertEqual([round(b[0] - a[0], 4) for a, b in zip(flat[2:4], flat[3:5])], [0.5, 0.5])
        for (_, e), (s, _) in zip(flat, flat[1:]):
            self.assertGreaterEqual(s, e - 1e-6, 'two clips on top of each other')
        self.assertGreaterEqual(end, flat[-1][1])
        self.assertAlmostEqual(end / beat_s, round(end / beat_s), 6)
        self.assertEqual(total, end + br.TAIL)


@unittest.skipUnless(beat, 'numpy is not installed here')
class Beat(unittest.TestCase):
    def test_the_same_reel_always_has_the_same_beat_and_another_reel_another(self):
        self.assertTrue(np.array_equal(beat.track(6, 'plonko/plonk'), beat.track(6, 'plonko/plonk')))
        plans = {json.dumps(beat.plan(f'hero{i}'), sort_keys=True) for i in range(12)}
        self.assertGreater(len(plans), 8)
        for i in range(12):
            p = beat.plan(f'hero{i}')
            self.assertIn(p['bpm'], beat.TEMPOS); self.assertIn(p['groove'], beat.GROOVES); self.assertEqual(len(p['riff']), 16)

    def test_it_is_as_long_as_the_reel_stops_on_the_last_beat_and_hits_on_the_catchword(self):
        x = beat.track(10.0, 'plonko/plonk', end=8.0)
        self.assertEqual(len(x), 10 * beat.SR)
        self.assertLessEqual(float(np.abs(x).max()), 1.0)
        self.assertLess(beat.rms(x[int(9.3 * beat.SR):]), 0.01, 'the last hit has rung out before the reel ends')
        self.assertGreater(beat.rms(x[int(8.0 * beat.SR):int(8.3 * beat.SR)]), beat.rms(x[int(4.0 * beat.SR):int(8.0 * beat.SR)]), 'the closing hit')
        quiet, loud = beat.track(6.0, 'plonko/plonk'), beat.track(6.0, 'plonko/plonk', hits=[3.1])
        a, b = int(3.1 * beat.SR), int(3.3 * beat.SR)
        self.assertGreater(beat.rms(loud[a:b] - quiet[a:b] * (np.abs(loud).max() / np.abs(quiet).max())), 0.01)

    def test_the_music_gives_way_under_the_voice(self):
        n = 6 * beat.SR
        t = np.arange(n) / beat.SR
        voice = np.where((t > 2) & (t < 4), np.sin(2 * np.pi * 300 * t) * (0.5 + 0.5 * np.sin(2 * np.pi * 4 * t)), 0.0)
        music = beat.track(6.0, 'plonko/plonk')
        y = beat.mix(voice, music)
        self.assertEqual(len(y), n)
        self.assertLess(float(np.abs(y).max()), 0.85)
        alone, under = y[int(0.5 * beat.SR):int(1.5 * beat.SR)], (y - beat.mix(voice, music * 0))[int(2.5 * beat.SR):int(3.5 * beat.SR)]
        self.assertLess(beat.rms(beat.heard(under)), 0.7 * beat.rms(beat.heard(alone)))

    def test_the_voice_of_a_rhyme_is_laid_on_its_beat(self):
        """make_voice with the speech stubbed: 0.3 s of tone for every word."""
        def clip(text, voice, mp3, sr, catch='', keep=0.06):
            words = text.split()
            x = np.sin(2 * np.pi * 220 * np.arange(int(0.3 * sr * len(words))) / sr) * 0.3
            return x, [{'w': w, 's': 0.3 * i, 'e': 0.3 * i + 0.25} for i, w in enumerate(words)]
        with tempfile.TemporaryDirectory() as d, mock.patch.object(br, '_clip', clip), contextlib.redirect_stdout(io.StringIO()):
            script = br.phase_script(ROT, d, lambda system, user, check, what: rhyme())
            timing = br.make_voice(script, 'voice', d)
            with wave.open(str(Path(d) / 'audio' / 'voice.wav')) as w:
                seconds, rate = w.getnframes() / w.getframerate(), w.getframerate()
            saved = json.loads((Path(d) / 'timing.json').read_text(encoding='utf-8'))
        self.assertEqual(saved, timing)
        self.assertEqual(rate, beat.SR)
        self.assertAlmostEqual(seconds, timing['total'], 2)
        b, sc = 60.0 / timing['music']['bpm'], timing['scenes']
        self.assertEqual([s['id'] for s in sc], [f's{i}' for i in range(1, 8)])
        self.assertEqual(sc[0]['start'], 0.0)
        for prev, cur in zip(sc, sc[1:]):
            self.assertEqual(prev['end'], cur['start'])
            self.assertAlmostEqual(cur['start'], round(cur['start'] / b) * b, delta=0.002, msg='a scene cuts on a beat')
        self.assertEqual(sc[-1]['end'], timing['total'])
        for s in sc:
            self.assertEqual(s['voice_start'], s['words'][0]['s'])
            self.assertTrue(all(s['start'] <= w['s'] < w['e'] <= s['end'] + 0.05 for w in s['words']), s['id'])
            self.assertEqual(' '.join(w['w'] for w in s['words']), next(x['narration'] for x in script['scenes'] if x['id'] == s['id']))
        hits = timing['music']['hits']
        self.assertEqual(len(hits), 9)
        chant = [w['s'] for w in sc[3]['words'][:3]]
        step = br.chant_step(0.3, b)
        for x, y in zip(chant, chant[1:]):
            self.assertAlmostEqual(y - x, step, delta=0.002, msg='the chant falls on beat after beat')
        self.assertGreater(timing['total'], 20); self.assertLess(timing['total'], 60)
        # the captions: no phrase runs from one line of the rhyme into the next, and they follow each other without a hole
        import lowpoly, speech
        ends = [w['w'] for s in sc for w in s['words'] if w.get('br')]
        self.assertEqual(ends, [re_last(x) for s in script['scenes'] for x in s['lines']])
        caps = lowpoly.captions_of(sc)
        self.assertFalse([c for c in caps if any(w.get('br') for w in c['words'][:-1])])
        self.assertEqual(' '.join(w['w'] for c in caps for w in c['words']), ' '.join(s['narration'] for s in script['scenes']))
        self.assertTrue(all(a['e'] <= b['s'] + 1e-6 for a, b in zip(caps, caps[1:])))
        plain = [{'words': [{k: v for k, v in w.items() if k != 'br'} for w in s['words']]} for s in sc]
        self.assertEqual(lowpoly.captions_of(plain), speech.phrases([w for s in plain for w in s['words']], max_chars=18), 'an explainer is captioned as before')


class Wiring(unittest.TestCase):
    def test_the_workflow_runs_the_trial_and_a_variable_ends_it(self):
        text = (ROOT / '.github' / 'workflows' / 'generate-fact-video.yml').read_text(encoding='utf-8').replace('\r\n', '\n')
        self.assertIn("GENRE: ${{ (github.event_name == 'schedule' || inputs.auto) && (vars.FACT_GENRE || 'brainrot') || inputs.genre || 'brainrot' }}", text)
        self.assertIn('        default: brainrot\n        options: [brainrot, fandom, pokemon, ben10, mcu, science, auto]\n', text)
        self.assertIn('"numpy>=1.26,<3"', text, 'the beat needs numpy on the runner')
        self.assertIn('name: Script, storyboard, SVG scenes, voice, render\n', text, 'pipeline/published_today.py finds the video by this job name')

    def test_the_stage_director_is_told_about_the_hero(self):
        import lowpoly
        script = {'title': 'T', 'hero': ROT, 'scenes': [{'id': 's1', 'part': 'hook', 'narration': 'PLONK!', 'visual_intent': 'he jumps'}]}
        plain = lowpoly.plan_prompt(script, 'topic')[1]
        with_note = lowpoly.plan_prompt(script, 'topic', br.stage_note(script))[1]
        self.assertNotIn('comic rhyme', plain)
        self.assertIn('comic rhyme', with_note)
        self.assertTrue(with_note.endswith(plain[plain.index('Write the stage plan'):]))

    def test_the_hashtags_of_the_lane(self):
        self.assertEqual(social.niche_of('brainrot'), 'brainrot')
        yt, ig = social.tag_lists(['#plonko', '#plonk'], 'brainrot')
        self.assertEqual(ig[:3], ['#reels', '#plonko', '#plonk'])
        self.assertIn('#brainrot', ig)
        self.assertLessEqual(len(ig), social.IG_MAX)
        self.assertEqual(len(social.TRENDING['brainrot']), len(set(social.TRENDING['brainrot'])))

    def run_main(self, hero):
        """make_video.main() --genre brainrot with Meta AI, the voice and the stage stubbed; `hero` is what premise() does."""
        import make_video as mv
        made = {}

        def video(a, script, out, genre):
            made.update(genre=genre, topic=a.topic, hero=script.get('hero'))
            return {'total': 30.0}
        fact = {'title': 'Why Does Eevee Evolve?', 'scenes': [{'id': 's1', 'part': 'hook', 'title': 't', 'narration': 'Why?', 'visual_intent': 'v'}]}
        with tempfile.TemporaryDirectory() as d:
            argv = ['make_video.py', '--genre', 'brainrot', '--format', 'short', '--style', 'lowpoly', '--out', d]
            with mock.patch.object(sys, 'argv', argv), mock.patch.dict(os.environ, {}, clear=False), \
                    mock.patch.object(br, 'premise', hero), mock.patch.object(br, 'phase_script', lambda rot, out, ask: {'title': br.title_of(rot), 'hero': rot, 'scenes': fact['scenes']}), \
                    mock.patch.object(mv, 'pick_topic', lambda avoid, notes, genre: 'Why Does Eevee Evolve?'), mock.patch.object(mv, 'phase_script', lambda *a, **k: fact), \
                    mock.patch.object(mv, 'lowpoly_video', video), contextlib.redirect_stdout(io.StringIO()) as out:
                os.environ.pop('GITHUB_OUTPUT', None)
                mv.main()
        return made, out.getvalue()

    def test_a_brainrot_run_makes_a_rhyme(self):
        made, _ = self.run_main(lambda idea, avoid, entries, ask: dict(ROT))
        self.assertEqual((made['genre'], made['topic'], made['hero']['catchword']), ('brainrot', ROT['topic'], 'PLONK'))

    def test_without_a_usable_rhyme_the_days_video_is_a_fandom_one(self):
        def no_hero(idea, avoid, entries, ask):
            raise SystemExit('hero: no usable answer from Meta AI (catchword must be ONE made-up word)')
        made, log = self.run_main(no_hero)
        self.assertIn(made['genre'], ('pokemon', 'ben10', 'mcu'))
        self.assertIsNone(made['hero'])
        self.assertIn('::warning::no brainrot rhyme today', log)

    def test_expired_cookies_stop_the_run_as_before(self):
        def logged_out(idea, avoid, entries, ask):
            raise SystemExit('Meta AI cookies expired: refresh META_AI_DATR / META_AI_ECTO_1_SESS')
        with self.assertRaises(SystemExit):
            self.run_main(logged_out)


if __name__ == '__main__':
    unittest.main()
