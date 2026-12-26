"""folk2d.draw - Pillow canvas, easing and primitives.

Design space is always 1080x1920 (9:16). The OUTPUT frame is chosen by FOLK_ASPECT:
  shorts    -> 1080x1920, world drawn 1:1
  landscape -> 1920x1080, world drawn at LZ (default 0.7) around the camera centre, so a wider slice of the
               world is visible; screen-glued elements (par == 0: titles, borders, buttons) are fitted to the
               frame height instead so nothing designed for the portrait frame falls off the top or bottom.
Everything is drawn at SS x for anti-aliasing and reduced in finish().
In the portrait frame the camera's zoom is held within a shot (folk2d/fit.py sets HOLD; FOLK_STEADY=0 turns that off). A
shot can also be zoomed in on its cast (FIT); that is off unless FOLK_FILL is set above 1.
"""
import math, os, glob
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageChops, ImageFilter

W, H = 1080, 1920
SS = int(os.environ.get("FOLK_SS", "2"))
INK = (38, 22, 46)

ASPECT = os.environ.get("FOLK_ASPECT", "shorts").strip().lower()
if ASPECT in ("landscape", "wide", "16:9", "16x9", "horizontal", "yt", "youtube"):
    ASPECT = "landscape"; OW, OH = 1920, 1080
    LZ = float(os.environ.get("FOLK_LZ", "0.7"))
else:
    ASPECT = "shorts"; OW, OH = 1080, 1920; LZ = 1.0
UZ = OH / H                                        # scale for screen-glued (par == 0) elements
# extra world width (design units) each side that a wide frame can reveal; 0 for portrait
XPAD = max(0, int((OW / LZ - W) / 2 * 1.25))
# design-space x range covered by the screen for par == 0 elements
UX0, UX1 = W / 2 - OW / 2 / UZ, W / 2 + OW / 2 / UZ
# Portrait fill (folk2d/fit.py). FIT = (k, tx, ty): zoom about the frame centre and shift (output px) applied on top of the
# story's camera for the shot being drawn, None = as composed. MEASURE = fit's dry pass: nothing is rasterised and the
# screen box of every main-plane character / animal is collected in FIGURES. CLEAN = the first frames of the video
# (fit.Renderer sets it): a flash is not drawn there, because the first frame is what a viewer swipes past or stays on.
# NO_PLATE / NO_TITLES = a Short whose words the renderer writes itself (folk2d/overlay.py): the story's caption plate
# and its screen titles (par == 0, size >= 48: the keyword across the figure, the name over the last shot) are not
# drawn. text(..., label=True) is the wording of a thing in the picture (the Follow button) and stays.
# HOLD = the zoom the camera keeps while a shot is drawn, whatever the story's set_cam() asks for (fit.Renderer sets it:
# the camera of a Short does not zoom during a shot), None = the story's own. ASKED = the zooms the story asked for
# during a dry pass (fit.widest reads them).
FIT = None; MEASURE = False; FIGURES = []; CLEAN = False; NO_PLATE = False; NO_TITLES = False; HOLD = None; ASKED = []
class _NoDraw:
    def __getattr__(self, name): return lambda *a, **k: None
_NODRAW = _NoDraw()

# ---------- easing / keyframes ----------
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def lerp(a, b, t): return a + (b - a) * t
def smooth(t): t = clamp(t); return t * t * t * (t * (t * 6 - 15) + 10)
def ease_out(t): t = clamp(t); return 1 - (1 - t) ** 3
def ease_in(t): t = clamp(t); return t ** 3
def ease_io(t): t = clamp(t); return 3 * t * t - 2 * t ** 3
def back(t, s=1.70158): t = clamp(t) - 1; return t * t * ((s + 1) * t + s) + 1      # overshoot then settle
def spring(t, k=9.0, d=5.0): t = clamp(t); return 1 - math.exp(-d * t) * math.cos(k * t) if t < 1 else 1.0
def prog(f, a, b): return clamp((f - a) / max(1.0, (b - a)))
def kf(f, keys, ease=smooth):
    """keyframes [(frame, value), ...] -> value at f (values may be numbers or tuples)"""
    if f <= keys[0][0]: return keys[0][1]
    for (f0, v0), (f1, v1) in zip(keys, keys[1:]):
        if f <= f1:
            t = ease((f - f0) / max(1e-9, f1 - f0))
            if isinstance(v0, (tuple, list)): return tuple(lerp(a, b, t) for a, b in zip(v0, v1))
            return lerp(v0, v1, t)
    return keys[-1][1]
def hexc(h): h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
def mixc(a, b, t): return tuple(int(lerp(x, y, t)) for x, y in zip(a, b))
def shade(c, k): return tuple(int(clamp(v * k, 0, 255)) for v in c)

# ---------- outline style ----------
# FOLK_OUTLINE=none (default): pure flat colour, no outlines at all - shapes are separated only by their fills.
# FOLK_OUTLINE=soft: thin lines in a darker tint of the fill.   FOLK_OUTLINE=ink: the classic thick dark-plum line.
# FOLK_OUTLINE_W scales every outline/stroke width.
OUTLINE = os.environ.get("FOLK_OUTLINE", "none").strip().lower()
OLW_K = float(os.environ.get("FOLK_OUTLINE_W", {"none": "0.4", "soft": "0.45"}.get(OUTLINE, "1.0")))
def resolve_ol(fill, ol, olw):
    """-> (outline colour or None, outline width in the caller's units). fill=None marks text, which keeps a thin dark edge."""
    if not ol or olw <= 0: return None, 0
    if OUTLINE == "none" and fill is not None: return None, 0
    if OUTLINE == "soft" and fill is not None and tuple(ol[:3]) == INK:
        ol = mixc(shade(tuple(fill[:3]), 0.6), INK, 0.3)
    return tuple(ol[:3]), olw * OLW_K

