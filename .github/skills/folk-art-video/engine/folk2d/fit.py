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

Close-ups: a standing figure already fills that room at about 1.15x, at 58 % of the frame height with a face of 7 %,
and on the story channel 62 % of the plays were swiped away at the first frame. So a shot that starts in the first
OPENING frames and holds ONE figure whose head stays in place is framed on that head instead: the head box (crown and
halo included) takes HEAD_SHARE of the frame height, up to CLOSE_MAX, the top of the figure (its crown, its halo, a
raised hand) just under the caption plate and the body running out of the picture below the hip. A raised arm makes
the close-up a little wider instead of pushing the face down: the face stays in the upper FACE_LOW of the frame. A shot that follows a close-up keeps the full-figure fit, so the
opening alternates close and full framing; shots with two or more figures, a figure that walks, and everything after
the opening are never close-ups. FOLK_CLOSE=1 turns them off. The first CLEAN_FRAMES frames of the video are drawn
without a flash (draw.CLEAN): a story that flashes its first cut would open on a washed-out picture.

Words: a Short's words are written by the renderer on the finished frame (folk2d/overlay.py: the headline of the
first seconds at the top, the spoken words low in the frame). The story's own caption plate is not drawn, and neither
are its keywords across the figure, except in the last shot (the spoken subscribe line with its button).

    render = Renderer(story_module);  img = render(f)        # instead of story_module.render_frame(f)
"""
import os
from . import draw as D
from . import overlay

FILL_MAX = float(os.environ.get("FOLK_FILL", "1.5"))
CLOSE_MAX = float(os.environ.get("FOLK_CLOSE", "2.5"))   # largest zoom of a close-up; 1 = no close-ups
HEAD_SHARE = 0.45                     # share of the frame height a close-up gives the head box (crown and halo included)
FACE = 0.68                           # where the face sits in the head box, from its top (the box leaves room for a crown and a halo)
FACE_LOW = 0.56                       # the face stays above this share of the frame height
REACH = 0.4                           # a raised hand or a prop is kept up to this share of the head box above the box; what is higher is cut
CLOSE_MIN = 1.3                       # a close-up that would zoom less than this is not one: the full-figure fit is used
OPENING = 300                         # frames (10 s): a shot that starts before this can be a close-up
CLEAN_FRAMES = 12                     # the first frames of the video carry no flash
SIDE = 30                             # output px kept free left and right of the cast
HEAD_TOP = 370                        # heads (crown and halo included) stay below this line: the card of the first seconds ends at about 365
EDGE_TOP = 40                         # the highest point of the cast (a raised weapon, a trident tip) stays this far from the top edge
FEET = 1650                           # the cast rests on this line at most: the Shorts player writes its own text below it
REST = 0.25                           # share of the spare height left under the feet when the cast is shorter than the room it has
PAD = 10                              # px added round the measured boxes (anti-aliasing, outline widths)
STEP = 5                              # the dry pass looks at every STEP-th frame of a shot


def visible(boxes, ow=D.OW, oh=D.OH):
    """The boxes clipped to the frame, without the figures that are mostly outside it (walking in or out, not what the
    shot frames). A box is (x0, y0, x1, y1, head) in output px: the figure's full extent and the top of its head box
    (y0 when left out)."""
    vis = []
    for x0, y0, x1, y1, *head in boxes:
        a0, b0, a1, b1 = max(x0, 0), max(y0, 0), min(x1, ow), min(y1, oh)
        if a1 <= a0 or b1 <= b0: continue
        if (a1 - a0) * (b1 - b0) < 0.25 * (x1 - x0) * (y1 - y0): continue
        vis.append((a0, b0, a1, b1, min(max(head[0] if head else y0, b0), b1)))
    return vis


def lone(frames, ow=D.OW, oh=D.OH):
    """True when the shot shows exactly one figure: never two in the same frame, and one in at least one frame."""
    counts = [len(visible(fr, ow, oh)) for fr in frames]
    return bool(counts) and max(counts) == 1


def close_for(frames, kmax=None, ow=D.OW, oh=D.OH):
    """(k, tx, ty) of a close-up on the one figure of a shot, or None when the shot is not one for a close-up: more
    than one figure in a frame, no head box (an animal), a head that travels (walking, flying, kneeling down), or a
    figure already so large that the close-up would zoom less than CLOSE_MIN. `frames` is measure()'s list."""
    kmax = CLOSE_MAX if kmax is None else kmax
    if kmax <= 1.0 or not lone(frames, ow, oh): return None
    seen = [b for fr in frames for b in fr if len(b) >= 10 and visible([b], ow, oh)]
    if not seen: return None
    heads = [b[5:9] for b in seen]
    x0, y0, x1, y1 = min(h[0] for h in heads), min(h[1] for h in heads), max(h[2] for h in heads), max(h[3] for h in heads)
    w, h = max(1.0, min(q[2] - q[0] for q in heads)), max(1.0, min(q[3] - q[1] for q in heads))
    if x1 - x0 > 1.5 * w or y1 - y0 > 1.4 * h: return None
    # what has to stay under the caption plate: the highest point the figure draws, a tall prop cut REACH above the head box
    peak = max(min(b[9] for b in seen), y0 - REACH * (y1 - y0))
    face = y0 + FACE * (y1 - y0)
    k = min(kmax, HEAD_SHARE * oh / (y1 - y0), (FACE_LOW * oh - HEAD_TOP - 20) / max(1.0, face - peak))
    if k < CLOSE_MIN: return None
    cx, cy = ow / 2, oh / 2
    mid, top = cx + ((x0 + x1) / 2 - cx) * k, cy + (peak - cy) * k
    # the head centred, the top of the figure just under the caption plate; the window stays inside the composed frame
    tx = min(max(cx - mid, -(k - 1) * cx), (k - 1) * cx)
    ty = min(max(HEAD_TOP + 20 - top, -(k - 1) * cy), (k - 1) * cy)
    return (round(k, 4), round(tx, 1), round(ty, 1))


