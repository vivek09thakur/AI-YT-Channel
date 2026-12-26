"""folk2d.fit - how a Short is framed: a camera that does not zoom, and (switched off) the portrait fill.

No zoom (26 Dec 2026, the channel owner's choice): a Short shows every shot the way the story composed it. Three
things used to zoom, and none of them does now:
  - the story's own camera crept 9 to 26 % closer during every shot and started over at the next cut (cam() in a
    story.py moves the zoom from one value to another and adds a creep). The renderer holds the zoom for the whole
    shot at the widest value the story asks for in it (widest(), draw.HOLD): a shot that zoomed in keeps its first
    framing, one that zoomed out to show more keeps its last, so nothing the shot showed is lost. Pans, kicks and
    roll stay. FOLK_STEADY=0 gives the story its moving zoom back;
  - the portrait fill, the close-ups and the cuts in the opening, described below. FOLK_FILL defaults to 1, which
    switches all three off; FOLK_FILL=1.5 switches them back on. The story's poster still frames its hero with
    close_for() and measure() (pipeline/folk/make_thumb.py); a poster is not the video.

Portrait fill (off by default): every shot is zoomed in on its cast so the figures fill the 9:16 frame. The stories compose in a 1080x1920 design space with the camera looking at y ~1130, which leaves the figures at about a
third of the frame height with a quarter of the frame empty under their feet. Before a shot is drawn its frames are
run once in a dry pass (draw.MEASURE: nothing is rasterised) that records where every main-plane character and animal
lands on screen. The shot then gets ONE zoom (at most FILL_MAX) and shift, on top of the story's own camera, that
brings the cast up to the room it has: heads below the caption plate, feet above the strip the Shorts player covers
with its own text, a raised weapon or a trident tip still inside the frame.
The zoomed window always lies inside the frame the story composed, so nothing unpainted is revealed and a figure
that was in frame is never cut; a shot whose cast already spans the frame stays as it is. One value per shot, so the
picture does not breathe. Landscape renders are untouched; FOLK_FILL=1 (the default) turns the fill off.

Close-ups (only with the fill on): a standing figure already fills that room at about 1.15x, at 58 % of the frame height with a face of 7 %,
and on the story channel 62 % of the plays were swiped away at the first frame. So a shot that starts in the first
OPENING frames and holds ONE figure whose head stays in place is framed on that head instead: the head box (crown and
halo included) takes HEAD_SHARE of the frame height, up to CLOSE_MAX, the top of the figure (its crown, its halo, a
raised hand) just under the caption plate and the body running out of the picture below the hip. A raised arm makes
the close-up a little wider instead of pushing the face down: the face stays in the upper FACE_LOW of the frame. A shot that follows a close-up keeps the full-figure fit, so the
opening alternates close and full framing; shots with two or more figures, a figure that walks, and everything after
the opening are never close-ups. FOLK_CLOSE=1 turns them off. The first CLEAN_FRAMES frames of the video are drawn
without a flash (draw.CLEAN): a story that flashes its first cut would open on a washed-out picture.

Cuts in the opening (only with the fill on): on 22 Dec 2026 a Short went out with one pose held for 3.2 s in its first 10 seconds. The scene
writer had been asked twice to liven that shot and broke the shot order both times. A model cannot be made to get
this right every time, so the renderer does it: a shot that starts in the opening and lasts longer than STILL frames
is cut into equal parts of at most PART frames that alternate two framings, the shot's own and a second one (the
close-up when the first is the full figure, the full figure when the first is the close-up, else a step closer on the
heads). The viewer gets a cut at least every three seconds whatever the story does; Renderer.cuts() lists the frames,
and the opening check (pipeline/folk/_probe.py) counts them.
The step closer keeps every face whole: until 22 Dec 2026 it zoomed PUNCH times on the middle of the cast, which in 40
of the 227 cuts of the 61 stories told so far put a face half outside the frame, and under the spoken words when one
figure sat and the other stood. Now the zoom is taken back until every head box lies inside the frame, under the top
bar and above the words; when no closer framing that still reads as a cut does that, the shot cuts to a step wider
instead, and a shot whose cast spans the frame as composed (two figures facing each other from its edges) cuts to a
close-up of one of them that shows no half face of another. Only a shot that leaves none of these gets the old step
closer.

Words: a Short's words are written by the renderer on the finished frame (folk2d/overlay.py: the spoken words low in
the frame, nothing else). The story's own caption plate is not drawn, and neither are its screen titles in any shot;
the Follow button of the last shot keeps its label.

    render = Renderer(story_module);  img = render(f)        # instead of story_module.render_frame(f)
"""
import os
from . import draw as D
from . import overlay