# ---------- fonts ----------
_FONT_CACHE = {}
_FONT_PATH = {}
KIT_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
NEED_DEVANAGARI = os.environ.get("FOLK_DEVANAGARI", "0") == "1"
def _has_devanagari(f):
    """a font without the glyph draws its .notdef box for both characters, so the two renders are identical"""
    try:
        def r(ch):
            im = Image.new("L", (90, 90), 0); ImageDraw.Draw(im).text((8, 8), ch, font=f, fill=255); return im.tobytes()
        return r("\u0915") != r("\ue000") and r("\u0923") != r("\ue000")
    except Exception: return False
def _font_candidates(bold):
    cands = [os.environ.get("FOLK_FONT", "")]
    kit = os.path.join(KIT_DIR, "fonts")
    pat = ["*Bold*.ttf", "*Bold*.otf", "*.ttf", "*.otf"] if bold else ["*Regular*.ttf", "*Regular*.otf", "*.ttf", "*.otf"]
    for p in pat: cands += sorted(glob.glob(os.path.join(kit, p)))
    names = ["NotoSansDevanagari-Bold", "NotoSansDevanagari[wdth,wght]", "NotoSerifDevanagari-Bold", "Mukta-Bold", "Hind-Bold", "Poppins-Bold",
             "NotoSans-Bold", "DejaVuSans-Bold", "FreeSansBold", "FreeSerifBold", "NirmalaB", "segoeuib", "arialbd"] if bold else \
            ["NotoSansDevanagari-Regular", "Mukta-Regular", "Hind-Regular", "Poppins-Regular", "NotoSans-Regular", "DejaVuSans", "FreeSans", "FreeSerif", "Nirmala", "segoeui", "arial"]
    dirs = ["/usr/share/fonts", os.path.expanduser("~/.fonts"), os.path.expanduser("~/.local/share/fonts"), os.path.expanduser("~/Library/Fonts"),
            os.path.join(os.environ.get("WINDIR", r"C:\Windows"), "Fonts")]
    for n in names:
        for d in dirs:
            if os.path.isdir(d): cands += glob.glob(os.path.join(d, "**", n + ".*"), recursive=True)
    return [p for p in cands if p and os.path.isfile(p)]
def font(size, bold=True):
    """first usable font (bundled kit font first; set FOLK_FONT=/path/font.ttf to force one, FOLK_DEVANAGARI=1 to require Devanagari glyphs)"""
    size = max(4, int(size))
    key = (size, bold)
    if key in _FONT_CACHE: return _FONT_CACHE[key]
    if bold in _FONT_PATH and _FONT_PATH[bold]:
        f = ImageFont.truetype(_FONT_PATH[bold], size); _FONT_CACHE[key] = f; return f
    for p in _font_candidates(bold):
        try:
            f = ImageFont.truetype(p, size)
            if NEED_DEVANAGARI and not _has_devanagari(f): continue
            _FONT_PATH[bold] = p; _FONT_CACHE[key] = f; return f
        except Exception: pass
    _FONT_PATH[bold] = None
    try: f = ImageFont.load_default(size)
    except Exception: f = ImageFont.load_default()
    _FONT_CACHE[key] = f; return f

_GRAD = {}; _VIG = {}; _FLASH = {}
# Per-process caches of things that are identical from frame to frame (sources for paste are kept in RGBA so paste()
# does not convert a full-frame image every call).  Bounded dicts: oldest entry is dropped once cap is reached.
_GLOW_BASE = {}; _GLOW = {}; _SHADOW = {}; _SOLID = {}; _SOLID_FULL = {}; _TEXT = {}; _HALO = {}
def _memo(d, key, make, cap=24):
    v = d.get(key)
    if v is None:
        if len(d) >= cap: del d[next(iter(d))]
        v = d[key] = make()
    return v
def _solid(size, color):
    """RGBA constant-colour image (a paste source; same pixels as the RGB image Pillow would convert on the fly)"""
    size, color = tuple(size), tuple(color[:3]); full = size == (OW * SS, OH * SS)
    return _memo(_SOLID_FULL if full else _SOLID, (size, color), lambda: Image.new("RGBA", size, color + (255,)), 4 if full else 8)
def _radial(n, fn):
    yy, xx = np.mgrid[-1:1:n * 1j, -1:1:n * 1j]
    return fn(np.clip(1 - np.sqrt(xx * xx + yy * yy), 0, 1))
