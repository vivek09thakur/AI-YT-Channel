"""pipeline/stick/generate_stick_reel.py: the objects a stickman reel shows (objects.json against the scenes, an LLM's SVG
drawing made safe for the kit) and where the host has to be.

    .venv\\Scripts\\python -m unittest pipeline.tests.test_stick_reel -v     (from the repository root)
"""
import sys, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'pipeline' / 'stick'))
import generate_stick_reel as g  # noqa: E402

NARR = {'duration': 12.0, 'lines': [{'i': i, 'text': 'x', 't0': 3.0 * i, 't1': 3.0 * i + 2.5} for i in range(4)]}
OBJECTS = '[{"name": "koala", "draw": "a grey koala hugging a brown branch, big round ears"}, {"name": "leaf", "draw": "a long green eucalyptus leaf with a midrib"}]'


def scenes(*bodies):
    """A scenes.tsx with one 3-second scene per body."""
    comps = ''.join(f'const S{i}: React.FC<SP> = ({{ t0, dur }}) => (\n  <Stage dur={{dur}}>{b}</Stage>\n);\n' for i, b in enumerate(bodies))
    rows = ''.join(f'  {{ s: {3.0 * i}, e: {3.0 * (i + 1)}, C: S{i} }},\n' for i in range(len(bodies)))
    return "import React from 'react';\n" + comps + 'export const SCENES: { s: number; e: number; C: React.FC<SP> }[] = [\n' + rows + '];\n'


HOST, KOALA, LEAF = '<Stick x={120} y={GROUND} />', '<Obj name="koala" x={270} y={400} w={360} />', "<Obj name='leaf' x={270} y={400} />"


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


if __name__ == '__main__':
    unittest.main()