def fit_for(boxes, kmax=None, ow=D.OW, oh=D.OH):
    """(k, tx, ty) for the figure boxes seen during one shot, or None to leave the shot alone."""
    kmax = FILL_MAX if kmax is None else kmax
    vis = visible(boxes, ow, oh)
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
    """Figure boxes of the frames a..b-1 of one shot (every STEP-th and the last), drawn without the fill: one list a frame."""
    frames = []
    keep = D.FIT, D.MEASURE
    D.FIT, D.MEASURE = None, True
    try:
        for f in sorted(set(range(a, b, STEP)) | {max(a, b - 1)}):
            del D.FIGURES[:]
            try: S.render_frame(f)
            except Exception: pass          # a frame that cannot be drawn is reported by the real render; what it drew so far still counts
            frames.append(list(D.FIGURES))
    finally:
        D.FIT, D.MEASURE = keep
        del D.FIGURES[:]
    return frames


class Renderer:
    """story.render_frame with the fill of the frame's shot applied; the fits are worked out on first use, per shot."""

    def __init__(self, S):
        self.S = S; self.fits = {}; self.close = {}
        self.on = D.ASPECT == "shorts" and FILL_MAX > 1.0
        self.words = D.ASPECT == "shorts" and overlay.ON
        try: self.shots = [(int(a), int(b)) for _, a, b in S.SHOTS]
        except Exception: self.shots = []

    def shot_fit(self, i):
        """The fit of shot i, worked out once. An opening shot looks at the one before it: two close-ups never follow each other."""
        if i not in self.fits:
            a, b = self.shots[i]
            frames = measure(self.S, a, b)
            near = close_for(frames) if a < OPENING else None
            if near and i: self.shot_fit(i - 1); near = None if self.close[i - 1] else near
            self.close[i] = near is not None
            self.fits[i] = near or fit_for([x for fr in frames for x in fr])
        return self.fits[i]

    def fit(self, f):
        if not self.on: return None
        for i, (a, b) in enumerate(self.shots):
            if a <= f < b: return self.shot_fit(i)
        return None

    def __call__(self, f):
        D.FIT = self.fit(f); D.CLEAN = f < CLEAN_FRAMES
        D.NO_PLATE = self.words; D.NO_TITLES = self.words and not (self.shots and f >= self.shots[-1][0])
        try: img = self.S.render_frame(f)
        finally: D.FIT = None; D.CLEAN = False; D.NO_PLATE = D.NO_TITLES = False
        return overlay.draw(img, getattr(self.S, "T", None), f) if self.words else img
