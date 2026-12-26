#!/usr/bin/env python3
"""make_thumb.py --story <kit>/stories/<slug> --out out/thumb.jpg [--script work/script.txt --video out/shorts.mp4 --provider auto --title "..."]

The poster of a folk-art Short: the Thumbnail stage of the story workflow.

Until 26 Dec 2026 the thumbnail was the frame at 30 % of the video: whichever shot fell there, its figure a third of
the frame high, half a spoken sentence across it. This draws the story's own picture again, for the poster:

  1. the shot: the first one that shows ONE figure whose head stays in place (the hook shows the story's hero, and a
     face is what reads at the size of a thumbnail); a story without such a shot gives its first shot of one figure,
     then the largest head of its first shot with several.
  2. the framing: that head box at HEAD of the poster's height, with a clear band for the title above the head or
     under the face, whichever the picture as composed allows (framing()).
  3. the picture: the engine draws that frame with this framing, without flash, caption plate, screen titles or
     spoken words (nothing is cut out of the video; a 3x close-up of a video frame would be a blur).
  4. the title: 2 to 5 words an LLM writes about this story (thumbnail.catchy_title), in the Short's white and gold.

Never leaves the video without a thumbnail: when the picture cannot be drawn, the title poster is made from the frame
the render wrote (thumbnail.ensure). Exit 1 only when there is neither.
"""
import argparse, importlib.util, json, os, sys, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import thumbnail as TH   # noqa: E402

KMAX = 3.0        # largest zoom of the poster's close-up (the video's own stop at 2.5; a poster is seen at a tenth of the size)
HEAD = 0.40       # share of the poster's height the head box takes (crown and halo included)
ABOVE = 0.45      # the top of the head box sits here when the title stands above it ...
BELOW = 0.17      # ... and here when the title stands under the face
GAP = 0.03        # between the head box and the title band
BAND = 0.20       # a title band this tall is taken as it comes; a smaller one makes the close-up a step wider
ORDER = ((ABOVE, True), (BELOW, False))   # which of the two is tried first
AT = 0.4          # the frame of the shot that is drawn: this far into it (past any pop-in, before the cut)


def clamp(v, lim):
    return min(max(v, -lim), lim)


def framing(head, W=1080, H=1920, kmax=KMAX):
    """((k, tx, ty), (band top, band bottom)) for a head box (x0, y0, x1, y1), px of the frame as composed.

    The zoom brings the head box to HEAD of the height (at most kmax, and never wider than 80 % of the poster); the
    shift centres it and puts its top at ABOVE (title over the head) or at BELOW (title under the face). The window
    stays inside the frame the story composed (|shift| <= (k - 1) * half the frame), so nothing unpainted shows; a head
    near the edge of the frame therefore cannot always go where it should, and the band that is left decides: the
    title goes above when that band is at least BAND tall, else below when that one is, else the close-up is taken a
    step wider and both are tried again."""
    x0, y0, x1, y1 = head
    cx, cy = W / 2, H / 2
    k = max(1.0, min(kmax, HEAD * H / max(1.0, y1 - y0), 0.8 * W / max(1.0, x1 - x0)))
    best = None
    while True:
        tx = clamp(cx - (cx + ((x0 + x1) / 2 - cx) * k), (k - 1) * cx)
        found = []
        for want, above in ORDER:
            ty = clamp(want * H - (cy + (y0 - cy) * k), (k - 1) * cy)
            top, bottom = (cy + (y0 - cy) * k + ty) / H, (cy + (y1 - cy) * k + ty) / H
            band = (TH.SAFE_TOP, top - GAP) if above else (bottom + GAP, TH.SAFE_BOTTOM)
            found.append((band[1] - band[0], (round(k, 4), round(tx, 1), round(ty, 1)), band))
        for size, fit, band in found:
            if size >= BAND:
                return fit, band
        top = max(found, key=lambda c: c[0])
        if best is None or top[0] > best[0]:
            best = top
        if k <= 1.0:
            break
        k = max(1.0, k * 0.9)
    size, fit, band = best
    if size < 0.12:     # no room clear of the head at any zoom: the title goes over the top of the picture
        band = (TH.SAFE_TOP, TH.SAFE_TOP + 0.24)
    return fit, band


def rank(shots, steady, W=1080, H=1920):
    """Where the poster's picture comes from, best first: [(shot index, frame, head box)].

    shots = [(index, a, b, frames)] with frames = fit.measure()'s list for the frames listed by sample(a, b);
    steady = indexes of the shots whose one figure keeps its head in place. Order: the steady shots of one figure,
    the other shots of one figure, then the largest head of each shot with several; each group in story order (the
    hook comes first, and it shows who the story is about)."""
    from_steady, from_lone, from_many = [], [], []
    for i, a, b, frames in shots:
        nums = sample(a, b)
        seen = []
        for f, boxes in zip(nums, frames):
            heads = [bx for bx in boxes if len(bx) >= 10 and inside(bx[5:9], W, H)]
            if heads:
                seen.append((f, heads, sum(1 for bx in boxes if shown(bx, W, H))))
        if not seen:
            continue
        want = a + AT * (b - a)
        lone = [s for s in seen if s[2] == 1]
        if lone:
            f, heads, _ = min(lone, key=lambda s: abs(s[0] - want))
            row = (i, f, tuple(heads[0][5:9]))
            (from_steady if i in steady and len(lone) == len(seen) else from_lone).append(row)
        else:
            f, heads, _ = min(seen, key=lambda s: abs(s[0] - want))
            big = max(heads, key=lambda bx: (bx[7] - bx[5]) * (bx[8] - bx[6]))
            from_many.append((i, f, tuple(big[5:9])))
    return from_steady + from_lone + from_many


