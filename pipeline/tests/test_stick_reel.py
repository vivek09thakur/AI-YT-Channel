"""pipeline/stick/generate_stick_reel.py: the objects a stickman reel shows (objects.json against the scenes, an LLM's SVG
drawing made safe for the kit) and where the host has to be.

    .venv\\Scripts\\python -m unittest pipeline.tests.test_stick_reel -v     (from the repository root)
"""
import sys, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'pipeline' / 'stick'))
import generate_stick_reel as g  # noqa: E402
import pick_fact as pf  # noqa: E402
import jsexpr as j  # noqa: E402

NARR = {'duration': 12.0, 'lines': [{'i': i, 'text': 'x', 't0': 3.0 * i, 't1': 3.0 * i + 2.5} for i in range(4)]}
OBJECTS = '[{"name": "koala", "draw": "a grey koala hugging a brown branch, big round ears"}, {"name": "leaf", "draw": "a long green eucalyptus leaf with a midrib"}]'


def scenes(*bodies):
    """A scenes.tsx with one 3-second scene per body."""
    comps = ''.join(f'const S{i}: React.FC<SP> = ({{ t0, dur }}) => (\n  <Stage dur={{dur}}>{b}</Stage>\n);\n' for i, b in enumerate(bodies))
    rows = ''.join(f'  {{ s: {3.0 * i}, e: {3.0 * (i + 1)}, C: S{i} }},\n' for i in range(len(bodies)))
    return "import React from 'react';\n" + comps + 'export const SCENES: { s: number; e: number; C: React.FC<SP> }[] = [\n' + rows + '];\n'


# the host on the left, the objects on the right: nothing across the host
HOST, KOALA, LEAF = '<Stick x={120} y={GROUND} />', '<Obj name="koala" x={385} y={400} w={280} />', "<Obj name='leaf' x={385} y={400} />"


class Objects(unittest.TestCase):
    def test_every_object_is_shown_and_every_obj_is_listed(self):
        objs, errs = g.check_objects(OBJECTS, scenes(HOST + KOALA, LEAF, HOST))
        self.assertEqual([o['name'] for o in objs], ['koala', 'leaf'])
        self.assertEqual(errs, [])
        _, errs = g.check_objects(OBJECTS, scenes(HOST + KOALA, '<Obj name="tree" x={1} y={1} />', HOST))
        self.assertTrue(any('"tree"> is not in objects.json' in e for e in errs), errs)
        self.assertTrue(any('"leaf" is never shown' in e for e in errs), errs)

    def test_an_obj_needs_a_literal_name(self):
        _, errs = g.check_objects(OBJECTS, scenes(HOST + KOALA + LEAF, '<Obj name={which} x={1} y={1} />', HOST))
        self.assertTrue(any('literal name' in e for e in errs), errs)

    def test_an_object_is_shown_large_at_least_once(self):
        small = scenes(HOST + '<Obj name="koala" x={400} y={300} w={150} />', "<Obj name='leaf' x={270} y={400} w={90} />" + LEAF, HOST)
        _, errs = g.check_objects(OBJECTS, small)
        self.assertEqual(len(errs), 1, errs)   # the leaf has a full-size copy
        self.assertTrue(errs[0].startswith('scenes.tsx: "koala" is never shown larger than w=150'), errs)

    def test_a_comment_is_not_an_object(self):
        _, errs = g.check_objects(OBJECTS, scenes(HOST + KOALA, '{/* an <Obj> has the scene to itself */}' + LEAF, HOST + ' // no <Obj> here'))
        self.assertEqual(errs, [])

    def test_names_and_count_are_checked(self):
        _, errs = g.check_objects('[{"name": "Koala Bear", "draw": "a grey koala hugging a branch"}]', scenes(HOST))
        self.assertTrue(any('lists 1 objects' in e for e in errs), errs)
        self.assertTrue(any("'Koala Bear' must be lowercase" in e for e in errs), errs)
        self.assertEqual(g.check_objects('{"name": "koala"}', '')[1], ['objects.json must be a JSON list of { "name": "...", "draw": "..." } entries'])


