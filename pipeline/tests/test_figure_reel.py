"""The stick-figure engine of the stickman reel: pipeline/stick/generate_figure_reel.py (caption words from the voice's
word times, what a shot may not use, what the engine's report on a shot list means), the word times pipeline/tts.py
keeps for it, and the sound made from the cues (.github/skills/stick-figure/engine/tools/audio.py).

    python -B -m unittest pipeline.tests.test_figure_reel -v     (from the repository root)

No browser here: the report a headless Chrome run gives is written out by hand.
"""
import copy, importlib.util, sys, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'pipeline'))
sys.path.insert(0, str(ROOT / 'pipeline' / 'stick'))
import generate_figure_reel as f  # noqa: E402
import tts  # noqa: E402

KIT = ROOT / '.github' / 'skills' / 'stick-figure'
NARR = {'duration': 17.5, 'lines': [
    {'i': 0, 'text': 'Have you ever wondered which planet spins backwards?', 't0': 0.1, 't1': 3.0, 'para': True},
    {'i': 1, 'text': 'Do you know which one it is?', 't0': 3.4, 't1': 5.5, 'para': True},
    {'i': 2, 'text': 'It is Venus!', 't0': 6.0, 't1': 7.5, 'para': True},
    {'i': 3, 'text': 'A day there is longer than a year.', 't0': 8.0, 't1': 11.0, 'para': True},
    {'i': 4, 'text': 'It turns the other way round.', 't0': 11.5, 't1': 14.0, 'para': True},
    {'i': 5, 'text': 'Follow for more.', 't0': 14.5, 't1': 16.0, 'para': True}]}
OBJS = [{'name': 'planet', 'draw': 'an orange planet with soft bands'}, {'name': 'clock', 'draw': 'a round wall clock with two hands'}]
BOUNDS = [(0, 3.2), (3.2, 5.8), (5.8, 7.8), (7.8, 11.2), (11.2, 14.2), (14.2, 17.5)]
BG = {'kind': 'bg', 'name': 'bgMeadow', 'box': None, 'o': {}}


def host(x=800):
    return {'kind': 'figure', 'name': 'person', 'box': [x - 84, 812, x + 84, 1215], 'head': [x - 80, 814, x + 80, 974], 's': 420}


def obj(name, x=330, y=640, w=440, known=True):
    h = int(w * .36)
    return {'kind': 'obj', 'name': name, 'box': [x - h, y - h, x + h, y + h], 'w': w, 'known': known}