def inside(head, W, H):
    """The head box lies whole inside the composed frame (a figure walking in or out is no poster)."""
    x0, y0, x1, y1 = head
    return x0 >= 0 and y0 >= 0 and x1 <= W and y1 <= H and x1 - x0 > 8 and y1 - y0 > 8


def shown(box, W, H):
    """A figure counts as in the picture when at least a quarter of its box is inside the frame (fit.visible's rule)."""
    x0, y0, x1, y1 = box[:4]
    w, h = min(x1, W) - max(x0, 0), min(y1, H) - max(y0, 0)
    return w > 0 and h > 0 and w * h >= 0.25 * (x1 - x0) * (y1 - y0)


def sample(a, b, step=5):
    """The frames fit.measure() looks at for the shot a..b-1 (every `step`-th and the last)."""
    return sorted(set(range(a, b, step)) | {max(a, b - 1)})


def load_story(sdir, kit):
    """(story module, folk2d.draw, folk2d.fit): the engine set up the way the render job sets it up for a Short."""
    sdir, kit = Path(sdir).resolve(), Path(kit).resolve()
    os.environ['FOLK_ASPECT'] = 'shorts'
    os.environ['FOLK_PHRASES'] = str(sdir / 'phrases.json')
    os.environ.setdefault('FOLK_SS', '2')
    for p in (str(sdir), str(kit / 'engine')):
        if p not in sys.path:
            sys.path.insert(0, p)
    from folk2d import draw as D, fit
    spec = importlib.util.spec_from_file_location('story', str(sdir / 'story.py'))
    S = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(S)
    return S, D, fit


def draw_art(S, D, f, fit):
    """Frame f of the story with the poster's framing: no flash, no caption plate, no screen titles, no spoken words."""
    keep = D.FIT, D.CLEAN, D.NO_PLATE, D.NO_TITLES
    D.FIT, D.CLEAN, D.NO_PLATE, D.NO_TITLES = fit, True, True, True
    try:
        return S.render_frame(f)
    finally:
        D.FIT, D.CLEAN, D.NO_PLATE, D.NO_TITLES = keep


def make(sdir, kit, title, out, by='story', only=None):
    """Draw the poster; returns what was chosen. Raises when the story has no shot that can be drawn for it."""
    S, D, fit = load_story(sdir, kit)
    shots = [(int(a), int(b)) for _, a, b in S.SHOTS]
    body = shots[:-1] if len(shots) > 1 else shots          # the last shot is the Subscribe outro
    measured, steady = [], set()
    for i, (a, b) in enumerate(body):
        frames = fit.measure(S, a, b)
        measured.append((i, a, b, frames))
        if fit.close_for(frames, kmax=KMAX) is not None:
            steady.add(i)
    order = rank(measured, steady, D.OW, D.OH)
    if only is not None:
        order = [row for row in order if row[0] == only] or order
    errors = []
    for i, f, head in order[:6]:
        fitting, band = framing(head, D.OW, D.OH)
        try:
            art = draw_art(S, D, f, fitting)
        except Exception as e:
            errors.append(f'shot {S.SHOTS[i][0]} frame {f}: {type(e).__name__}: {e}')
            continue
        TH.folk_poster(art, title, out, band=band, by=by)
        return dict(shot=S.SHOTS[i][0], frame=f, zoom=fitting[0], band=[round(v, 3) for v in band],
                    kind='steady' if i in steady else 'other', shots=len(body), with_head=len(order))
    raise RuntimeError('; '.join(errors)[:400] if errors else 'no shot of the story shows a figure with a head')


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--story', required=True, help='story dir with story.py, phrases.json and meta.json')
    ap.add_argument('--kit', default=None); ap.add_argument('--out', required=True)
    ap.add_argument('--title', default='', help='the words on the poster; left out, an LLM writes them')
    ap.add_argument('--script', default='', help='the narration, for the LLM')
    ap.add_argument('--video', default='', help='where a frame comes from when the picture cannot be drawn and no thumb.jpg is there')
    ap.add_argument('--provider', default='auto'); ap.add_argument('--model', default='')
    ap.add_argument('--shot', type=int, default=None, help='debug: take the picture from this shot')
    a = ap.parse_args()
    t0 = time.time()
    sdir = Path(a.story)
    kit = Path(a.kit) if a.kit else sdir.resolve().parent.parent
    try:
        meta = json.loads((sdir / 'meta.json').read_text(encoding='utf-8'))
    except (OSError, ValueError):
        meta = {}
    name = str(meta.get('title') or meta.get('topic') or sdir.name.replace('-', ' ').title())
    if a.title:
        title, by = TH.clean_title(a.title), 'given'
    else:
        script = Path(a.script).read_text(encoding='utf-8', errors='replace') if a.script and Path(a.script).is_file() else str(meta.get('description', ''))
        title, by = TH.catchy_title(name, script, 'story', provider=a.provider, model=a.model)
    try:
        got = make(sdir, kit, title, a.out, by=f'story, title by {by}', only=a.shot)
        print(f'thumbnail: shot "{got["shot"]}" frame {got["frame"]} ({got["kind"]}, {got["with_head"]} of {got["shots"]} shots show a head), '
              f'zoom {got["zoom"]}, title band {got["band"]}, "{title}", {time.time() - t0:.0f}s', flush=True)
    except Exception as e:
        print(f'::warning title=Thumbnail::the story picture could not be drawn for the poster ({type(e).__name__}: {str(e)[:300]}); '
              'a title poster is made from a frame of the video instead', flush=True)
        try:
            TH.ensure(a.out, title, a.video, by=f'title poster, title by {by}')
        except Exception as e2:
            sys.exit(f'no thumbnail: {type(e2).__name__}: {e2}')


if __name__ == '__main__':
    main()