class Drawing(unittest.TestCase):
    SVG = ('Here it is:\n```svg\n<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 400">'
           '<defs><linearGradient id="fur"><stop offset="0" stop-color="#999"/></linearGradient></defs>'
           '<rect width="400" height="400" fill="#fff"/><script>alert(1)</script><text x="9" y="9">KOALA</text>'
           '<ellipse cx="200" cy="230" rx="110" ry="130" fill="url(#fur)" stroke="#141414" onclick="x()"/>'
           '<circle cx="120" cy="110" r="50" fill="#9AA3AF"/><circle cx="280" cy="110" r="50" fill="#9AA3AF"/>'
           '<ellipse cx="200" cy="200" rx="30" ry="40" fill="#141414"/></svg>\n```')

    def test_only_the_drawing_is_kept_and_its_ids_are_its_own(self):
        inner, err = g.clean_object(self.SVG, 'koala')
        self.assertIsNone(err)
        for gone in ('<svg', '<script', '<text', 'onclick', 'xmlns', 'width="400"'):
            self.assertNotIn(gone, inner)
        self.assertIn('id="o-koala-fur"', inner)
        self.assertIn('fill="url(#o-koala-fur)"', inner)
        self.assertIn('stroke="#141414"', inner)   # a colour is not taken for an id

    def test_another_view_box_is_fitted_into_the_box(self):
        svg = '<svg viewBox="0 0 100 50"><circle cx="10" cy="10" r="5"/><circle cx="30" cy="10" r="5"/><rect x="1" y="1" width="9" height="9"/><path d="M0 0 L5 5"/></svg>'
        inner, err = g.clean_object(svg, 'bus')
        self.assertIsNone(err)
        self.assertTrue(inner.startswith('<g transform="translate(0.00,100.00) scale(4.0000)">'), inner[:70])

    def test_a_reply_that_is_no_drawing_is_rejected(self):
        self.assertEqual(g.clean_object('I cannot draw that.', 'x')[1], 'no <svg> ... </svg> in the reply')
        self.assertIn('only 1 shapes', g.clean_object('<svg viewBox="0 0 400 400"><rect width="400" height="400"/><circle r="9"/></svg>', 'x')[1])
        self.assertIn('not well-formed', g.clean_object('<svg><circle></svg>', 'x')[1])

    def test_the_written_module_holds_every_object(self):
        objs = [{'name': 'koala', 'draw': 'd1'}, {'name': 'leaf', 'draw': 'd2'}]
        ts = g.objects_ts(objs, {('koala', 'd1'): '<circle r="1" fill="#fff"/>', ('leaf', 'd2'): g.name_card('leaf')})
        self.assertEqual(g.declared_objects(ts), ['koala', 'leaf'])
        self.assertIn('>LEAF</text>', ts)


class Host(unittest.TestCase):
    def test_the_host_opens_and_closes_and_may_be_absent_between(self):
        self.assertEqual(g.check_scenes(scenes(HOST + KOALA, KOALA, '<Planet x={270} y={400} />', HOST), NARR), [])
        errs = g.check_scenes(scenes(KOALA, HOST, HOST, KOALA), NARR)
        self.assertTrue(any('S0 is the hook scene and needs the host' in e for e in errs), errs)
        self.assertTrue(any('S3 is the closing scene and needs the host' in e for e in errs), errs)

    def test_a_scene_with_neither_object_nor_host_shows_nothing(self):
        errs = g.check_scenes(scenes(HOST, '<Big x={270} y={300} text="WOW" />', HOST + KOALA, HOST), NARR)
        self.assertTrue(any('S1 shows nothing' in e for e in errs), errs)

    def test_a_host_in_every_scene_is_sent_back(self):
        narr = {'duration': 15.0, 'lines': [{'i': i, 'text': 'x', 't0': 3.0 * i, 't1': 3.0 * i + 2.5} for i in range(5)]}
        errs = g.check_scenes(scenes(*[HOST + KOALA] * 5), narr)
        self.assertTrue(any('the host is in every scene' in e for e in errs), errs)
        self.assertEqual(g.check_scenes(scenes(HOST, HOST + KOALA, KOALA, HOST + KOALA, HOST), narr), [])


