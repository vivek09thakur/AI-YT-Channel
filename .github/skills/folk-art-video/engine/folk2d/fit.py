"""folk2d.fit - portrait fill: every shot is zoomed in on its cast so the figures fill the 9:16 frame.

The stories compose in a 1080x1920 design space with the camera looking at y ~1130, which leaves the figures at about a
third of the frame height with a quarter of the frame empty under their feet. Before a shot is drawn its frames are
run once in a dry pass (draw.MEASURE: nothing is rasterised) that records where every main-plane character and animal
lands on screen. The shot then gets ONE zoom (at most FILL_MAX) and shift, on top of the story's own camera, that
brings the cast up to the room it has: heads below the caption plate, feet above the strip the Shorts player covers
with its own text, a raised weapon or a trident tip still inside the frame.
The zoomed window always lies inside the frame the story composed, so nothing unpainted is revealed and a figure
that was in frame is never cut; a shot whose cast already spans the frame stays as it is. One value per shot, so the
picture does not breathe. Landscape renders are untouched; FOLK_FILL=1 turns the fill off.

    render = Renderer(story_module);  img = render(f)        # instead of story_module.render_frame(f)
"""
import os
from . import draw as D

FILL_MAX = float(os.environ.get("FOLK_FILL", "1.5"))
SIDE = 30                             # output px kept free left and right of the cast
HEAD_TOP = 370                        # heads (crown and halo included) stay below this line: the caption plate ends at about 345
EDGE_TOP = 40                         # the highest point of the cast (a raised weapon, a trident tip) stays this far from the top edge
FEET = 1650                           # the cast rests on this line at most: the Shorts player writes its own text below it
REST = 0.25                           # share of the spare height left under the feet when the cast is shorter than the room it has
PAD = 10                              # px added round the measured boxes (anti-aliasing, outline widths)
STEP = 5                              # the dry pass looks at every STEP-th frame of a shot


def fit_for(boxes, kmax=None, ow=D.OW, oh=D.OH):
    """(k, tx, ty) for the figure boxes seen during one shot, or None to leave the shot alone. A box is
    (x0, y0, x1, y1, head) in output px: the figure's full extent and the top of its head box (y0 when left out)."""
    kmax = FILL_MAX if kmax is None else kmax
    vis = []
    for x0, y0, x1, y1, *head in boxes:
        a0, b0, a1, b1 = max(x0, 0), max(y0, 0), min(x1, ow), min(y1, oh)
        if a1 <= a0 or b1 <= b0: continue
        if (a1 - a0) * (b1 - b0) < 0.25 * (x1 - x0) * (y1 - y0): continue      # mostly outside: walking in or out, not what the shot frames
        vis.append((a0, b0, a1, b1, min(max(head[0] if head else y0, b0), b1)))
    if not vis: return None
    x0 = max(0, min(b[0] for b in vis) - PAD); x1 = min(ow, max(b[2] for b in vis) + PAD)
    top = max(0, min(b[1] for b in vis) - PAD); head = max(0, min(b[4] for b in vis) - PAD); feet = min(oh, max(b[3] for b in vis) + PAD)
    room = FEET - HEAD_TOP
    k = min(kmax, (ow - 2 * SIDE) / max(1.0, x1 - x0), room / max(1.0, feet - head), (FEET - EDGE_TOP) / max(1.0, feet - top))
    if k < 1.03: return None
    cx, cy = ow / 2, oh / 2
    x0, x1 = cx + (x0 - cx) * k, cx + (x1 - cx) * k
    top, head, feet = (cy + (v - cy) * k for v in (top, head, feet))
    tx = SIDE - x0 if x0 < SIDE else (ow - SIDE - x1 if x1 > ow - SIDE else 0.0)
    ty = max(FEET - REST * (room - (feet - head)) - feet, EDGE_TOP - top)
    # the window stays inside the composed frame (|shift| <= (k - 1) * half the frame) and keeps the cast inside the screen
    tx = min(max(tx, -(k - 1) * cx, -x0), (k - 1) * cx, ow - x1)
    ty = min(max(ty, -(k - 1) * cy, -top), (k - 1) * cy, oh - feet)
    return (round(k, 4), round(tx, 1), round(ty, 1))


def measure(S, a, b):
    """Figure boxes of the frames a..b-1 of one shot (every STEP-th and the last), drawn without the fill."""
    boxes = []
    keep = D.FIT, D.MEASURE
    D.FIT, D.MEASURE = None, True
    try:
        for f in sorted(set(range(a, b, STEP)) | {max(a, b - 1)}):
            del D.FIGURES[:]
            try: S.render_frame(f)
            except Exception: pass          # a frame that cannot be drawn is reported by the real render; what it drew so far still counts
            boxes += D.FIGURES
    finally:
        D.FIT, D.MEASURE = keep
        del D.FIGURES[:]
    return boxes


class Renderer:
    """story.render_frame with the fill of the frame's shot applied; the fits are worked out on first use, per shot."""

    def __init__(self, S):
        self.S = S; self.fits = {}
        self.on = D.ASPECT == "shorts" and FILL_MAX > 1.0
        try: self.shots = [(int(a), int(b)) for _, a, b in S.SHOTS]
        except Exception: self.shots = []

    def fit(self, f):
        if not self.on: return None
        for i, (a, b) in enumerate(self.shots):
            if a <= f < b:
                if i not in self.fits: self.fits[i] = fit_for(measure(self.S, a, b))
                return self.fits[i]
        return None

    def __call__(self, f):
        D.FIT = self.fit(f)
        try: return self.S.render_frame(f)
        finally: D.FIT = None