FILL_MAX = float(os.environ.get("FOLK_FILL", "1"))       # largest zoom of the portrait fill; 1 = no fill, no close-ups, no cuts in the opening
STEADY = os.environ.get("FOLK_STEADY", "1") != "0"      # the camera's zoom is held within a shot
CLOSE_MAX = float(os.environ.get("FOLK_CLOSE", "2.5"))   # largest zoom of a close-up; 1 = no close-ups
HEAD_SHARE = 0.45                     # share of the frame height a close-up gives the head box (crown and halo included)
FACE = 0.68                           # where the face sits in the head box, from its top (the box leaves room for a crown and a halo)
FACE_LOW = 0.56                       # the face stays above this share of the frame height
REACH = 0.4                           # a raised hand or a prop is kept up to this share of the head box above the box; what is higher is cut
CLOSE_MIN = 1.3                       # a close-up that would zoom less than this is not one: the full-figure fit is used
OPENING = 300                         # frames (10 s): a shot that starts before this can be a close-up
STILL = 90                            # frames an opening shot may hold one framing; a longer one is cut into parts
PART = 84                             # ... of at most this many frames (the opening check looks at every third frame)
PUNCH = 1.28                          # the second framing of a shot without a close-up: this much closer, turned to the heads
WORDS_CLEAR = 70                      # px above the centre of the spoken words (overlay.WORDS_Y) a face stays clear of in that framing
DISTINCT = 1.15                       # two framings read as a cut when their zooms differ by at least this factor
CLEAN_FRAMES = 12                     # the first frames of the video carry no flash
SIDE = 30                             # output px kept free left and right of the cast
HEAD_TOP = 370                        # heads (crown and halo included) stay below this line: the Shorts player lays its own bar over the top of the frame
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