class Intro(unittest.TestCase):
    """The intro is two questions that speak to the viewer, and the host stays through it."""
    LINES = ['Have you ever wondered whether every planet spins the same way?', 'Do you know which one spins backwards?', "It's Venus!",
             'On Venus, the Sun rises in the west and sets in the east.', 'One day on Venus lasts 243 Earth days, which is longer than its whole year.',
             'Scientists think a giant collision long ago flipped the planet upside down.',
             'Its thick clouds trap so much heat that Venus is hotter than Mercury.', 'If you like knowing facts like this, subscribe and follow for more.']

    def answer(self, lines):
        return {'topic': 'Which planet spins backwards?', 'question': lines[1], 'fact': 'It is Venus', 'script': '\n\n'.join(lines)}

    def test_the_script_opens_with_two_intro_questions(self):
        self.assertEqual(pf.check(self.answer(self.LINES)), [])
        single = pf.check(self.answer(['Did you know which planet in our solar system spins backwards?'] + self.LINES[2:]
                                      + ['One more line so that the word count still fits the budget of the script.']))
        self.assertTrue(any('second paragraph must be one intro question' in p for p in single), single)

    def test_the_questions_speak_to_the_viewer_and_open_differently(self):
        same = pf.check(self.answer(['Do you know whether every planet spins the same way?'] + self.LINES[1:]))
        self.assertTrue(any('both intro questions open with "Do you know"' in p for p in same), same)
        bare = pf.check(self.answer(['Which way does every planet in our solar system spin?'] + self.LINES[1:]))
        self.assertTrue(any('first intro question must open with one of' in p for p in bare), bare)

    def test_the_picker_knows_how_the_newest_reels_opened(self):
        rows = [{'intro': 'Have you ever wondered whether every planet spins the same way?', 'question': 'Do you know which one?'},
                {'question': 'Did you know which animal has fingerprints like ours?'}, {'question': 'Which Planet Spins Backwards?'},
                {'intro': 'Can you guess how long your blood vessels are?'}]
        self.assertEqual(pf.recent_openers(rows), ['Have you ever wondered', 'Did you know'])
        self.assertEqual(pf.recent_openers([]), [])
        # the first question opens differently than the newest two reels, look-alikes included
        fresh = pf.fresh_openers(rows)
        self.assertEqual(fresh, ['Have you ever noticed', 'Can you guess', 'What do you think', 'Would you believe'])
        self.assertEqual(pf.fresh_openers([]), pf.OPENERS)
        again = pf.check(self.answer(self.LINES), fresh=fresh)
        self.assertTrue(any('opens with "Have you ever wondered" like the newest reels' in p for p in again), again)
        self.assertEqual(pf.check(self.answer(['Can you guess whether every planet spins the same way?'] + self.LINES[1:]), fresh=fresh), [])

    def test_the_fact_of_the_prompts_own_example_is_taken(self):
        copied = pf.check(self.answer(self.LINES), rows=pf.EXAMPLE_ROWS)
        self.assertTrue(any('already published' in p and 'Which planet spins backwards?' in p for p in copied), copied)
        reworded = dict(self.answer(self.LINES), topic='Have you ever wondered why Venus spins backwards?')
        self.assertTrue(any('already published' in p for p in pf.check(reworded, rows=pf.EXAMPLE_ROWS)))
        other = dict(self.answer(self.LINES), topic='Which planet has the most moons?', question='Do you know which planet has the most moons?')
        self.assertEqual(pf.check(other, rows=pf.EXAMPLE_ROWS), [])

    def test_a_script_without_blank_lines_is_read_line_by_line(self):
        ans = dict(self.answer(self.LINES), script='\n'.join(self.LINES))
        self.assertEqual(pf.paragraphs(ans['script']), self.LINES)
        self.assertEqual(pf.check(ans), [])
        merged = pf.check(dict(ans, script='\n\n'.join(self.LINES[:3] + [' '.join(self.LINES[3:7])] + self.LINES[7:])))
        self.assertTrue(any('need 6-8 paragraphs, got 5' in p for p in merged), merged)

    def test_the_host_stays_until_the_answer(self):
        narr = {'duration': 12.0, 'lines': [{'i': i, 'text': t, 't0': 3.0 * i, 't1': 3.0 * i + 2.5, 'para': True}
                                           for i, t in enumerate(['Have you ever wondered which?', 'Do you know which one?', 'It is this one!', 'Follow for more.'])]}
        self.assertEqual(g.answer_start(narr), 6.0)
        errs = g.check_scenes(scenes(HOST + KOALA, KOALA, KOALA, HOST), narr)
        self.assertEqual(len(errs), 1, errs)
        self.assertIn('S1 (3.0-6.0s) is part of the intro, which runs until the answer at 6.0s', errs[0])
        self.assertEqual(g.check_scenes(scenes(HOST + KOALA, HOST + KOALA, KOALA, HOST), narr), [])
        old = dict(narr, lines=[narr['lines'][0], dict(narr['lines'][2], t0=3.0, t1=5.5), dict(narr['lines'][1], t0=6.0, t1=8.5, text='It is big.'), narr['lines'][3]])
        self.assertEqual(g.answer_start(old), 3.0)   # a narration with one question: the intro is that question alone