def _vig_pieces(mask, color, strip=32):
    """split a full-frame L mask into (x, y, solid RGBA, mask crop) pieces that skip the mask's zero region.
    paste() with mask 0 is an exact identity, so pasting only the pieces is bit-identical to one full-frame paste
    while touching ~2/3 of the pixels (the vignette is 0 inside a central ellipse; each row's zero set is one run)."""
    a = np.asarray(mask); h, w = a.shape; pieces = []
    for y0 in range(0, h, strip):
        rows = a[y0:y0 + strip]
        if not rows.any(): continue
        zx0, zx1 = 0, w                                     # zero rectangle shared by every row of the strip (intersection of the runs)
        for r in rows:
            zc = np.flatnonzero(r == 0)
            if len(zc) == 0 or zc[-1] - zc[0] + 1 != len(zc): zx0, zx1 = 0, 0; break        # no zeros / not one contiguous run -> paste the full row
            zx0, zx1 = max(zx0, zc[0]), min(zx1, zc[-1] + 1)
        spans = [(0, w)] if zx0 >= zx1 else [(0, int(zx0)), (int(zx1), w)]
        for x0, x1 in spans:
            if x1 <= x0: continue
            box = (x0, y0, x1, min(h, y0 + strip))
            pieces.append((x0, y0, Image.new("RGBA", (box[2] - x0, box[3] - y0), tuple(color[:3]) + (255,)), mask.crop(box)))
    return pieces