def parts(a, b):
    """First frames of the parts of the shot a..b: [a] unless it starts in the opening and is longer than STILL frames."""
    n = b - a
    if a >= OPENING or n <= STILL: return [a]
    m = -(-n // PART)
    return [a + round(n * j / m) for j in range(m)]


def zoom(framing):
    return framing[0] if framing else 1.0


def distinct(one, other):
    return max(zoom(one), zoom(other)) / min(zoom(one), zoom(other)) >= DISTINCT


def faces(frames, ow=D.OW, oh=D.OH):
    """The head boxes (crown and halo included) of the figures a shot shows, clipped to the composed frame: what lies
    outside it no framing can show. `frames` is measure()'s list; animals have no head box."""
    out = []
    for fr in frames:
        for b in fr:
            if len(b) < 10 or not visible([b], ow, oh): continue
            x0, y0, x1, y1 = max(b[5], 0), max(b[6], 0), min(b[7], ow), min(b[8], oh)
            if x1 > x0 and y1 > y0: out.append((x0, y0, x1, y1))
    return out


def whole(framing, heads, ow=D.OW, oh=D.OH):
    """True when the framing shows every head box whole: inside the frame, under the top bar, above the spoken words."""
    k, tx, ty = framing or (1.0, 0.0, 0.0)
    cx, cy = ow / 2, oh / 2; low = oh * overlay.WORDS_Y - WORDS_CLEAR
    for x0, y0, x1, y1 in heads:
        if cx + (x0 - cx) * k + tx < -1 or cx + (x1 - cx) * k + tx > ow + 1: return False
        if cy + (y0 - cy) * k + ty < HEAD_TOP - 1 or cy + (y1 - cy) * k + ty > low + 1: return False
    return True


def punch_for(frames, base=None, ow=D.OW, oh=D.OH):
    """(k, tx, ty) a step closer than `base` (None = as composed) that shows every face whole, or None when there is
    none: up to PUNCH times its zoom, taken back until the head boxes of the whole shot fit between the side margins
    and between the top bar and the spoken words, and at least DISTINCT times its zoom so that it still reads as a cut.
    The heads sit in the upper part of that room. Zooming in never leaves the frame the story composed. A shot without
    a head box (animals only) has nothing to cut and gets crop_for(). `frames` is measure()'s list."""
    heads = faces(frames, ow, oh)
    if not heads: return crop_for(frames, base, ow, oh)
    x0, y0, x1, y1 = min(h[0] for h in heads), min(h[1] for h in heads), max(h[2] for h in heads), max(h[3] for h in heads)
    cx, cy = ow / 2, oh / 2; room = oh * overlay.WORDS_Y - WORDS_CLEAR - HEAD_TOP
    k = min(zoom(base) * PUNCH, (ow - 2 * SIDE) / max(1.0, x1 - x0), room / max(1.0, y1 - y0))
    while k >= zoom(base) * DISTINCT:
        tx = min(max(cx - (cx + ((x0 + x1) / 2 - cx) * k), -(k - 1) * cx), (k - 1) * cx)
        ty = min(max(HEAD_TOP + 0.3 * (room - (y1 - y0) * k) - (cy + (y0 - cy) * k), -(k - 1) * cy), (k - 1) * cy)
        framing = (round(k, 4), round(tx, 1), round(ty, 1))
        if whole(framing, heads, ow, oh): return framing
        k -= 0.02
    return None


def crop_for(frames, base=None, ow=D.OW, oh=D.OH):
    """(k, tx, ty) PUNCH times closer than `base` on the middle of the cast at head height, whatever that cuts: the
    second framing of a shot that has no other (see second_for)."""
    k = zoom(base) * PUNCH
    seen = [b for fr in frames for b in visible(fr, ow, oh)]
    cx, cy = ow / 2, oh / 2
    if seen:
        px = (min(b[0] for b in seen) + max(b[2] for b in seen)) / 2
        head = min(b[4] for b in seen); py = head + 0.12 * (max(b[3] for b in seen) - head)
    else:
        px, py = cx, cy
    tx = min(max(cx - (cx + (px - cx) * k), -(k - 1) * cx), (k - 1) * cx)
    ty = min(max(0.40 * oh - (cy + (py - cy) * k), -(k - 1) * cy), (k - 1) * cy)
    return (round(k, 4), round(tx, 1), round(ty, 1))


def single_for(frames, first=None, ow=D.OW, oh=D.OH):
    """(k, tx, ty) of a close-up on one figure of a shot that shows several, or None: the figure with the largest head
    that can be framed with its own face whole (wherever the head goes during the shot, its box up to HEAD_SHARE of
    the frame height, just under the top bar) and every other face whole or not in the picture at all. The zoom is
    taken back until that holds, down to CLOSE_MIN and to what still reads as a cut from `first`. The figures are told
    apart by the order they are drawn in, so a shot whose cast changes has none."""
    n = len(frames[0]) if frames else 0
    if n < 2 or any(len(fr) != n for fr in frames): return None
    cx, cy = ow / 2, oh / 2
    heads = [faces([[fr[j]] for fr in frames], ow, oh) for j in range(n)]
    def size(j):
        return max((h[2] - h[0]) * (h[3] - h[1]) for h in heads[j]) if len(heads[j]) == len(frames) else 0
    def unseen(framing, h):
        k, tx, ty = framing
        return (cx + (h[2] - cx) * k + tx <= 1 or cx + (h[0] - cx) * k + tx >= ow - 1
                or cy + (h[3] - cy) * k + ty <= 1 or cy + (h[1] - cy) * k + ty >= oh - 1)
    for j in sorted(range(n), key=lambda j: -size(j)):
        if not size(j): continue
        x0, y0, x1, y1 = min(h[0] for h in heads[j]), min(h[1] for h in heads[j]), max(h[2] for h in heads[j]), max(h[3] for h in heads[j])
        rest = [h for q in range(n) if q != j for h in heads[q]]
        k = min(CLOSE_MAX, HEAD_SHARE * oh / max(1.0, y1 - y0), (ow - 2 * SIDE) / max(1.0, x1 - x0))
        while k >= max(CLOSE_MIN, zoom(first) * DISTINCT):
            tx = min(max(cx - (cx + ((x0 + x1) / 2 - cx) * k), -(k - 1) * cx), (k - 1) * cx)
            ty = min(max(HEAD_TOP + 20 - (cy + (y0 - cy) * k), -(k - 1) * cy), (k - 1) * cy)
            framing = (round(k, 4), round(tx, 1), round(ty, 1))
            if whole(framing, heads[j], ow, oh) and all(unseen(framing, h) or whole(framing, [h], ow, oh) for h in rest): return framing
            k -= 0.05
    return None


def second_for(frames, first, ow=D.OW, oh=D.OH):
    """The framing a long opening shot without a close-up cuts to: a step closer with every face whole, else a step
    wider (the fill held to 1 / PUNCH of the first framing's zoom, which cuts nothing the first one shows), else a
    close-up of one figure with no half face of another in it, else the step closer that may cut a face. Always one
    that reads as a cut."""
    closer = punch_for(frames, first, ow, oh)
    if closer: return closer
    wider = fit_for([x for fr in frames for x in fr], max(1.0, zoom(first) / PUNCH), ow, oh)
    if distinct(first, wider): return wider
    return single_for(frames, first, ow, oh) or crop_for(frames, first, ow, oh)


def sampled(a, b):
    """The frames of the shot a..b-1 a dry pass looks at: every STEP-th and the last."""
    return sorted(set(range(a, b, STEP)) | {max(a, b - 1)})


def widest(S, a, b):
    """The smallest zoom the story's camera asks for during the shot a..b-1, None when it never sets its camera: the
    zoom the shot is held at. Nothing is rasterised."""
    asked = []
    keep = D.FIT, D.MEASURE, D.HOLD
    D.FIT, D.MEASURE, D.HOLD = None, True, None
    try:
        for f in sampled(a, b):
            del D.ASKED[:]
            try: S.render_frame(f)
            except Exception: pass          # a frame that cannot be drawn is reported by the real render
            asked += D.ASKED
    finally:
        D.FIT, D.MEASURE, D.HOLD = keep
        del D.ASKED[:], D.FIGURES[:]
    return min(asked) if asked else None


def measure(S, a, b, hold=None):
    """Figure boxes of the frames a..b-1 of one shot (every STEP-th and the last), drawn without the fill: one list a
    frame. `hold` = the zoom the camera is held at (widest()), None = the story's own moving zoom."""
    frames = []
    keep = D.FIT, D.MEASURE, D.HOLD
    D.FIT, D.MEASURE, D.HOLD = None, True, hold
    try:
        for f in sampled(a, b):
            del D.FIGURES[:]
            try: S.render_frame(f)
            except Exception: pass          # a frame that cannot be drawn is reported by the real render; what it drew so far still counts
            frames.append(list(D.FIGURES))
    finally:
        D.FIT, D.MEASURE, D.HOLD = keep
        del D.FIGURES[:], D.ASKED[:]
    return frames


class Renderer:
    """story.render_frame the way a Short shows it: the camera's zoom held within a shot and, when the fill is on, the
    fill of the frame's shot applied. Both are worked out on first use, per shot."""

    def __init__(self, S):
        self.S = S; self.fits = {}; self.close = {}; self.alts = {}; self.ends_close = {}; self.zooms = {}
        self.on = D.ASPECT == "shorts" and FILL_MAX > 1.0
        self.steady = D.ASPECT == "shorts" and STEADY
        self.words = D.ASPECT == "shorts" and overlay.ON
        try: self.shots = [(int(a), int(b)) for _, a, b in S.SHOTS]
        except Exception: self.shots = []

    def held(self, f):
        """The zoom the camera keeps while the shot of frame f is drawn (widest(), worked out once a shot); None = the
        story's own."""
        if not self.steady: return None
        for i, (a, b) in enumerate(self.shots):
            if a <= f < b:
                if i not in self.zooms: self.zooms[i] = widest(self.S, a, b)
                return self.zooms[i]
        return None

    def shot_fit(self, i):
        """The framing shot i starts on, worked out once. An opening shot looks at the one before it: two close-ups
        never follow each other. A long opening shot gets its later parts in self.alts[i] as (first frame, framing),
        alternating a second framing with the first."""
        if i not in self.fits:
            a, b = self.shots[i]
            frames = measure(self.S, a, b, self.held(a))
            full = fit_for([x for fr in frames for x in fr])
            near = close_for(frames) if a < OPENING else None
            if near and i: self.shot_fit(i - 1)
            closeup = near is not None and not (i and self.ends_close[i - 1])
            first = near if closeup else full
            starts = parts(a, b); other = first
            if len(starts) > 1:
                other = full if closeup else near
                if other is None and not closeup or not distinct(first, other): other = second_for(frames, first)
            self.alts[i] = [(s, other if j % 2 else first) for j, s in enumerate(starts)][1:]
            self.close[i] = closeup
            self.ends_close[i] = near is not None and (other if len(starts) % 2 == 0 else first) == near
            self.fits[i] = first
        return self.fits[i]

    def fit(self, f):
        if not self.on: return None
        for i, (a, b) in enumerate(self.shots):
            if a <= f < b:
                framing = self.shot_fit(i)
                for start, alt in self.alts[i]:
                    if f >= start: framing = alt
                return framing
        return None

    def cuts(self):
        """Frames where the renderer cuts inside a shot (the later parts of long opening shots); [] with the fill off."""
        if not self.on: return []
        out = []
        for i in range(len(self.shots)):
            self.shot_fit(i)
            out += [start for start, _ in self.alts[i]]
        return out

    def __call__(self, f):
        fitted, held = self.fit(f), self.held(f)
        D.FIT, D.HOLD = fitted, held; D.CLEAN = f < CLEAN_FRAMES
        D.NO_PLATE = D.NO_TITLES = self.words
        try: img = self.S.render_frame(f)
        finally: D.FIT = D.HOLD = None; D.CLEAN = False; D.NO_PLATE = D.NO_TITLES = False
        return overlay.draw(img, getattr(self.S, "T", None), f) if self.words else img