class Column(unittest.TestCase):
    """Nothing is drawn across the host."""
    def test_a_prop_across_the_head_or_chest_is_sent_back_with_where_to_put_it(self):
        gauge = '<Obj name="koala" x={150} y={320} w={180} k={pop(f, lf(15.2))} />' + '<Stick x={120} y={GROUND} s={1.1} pose="explain" face={t < 3 ? \'happy\' : \'sad\'} />'
        stamp = '<Stamp x={270} y={430} text="SHREDDED!" k={1} />' + '<Stick x={130} y={GROUND} s={1.05} />'
        errs = g.check_scenes(scenes(HOST, gauge, stamp, HOST), NARR)
        self.assertEqual(len(errs), 2, errs)
        self.assertIn('S1 draws <Obj "koala"> at (150, 320) across the host, who stands at x=120', errs[0])
        self.assertIn('move the prop beside it (x >= 253)', errs[0])
        self.assertIn('S2 draws <Stamp "SHREDDED!">', errs[1])

    def test_beside_the_host_above_its_head_and_other_figures_are_fine(self):
        beside = '<Obj name="koala" x={385} y={400} w={280} />' + '<Walker from={[-40, GROUND]} to={[120, GROUND]} s0={0} s1={1} t={t} s={1.15} />'
        above = '<Stamp x={270} y={200} text="VENUS!" />' + '<Planet x={415} y={410} r={62} />' + '<Stick x={185 + shake(f, 0, 6)} y={GROUND} s={1.15} pose="cheer" />'
        friend = '<Obj name="koala" x={400} y={420} w={300} />' + '<Stick x={400} y={GROUND} s={0.8} color={C.pink} />' + HOST
        self.assertEqual(g.check_scenes(scenes(beside, above, friend, HOST), NARR), [])

    def test_two_props_on_top_of_each_other_are_sent_back_with_where_to_move_one(self):
        words = '<Planet x={270} y={300} r={60} />' + '<Stamp x={270} y={310} text="VENUS!" />'
        pictures = '<Sun x={400} y={380} />' + '<Obj name="koala" x={410} y={390} w={240} />'
        errs = g.check_scenes(scenes(HOST, words, pictures, HOST), NARR)
        self.assertEqual(len(errs), 2, errs)
        self.assertIn('S1 draws <Stamp "VENUS!"> at (270, 310) on top of <Planet> at (270, 300)', errs[0])
        self.assertIn('move <Stamp "VENUS!"> above it (y <= 194) or below it (y >= 406)', errs[0])
        self.assertIn('S2 draws <Obj "koala"> at (410, 390) on top of <Sun> at (400, 380)', errs[1])
        # the writer's last attempt: the generator moves them itself, and what it leaves passes the checks
        fixed, notes = g.settle(scenes(HOST, words, pictures, HOST), NARR)
        self.assertEqual(len(notes), 2, notes)
        self.assertIn('S1: <Stamp "VENUS!"> moved by (+0, +100)', notes[0])
        self.assertIn('S2: <Obj "koala"> moved by', notes[1])
        self.assertEqual(g.check_scenes(fixed, NARR), [])

    def test_on_the_last_attempt_a_prop_across_the_host_is_moved_too(self):
        gauge = '<Obj name="koala" x={150} y={320} w={180} />' + '<Stick x={120} y={GROUND} s={1.1} />'
        src = scenes(HOST, gauge, KOALA, HOST)
        self.assertEqual(len(g.check_scenes(src, NARR)), 1)
        fixed, notes = g.settle(src, NARR)
        self.assertIn('<Obj name="koala" x={150} y={210} w={180} />', fixed, notes)   # above the hair, not down across the legs
        self.assertEqual(g.check_scenes(fixed, NARR), [])
        self.assertEqual(g.settle(fixed, NARR), (fixed, []))          # nothing left to do: the source is not touched

    def test_a_stamp_with_no_room_is_taken_out(self):
        full = '<Obj name="koala" x={270} y={380} w={1400} />' + '{t > 1 && <Stamp x={270} y={200} text="HUGE!" />}'
        fixed, notes = g.settle(scenes(HOST, full, KOALA, HOST), NARR)
        self.assertIn('S1: <Stamp "HUGE!"> taken out', notes[0])
        self.assertIn('{t > 1 && null}', fixed)
        self.assertEqual(g.check_scenes(fixed, NARR), [])

    def test_side_by_side_a_badge_on_a_corner_and_props_that_take_turns_are_fine(self):
        side = KOALA + '<Sun x={130} y={250} />'
        badge = '<Planet x={415} y={410} r={62} />' + '<Check x={475} y={340} />'
        turns = '{t < 5 && <Obj name="koala" x={385} y={400} w={280} />}' + "{t >= 5 ? <Obj name='leaf' x={385} y={400} /> : null}"
        self.assertEqual(g.check_scenes(scenes(HOST, side, badge, HOST), NARR), [])
        self.assertEqual(g.check_overlaps('S1', turns), [])
        self.assertEqual(len(g.check_overlaps('S1', KOALA + LEAF)), 1)   # the same two without the conditions

    def test_a_label_or_a_number_across_a_picture_counts_and_one_next_to_it_does_not(self):
        on = KOALA + '<Label x={385} y={410} text="eucalyptus only" size={28} />'
        near = KOALA + '<Label x={385} y={540} text="eucalyptus only" size={28} />' + '<Counter x={130} y={300} to={2500} k={ramp(f, 10, 40)} size={60} suffix=" yrs" />'
        self.assertIn('S1 draws <Label "eucalyptus only"> at (385, 402) on top of <Obj "koala">', g.check_overlaps('S1', on)[0])
        self.assertEqual(g.check_overlaps('S1', near), [])

    def test_words_across_the_ground_line_are_lifted_off_it(self):
        label = '<Label x={270} y={620} text="Low moisture" size={28} />'
        src = scenes(HOST, '<Ground color={C.green} />' + KOALA + label, KOALA, HOST)
        errs = g.check_scenes(src, NARR)
        self.assertEqual(len(errs), 1, errs)
        self.assertIn('S1 writes <Label "Low moisture"> across the ground line (y=620), which strikes it through. Put it above the line (y <= 608)', errs[0])
        fixed, notes = g.settle(src, NARR, everything=False)            # done on every attempt, not only the last
        self.assertIn('<Label x={270} y={590} text="Low moisture" size={28} />', fixed, notes)
        self.assertEqual(g.check_scenes(fixed, NARR), [])
        self.assertEqual(g.check_overlaps('S1', KOALA + label), [])     # a scene without a ground has no line

    def test_a_prop_that_comes_to_rest_on_another_is_sent_back_one_that_passes_it_is_not(self):
        rests = '<Planet x={380} y={380} r={70} />' + '<Sun x={interpolate(f, [0, 20], [100, 370], clamp)} y={390} />'
        passes = '<Planet x={270} y={380} r={70} />' + '<Sun x={interpolate(f, [0, 90], [60, 480], clamp)} y={400} s={0.6} />'
        errs = g.check_overlaps('S1', rests)
        self.assertEqual(len(errs), 1, errs)
        self.assertIn('on top of <Planet> at (380, 380) for most of the time both are on screen', errs[0])
        self.assertEqual(g.check_overlaps('S1', passes), [])

    def test_a_prop_inside_a_translated_group_is_where_the_group_puts_it(self):
        grouped = '<g transform="translate(300,300)"><Planet x={0} y={0} r={60} /></g>' + '<Stamp x={300} y={305} text="VENUS!" />'
        apart = '<g transform={`translate(${100 + 0 * f},300)`}><Planet x={0} y={0} r={60} /></g>' + '<Stamp x={380} y={150} text="VENUS!" />'
        self.assertEqual(len(g.check_overlaps('S1', grouped)), 1)
        self.assertEqual(g.check_overlaps('S1', apart), [])

    def test_the_expressions_of_a_scene_are_worked_out(self):
        consts = j.declared('({ t0, dur }) => { const { f, lf } = useT(t0); const p = ramp(f, 8, dur - 8); const hit = lf(22.4), fall = ramp(f, lf(21.2), hit); return (<a/>); }')
        self.assertEqual(consts, {'p': 'ramp(f, 8, dur - 8)', 'hit': 'lf(22.4)', 'fall': 'ramp(f, lf(21.2), hit)'})
        at = j.Scope(30, 20.0, 100, consts)                              # local frame 30 of a scene that starts at 20 s
        self.assertEqual(j.evaluate('hit', at), 72)
        self.assertAlmostEqual(j.evaluate('470 - 400 * p', at), 470 - 400 * 22 / 84)
        self.assertEqual(j.evaluate('interpolate(f, [0, 60], [520, 300], clamp)', at), 410)
        self.assertEqual(j.evaluate("t < 20.5 ? 'think' : 'wink'", at), 'wink')
        self.assertIsNone(j.evaluate('mouthOpen("host", t)', at))        # not known: no value, and no error
        self.assertIsNone(j.evaluate('(() => 1)()', at))

    def test_the_example_of_the_kit_passes_what_is_asked_of_the_writer(self):
        kit = ROOT / '.github' / 'skills' / 'stickman-reel' / 'template'
        src = (kit / 'src' / 'scenes.tsx').read_text(encoding='utf-8')
        cuts = [(float(s), float(e)) for s, e, _ in g.SCENE_RE.findall(g.block(src, 'SCENES'))]
        narr = {'duration': cuts[-1][1], 'lines': [{'i': i, 'text': 'x', 't0': s, 't1': e - 0.5} for i, (s, e) in enumerate(cuts)]}
        objs, errs = g.check_objects((kit / 'objects.json').read_text(encoding='utf-8'), src)
        self.assertEqual(g.check_scenes(src, narr) + errs, [])
        self.assertEqual(g.declared_objects((kit / 'src' / 'objects.ts').read_text(encoding='utf-8')), [o['name'] for o in objs])


if __name__ == '__main__':
    unittest.main()