_BLANK = {}
class Canvas:
    def __init__(self):
        # the frame image is created on first use: a story's first call is normally gradient(), which then just copies the
        # cached gradient instead of filling a black canvas and pasting over it (Image.new with a colour is a slow per-pixel fill)
        self._img = None; self._d = None; self._abox = None
        self.cam = dict(x=W / 2, y=H / 2, zoom=1.0, roll=0.0)
        self.faces = []                                                           # screen-px keep-out boxes round character heads (see mark_face / text)
        self._fig = None                                                          # MEASURE: running screen box of the figure being drawn
        self._figtop = None; self._marking = False                                # ... and the highest point it really draws (its head box left out)
    def _set_img(self, im):
        self._img = im; self._d = _NODRAW if MEASURE else ImageDraw.Draw(im, "RGBA")
    @property
    def img(self):
        if self._img is None:
            if MEASURE: self._set_img(Image.new("RGBA", (4, 4), (0, 0, 0, 255)))
            else: self._set_img(_memo(_BLANK, (OW * SS, OH * SS), lambda: Image.new("RGBA", (OW * SS, OH * SS), (0, 0, 0, 255)), 1).copy())
        return self._img
    @img.setter
    def img(self, im): self._set_img(im)
    @property
    def d(self):
        if self._d is None: self.img
        return self._d
    def alpha_mark(self, cx, cy, rad, ry=None):
        """record that a translucent (alpha < 255) colour was written STRAIGHT into the canvas (self.d with an RGBA fill, or
        paste() of a non-opaque RGBA source) around screen pixel (cx, cy) within rad (x) / ry (y) pixels; finish() needs
        the premultiplied reduce only inside this bbox"""
        if ry is None: ry = rad
        x0, y0, x1, y1 = int(cx - rad) - 1, int(cy - ry) - 1, int(cx + rad) + 2, int(cy + ry) + 2
        b = self._abox
        self._abox = (x0, y0, x1, y1) if b is None else (min(b[0], x0), min(b[1], y0), max(b[2], x1), max(b[3], y1))

    # ----- camera: parallax factor p (1 = world, 0 = glued to screen)
    @staticmethod
    def Z(par): return UZ if par == 0 else LZ
    def T(self, x, y, par=1.0):
        c = self.cam
        z = 1 + (c['zoom'] - 1) * par
        cx = W / 2 + (c['x'] - W / 2) * par; cy = H / 2 + (c['y'] - H / 2) * par
        dx, dy = (x - cx) * z, (y - cy) * z
        if c['roll']:
            r = math.radians(c['roll']); dx, dy = dx * math.cos(r) - dy * math.sin(r), dx * math.sin(r) + dy * math.cos(r)
        k = self.Z(par)
        if FIT and par:
            q = min(par, 1.0); fk = 1 + (FIT[0] - 1) * q; dx = dx * fk + FIT[1] * q; dy = dy * fk + FIT[2] * q
        px, py = (OW / 2 + dx * k) * SS, (OH / 2 + dy * k) * SS
        if self._fig is not None: self._reach(px, py, 0)
        return (px, py)
    def S(self, v, par=1.0):
        v = v * (1 + (self.cam['zoom'] - 1) * par) * SS * self.Z(par)
        return v * (1 + (FIT[0] - 1) * min(par, 1.0)) if FIT and par else v
    def set_cam(self, x=W / 2, y=H / 2, zoom=1.0, roll=0.0):
        if MEASURE: ASKED.append(zoom)
        self.cam.update(x=x, y=y, zoom=zoom if HOLD is None else HOLD, roll=roll)
    def _reach(self, px, py, r):
        b = self._fig
        if not self._marking and py - r < self._figtop: self._figtop = py - r
        if px - r < b[0]: b[0] = px - r
        if py - r < b[1]: b[1] = py - r
        if px + r > b[2]: b[2] = px + r
        if py + r > b[3]: b[3] = py + r
    def fig_begin(self, par=1.0):
        """fit's dry pass: start collecting the screen box of one main-plane figure; True when this call opened it"""
        if not MEASURE or par < 0.9 or self._fig is not None: return False
        self._fig = [1e9, 1e9, -1e9, -1e9]; self._figface = None; self._figtop = 1e9; return True
    def fig_end(self):
        b, self._fig = self._fig, None
        if b and b[2] > b[0] and b[3] > b[1]:                                    # (x0, y0, x1, y1, top of the head box[, the head box itself, the highest point drawn]): props and raised arms reach above the head
            fb = self._figface
            FIGURES.append((b[0] / SS, b[1] / SS, b[2] / SS, b[3] / SS, (b[1] if fb is None else fb[1]) / SS)
                           + ((*(v / SS for v in fb), min(self._figtop, b[3]) / SS) if fb else ()))

    # ----- background
    def gradient(self, stops):
        if MEASURE: return
        key = tuple((p, tuple(c)) for p, c in stops)
        if key not in _GRAD:
            ys = np.linspace(0, 1, OH * SS)
            arr = np.zeros((OH * SS, 1, 3), np.uint8)
            for ch in range(3):
                arr[:, 0, ch] = np.interp(ys, [s[0] for s in stops], [s[1][ch] for s in stops])
            _GRAD[key] = Image.fromarray(arr).resize((OW * SS, OH * SS)).convert("RGBA")
        if self._img is None: self._set_img(_GRAD[key].copy())
        else: self.img.paste(_GRAD[key], (0, 0))
    def glow(self, x, y, r, color, alpha=0.8, par=1.0):
        px, py = self.T(x, y, par); pr = max(2, int(self.S(r, par)))
        if MEASURE: return
        base = _memo(_GLOW_BASE, alpha, lambda: Image.fromarray(_radial(96, lambda d: (255 * alpha * d ** 2).astype(np.uint8))))
        a = _memo(_GLOW, (pr, alpha), lambda: base.resize((2 * pr, 2 * pr), Image.BICUBIC))
        self.img.paste(_solid(a.size, color), (int(px - pr), int(py - pr)), a)
    def shadow(self, x, y, rx, ry, alpha=0.3, color=(24, 12, 34), par=1.0):
        """soft elliptical ground shadow (world coords)"""
        px, py = self.T(x, y, par); a_ = max(2, int(self.S(rx, par))); b_ = max(2, int(self.S(ry, par)))
        if MEASURE: return
        base = _memo(_GLOW_BASE, ("sh", alpha), lambda: Image.fromarray(_radial(64, lambda d: (255 * alpha * np.sqrt(d)).astype(np.uint8))))
        m = _memo(_SHADOW, (a_, b_, alpha), lambda: base.resize((2 * a_, 2 * b_), Image.BICUBIC), 64)
        self.img.paste(_solid(m.size, color), (int(px - a_), int(py - b_)), m)
    def vignette(self, strength=0.45):
        if MEASURE: return
        if strength not in _VIG:
            n = 128; yy, xx = np.mgrid[-1:1:n * 1j, -1:1:n * 1j]
            d = np.clip((np.sqrt(xx * xx * 0.8 + yy * yy * 0.6) - 0.55) / 0.9, 0, 1)
            m = Image.fromarray((255 * strength * d ** 1.5).astype(np.uint8)).resize((OW * SS, OH * SS), Image.BICUBIC)
            _VIG[strength] = _vig_pieces(m, (10, 6, 24))
        for x, y, src, mask in _VIG[strength]: self.img.paste(src, (x, y), mask)
    def flash(self, a, color=(255, 255, 255)):
        # ImageDraw does not alpha-blend onto an RGBA image (it would overwrite with a translucent white that finish() flattens to pure white)
        a = min(clamp(a), 0.55)                                                                                                            # never a blank white frame; stories tend to ask for ~0.85
        if a <= 0.01 or MEASURE or CLEAN: return
        m = _memo(_FLASH, int(255 * a), lambda: Image.new("L", (OW * SS, OH * SS), int(255 * a)), 8)
        self.img.paste(_solid(self.img.size, color), (0, 0), m)

    # ----- primitives (all take world coords)
    @staticmethod
    def _tl(c): return c is not None and len(c) == 4 and c[3] < 255          # translucent colour: ImageDraw writes its alpha straight into the canvas
    def _mark_pts(self, P, w=0):
        xs = [p[0] for p in P]; ys = [p[1] for p in P]
        self.alpha_mark((min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2, (max(xs) - min(xs)) / 2 + w, (max(ys) - min(ys)) / 2 + w)
    def poly(self, pts, fill, ol=INK, olw=5, par=1.0):
        P = [self.T(x, y, par) for x, y in pts]
        if len(P) < 2: return
        ol, olw = resolve_ol(fill, ol, olw)
        if fill is not None and len(P) >= 3:
            if len(fill) == 4 and fill[3] < 255: self._blend_poly(P, fill)
            else: self.d.polygon(P, fill=fill)
        if ol:
            wd = max(1, int(self.S(olw, par)))
            if self._tl(ol): self._mark_pts(P, wd)
            self.d.line(P + [P[0]], fill=ol, width=wd, joint="curve")
    def _blend_poly(self, P, fill):
        """translucent fill: Pillow does not blend RGBA colours on RGBA images, so composite a bbox-sized layer"""
        x0, y0 = int(min(p[0] for p in P)) - 1, int(min(p[1] for p in P)) - 1
        x1, y1 = int(max(p[0] for p in P)) + 2, int(max(p[1] for p in P)) + 2
        x0, y0 = max(x0, 0), max(y0, 0); x1, y1 = min(x1, self.img.width), min(y1, self.img.height)
        if x1 <= x0 or y1 <= y0: return
        lay = Image.new("RGBA", (x1 - x0, y1 - y0), (0, 0, 0, 0))
        ImageDraw.Draw(lay).polygon([(x - x0, y - y0) for x, y in P], fill=tuple(fill))
        self.img.alpha_composite(lay, (x0, y0))
    def ell(self, cx, cy, rx, ry, fill, ol=INK, olw=5, par=1.0):
        x, y = self.T(cx, cy, par); a, b = abs(self.S(rx, par)), abs(self.S(ry, par))
        if self._fig is not None: self._reach(x, y - b, 0); self._reach(x, y + b, 0); self._reach(x - a, y, 0); self._reach(x + a, y, 0)
        ol, olw = resolve_ol(fill, ol, olw)
        wd = max(1, int(self.S(olw, par))) if ol else 0
        if self._tl(fill) or self._tl(ol): self.alpha_mark(x, y, a + wd, b + wd)
        self.d.ellipse([x - a, y - b, x + a, y + b], fill=fill, outline=ol, width=wd)
    def clip_ell(self, clip_pts, cx, cy, rx, ry, fill, par=1.0):
        """ellipse clipped to a polygon (L-mode mask over the polygon's bbox) - lets an oversized pupil sit in the eye corner"""
        P = [self.T(x, y, par) for x, y in clip_pts]
        if len(P) < 3: return
        x0, y0 = max(int(min(p[0] for p in P)) - 1, 0), max(int(min(p[1] for p in P)) - 1, 0)
        x1, y1 = min(int(max(p[0] for p in P)) + 2, self.img.width), min(int(max(p[1] for p in P)) + 2, self.img.height)
        if x1 <= x0 or y1 <= y0: return
        mask = Image.new("L", (x1 - x0, y1 - y0), 0)
        ImageDraw.Draw(mask).polygon([(x - x0, y - y0) for x, y in P], fill=255)
        lay = Image.new("RGBA", mask.size, (0, 0, 0, 0))
        x, y = self.T(cx, cy, par); a, b = abs(self.S(rx, par)), abs(self.S(ry, par))
        ImageDraw.Draw(lay).ellipse([x - a - x0, y - b - y0, x + a - x0, y + b - y0], fill=tuple(fill[:3]) + (255,))
        lay.putalpha(ImageChops.multiply(lay.getchannel("A"), mask))
        self.img.alpha_composite(lay, (x0, y0))
    def rrect(self, x0, y0, x1, y1, rad, fill, ol=INK, olw=5, par=1.0):
        a = self.T(x0, y0, par); b = self.T(x1, y1, par)
        box = [min(a[0], b[0]), min(a[1], b[1]), max(a[0], b[0]), max(a[1], b[1])]
        rad = min(self.S(rad, par), (box[2] - box[0]) / 2, (box[3] - box[1]) / 2)
        ol, olw = resolve_ol(fill, ol, olw)
        wd = max(1, int(self.S(olw, par))) if ol else 0
        if self._tl(fill) or self._tl(ol): self._mark_pts([(box[0], box[1]), (box[2], box[3])], wd)
        self.d.rounded_rectangle(box, radius=max(0, rad), fill=fill, outline=ol, width=wd)
    def line(self, pts, color, w=4, par=1.0):
        if len(pts) < 2: return
        P = [self.T(x, y, par) for x, y in pts]; wd = max(1, int(self.S(w, par)))
        if self._tl(color): self._mark_pts(P, wd)
        self.d.line(P, fill=color, width=wd, joint="curve")
    def arc(self, cx, cy, rx, ry, a0, a1, color, w=4, par=1.0):
        pts = [(cx + rx * math.cos(math.radians(a)), cy + ry * math.sin(math.radians(a))) for a in np.linspace(a0, a1, 24)]
        self.line(pts, color, w, par)
    def cap(self, p1, p2, r1, r2, fill, ol=INK, olw=5, par=1.0):
        """tapered capsule between two world points (limbs)"""
        def shape(ra, rb, col):
            (x1, y1), (x2, y2) = self.T(*p1, par), self.T(*p2, par)
            ra, rb = abs(self.S(ra, par)), abs(self.S(rb, par))
            if self._fig is not None: self._reach(x1, y1, ra); self._reach(x2, y2, rb)
            if self._tl(col): self._mark_pts([(x1, y1), (x2, y2)], max(ra, rb))
            ang = math.atan2(y2 - y1, x2 - x1) + math.pi / 2; nx, ny = math.cos(ang), math.sin(ang)
            self.d.polygon([(x1 + nx * ra, y1 + ny * ra), (x2 + nx * rb, y2 + ny * rb), (x2 - nx * rb, y2 - ny * rb), (x1 - nx * ra, y1 - ny * ra)], fill=col)
            self.d.ellipse([x1 - ra, y1 - ra, x1 + ra, y1 + ra], fill=col); self.d.ellipse([x2 - rb, y2 - rb, x2 + rb, y2 + rb], fill=col)
        ol, olw = resolve_ol(fill, ol, olw)
        if ol: shape(r1 + olw, r2 + olw, ol)
        shape(r1, r2, fill)
    def dots(self, pts, r, color, par=1.0):
        tl = self._tl(color)
        for x, y in pts:
            a, b = self.T(x, y, par); rr = abs(self.S(r, par))
            if self._fig is not None: self._reach(a, b, rr)
            if tl: self.alpha_mark(a, b, rr)
            self.d.ellipse([a - rr, b - rr, a + rr, b + rr], fill=color)

    # ----- text
    @staticmethod
    def _text_sprite(s, size_px, fill, ol, olw_px, bold):
        """text block rendered on a transparent RGBA sprite, cropped to its bbox (None if nothing was drawn)"""
        f = font(size_px, bold)
        tw = max(int(OW * SS), int(f.getlength(s) + size_px * 2))
        tmp = Image.new("RGBA", (tw, int(size_px * 3)), (0, 0, 0, 0))
        td = ImageDraw.Draw(tmp)
        td.text((tw / 2, size_px * 1.5), s, font=f, fill=tuple(fill[:3]) + (255,), anchor="mm", stroke_width=int(olw_px) if ol else 0, stroke_fill=(tuple(ol[:3]) if ol else tuple(fill[:3])) + (255,))
        bb = tmp.getbbox()
        return tmp.crop(bb) if bb else None
    @staticmethod
    def _halo(tmp, size_px):
        # soft dark halo behind big titles so they stay legible over busy art and bright sprites
        pad = int(size_px * 0.45); r = size_px * 0.16
        a = Image.new("L", (tmp.width + 2 * pad, tmp.height + 2 * pad), 0); a.paste(tmp.getchannel("A"), (pad, pad))
        a = a.filter(ImageFilter.GaussianBlur(r)).point(lambda v: min(255, int(v * 1.6 * 0.72)))
        halo = Image.new("RGBA", a.size, (12, 8, 30, 255)); halo.putalpha(a)
        return halo
    def _blit_text(self, s, px, py, size_px, fill, ol, olw_px, scale=1.0, alpha=1.0, bold=True, glow=False):
        """draw a text block centred at screen pixel (px, py); sizes already in output pixels * SS"""
        if not s or size_px < 2 or MEASURE: return
        tkey = (s, size_px, tuple(fill[:3]), tuple(ol[:3]) if ol else None, int(olw_px) if ol else 0, bold)
        tmp = _memo(_TEXT, tkey, lambda: self._text_sprite(s, size_px, fill, ol, olw_px, bold), 64)
        if tmp is None: return
        if scale != 1.0: tmp = tmp.resize((max(1, int(tmp.width * scale)), max(1, int(tmp.height * scale))), Image.LANCZOS)
        if alpha < 1:
            if scale == 1.0: tmp = tmp.copy()                       # never mutate the cached sprite
            tmp.putalpha(tmp.getchannel("A").point(lambda v: int(v * clamp(alpha))))
        if glow and size_px >= 40 * SS:
            halo = _memo(_HALO, (tkey, scale, alpha), lambda: self._halo(tmp, size_px), 16)
            self.img.alpha_composite(halo, (int(px - halo.width / 2), int(py - halo.height / 2)))
        tx, ty = int(px - tmp.width / 2), int(py - tmp.height / 2)
        self.alpha_mark(tx + tmp.width / 2, ty + tmp.height / 2, tmp.width / 2, tmp.height / 2)     # paste(tmp, mask=tmp) leaves alpha < 255 on the anti-aliased edges
        self.img.paste(tmp, (tx, ty), tmp)
    def text(self, s, x, y, size, fill=(255, 240, 210), ol=INK, olw=6, scale=1.0, alpha=1.0, par=0.0, bold=True, anchor="mm", glow=True, label=False):
        if MEASURE or (NO_TITLES and par == 0 and size >= 48 and not label): return
        k = self.Z(par)
        px, py = self.T(x, y, par)
        ol, olw = resolve_ol(None, ol, olw)          # text keeps a dark edge for legibility, just thinner
        kd = 1.0
        if par == 0 and self.faces and size >= 48: py, kd = self._dodge_faces(str(s), px, py, size * k * SS, bold)
        if par == 0 and size >= 48:                  # a screen title wider than the frame is shrunk to fit it, not cut at both ends
            wide = font(size * k * SS * kd, bold).getlength(str(s))
            if wide > 0.9 * OW * SS: kd *= 0.9 * OW * SS / wide
        self._blit_text(str(s), px, py, size * k * SS * kd, fill, ol, olw * k * SS * kd, scale, alpha, bold, glow)
    def mark_face(self, pts, par=1.0):
        """record a keep-out box (world points -> screen px) round a character's head; screen-glued titles (par == 0) move off it"""
        self._marking = True                                                      # the keep-out box is roomier than the head: it does not count as drawn
        try: xs, ys = zip(*[self.T(qx, qy, par) for qx, qy in pts])
        finally: self._marking = False
        self.faces.append((min(xs), min(ys), max(xs), max(ys)))
        if self._fig is not None: self._figface = (min(xs), min(ys), max(xs), max(ys))
    def _dodge_faces(self, s, px, py, size_px, bold):
        """keep a screen-space title off every marked face: nearest clear spot up (sky) or down, a modest shrink counting as extra travel; returns (py, size factor)"""
        f = font(size_px, bold); w = f.getlength(s) + size_px * 0.5; h = size_px * 1.3
        if ASPECT == "landscape": top, bot = 70 * SS, (OH - 240) * SS            # title band: clear of the bottom caption plate
        else: top, bot = self.T(W / 2, 420, 0)[1], self.T(W / 2, H - 190, 0)[1]  # below the top caption plate, above the bottom safe zone
        def hit(y, kk):
            x0, y0, x1, y1 = px - w * kk / 2, y - h * kk / 2, px + w * kk / 2, y + h * kk / 2
            return sum(max(0.0, min(x1, b[2]) - max(x0, b[0])) * max(0.0, min(y1, b[3]) - max(y0, b[1])) for b in self.faces)
        if hit(py, 1.0) <= 0: return py, 1.0
        big = max(self.faces, key=lambda b: b[3] - b[1])
        if big[3] - big[1] > 0.35 * OH * SS:                                      # a close-up (folk2d/fit.py): the head has the upper half, so the title sits on the chest under it and stays there
            return min(big[3] + h / 2 + 12 * SS, bot - h / 2), 1.0
        step = 6 * SS * UZ; best = None; least = (hit(py, 1.0), py, 1.0)
        for kk in (1.0, 0.86, 0.74):
            for sgn in (-1, 1):
                y = py
                while True:
                    y += sgn * step
                    if y - h * kk / 2 < top or y + h * kk / 2 > bot: break
                    a = hit(y, kk)
                    if a <= 0:
                        cost = abs(y - py) * (1.0 if sgn < 0 else 1.15) + (1 - kk) * 900 * SS * UZ
                        if best is None or cost < best[0]: best = (cost, y, kk)
                        break
                    if a < least[0]: least = (a, y, kk)
        return (best[1], best[2]) if best else (least[1], least[2])
    def wrap(self, s, size, maxw):
        """wrap s into lines no wider than maxw (same units as size)"""
        f = font(size * SS); words = str(s).split(); lines, cur = [], ""
        for w in words:
            t = (cur + " " + w).strip()
            if f.getlength(t) / SS <= maxw or not cur: cur = t
            else: lines.append(cur); cur = w
        if cur: lines.append(cur)
        return lines
    def subtitle(self, s, t=1.0, top=150, size=64, maxw=900):
        """Compact, readable caption plate in SCREEN space; prefer 1 line, max 2.
        shorts: plate near the top (top=150 px); landscape: plate anchored above the bottom edge."""
        if not s or MEASURE or NO_PLATE: return
        s = str(s).strip()
        if ASPECT == "landscape":
            size = int(size * 0.72); maxw = max(maxw, 1500)
            sizes = [size] + [v for v in (44, 40, 36, 32, 28, 24) if v < size]
        else:
            sizes = [size] + [v for v in (60, 56, 52, 48, 44, 40, 36, 32, 28) if v < size]
        lines = [s]
        for candidate in sizes:
            size = candidate
            lines = self.wrap(s, size, maxw)
            if len(lines) <= 2: break
        if len(lines) > 2:                                   # extremely long caption: force 2 lines, shrink to fit
            words = s.split(); mid = len(words) // 2
            lines = [" ".join(words[:mid]), " ".join(words[mid:])]
            f = font(size * SS)
            while size > 14 and max(f.getlength(l) / SS for l in lines) > maxw:
                size -= 2; f = font(size * SS)
        f = font(size * SS)
        text_w = max((f.getlength(line) / SS for line in lines), default=0)
        plate_w = min(maxw + 36, max(340, text_w + 76))
        lh = size * 1.24; hh = lh * len(lines) + 34
        sc = 0.96 + 0.04 * back(t); a = clamp(t * 2.5)
        cy = (OH - 70 - hh / 2) if ASPECT == "landscape" else (top + hh / 2)
        x0, x1 = OW / 2 - plate_w / 2 * sc, OW / 2 + plate_w / 2 * sc
        y0 = cy - hh / 2 * sc
        box = [x0 * SS, y0 * SS, x1 * SS, (y0 + hh * sc) * SS]
        # plate layer only as big as the plate: an EVEN whole-pixel offset keeps Pillow's round-half-even of the .5 edge coordinates identical
        bx, by = (int(box[0]) - 2) & ~1, (int(box[1]) - 2) & ~1; bw, bh = int(box[2]) + 4 - bx, int(box[3]) + 4 - by
        if bx < 0 or by < 0 or bx + bw > OW * SS or by + bh > OH * SS: bx = by = 0; bw, bh = OW * SS, OH * SS   # off-frame plate: keep Pillow's own clipping
        lay = Image.new("RGBA", (bw, bh), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
        ld.rounded_rectangle([box[0] - bx, box[1] - by, box[2] - bx, box[3] - by], radius=30 * SS, fill=(14, 10, 40, int(190 * a)))
        self.img.alpha_composite(lay, (bx, by))
        for i, ln in enumerate(lines):
            self._blit_text(ln, OW / 2 * SS, (y0 + (17 + lh * (i + 0.5)) * sc) * SS, size * SS, (255, 246, 226), (20, 12, 44), 5 * SS * OLW_K, scale=sc, alpha=a)
    def finish(self):
        im = self.img
        if MEASURE: return im
        if SS > 1:
            # Image.reduce() on RGBA round-trips through premultiplied RGBa (two full-frame converts, ~3x the reduce itself).
            # Premultiplication only matters where alpha < 255; Canvas primitives always write alpha 255, and the world.py
            # effects that draw RGBA fills straight onto self.d register their bbox with alpha_mark().  So reduce the frame
            # with the core op and redo just that bbox exactly (bit-identical), unless the bbox is most of the frame.
            bb = self._abox
            if bb: bb = (max(0, bb[0]), max(0, bb[1]), min(im.width, bb[2]), min(im.height, bb[3]))
            if bb and (bb[2] <= bb[0] or bb[3] <= bb[1]): bb = None
            if bb and (bb[2] - bb[0]) * (bb[3] - bb[1]) > 0.4 * im.width * im.height: im = im.reduce(SS)
            else:
                try:
                    red = im._new(im.im.reduce((SS, SS), (0, 0, im.width, im.height)))
                    if bb:
                        x0, y0 = bb[0] // SS * SS, bb[1] // SS * SS; x1, y1 = -(-bb[2] // SS) * SS, -(-bb[3] // SS) * SS
                        red.paste(im.crop((x0, y0, x1, y1)).reduce(SS), (x0 // SS, y0 // SS))
                    im = red
                except Exception: im = im.reduce(SS)
        im = im.convert("RGB")
        return grade(im) if GRADE != "none" else im

# ---------- colour grade ----------
# FOLK_GRADE=folk (default): earthy folk-painting look (Pattachitra / Kalamkari) - darker exposure and midtones, warm sandalwood
# tint, deep maroon shadows / ochre highlights, fine grain; hues are kept, every colour becomes a darker tone of itself.
# FOLK_GRADE=series: the older cinematic look (desaturated, plum shadows / amber highlights).  FOLK_GRADE=none keeps the raw colours.
# FOLK_GRADE_K scales the strength (1.0 default).
GRADE = os.environ.get("FOLK_GRADE", "folk").strip().lower()
GRADE_K = clamp(float(os.environ.get("FOLK_GRADE_K", "1.0")), 0.0, 2.0)
FOLK = GRADE == "folk"
_GRAIN = None
_LUT = None
_MASKS = None
def _lut():
    global _LUT
    if _LUT is None:
        xs = np.linspace(0, 1, 256)
        if FOLK:
            y = xs ** (1 + 0.22 * GRADE_K)                                     # deeper midtones
            y = 0.5 + (y - 0.5) * (1 + 0.08 * GRADE_K)                         # a little more contrast
            y = y * (1 - 0.16 * GRADE_K) + 0.015 * GRADE_K                      # lower exposure, lift blacks a touch
            tint = (1.0, 1 - 0.035 * GRADE_K, 1 - 0.11 * GRADE_K)              # warm sandalwood cast: whites go parchment, blues go indigo
            _LUT = sum(([int(round(v * t * 255)) for v in np.clip(y, 0, 1)] for t in tint), [])
        else:
            y = xs ** (1 + 0.10 * GRADE_K)                                         # darker midtones
            y = 0.5 + (y - 0.5) * (1 + 0.10 * GRADE_K)                             # a little more contrast
            y = y * (1 - 0.06 * GRADE_K) + 0.02 * GRADE_K                           # lift blacks slightly, pull whites off peak
            _LUT = [int(round(v * 255)) for v in np.clip(y, 0, 1)] * 3            # one 8-bit curve per RGB channel for Image.point
    return _LUT
def _masks():
    """8-bit luma -> shadow / highlight blend weights (the sh*0.22K and hi*0.14K terms of the split tone)"""
    global _MASKS
    if _MASKS is None:
        l = np.arange(256) / 255.0
        ks, kh = (0.26, 0.16) if FOLK else (0.22, 0.14)
        sh = np.clip(1 - l * 1.6, 0, 1) * ks * GRADE_K
        hi = np.clip(l * 1.6 - 0.6, 0, 1) * kh * GRADE_K
        _MASKS = ([int(round(v * 255)) for v in sh], [int(round(v * 255)) for v in hi])
    return _MASKS
def _grain(w, h):
    global _GRAIN
    if _GRAIN is None or _GRAIN.size[1] < h + 256 or _GRAIN.size[0] < w + 256:
        g = np.random.RandomState(7).normal(0, 1, (h + 256, w + 256)) * 0.018 * GRADE_K * 255 + 128
        _GRAIN = Image.fromarray(np.clip(g, 0, 255).astype(np.uint8), "L").convert("RGB")        # noise stored around 128
    return _GRAIN
SHADOW_TONE, HIGHLIGHT_TONE = ((52, 18, 34), (226, 186, 118)) if FOLK else ((41, 20, 66), (255, 219, 158))   # maroon / ochre vs plum / amber
_TONE = {}
def grade(im):
    """tone grade: desaturate, tone curve (+ warm tint for folk), split tone, grain.
    Same maths as the original float pipeline but run through Pillow's C ops (blend / point / composite / add),
    ~15x faster; per-pixel results differ only by 8-bit rounding (<= 2 levels)."""
    im = Image.blend(im.convert("L").convert("RGB"), im, 1 - (0.12 if FOLK else 0.22) * GRADE_K)   # desaturate (folk keeps more of the pigment)
    im = im.point(_lut())
    lum = im.convert("L")
    sh, hi = _masks()
    # Image.composite(tone, im, mask) == im.copy().paste(tone, None, mask); im is already a fresh intermediate, so paste in place
    im.paste(_memo(_TONE, (im.size, SHADOW_TONE), lambda: Image.new("RGB", im.size, SHADOW_TONE), 4), None, lum.point(sh))
    im.paste(_memo(_TONE, (im.size, HIGHLIGHT_TONE), lambda: Image.new("RGB", im.size, HIGHLIGHT_TONE), 4), None, lum.point(hi))
    w, h = im.size
    if _GRAIN_OFF: ox, oy = _GRAIN_OFF                                   # FOLK_GRAIN_OFF="x,y": fixed grain offset (deterministic renders for tests)
    else: ox, oy = np.random.randint(0, 256, 2)[::-1]
    return ImageChops.add(im, _grain(w, h).crop((ox, oy, ox + w, oy + h)), 1.0, -128)
_GRAIN_OFF = tuple(int(v) % 256 for v in os.environ["FOLK_GRAIN_OFF"].split(",")) if os.environ.get("FOLK_GRAIN_OFF") else None