def txt(s, x=540, y=300, w=520, h=90):
    return {'kind': 'text', 'name': s, 'box': [x - w // 2, y - h // 2, x + w // 2, y + h // 2]}


# a reel that is in order: the host through the intro and at the end, two shots without it, every object large once
GOOD = [[BG, txt('EVER WONDERED?'), obj('planet'), host()], [BG, obj('planet'), host()], [BG, txt('VENUS!'), obj('planet'), host()],
        [BG, obj('clock', 540, 700, 600)], [BG, obj('planet', 540, 700, 600)], [BG, txt('Follow', 540, 540, 300), host(540)]]


def report(per_shot, bounds=BOUNDS, n=5):
    """What render.js check reports for shots that draw these items: a list a shot, or a function of the sample number."""
    shots = [{'start': a, 'end': b, 'tr': 'whip', 'draws': True} for a, b in bounds]
    samples = [{'i': i, 't': round(a + (b - a) * (k + .5) / n, 2), 'ms': 40, 'error': None,
                'items': copy.deepcopy(per_shot[i](k) if callable(per_shot[i]) else per_shot[i])} for i, (a, b) in enumerate(bounds) for k in range(n)]
    return {'errors': [], 'total': bounds[-1][1], 'shots': shots, 'sfx': [], 'objects': [o['name'] for o in OBJS], 'undrawn': [], 'samples': samples,
            'motion': [{'i': i, 'sdA': 40.0, 'sdB': 41.0, 'pct': 6.0} for i in range(len(bounds))]}


def faults(per_shot, **kw):
    errs, layout = f.check_report(report(per_shot, **kw), NARR, OBJS)
    return errs, layout


def swap(i, items):
    return [items if k == i else s for k, s in enumerate(GOOD)]


class CaptionWords(unittest.TestCase):
    def test_the_voices_own_word_times_are_used(self):
        L = {'i': 2, 'text': 'It is Venus!', 't0': 6.0, 't1': 7.5, 'words': [['it', 6.0, 6.2], ['is', 6.25, 6.4], ['venus', 6.5, 7.4]]}
        self.assertEqual(f.line_words(L), [('It', 6.0, 6.25), ('is', 6.25, 6.5), ('Venus!', 6.5, 7.5)])

    def test_a_word_the_voice_has_no_time_for_is_placed_between_its_neighbours(self):
        L = {'i': 0, 'text': 'It weighs 500 tonnes now', 't0': 1.0, 't1': 4.0, 'words': [['it', 1.0, 1.2], ['weighs', 1.3, 1.8], ['five', 2.0, 2.3], ['hundred', 2.3, 2.7], ['tonnes', 2.9, 3.4], ['now', 3.5, 3.9]]}
        got = f.line_words(L)
        self.assertEqual([w for w, _, _ in got], ['It', 'weighs', '500', 'tonnes', 'now'])
        self.assertTrue(1.3 < got[2][1] < 2.9, got)                      # "500" between "weighs" and "tonnes"
        self.assertEqual([s for _, s, _ in got], sorted(s for _, s, _ in got))

    def test_a_line_without_word_times_is_spread_by_length(self):
        got = f.line_words({'i': 0, 'text': 'a hippopotamus yawns', 't0': 2.0, 't1': 5.0})
        self.assertEqual(got[0][1], 2.0)
        self.assertLess(got[1][1] - got[0][1], got[2][1] - got[1][1])    # the long word takes longer
        self.assertLessEqual(got[-1][2], 5.0)

    def test_the_engine_gets_every_word_once_in_order(self):
        ws = f.caption_words(NARR)
        self.assertEqual(len(ws), sum(len(L['text'].split()) for L in NARR['lines']))
        self.assertEqual([w['s'] for w in ws], sorted(w['s'] for w in ws))
        self.assertEqual(ws[0], {'w': 'Have', 's': 0.1, 'e': ws[1]['s'], 'line': 0})


class WhatAShotMayUse(unittest.TestCase):
    SHOT = "SHOTS.push({ start: 0, end: 3, tr: 'cut', draw(ctx, lt, t) { bgSky(ctx, t, drift(t, lt)); %s } });\n"

    def test_the_example_is_clean(self):
        src = (KIT / 'example' / 'shots.js').read_text(encoding='utf-8')
        self.assertEqual(f.static_check(src), [])
        self.assertIn('window.SHOTS.push(...SHOTS)', f.wrap_shots(src))

    def test_the_page_the_network_the_clock_and_chance_are_refused(self):
        for bad, said in (("fetch('https://x.y')", '`fetch`'), ("document.title = 'x'", '`document`'), ('const n = Date.now()', '`Date`'),
                          ('const r = Math.random()', 'Math.random()'), ("ctx.filter = 'blur(5px)'", 'ctx.filter'), ('setTimeout(() => 1, 5)', '`setTimeout`')):
            errs = f.static_check(self.SHOT % bad)
            self.assertTrue(any(said in e for e in errs), (bad, errs))

    def test_a_word_in_a_string_or_a_comment_is_not_code(self):
        self.assertEqual(f.static_check(self.SHOT % "label(ctx, 'location: document', 540, 300); // fetch the import"), [])
        self.assertEqual(f.static_check(self.SHOT % "const o = { location: 3 }; big(ctx, 'DATE', 1, 2);"), [])

    def test_shots_is_not_declared_again(self):
        self.assertTrue(any('do not declare SHOTS' in e for e in f.static_check('const SHOTS = [];\n' + self.SHOT % '')))
        self.assertTrue(any('no `SHOTS.push' in e for e in f.static_check('const a = 1;')))


class Report(unittest.TestCase):
    def test_a_reel_in_order_passes(self):
        self.assertEqual(faults(GOOD), ([], []))

    def test_the_shots_tile_the_narration(self):
        errs, _ = faults(GOOD, bounds=[(0, 3.2), (3.4, 5.8), (5.8, 7.8), (7.8, 11.2), (11.2, 14.2), (14.2, 17.0)])
        self.assertTrue(any('shot 1 ends at 3.2 and shot 2 starts at 3.4' in e for e in errs), errs)
        self.assertTrue(any('must end at TOTAL = 17.5' in e for e in errs), errs)

    def test_a_shot_that_throws_is_slow_flat_or_still_is_sent_back(self):
        rep = report(GOOD)
        rep['samples'][7]['error'] = 'ReferenceError: sparkel is not defined (shots.js line 12)'
        for sm in rep['samples'][15:20]:
            sm['ms'] = 900
        rep['motion'][4].update(pct=0.1)
        rep['motion'][5].update(sdA=2.0)
        errs, _ = f.check_report(rep, NARR, OBJS)
        for said in ('shot 2 throws at', 'shot 4 takes 900 ms a frame', 'shot 5 does not move', 'shot 6 is a flat colour'):
            self.assertTrue(any(said in e for e in errs), (said, errs))

    def test_the_host_is_in_the_intro_and_at_the_end_and_not_everywhere(self):
        errs, _ = faults(swap(1, [BG, obj('planet')]))
        self.assertTrue(any('shot 2 (3.2-5.8 s) is part of the intro' in e for e in errs), errs)
        errs, _ = faults(swap(5, [BG, txt('Follow', 540, 540, 300)]))
        self.assertTrue(any('is the last shot and needs the host' in e for e in errs), errs)
        errs, _ = faults([s + ([] if host() in s else [host(900)]) for s in GOOD])
        self.assertTrue(any('the host is in every shot' in e for e in errs), errs)

    def test_the_intro_does_not_give_the_answer_away(self):
        errs, _ = faults(swap(0, [BG, txt('VENUS?'), obj('planet'), host()]))
        self.assertTrue(any('shot 1 is asked before the answer and already shows "VENUS?"' in e for e in errs), errs)
        self.assertEqual(faults(swap(2, [BG, txt('VENUS!'), obj('planet'), host()]))[0], [])     # the answer shot says it
        errs, _ = faults(swap(1, [BG, obj('venus'), host()]))
        self.assertTrue(any('already shows "venus"' in e for e in errs), errs)
        self.assertEqual(faults(swap(1, [BG, dict(obj('venus'), hidden=True), host()])), ([], []))   # as a silhouette it tells nothing

    def test_the_answers_picture_is_known_without_its_name(self):
        # "which country ...?" / the Swiss flag: no word of it is a word of the answer. The writer marks it, ...
        marked = [dict(OBJS[0]), dict(OBJS[1], answer=True)]
        early = swap(1, [BG, obj('clock'), host()])
        errs, _ = f.check_report(report(early), NARR, marked)
        self.assertTrue(any('shot 2 is asked before the answer and already shows "clock"' in e and 'sil: true' in e for e in errs), errs)
        self.assertEqual(faults(early)[0], [])                                   # unmarked and beside the point: fine
        # ... and when it does not, the one thing the answer shot shows is taken for it, unless the questions named it
        alone = swap(2, [BG, txt('VENUS!'), obj('clock'), host()])
        self.assertEqual(faults(alone)[0], [])                                   # shown at the answer only
        both = [s if k != 1 else [BG, obj('clock'), host()] for k, s in enumerate(alone)]
        errs, _ = faults(both)
        self.assertTrue(any('already shows "clock"' in e for e in errs), errs)
        self.assertEqual(faults(GOOD)[0], [])                                    # the planet is what the question asks about

    def test_words_of_one_family(self):
        self.assertTrue(f.akin('india', 'indian') and f.akin('japan', 'japanese') and f.akin('horse', 'horses'))
        self.assertFalse(f.akin('sun', 'sunday') or f.akin('cloud', 'clock'))

    def test_objects_are_listed_shown_and_shown_large(self):
        errs, _ = faults(swap(3, [BG, obj('clock', 540, 700, 200)]))
        self.assertTrue(any('"clock" is never shown wider than 200 px' in e for e in errs), errs)
        errs, _ = faults(swap(3, [BG, obj('tree', 540, 700, 600, known=False)]))
        self.assertTrue(any('drawObj(ctx, "tree", ...) is not in objects.json' in e for e in errs), errs)
        self.assertTrue(any('"clock" is never shown' in e for e in errs), errs)

    def test_words_on_screen_are_short(self):
        errs, _ = faults(swap(3, [BG, obj('clock', 540, 700, 600), txt('A day there is longer than a year', 540, 300, 900)]))
        self.assertTrue(any('on-screen words are 1 to 3' in e for e in errs), errs)

    def test_nothing_stands_in_the_captions_or_off_the_frame(self):
        _, layout = faults(swap(3, [BG, obj('clock', 540, 700, 600), txt('243 days', 540, 1300, 400)]))
        self.assertEqual(len(layout), 1, layout)
        self.assertIn('shot 4: the words "243 days" reaches down to y 1345, into the captions', layout[0])
        _, layout = faults(swap(4, [BG, obj('planet', 980, 700, 600)]))
        self.assertTrue(any('"planet" reaches from x 764 to x 1196' in e for e in layout), layout)

    def test_nothing_rests_on_the_hosts_head_or_on_another_thing(self):
        _, layout = faults(swap(2, [BG, txt('VENUS!', 800, 900), obj('planet'), host()]))
        self.assertTrue(any('the host\'s head and the words "VENUS!" are drawn on top of each other' in e for e in layout), layout)
        _, layout = faults(swap(3, [BG, obj('clock', 540, 700, 600), obj('planet', 600, 760, 500)]))
        self.assertTrue(any('"clock" and "planet" are drawn on top of each other' in e for e in layout), layout)

    def test_a_thing_that_flies_past_another_is_fine(self):
        fly = lambda k: [BG, obj('clock', 540, 700, 600), txt('243', 200 + k * 220, 700, 200)]      # crosses the clock in one sample of five
        self.assertEqual(faults(swap(3, fly)), ([], []))

    def test_small_copies_are_not_compared(self):
        row = [BG, obj('clock', 540, 500, 600)] + [obj('planet', 200 + i * 60, 1000, 90) for i in range(12)]
        self.assertEqual(faults(swap(3, row)), ([], []))


class SoundCues(unittest.TestCase):
    def test_what_the_mixer_cannot_place_is_left_out(self):
        cues, dropped = f.clean_sfx([['pop', 1.2, .35], ['kaboom', 2, .5], ['stamp', 99, .8], ['ding', 3, 7], ['tick', 0.5], 'x'], 17.5)
        self.assertEqual(cues, [['tick', 0.5, 0.4], ['pop', 1.2, 0.35], ['ding', 3.0, 1.0]])
        self.assertEqual(len(dropped), 3)

    def test_the_mix_has_the_length_of_the_reel_and_is_not_silent(self):
        try:
            import numpy as np
            spec = importlib.util.spec_from_file_location('figure_audio', KIT / 'engine' / 'tools' / 'audio.py')
            audio = importlib.util.module_from_spec(spec); spec.loader.exec_module(audio)
        except ImportError as e:
            self.skipTest(f'numpy / scipy are not installed here ({e})')
        cues = {'total': 8.0, 'answer': 2.5, 'shots': [{'start': 0, 'end': 2.5, 'tr': 'whip'}, {'start': 2.5, 'end': 5, 'tr': 'whip'}, {'start': 5, 'end': 8, 'tr': 'cut'}],
                'sfx': [['pop', .5, .35], ['stamp', 2.5, .8]]}
        out = audio.mix(np.zeros(audio.SR * 6), cues)
        self.assertEqual(len(out), int(8.05 * audio.SR))
        self.assertLessEqual(float(abs(out).max()), 0.9)
        self.assertGreater(float(abs(out[int(2.5 * audio.SR):int(3 * audio.SR)]).max()), 0.1)      # the stamp is heard


class BothEnginesAreWired(unittest.TestCase):
    def test_every_engine_step_of_the_workflow_belongs_to_one_engine(self):
        wf = (ROOT / '.github' / 'workflows' / 'generate-stickman-reel.yml').read_text(encoding='utf-8')
        self.assertIn("ENGINE: ${{ (github.event_name == 'schedule' || inputs.auto) && (vars.STICKMAN_ENGINE || 'stick-figure') || inputs.engine || 'stick-figure' }}", wf)
        for step in ('Prepare project assets (fonts, sfx, voice, rms)', 'Place fact files', 'Render with Remotion (headless Chrome)'):
            self.assertIn(f"- name: {step}\n        if: env.ENGINE == 'classic'\n", wf.replace('\r\n', '\n'))
        self.assertIn("- name: Render with the stick-figure engine (headless Chrome workers)\n        if: env.ENGINE != 'classic'\n", wf.replace('\r\n', '\n'))
        for script in ('generate_stick_reel.py', 'generate_figure_reel.py', 'render_figure_reel.py', 'make_thumb.py', 'make_figure_thumb.py'):
            self.assertIn(f'pipeline/stick/{script}' if 'thumb' not in script else script, wf)
        # the render and publish jobs follow the engine the author job settled on (a retry after a failed run is classic)
        self.assertEqual(wf.count('ENGINE: ${{ needs.author.outputs.engine }}'), 2)
        self.assertEqual(wf.count('KIT: ${{ needs.author.outputs.kit }}'), 2)


class VoiceWordTimes(unittest.TestCase):
    def test_every_word_goes_to_its_line(self):
        lines = [{'text': 'It is Venus!'}, {'text': 'A day there is long.'}]
        words = [(0.1, 0.2, 'It'), (0.2, 0.3, 'is'), (0.3, 0.8, 'Venus'), (1.2, 1.3, 'A'), (1.3, 1.6, 'day'), (1.6, 1.8, 'there'), (1.8, 1.9, 'is'), (1.9, 2.3, 'long')]
        got = tts.words_by_line(words, lines)
        self.assertEqual([[w for _, _, w in ws] for ws in got], [['it', 'is', 'venus'], ['a', 'day', 'there', 'is', 'long']])

    def test_the_trim_keeps_what_it_kept_before(self):
        import array
        pcm = array.array('h', [0] * 5000 + [900] * 3000 + [0] * 9000).tobytes()
        i, j = tts.trim_span(pcm)
        self.assertEqual((i, j), (5000 - tts.SR // 20, 8000 + tts.SR // 10))
        self.assertEqual(tts.trim_silence(pcm), pcm[i * 2:j * 2])


if __name__ == '__main__':
    unittest.main()
