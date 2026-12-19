"""folk2d.animals - folk-art creatures as flat Madhubani / Pattachitra cutouts: no outlines, shapes read by fill contrast (far legs darker, highlight
patches), almond eyes with heavy brows, dotted ornament, red-and-gold cloths.
draw_animal(c, kind, x, y, s, f, flip, par, col): feet / belly at (x, y), facing +x unless flip; f animates legs, tails, trunks, wings."""
import math
from .draw import *
from .cast import smooth as _smooth
from .cast import warn, _strip, _star, GOLD, CRIMSON, SAFFRON, CREAM, PUPIL, BONE, BEAK, NOSE, TONGUE

ANIMALS = ("elephant", "horse", "deer", "dog", "cow", "bull", "lion", "tiger", "monkey", "bird", "eagle", "peacock", "snake", "fish", "swan", "boar", "rabbit", "tortoise", "mouse", "owl")
ALIASES = {"nandi": "bull", "ox": "bull", "buffalo": "bull", "golden deer": "deer", "stag": "deer", "jatayu": "eagle", "garuda": "eagle", "hawk": "eagle", "vulture": "eagle", "crow": "bird",
           "parrot": "bird", "dove": "bird", "sparrow": "bird", "naga": "snake", "serpent": "snake", "cobra": "snake", "vanara": "monkey", "ape": "monkey", "mushak": "mouse", "rat": "mouse",
           "hamsa": "swan", "goose": "swan", "duck": "swan", "varaha": "boar", "pig": "boar", "hare": "rabbit", "turtle": "tortoise", "kurma": "tortoise", "matsya": "fish", "puppy": "dog", "wolf": "dog", "jackal": "dog", "cat": "tiger", "leopard": "tiger"}

HOOF = (58, 36, 48); IVORY = (252, 246, 228); PINK = (236, 172, 160); STRIPE = (46, 26, 34)

class _Rig:
    """local design space: (px, py) in animal units, feet at py=0, facing +x; flip mirrors through sx"""
    def __init__(r, c, x, y, s, sx, par): r.c, r.x, r.y, r.s, r.sx, r.par = c, x, y, s, sx, par
    def P(r, px, py): return (r.x + r.sx * px * r.s, r.y + py * r.s)
    def poly(r, pts, fill, ol=INK, w=3): r.c.poly([r.P(*q) for q in pts], fill, ol, w * r.s, r.par)
    def sm(r, pts, fill, it=3, ol=INK): r.poly(_smooth(pts, it), fill, ol)
    def ell(r, cx, cy, rx, ry, fill, ol=INK, w=3): r.c.ell(*r.P(cx, cy), rx * r.s, ry * r.s, fill, ol, w * r.s, r.par)
    def cap(r, p1, p2, r1, r2, fill, ol=INK): r.c.cap(r.P(*p1), r.P(*p2), r1 * r.s, r2 * r.s, fill, ol, 3 * r.s, r.par)
    def line(r, pts, color, w=4): r.c.line([r.P(*q) for q in pts], color, w * r.s, r.par)
    def dot(r, cx, cy, rad, fill): r.c.dots([r.P(cx, cy)], rad * r.s, fill, r.par)
    def strip(r, cl, fill, pad=0): r.poly(_strip([(x, y, w + pad) for x, y, w in cl]), fill)
    def shadow(r, cx, rx, ry, a=0.25): r.c.shadow(*r.P(cx, 4), rx * r.s, ry * r.s, a, par=r.par)
    def eye(r, ex, ey, w, h, look=0.25):
        """Madhubani almond eye: cream leaf, oversized pupil clipped to the leaf, heavy brow"""
        leaf = _smooth([(ex - w, ey, 'k'), (ex, ey - h), (ex + w, ey - h * 0.15, 'k'), (ex, ey + h * 0.8)])
        r.poly(leaf, IVORY, None, 0)
        pr = min(h * 0.85, w * 0.5)
        r.c.clip_ell([r.P(*q) for q in leaf], *r.P(ex + look * w, ey), pr * r.s, pr * r.s, PUPIL, r.par)
        r.poly(_smooth([(ex - w - 2, ey - h * 0.35, 'k'), (ex, ey - h - 4), (ex + w + 4, ey - h * 0.5 - 2, 'k'), (ex, ey - h - 0.5)]), INK, None, 0)

def _hoof(sz):
    def foot(r, ax, cc): r.poly([(ax - sz, -sz * 1.2), (ax + sz, -sz * 1.2), (ax + sz * 1.15, 0), (ax - sz * 1.15, 0)], HOOF)
    return foot

def _paw(sz):
    def foot(r, ax, cc):
        r.ell(ax + sz * 0.3, -sz * 0.6, sz * 1.5, sz * 0.7, cc)
        for i in range(3): r.dot(ax - sz * 0.5 + i * sz * 0.75, -sz * 0.3, sz * 0.24, shade(cc, 0.62))
    return foot

def _legs(r, col, d, legs, hip_y, legL, up, lo, foot, f, amp=10):
    """legs = [(x, phase, near, hind)]: two tapered segments (thigh + hock, or shoulder + knee) and a foot; far legs in the darker tone"""
    for hx, ph, near, hind in legs:
        cc = col if near else d
        st = math.sin(f * 0.3 + ph) * amp
        kx, ky = hx + (-0.09 if hind else 0.05) * legL + st * 0.4, -legL * 0.48
        ax = hx + st
        r.cap((hx, hip_y), (kx, ky), up[0], up[1], cc)
        r.cap((kx, ky), (ax, -12), lo[0], lo[1], cc)
        foot(r, ax, cc)

def _cloth(r, x0, x1, y0, y1, base=CRIMSON, border=GOLD):
    """ceremonial back cloth (jhul): red field, gold hem with tassels, cream dot lattice"""
    r.sm([(x0, y0), (x1, y0), (x1 + 12, y1), (x0 - 12, y1)], base, 2)
    r.poly([(x0 - 12, y1), (x1 + 12, y1), (x1 + 10, y1 - 16), (x0 - 10, y1 - 16)], border, None, 0)
    n = max(3, int((x1 - x0) / 34))
    for i in range(n + 1):
        t = i / n; r.dot(x0 - 12 + (x1 - x0 + 24) * t, y1 + 8, 6, border)
    rows = max(2, int((y1 - y0 - 24) / 30))
    for j in range(rows):
        yy = y0 + 22 + j * (y1 - 26 - y0 - 22) / max(1, rows - 1)
        for i in range(n):
            if (i + j) % 2 == 0: r.dot(x0 + 14 + (x1 - x0 - 28) * i / max(1, n - 1), yy, 5, IVORY)

def _curve(ctrl, n=14):
    """open Catmull-Rom curve through the control points -> n points"""
    P = [ctrl[0]] + list(ctrl) + [ctrl[-1]]; segs = len(ctrl) - 1; out = []
    for i in range(n):
        u = i / (n - 1) * segs; j = min(int(u), segs - 1); t = u - j
        (x0, y0), (x1, y1), (x2, y2), (x3, y3) = P[j], P[j + 1], P[j + 2], P[j + 3]
        out.append((0.5 * (2 * x1 + (-x0 + x2) * t + (2 * x0 - 5 * x1 + 4 * x2 - x3) * t * t + (-x0 + 3 * x1 - 3 * x2 + x3) * t ** 3),
                    0.5 * (2 * y1 + (-y0 + y2) * t + (2 * y0 - 5 * y1 + 4 * y2 - y3) * t * t + (-y0 + 3 * y1 - 3 * y2 + y3) * t ** 3)))
    return out

def _tube(r, ctrl, w0, w1, fill, n=14, pad=0):
    """smooth tapering tube (tails, trunks, necks) along a Catmull-Rom curve; returns the sampled centreline"""
    pts = _curve(ctrl, n); r.strip([(x, y, w0 + (w1 - w0) * i / (n - 1)) for i, (x, y) in enumerate(pts)], fill, pad); return pts

def _wing(r, wr, col, a_lo, a_hi, L, w, n=6, sh=None, arm=(70, 44)):
    """fan of n tapered primaries from the wrist wr over screen angles a_lo..a_hi (deg, -90 = up), alternating shades; sh = shoulder -> a covert arm joins body to wrist"""
    if sh: r.strip([(sh[0], sh[1], arm[0]), ((sh[0] + wr[0]) / 2, (sh[1] + wr[1]) / 2, (arm[0] + arm[1]) / 2), (wr[0], wr[1], arm[1])], shade(col, 0.86))
    for i in range(n):
        t = i / max(1, n - 1); a = math.radians(a_lo + (a_hi - a_lo) * t); Li = L * (0.68 + 0.32 * math.sin(math.pi * (0.2 + 0.8 * t)))
        ux, uy = math.cos(a), math.sin(a); nx, ny = -uy, ux; w1 = w * 0.38
        tx, ty = wr[0] + ux * Li, wr[1] + uy * Li
        r.poly([(wr[0] + nx * w / 2, wr[1] + ny * w / 2), (tx + nx * w1 / 2, ty + ny * w1 / 2), (tx + ux * 14, ty + uy * 14), (tx - nx * w1 / 2, ty - ny * w1 / 2), (wr[0] - nx * w / 2, wr[1] - ny * w / 2)],
               shade(col, 1.0 if i % 2 == 0 else 1.24))

def _feather_row(r, p0, p1, col, a0, a1, L0, L1, w, n=6):
    """row of n hanging feathers (secondaries) with bases spread p0..p1, screen angles a0..a1 (deg), lengths L0..L1"""
    for i in range(n):
        t = i / max(1, n - 1); bx, by = p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t
        a = math.radians(a0 + (a1 - a0) * t); L = L0 + (L1 - L0) * t
        ux, uy = math.cos(a), math.sin(a); nx, ny = -uy, ux; tx, ty = bx + ux * L, by + uy * L
        r.poly([(bx + nx * w / 2, by + ny * w / 2), (tx + nx * w * 0.22, ty + ny * w * 0.22), (tx + ux * 10, ty + uy * 10), (tx - nx * w * 0.22, ty - ny * w * 0.22), (bx - nx * w / 2, by - ny * w / 2)],
               shade(col, 1.0 if i % 2 else 1.2))

def _stripe(r, x0, y0, x1, y1, w0, w1, col):
    """tapered curved band (tiger / zebra stripe) from (x0, y0) to (x1, y1), bulging slightly to the right of travel"""
    mx, my = (x0 + x1) / 2 + (y1 - y0) * 0.08, (y0 + y1) / 2 - (x1 - x0) * 0.08
    r.sm([(x0 - w0 / 2, y0), (x0 + w0 / 2, y0), (mx + (w0 + w1) / 4, my), (x1 + w1 / 2, y1, 'k'), (x1 - w1 / 2, y1, 'k'), (mx - (w0 + w1) / 4, my)], col, 2)

def _antler(r, bx, by, col, sd=1):
    for a, b in (((bx, by), (bx - 16 * sd, by - 56)), ((bx - 16 * sd, by - 56), (bx - 24 * sd, by - 116)), ((bx - 12 * sd, by - 44), (bx - 44 * sd, by - 80)), ((bx - 20 * sd, by - 86), (bx + 10 * sd, by - 120))):
        r.cap(a, b, 5, 3.5, col); r.dot(*b, 4, col)

def draw_animal(c, kind, x, y, s=1.0, f=0, flip=False, par=1.0, col=None):
    k = str(kind).strip().lower(); k = ALIASES.get(k, k)
    if k not in ANIMALS:
        warn(f"unknown animal {kind!r} (drawn as deer); known: {', '.join(ANIMALS)}"); k = "deer"
    r = _Rig(c, x, y, s, -1 if flip else 1, par)
    sw = math.sin(f * 0.15); flap = math.sin(f * 0.35)
    if col is not None: col = tuple(col)
    fig = c.fig_begin(par) if hasattr(c, 'fig_begin') else False
    globals()["_" + k](r, col, f, sw, flap)
    if fig: c.fig_end()

# ============================================================ quadrupeds ============================================================
def _elephant(r, col, f, sw, flap):
    """Asian elephant: arched back, twin-domed forehead, big fan ear, thick trunk tapering to a curled tip, forward-curving tusk, column legs with toenails"""
    col = col or (118, 128, 160); d = shade(col, 0.8); hl = shade(col, 1.12)
    r.shadow(0, 260, 18, 0.28)
    _tube(r, [(-246, -236), (-268, -190), (-278, -140 + sw * 8), (-272, -100 + sw * 12)], 14, 6, d); r.dot(-270, -92 + sw * 12, 12, INK)
    for lx in (-130, 80):                                                                                                                  # far legs
        r.sm([(lx - 30, -240), (lx + 30, -240), (lx + 34, -8, 'k'), (lx - 34, -8, 'k')], d, 2); r.ell(lx, -6, 38, 10, d)
        for i in range(3): r.dot(lx - 20 + i * 20, -8, 6, BONE)
    r.sm([(-250, -250), (-222, -350), (-130, -402), (0, -412), (120, -396), (200, -350), (230, -260), (212, -170), (120, -128), (-40, -118), (-180, -134), (-245, -180)], col)
    for lx in (-50, 160):                                                                                                                  # near legs
        r.sm([(lx - 32, -240), (lx + 32, -240), (lx + 36, -8, 'k'), (lx - 36, -8, 'k')], col, 2); r.ell(lx, -6, 40, 10, col)
        for i in range(3): r.dot(lx - 20 + i * 20, -8, 6, BONE)
        r.line([(lx - 18, -130), (lx + 18, -130)], d, 2.5)                                                                                  # knee crease
    r.sm([(166, -430), (206, -462), (248, -472), (266, -458), (284, -470), (326, -448), (352, -392), (354, -330), (334, -270), (292, -248), (238, -256), (186, -300)], col)   # head, twin dome
    tr = [(334, -330), (362, -272), (370, -208), (358, -148), (334, -100), (306, -62), (286, -30 + sw * 6), (306, -10 + sw * 8)]
    cl = [(xx, yy, 66 - 46 * i / 17) for i, (xx, yy) in enumerate(_curve(tr, 18))]
    r.strip(cl, d, 8); r.strip(cl, col)                                                                                                    # trunk, dark rim so it reads against the chest
    for xx, yy, ww in cl[3:15:2]: r.line([(xx - ww / 2 + 3, yy), (xx + ww / 2 - 3, yy)], d, 2.5)
    r.sm([(294, -284), (332, -276), (372, -260), (402, -234, 'k'), (380, -246), (336, -264), (296, -272)], BONE)                            # tusk curving forward
    r.sm([(202, -452), (248, -424), (256, -336), (230, -260), (180, -248), (144, -302), (152, -404)], d); r.sm([(208, -428), (238, -408), (244, -338), (224, -282), (190, -276), (170, -316), (178, -396)], hl)   # ear fan
    for i in range(5): r.dot(212 + i * 6, -416 + i * 28, 5, GOLD)
    _cloth(r, -150, 90, -392, -220)
    r.poly([(256, -470), (282, -468), (312, -336), (292, -334)], GOLD, None, 0)                                                              # forehead jhul
    for i in range(4): r.dot(272 + i * 6, -452 + i * 28, 4, CRIMSON)
    r.eye(292, -352, 14, 9)

def _horse(r, col, f, sw, flap):
    """horse: deep chest, long arched neck with a mane along the crest, long head carried at an angle, slender lower legs"""
    col = col or (196, 118, 62); d = shade(col, 0.78); hair = shade(col, 0.55)
    r.shadow(-10, 190, 16)
    r.sm([(-172, -262), (-212, -246), (-242, -196 + sw * 8), (-238, -132 + sw * 14), (-214, -118), (-206, -168), (-196, -226), (-180, -250)], hair)
    _legs(r, col, d, [(-112, 0.0, False, True), (88, 1.0, False, False)], -230, 160, (26, 15), (12, 8), _hoof(13), f)
    r.sm([(-178, -212), (-186, -258), (-152, -300), (-60, -316), (30, -312), (90, -306), (126, -290), (146, -250), (150, -210), (128, -170), (20, -152), (-100, -156), (-166, -180)], col)
    _legs(r, col, d, [(-86, 0.5, True, True), (112, 1.5, True, False)], -230, 160, (26, 15), (12, 8), _hoof(13), f)
    r.sm([(50, -304), (96, -346), (150, -400), (196, -442), (238, -446), (246, -406), (220, -356), (176, -300), (130, -266), (96, -258)], col)   # neck
    r.sm([(196, -452), (234, -462), (262, -444), (288, -400), (312, -358), (316, -336, 'k'), (290, -326), (262, -338), (238, -368), (222, -392), (206, -404)], col)   # head
    r.sm([(60, -304), (96, -346), (150, -400), (196, -442), (230, -458), (214, -468), (166, -432), (114, -386), (70, -338), (46, -316)], hair, 2)   # mane along the crest
    r.sm([(222, -460), (246, -480), (260, -456), (244, -446)], hair)                                                                          # forelock
    r.sm([(228, -458), (238, -494, 'k'), (252, -456)], col); r.sm([(234, -460), (240, -484, 'k'), (248, -460)], d)                            # ear
    _cloth(r, -120, 50, -304, -200)
    r.line([(306, -342), (258, -400)], GOLD, 3); r.dot(258, -400, 5, GOLD)                                                                   # bridle
    r.eye(258, -414, 13, 8); r.dot(304, -348, 4, d); r.line([(288, -330), (312, -336)], d, 3)

def _deer(r, col, f, sw, flap):
    col = col or (226, 168, 82); d = shade(col, 0.78); antler = (140, 96, 58)
    r.shadow(-10, 150, 14)
    r.sm([(-138, -250), (-160, -262), (-170, -240), (-150, -228)], IVORY)
    _legs(r, col, d, [(-100, 0.0, False, True), (78, 1.0, False, False)], -215, 150, (18, 10), (9, 6), _hoof(10), f, 12)
    r.sm([(-132, -206), (-142, -246), (-112, -280), (-30, -292), (60, -284), (104, -262), (116, -214), (96, -176), (10, -160), (-90, -166), (-126, -186)], col)
    r.sm([(-100, -186), (-10, -170), (85, -190), (90, -176), (-10, -160), (-105, -172)], IVORY)
    _legs(r, col, d, [(-78, 0.5, True, True), (100, 1.5, True, False)], -215, 150, (18, 10), (9, 6), _hoof(10), f, 12)
    r.sm([(66, -280), (112, -362), (152, -390), (170, -340), (118, -248)], col)
    r.sm([(118, -398), (158, -412), (196, -398), (228, -372), (240, -356, 'k'), (222, -348), (192, -352), (156, -360), (124, -372)], col)
    r.sm([(130, -400), (112, -446, 'k'), (146, -404)], col); r.sm([(124, -404), (116, -434, 'k'), (138, -406)], PINK)
    _antler(r, 150, -404, antler); _antler(r, 166, -400, shade(antler, 1.2), 0.6)
    for i in range(8): r.dot(-110 + i * 28, -238 + (i % 2) * 22, 6, IVORY)
    for i in range(5): r.dot(-80 + i * 34, -205, 5, IVORY)
    r.eye(176, -380, 11, 7); r.dot(236, -360, 4, INK)

def _cow(r, col, f, sw, flap):
    """zebu cow: shoulder hump, dewlap, long droopy ears, lyre horns, pink muzzle, udder"""
    col = col or (246, 238, 224); d = shade(col, 0.82); patch = (196, 142, 92)
    r.shadow(-10, 175, 15)
    _tube(r, [(-172, -262), (-196, -220), (-206, -160 + sw * 8), (-200, -118 + sw * 12)], 14, 6, d); r.dot(-198, -110 + sw * 12, 12, INK)
    _legs(r, col, d, [(-110, 0.0, False, True), (90, 1.0, False, False)], -210, 140, (24, 14), (12, 9), _hoof(13), f, 0)
    r.sm([(-172, -196), (-178, -242), (-150, -278), (-60, -290), (40, -292), (90, -298), (130, -304), (160, -280), (166, -232), (150, -180), (122, -152), (20, -136), (-100, -142), (-160, -166)], col)
    r.sm([(70, -290), (100, -328), (146, -332), (178, -302), (160, -282), (90, -284)], col)                                                   # hump
    r.sm([(-120, -280), (-40, -286), (-20, -240), (-60, -200), (-130, -220)], patch); r.sm([(30, -200), (90, -224), (104, -170), (60, -150)], patch)
    r.ell(-50, -134, 30, 18, PINK)
    _legs(r, col, d, [(-84, 0.5, True, True), (112, 1.5, True, False)], -210, 140, (24, 14), (12, 9), _hoof(13), f, 0)
    r.sm([(120, -300), (192, -322), (230, -292), (228, -232), (204, -192), (176, -180), (140, -206)], col)                                     # neck + dewlap
    r.sm([(186, -338), (236, -348), (278, -324), (300, -278), (298, -236, 'k'), (264, -220), (228, -232), (198, -266)], col)                   # head
    r.ell(278, -248, 24, 17, PINK); r.dot(290, -250, 3.5, shade(PINK, 0.7))
    _tube(r, [(196, -336), (200, -366), (212, -400), (232, -420)], 8, 3, shade(BONE, 0.85), 10); _tube(r, [(214, -336), (220, -366), (236, -398), (260, -416)], 8, 3, BONE, 10)   # lyre horns
    r.sm([(194, -326), (150, -344), (136, -320, 'k'), (182, -306)], col); r.sm([(188, -322), (156, -334), (152, -320, 'k'), (182, -312)], PINK)   # droopy ear
    r.eye(242, -300, 12, 7.5); r.dot(230, -326, 5, CRIMSON)
    r.line([(180, -234), (216, -214)], GOLD, 3); r.dot(198, -216, 11, GOLD); r.dot(198, -212, 4, INK)

def _bull(r, col, f, sw, flap):
    """Nandi bull: heavy zebu hump, deep dewlap, broad head with big curving horns, garland and bell"""
    col = col or (236, 234, 228); d = shade(col, 0.8)
    r.shadow(-10, 185, 16)
    _tube(r, [(-184, -270), (-210, -226), (-220, -168 + sw * 8), (-214, -122 + sw * 12)], 16, 7, d); r.dot(-212, -112 + sw * 12, 13, INK)
    _legs(r, col, d, [(-120, 0.0, False, True), (96, 1.0, False, False)], -225, 150, (28, 16), (14, 10), _hoof(14), f, 0)
    r.sm([(-184, -202), (-190, -252), (-156, -290), (-50, -302), (40, -306), (90, -316), (140, -326), (176, -296), (180, -236), (150, -174), (20, -152), (-110, -158), (-172, -178)], col)
    r.sm([(60, -306), (96, -358), (150, -362), (192, -314), (172, -296), (90, -298)], col)                                                     # hump
    _legs(r, col, d, [(-94, 0.5, True, True), (120, 1.5, True, False)], -225, 150, (28, 16), (14, 10), _hoof(14), f, 0)
    r.sm([(130, -322), (214, -342), (254, -302), (244, -232), (210, -194), (172, -186), (146, -220)], col)                                     # neck + dewlap
    r.sm([(174, -246), (228, -240), (222, -198), (192, -186), (168, -206)], shade(col, 0.93))                                                  # dewlap fold
    r.sm([(198, -362), (248, -370), (290, -344), (308, -296), (302, -254, 'k'), (266, -238), (232, -252), (206, -290)], col)                   # head
    r.ell(286, -266, 24, 17, (214, 190, 190)); r.dot(298, -268, 3.5, (150, 120, 130))
    _tube(r, [(208, -358), (214, -394), (234, -430), (262, -452)], 10, 3.5, shade(BONE, 0.85), 10); _tube(r, [(228, -358), (240, -392), (266, -424), (298, -440)], 10, 3.5, BONE, 10)   # horns
    r.sm([(208, -350), (168, -372), (158, -348, 'k'), (198, -334)], col)                                                                      # ear
    _cloth(r, -130, 60, -306, -206)
    for i in range(7): r.dot(146 + i * 17, -266 + 44 * math.sin(math.pi * i / 6), 7, SAFFRON if i % 2 == 0 else GOLD)                           # garland
    r.dot(218, -202, 12, GOLD); r.dot(218, -198, 4, INK)
    r.eye(256, -322, 12, 7.5); r.dot(246, -348, 5, CRIMSON)

def _dog(r, col, f, sw, flap):
    """Indian pariah dog: lean deep-chested body, wedge head with pointed muzzle, erect ears, sickle tail curled over the back"""
    col = col or (150, 100, 60); d = shade(col, 0.78)
    r.shadow(0, 130, 12)
    _tube(r, [(-118, -182), (-150, -214), (-146, -252 + sw * 6), (-114, -266 + sw * 8), (-90, -252 + sw * 6)], 15, 7, col)
    _legs(r, col, d, [(-86, 0.0, False, True), (70, 1.0, False, False)], -160, 110, (18, 10), (9, 6), _paw(9), f)
    r.sm([(-120, -128), (-134, -176), (-100, -214), (-10, -224), (70, -218), (112, -196), (122, -150), (100, -110), (0, -96), (-90, -102), (-114, -116)], col)
    r.sm([(70, -200), (112, -186), (118, -140), (84, -110), (56, -150)], IVORY)                                                                # chest
    _legs(r, col, d, [(-62, 0.5, True, True), (92, 1.5, True, False)], -160, 110, (18, 10), (9, 6), _paw(9), f)
    r.sm([(66, -216), (116, -262), (150, -268), (160, -220), (110, -180)], col)                                                                # neck
    r.sm([(136, -284), (150, -326, 'k'), (164, -284)], d)                                                                                      # far ear
    r.sm([(112, -282), (152, -292), (188, -280), (222, -258), (236, -242, 'k'), (214, -230), (176, -230), (136, -240)], col)                    # head
    r.sm([(176, -258), (214, -256), (236, -242), (222, -232), (182, -232)], IVORY)                                                             # muzzle
    r.sm([(200, -232), (214, -230), (210, -216), (200, -218)], TONGUE)
    r.dot(232, -246, 5.5, INK)
    r.sm([(116, -278), (126, -332, 'k'), (146, -282)], col); r.sm([(122, -282), (127, -316, 'k'), (140, -284)], PINK)                           # erect ear
    r.poly([(104, -226), (158, -254), (160, -242), (108, -214)], CRIMSON, None, 0)
    for i in range(3): r.dot(118 + i * 16, -228 - i * 8, 4, GOLD)
    r.eye(170, -268, 9, 6)

def _lion(r, col, f, sw, flap):
    """lion: high shoulders sloping to lower haunches, pale belly, mane framing the head and spilling over the chest, square muzzle"""
    col = col or (224, 168, 78); d = shade(col, 0.78); mane = (158, 86, 40); mane2 = shade(mane, 1.18)
    r.shadow(-10, 175, 15)
    _tube(r, [(-166, -230), (-206, -214), (-232, -174), (-236, -134 + sw * 14)], 16, 9, col); r.dot(-238, -122 + sw * 14, 17, mane)
    _legs(r, col, d, [(-110, 0.0, False, True), (84, 1.0, False, False)], -200, 135, (26, 15), (14, 10), _paw(11), f)
    r.sm([(-160, -184), (-174, -230), (-144, -262), (-60, -276), (30, -282), (100, -292), (138, -270), (146, -218), (124, -170), (64, -150), (-40, -146), (-120, -152), (-154, -168)], col)
    r.sm([(-110, -176), (-40, -160), (60, -164), (110, -186), (100, -168), (40, -150), (-40, -144), (-124, -156)], shade(col, 1.16))              # pale belly
    _legs(r, col, d, [(-82, 0.5, True, True), (110, 1.5, True, False)], -200, 135, (26, 15), (14, 10), _paw(11), f)
    r.poly(_star(160, -306, 112, 92, 18, 1.0), mane); r.poly(_star(160, -306, 90, 76, 18, 1.0), mane2)                                           # mane
    r.sm([(80, -270), (120, -290), (176, -278), (200, -236), (180, -190), (130, -180), (96, -214)], mane)                                        # chest ruff
    r.sm([(100, -262), (134, -276), (170, -266), (186, -232), (170, -198), (136, -190), (108, -216)], mane2)
    for sd in (-1, 1): r.dot(160 + sd * 46, -368, 15, col); r.dot(160 + sd * 46, -368, 8, d)                                                    # ears
    r.sm([(104, -350), (150, -370), (200, -364), (238, -340), (258, -306), (256, -276, 'k'), (230, -262), (196, -266), (150, -280), (110, -306)], col)   # head
    r.sm([(188, -314), (246, -316), (260, -292), (246, -270, 'k'), (196, -272)], shade(col, 1.14))                                                # square muzzle
    r.poly([(242, -318), (262, -308), (244, -296)], NOSE); r.line([(246, -296), (236, -284), (222, -280)], d, 3)
    for dy in (-7, 0, 7): r.line([(236, -290), (276, -294 + dy * 1.3)], shade(col, 0.7), 1.5)
    r.dot(226, -288, 2.5, d); r.dot(234, -282, 2.5, d)
    r.eye(188, -330, 13, 8)

def _tiger(r, col, f, sw, flap):
    """tiger: long low body with curved stripes wrapping down the flanks, white belly and cheeks, round head with barred forehead"""
    col = col or (236, 140, 46); d = shade(col, 0.78)
    r.shadow(-10, 190, 15)
    tail = _tube(r, [(-180, -222), (-230, -206), (-266, -166), (-276, -116 + sw * 14)], 16, 10, col)
    for xx, yy in tail[4::3]: r.dot(xx, yy, 7, STRIPE)
    _legs(r, col, d, [(-120, 0.0, False, True), (92, 1.0, False, False)], -196, 128, (26, 15), (14, 10), _paw(11), f)
    r.sm([(-176, -182), (-186, -226), (-152, -258), (-50, -270), (50, -270), (124, -264), (150, -224), (142, -176), (84, -150), (-40, -146), (-130, -152), (-170, -164)], col)
    r.sm([(-120, -170), (-40, -156), (70, -160), (116, -182), (106, -166), (50, -148), (-40, -142), (-130, -152)], IVORY)                         # white belly
    for i, x0 in enumerate(range(-150, 120, 38)):
        _stripe(r, x0, -262 + abs(i - 3) * 3, x0 + 14, -190 + (i % 2) * 14, 17, 5, STRIPE)
        if i % 2 == 0: _stripe(r, x0 + 20, -258, x0 + 30, -212, 9, 3, STRIPE)
    _legs(r, col, d, [(-92, 0.5, True, True), (116, 1.5, True, False)], -196, 128, (26, 15), (14, 10), _paw(11), f)
    for lx in (-92, 116): _stripe(r, lx - 10, -150, lx + 4, -124, 12, 4, STRIPE); _stripe(r, lx - 14, -112, lx, -92, 10, 3, STRIPE)                # leg bars
    r.sm([(100, -258), (150, -296), (200, -304), (210, -248), (140, -210)], col)
    for sd in (-1, 1): r.dot(184 + sd * 34, -344, 15, col); r.dot(184 + sd * 34, -344, 7, IVORY)                                                 # ears
    r.sm([(132, -338), (178, -358), (226, -348), (258, -314), (262, -280), (246, -254, 'k'), (208, -246), (166, -254), (134, -282)], col)        # head
    r.sm([(200, -288), (254, -286), (262, -262), (244, -244, 'k'), (206, -248), (190, -268)], IVORY)                                             # white muzzle / cheek
    r.sm([(132, -300), (160, -312), (170, -282), (150, -262), (130, -276)], IVORY)                                                               # cheek ruff
    r.sm([(176, -354), (190, -352), (184, -318, 'k')], STRIPE); r.sm([(160, -340), (172, -346), (170, -314, 'k')], STRIPE); r.sm([(196, -346), (208, -340), (200, -316, 'k')], STRIPE)   # forehead bars
    r.sm([(144, -300), (156, -306), (154, -278, 'k')], STRIPE)
    r.poly([(250, -294), (268, -286), (252, -276)], NOSE); r.line([(252, -276), (242, -262), (228, -258)], d, 3)
    for dy in (-6, 0, 6): r.line([(240, -270), (282, -274 + dy * 1.4)], shade(col, 0.7), 1.5)
    r.eye(208, -312, 12, 7.5)

def _boar(r, col, f, sw, flap):
    """wild boar (Varaha): barrel body on short legs, bristle crest from crown to shoulders, long wedge head with snout disc and upturned tusk"""
    col = col or (88, 66, 72); d = shade(col, 0.78); br = shade(col, 0.6)
    r.shadow(0, 150, 12)
    r.line([(-150, -190), (-176, -176 + sw * 6), (-186, -150 + sw * 8), (-176, -134)], d, 5)
    _legs(r, col, d, [(-96, 0.0, False, True), (76, 1.0, False, False)], -140, 95, (20, 11), (10, 7), _hoof(9), f, 8)
    r.sm([(-150, -130), (-165, -170), (-140, -215), (-50, -235), (50, -240), (110, -230), (140, -190), (140, -140), (110, -105), (0, -95), (-100, -100), (-140, -112)], col)
    _legs(r, col, d, [(-70, 0.5, True, True), (100, 1.5, True, False)], -140, 95, (20, 11), (10, 7), _hoof(9), f, 8)
    r.sm([(150, -270), (168, -306, 'k'), (186, -266)], d)                                                                                      # ear
    r.sm([(104, -248), (160, -270), (222, -262), (266, -224), (288, -186), (284, -166, 'k'), (256, -154), (212, -160), (166, -176), (122, -204)], col)   # head
    r.poly([(-136, -212)] + [q for i in range(9) for q in ((-120 + i * 34, -238 - (i > 6) * 10), (-104 + i * 34, -258 + (i % 2) * 6 - (i > 6) * 10))] + [(186, -250)], br, None, 0)   # bristle crest
    r.ell(282, -178, 13, 15, shade(col, 1.3)); r.dot(279, -183, 2.6, PUPIL); r.dot(279, -173, 2.6, PUPIL)                                       # snout disc
    r.sm([(236, -164), (254, -172), (266, -202, 'k'), (256, -182), (242, -170)], BONE)                                                           # tusk curving up
    r.line([(222, -164), (262, -160)], d, 2.5)
    r.eye(212, -226, 9, 6)

# ============================================================ monkey ============================================================
def _monkey(r, col, f, sw, flap):
    """macaque squatting on its haunches: hunched back, thighs folded, long arms with knuckles on the ground, pale face with brow ridge and muzzle"""
    col = col or (176, 104, 56); d = shade(col, 0.8); face = (238, 190, 150)
    r.shadow(30, 130, 12)
    r.strip([(-40, -120, 22)] + [(xx, yy, 18 - 10 * i / 11) for i, (xx, yy) in enumerate(_curve([(-70, -132), (-120, -170 + sw * 15), (-152, -250), (-128, -312 + sw * 8), (-84, -304)], 12))], d)
    r.cap((-24, -140), (62, -150), 26, 20, d); r.cap((62, -150), (42, -16), 16, 11, d); r.ell(62, -10, 36, 12, d)                             # far leg (folded)
    r.cap((22, -270), (86, -204), 15, 11, d); r.cap((86, -204), (106, -20), 11, 9, d); r.ell(110, -12, 16, 10, d)                             # far arm
    r.sm([(-64, -126), (-84, -204), (-58, -282), (0, -304), (56, -288), (82, -214), (62, -130), (0, -104)], col)
    r.sm([(-30, -170), (-40, -236), (-10, -270), (30, -260), (46, -200), (30, -150), (0, -134)], shade(col, 1.25))                              # pale belly
    r.cap((-12, -134), (80, -142), 26, 20, col); r.cap((80, -142), (58, -14), 16, 11, col); r.ell(80, -8, 38, 12, col)                         # near leg (folded)
    r.poly([(-66, -150), (64, -140), (66, -118), (-62, -124)], CRIMSON, None, 0); r.dot(0, -134, 7, GOLD)                                       # loincloth
    r.cap((40, -272), (104, -198), 16, 12, col); r.cap((104, -198), (126, -18), 12, 10, col); r.ell(132, -10, 18, 11, col)                   # near arm, knuckles down
    r.dot(-24, -346, 18, col); r.dot(-22, -346, 10, face)                                                                                     # ear
    r.ell(30, -348, 60, 58, col)
    for i, (dx, h) in enumerate(((-18, 26), (0, 34), (18, 26))): r.poly([(30 + dx - 7, -400), (30 + dx + 7, -400), (30 + dx * 1.4, -400 - h)], d if i % 2 == 0 else shade(col, 1.2), None, 0)
    r.sm([(14, -382), (56, -384), (80, -356), (84, -322), (66, -300), (40, -294), (14, -312), (4, -348)], face)
    r.sm([(10, -368), (36, -378), (62, -372), (80, -354), (70, -356), (44, -364), (18, -360)], col, 2)                                           # brow ridge
    r.ell(66, -318, 20, 15, shade(face, 1.08)); r.dot(70, -322, 2.6, PUPIL); r.dot(78, -320, 2.6, PUPIL); r.line([(56, -306), (76, -306)], d, 2.5)
    r.eye(30, -350, 9, 6); r.eye(60, -350, 8, 5.5)

# ============================================================ birds ============================================================
def _bird(r, col, f, sw, flap):
    """perched songbird (crow / parrot / dove): oval body, folded wing lying along the flank with feather tips, long tail, round head"""
    col = col or (70, 150, 220); d = shade(col, 0.8); fl = flap * 8
    r.shadow(0, 70, 8)
    r.sm([(-80, -122), (-150, -152 + fl), (-176, -122 + fl), (-152, -96 + fl), (-84, -88)], d)                                                    # tail
    r.sm([(-90, -110), (-60, -162), (0, -184), (60, -176), (96, -138), (94, -96), (62, -62), (0, -48), (-60, -58), (-92, -84)], col)             # body
    r.sm([(20, -150), (76, -136), (84, -100), (60, -66), (10, -60)], shade(col, 1.25))                                                            # breast
    r.sm([(-50, -156), (20, -176), (70, -156), (56, -114), (-30, -98), (-116, -108 + fl, 'k'), (-70, -124)], d)                                  # folded wing
    for i in range(3): r.poly([(-116 + i * 22, -108 + fl - i * 4), (-96 + i * 22, -118 + fl - i * 4), (-100 + i * 22, -96 + fl)], shade(col, 0.66), None, 0)   # wing tips
    r.ell(74, -202, 32, 30, col); r.poly([(100, -206), (138, -198), (100, -190)], BEAK); r.poly([(60, -228), (74, -250), (84, -226)], d, None, 0)
    r.eye(80, -208, 8, 5)
    for lx in (-6, 14): r.line([(lx, -62), (lx - 4, -10)], BEAK, 5); r.line([(lx - 18, -4), (lx - 4, -10), (lx + 12, -4)], BEAK, 4)

def _eagle(r, col, f, sw, flap):
    """raptor with wings raised (Garuda / Jatayu): tapered torso, big hooked beak under a heavy brow, covert arm + hanging secondaries + fingered primaries, fanned tail, feathered thighs, talons"""
    col = col or (150, 90, 50); d = shade(col, 0.78); hl = shade(col, 1.25); fl = flap * 46
    r.shadow(0, 130, 12)
    _feather_row(r, (-60, -306), (-132, -364 + fl), d, 82, 128, 86, 118, 26, 7)                                                              # far secondaries
    _wing(r, (-156, -378 + fl), d, -104, -192, 186, 36, 8, (-36, -276), (82, 52))                                                               # far arm + primaries
    _wing(r, (0, -112), d, 56, 124, 118, 30, 7)                                                                                                 # tail fan
    r.sm([(-72, -150), (-82, -236), (-46, -298), (20, -318), (86, -300), (110, -238), (98, -168), (62, -108), (0, -88), (-50, -104)], col)       # torso
    for row in range(5):
        for j in range(4): r.sm([(-42 + j * 26 + row * 5, -254 + row * 28), (-26 + j * 26 + row * 5, -262 + row * 28), (-10 + j * 26 + row * 5, -254 + row * 28), (-26 + j * 26 + row * 5, -242 + row * 28)], hl if (j + row) % 2 else shade(col, 1.08), 2)
    for lx in (-14, 30):                                                                                                                        # feathered thighs, tarsi, talons
        r.cap((lx, -124), (lx - 4, -62), 22, 15, col); r.line([(lx - 4, -62), (lx - 8, -16)], BEAK, 7)
        for i in range(3): r.line([(lx - 8, -16), (lx - 24 + i * 14, -2)], BEAK, 5)
        r.line([(lx - 8, -16), (lx - 22, -8)], BEAK, 4)
    _feather_row(r, (64, -306), (138, -364 + fl), shade(col, 0.92), 98, 52, 86, 118, 26, 7)                                                   # near secondaries
    _wing(r, (160, -378 + fl), col, -76, 12, 192, 38, 8, (40, -276), (84, 54))                                                                 # near arm + primaries
    r.sm([(30, -300), (46, -346), (126, -348), (138, -296), (98, -282), (52, -286)], IVORY)                                                     # neck ruff
    r.poly([(42, -300), (134, -296), (132, -280), (44, -284)], GOLD, None, 0)
    for i in range(5): r.dot(56 + i * 17, -290, 3.5, CRIMSON)
    r.sm([(44, -352), (76, -382), (118, -390), (156, -374), (176, -342), (172, -310), (146, -294), (98, -296), (56, -316)], IVORY)              # head
    r.poly([(154, -356), (196, -346), (214, -324), (210, -298), (200, -304), (194, -318), (178, -328), (152, -330)], BEAK)                      # hooked upper mandible
    r.poly([(210, -298), (200, -304), (194, -318), (206, -312)], shade(BEAK, 0.55))
    r.poly([(150, -330), (178, -328), (192, -318), (184, -306), (152, -314)], shade(BEAK, 0.8))                                                  # lower mandible
    r.dot(166, -344, 3, shade(BEAK, 0.6))
    r.sm([(100, -362), (156, -356), (168, -346), (150, -342), (102, -350)], INK, 2)                                                              # brow ridge
    for pts, cc in (([(70, -380), (86, -392), (28, -424)], d), ([(66, -376), (78, -388), (22, -400)], hl), ([(62, -372), (72, -384), (20, -378)], d)): r.poly(pts, cc, None, 0)   # crest
    r.eye(132, -336, 12, 7, 0.3)

def _peacock(r, col, f, sw, flap):
    """peacock displaying: solid scalloped fan (Madhubani style) with three arcs of ocelli on radiating shafts, blue S-neck, barred tan wing, crest fan"""
    col = col or (22, 116, 190); green = (30, 150, 110); g2 = shade(green, 0.86); eyeb = (24, 80, 200)
    r.shadow(0, 110, 10)
    cx, cy = 0, -120; breathe = 1 + 0.012 * math.sin(f * 0.1)
    rim = []
    for i in range(37):
        a = math.radians(-178 + i * (176 / 36)); R = (344 if i % 2 == 0 else 326) * breathe
        rim.append((cx + math.cos(a) * R, cy + math.sin(a) * R))
    r.poly(rim + [(cx + 60, cy + 40), (cx - 60, cy + 40)], g2, None, 0)                                                                         # scalloped fan
    inner = [(cx + math.cos(math.radians(-176 + i * (172 / 30))) * 300 * breathe, cy + math.sin(math.radians(-176 + i * (172 / 30))) * 300 * breathe) for i in range(31)]
    r.poly(inner + [(cx + 50, cy + 30), (cx - 50, cy + 30)], green, None, 0)
    for n, R, es in ((13, 296, 1.0), (10, 214, 0.84), (7, 134, 0.7)):
        for i in range(n):
            t = (i - (n - 1) / 2) / ((n - 1) / 2); a = math.radians(-90 + t * 82); Ri = R * breathe
            tx, ty = cx + math.cos(a) * Ri, cy + math.sin(a) * Ri
            r.line([(cx, cy), (tx, ty)], g2, 3)
            r.ell(tx, ty, 28 * es, 20 * es, (60, 170, 120)); r.ell(tx, ty, 21 * es, 15 * es, eyeb); r.ell(tx, ty, 13 * es, 9 * es, (40, 170, 120)); r.dot(tx, ty, 6 * es, GOLD); r.dot(tx + 2.5 * es, ty, 3 * es, INK)
    for i in range(18): a = math.radians(-176 + i * (172 / 17)); r.dot(cx + math.cos(a) * 318 * breathe, cy + math.sin(a) * 318 * breathe, 4, IVORY)
    r.sm([(-90, -120), (-60, -170), (0, -190), (60, -180), (96, -146), (98, -104), (70, -64), (10, -50), (-50, -60), (-88, -90)], col)           # body
    r.sm([(-60, -150), (10, -176), (62, -160), (72, -120), (40, -88), (-20, -84), (-70, -112)], (176, 128, 70))                                   # tan wing
    for row in range(4): r.line([(-62 + row * 6, -148 + row * 18), (62 - row * 10, -158 + row * 20)], (60, 40, 30), 3)                            # wing bars
    r.sm([(-40, -176), (20, -186), (60, -176), (56, -164), (10, -168), (-40, -164)], shade(col, 1.2))                                              # wing coverts, lighter blue
    _tube(r, [(60, -180), (82, -232), (86, -282), (80, -322)], 46, 32, col); _tube(r, [(68, -186), (92, -234), (94, -282), (88, -320)], 16, 10, shade(col, 1.3))   # neck + sheen
    r.ell(84, -340, 27, 25, col); r.poly([(108, -344), (142, -336), (108, -328)], BEAK)
    r.sm([(84, -352), (104, -354), (112, -342), (104, -330), (88, -332)], IVORY, 2); r.eye(94, -346, 8, 5)                                       # white cheek patch
    for i in range(5):                                                                                                                            # crest fan
        a = math.radians(-132 + i * 21); tx, ty = 86 + math.cos(a) * 46, -358 + math.sin(a) * 46
        r.line([(86, -358), (tx, ty)], col, 2); r.ell(tx, ty, 8, 5, (40, 170, 120)); r.dot(tx, ty, 3, GOLD)
    for lx in (-10, 20): r.line([(lx, -62), (lx - 2, -8)], (120, 100, 80), 6); r.line([(lx - 16, -3), (lx - 2, -8), (lx + 14, -3)], (120, 100, 80), 5)

def _swan(r, col, f, sw, flap):
    """hamsa / mute swan: round body with scalloped wing coverts, raised tail, long S neck, black face mask with knobbed orange bill"""
    col = col or (250, 248, 240); d = shade(col, 0.86); bill = (232, 120, 40)
    r.shadow(0, 130, 10)
    r.sm([(-110, -120), (-150, -150), (-170, -200, 'k'), (-150, -170), (-120, -130)], col); r.sm([(-100, -130), (-146, -140), (-182, -170, 'k'), (-140, -148), (-108, -124)], d)
    for lx in (-20, 20): r.poly([(lx - 10, -70), (lx + 10, -70), (lx + 20, -4), (lx - 24, -4)], (60, 50, 50), None, 0)
    r.sm([(-130, -120), (-110, -160), (-40, -184), (50, -184), (110, -160), (126, -124), (106, -86), (40, -66), (-50, -66), (-116, -86)], col)
    r.sm([(-100, -170), (0, -190), (90, -170), (100, -140), (40, -120), (-50, -118), (-110, -140)], d)
    for row, yy in enumerate((-172, -156, -140)):
        for j in range(7): r.ell(-98 + j * 28 + (row % 2) * 14, yy, 13, 7, col)
    _tube(r, [(74, -176), (104, -216), (120, -258), (116, -296), (100, -330)], 52, 32, d); _tube(r, [(70, -180), (100, -220), (116, -262), (112, -300), (96, -334)], 52, 32, col)
    r.sm([(66, -366), (96, -382), (130, -376), (158, -354), (166, -336, 'k'), (144, -326), (112, -330), (82, -338)], col)                        # head
    r.sm([(132, -366), (156, -354), (164, -336), (150, -328), (126, -340)], INK, 2)                                                               # black mask
    r.poly([(150, -352), (204, -336), (202, -326), (150, -328)], bill); r.poly([(150, -352), (166, -360), (168, -348)], INK, None, 0)              # bill with knob
    r.dot(158, -340, 2.5, shade(bill, 0.5))
    for i in range(5): r.dot(68 + i * 12, -258 - i * 14 + (i % 2) * 6, 4, GOLD)
    r.eye(120, -354, 9, 5.5); r.dot(104, -368, 4, CRIMSON)

def _owl(r, col, f, sw, flap):
    col = col or (150, 120, 90); d = shade(col, 0.8); face = (236, 216, 180)
    r.shadow(0, 90, 10)
    for sd in (-1, 1): r.cap((sd * 20, -22), (sd * 22, -6), 9, 7, BEAK); r.line([(sd * 8, -3), (sd * 22, -8), (sd * 36, -3)], BEAK, 5)
    r.sm([(-80, -60), (-90, -140), (-60, -220), (0, -250), (60, -220), (90, -140), (80, -60), (40, -14), (-40, -14)], col)
    for sd in (-1, 1):
        r.sm([(sd * 90, -140), (sd * 100, -200), (sd * 70, -224), (sd * 50, -150), (sd * 60, -60), (sd * 90, -70)], d)
        r.poly([(sd * 50, -240), (sd * 20, -262), (sd * 70, -302)], col, None, 0)
    for row in range(4):
        for j in range(3 + row % 2): r.dot(-28 + j * 28 - (row % 2) * 14, -176 + row * 28, 7, shade(col, 1.3))
    r.ell(0, -232, 62, 54, face)
    for sd in (-1, 1):
        r.ell(sd * 26, -234, 22, 22, IVORY); r.dot(sd * 26, -234, 15, GOLD); r.dot(sd * 28, -234, 9, INK)
        r.sm([(sd * 4, -252), (sd * 30, -266), (sd * 54, -252, 'k'), (sd * 30, -256)], d)
    r.poly([(-8, -228), (8, -228), (0, -204)], BEAK)

# ============================================================ ground creatures ============================================================
def _snake(r, col, f, sw, flap):
    """cobra rearing in profile (Pattachitra Naga): tapered S body, broad paddle hood flared up behind the head, flat wedge head with open jaw and forked tongue, naga-mani on the crown"""
    col = col or (56, 150, 96); d = shade(col, 0.72); hl = shade(col, 1.25)
    r.x -= r.sx * 90 * r.s                                                                                                                       # keep the head above the anchor as stories expect (envelope -342..+270)
    r.shadow(-20, 240, 10)
    ctrl = [(-252, -14), (-196, -54), (-126, -22), (-54, -62), (20, -26), (84, -58), (132, -118), (160, -190), (172, -262)]
    ctrl = [(xx, yy + (5 * math.sin(f * 0.1 + i) if 0 < i < 6 else 0)) for i, (xx, yy) in enumerate(ctrl)]
    pts = _curve(ctrl, 30)
    def wd(t): return 8 + 28 * min(1.0, t / 0.35) if t < 0.35 else 36 - 8 * (t - 0.35) / 0.65
    cl = [(xx, yy, wd(i / 29)) for i, (xx, yy) in enumerate(pts)]
    r.strip(cl, d, 8); r.strip(cl, col)
    r.strip([(xx, yy + ww * 0.22, ww * 0.34) for xx, yy, ww in cl[3:-2]], hl)                                                                   # belly band
    for xx, yy, ww in cl[4:-4:2]: r.poly([(xx, yy - ww * 0.42), (xx + 9, yy - ww * 0.12), (xx, yy + ww * 0.14), (xx - 9, yy - ww * 0.12)], GOLD, None, 0)
    hood = [(158, -262), (122, -298), (100, -352), (108, -408), (146, -446), (200, -456), (250, -440), (276, -400), (274, -352), (250, -308), (214, -278), (188, -262)]
    r.sm(hood, d, 3); r.sm([(xx + 6, yy + 4) for xx, yy in hood[:-1]] + [(188, -262)], col, 3)                                                  # hood with a darker back rim
    r.sm([(172, -282), (142, -312), (128, -356), (136, -400), (166, -428), (204, -434), (240, -418), (254, -384), (248, -344), (226, -310), (196, -288)], hl, 3)
    for i in range(9):                                                                                                                          # rim dots along the hood's back edge
        t = i / 8; a = math.radians(96 + t * 180); r.dot(190 + math.cos(a) * 82, -356 + math.sin(a) * 92, 5.5, IVORY)
    for xx, yy in ((176, -310), (160, -350), (168, -392), (200, -414)): r.poly([(xx, yy - 12), (xx + 9, yy), (xx, yy + 12), (xx - 9, yy)], GOLD, None, 0)   # spine diamonds continue onto the hood
    r.sm([(218, -426), (258, -436), (296, -424), (322, -400), (326, -386, 'k'), (304, -378), (268, -376), (232, -388)], col)                    # head: flat wedge, snout forward
    r.sm([(238, -384), (276, -380), (306, -378), (322, -384), (312, -364, 'k'), (276, -362), (244, -372)], shade(col, 0.86))                     # lower jaw, slightly open
    r.line([(238, -382), (306, -380)], d, 2.5)
    r.line([(324, -386), (348 + sw * 4, -378)], CRIMSON, 3); r.line([(348 + sw * 4, -378), (358 + sw * 4, -386)], CRIMSON, 2.5); r.line([(348 + sw * 4, -378), (360 + sw * 4, -370)], CRIMSON, 2.5)   # tongue
    r.dot(312, -396, 2.6, INK)                                                                                                                   # nostril
    r.eye(276, -406, 11, 7, 0.3)
    r.dot(258, -442, 10, GOLD); r.dot(258, -442, 5.5, CRIMSON)                                                                                    # naga-mani

def _fish(r, col, f, sw, flap):
    col = col or (240, 140, 60); d = shade(col, 0.78); hl = shade(col, 1.18)
    r.sm([(-110, -60), (-154, -102 + sw * 10), (-176, -92 + sw * 10), (-150, -56), (-176, -14 + sw * 10), (-154, -4 + sw * 10)], d)             # tail fin
    r.sm([(-40, -98), (-10, -140), (40, -132), (70, -100)], d); r.sm([(-30, -4), (-10, 18), (30, 12), (50, -2)], d)                              # dorsal, anal fins
    r.sm([(-110, -60), (-50, -112), (40, -122), (110, -82), (126, -56, 'k'), (110, -30), (40, 8), (-50, 0), (-110, -50)], col)
    r.sm([(-60, -42), (20, -30), (90, -36), (80, -20), (20, 2), (-60, -8)], hl)                                                                 # belly
    for row in range(3):
        for j in range(5): r.ell(-66 + j * 28 + (row % 2) * 14, -88 + row * 20, 13, 9, d if row % 2 == 0 else shade(col, 0.9), None, 0)
    for row in range(3):
        for j in range(5): r.ell(-66 + j * 28 + (row % 2) * 14, -94 + row * 20, 11, 8, col if row % 2 == 0 else hl, None, 0)
    r.sm([(10, -56), (50, -62), (70, -46), (52, -24), (14, -30)], d, 2)                                                                          # pectoral fin
    r.line([(74, -100), (62, -56), (72, -18)], d, 3)                                                                                              # gill
    r.eye(90, -66, 11, 8); r.poly([(118, -60), (128, -52), (118, -44)], shade(col, 0.7), None, 0)

def _rabbit(r, col, f, sw, flap):
    col = col or (240, 232, 224); d = shade(col, 0.88)
    r.shadow(0, 100, 10)
    r.dot(-96, -70, 18, IVORY)
    r.ell(-40, -46, 46, 36, d)
    r.sm([(-90, -40), (-100, -90), (-60, -130), (0, -140), (50, -125), (80, -95), (80, -50), (40, -10), (-40, 0), (-85, -15)], col)
    r.ell(-44, -46, 38, 30, col)
    r.cap((40, -60), (70, -12), 11, 9, col); r.ell(78, -8, 18, 8, col); r.cap((20, -56), (46, -14), 11, 9, d); r.ell(52, -10, 16, 8, d)
    r.sm([(60, -176), (100, -186), (128, -166), (136, -142, 'k'), (122, -124), (90, -118), (60, -132)], col)
    for dx, cc in ((-8, d), (12, col)):
        r.sm([(74 + dx, -170), (84 + dx, -262, 'k'), (102 + dx, -172)], cc); r.sm([(80 + dx, -178), (85 + dx, -244, 'k'), (96 + dx, -178)], PINK)
    r.dot(134, -142, 5, PINK)
    for dy in (-4, 2, 8): r.line([(126, -136), (156, -138 + dy * 1.5)], shade(col, 0.6), 1.5)
    r.eye(100, -152, 9, 6)

def _tortoise(r, col, f, sw, flap):
    col = col or (60, 130, 90); skin = (168, 150, 92); d = shade(col, 0.75)
    r.shadow(0, 140, 10)
    for lx in (-96, 84): r.cap((lx, -60), (lx + 10, -14), 20, 16, shade(skin, 0.85)); r.ell(lx + 12, -8, 24, 9, shade(skin, 0.85))
    for lx in (-70, 110): r.cap((lx, -60), (lx + 6, -14), 20, 16, skin); r.ell(lx + 8, -8, 24, 9, skin)
    _tube(r, [(-130, -62), (-156, -50), (-170, -30 + sw * 4)], 10, 4, skin)
    r.sm([(120, -92), (160, -100), (196, -84), (200, -64, 'k'), (172, -48), (130, -52)], skin)
    r.sm([(-134, -62), (-108, -118), (-30, -150), (50, -146), (110, -112), (136, -62), (124, -44), (-124, -44)], col)
    r.poly([(-124, -70), (124, -70), (126, -46), (-126, -46)], d, None, 0)
    for i in range(7): r.dot(-108 + i * 36, -58, 6, GOLD)
    for cx, cy, rx, ry in ((0, -118, 30, 22), (-62, -104, 24, 18), (62, -104, 24, 18), (-30, -84, 22, 14), (30, -84, 22, 14), (-96, -84, 16, 12), (96, -84, 16, 12)):
        r.ell(cx, cy, rx, ry, shade(col, 1.25), None, 0); r.ell(cx, cy, rx * 0.5, ry * 0.5, col, None, 0)
    r.eye(172, -78, 7, 5); r.dot(196, -66, 2.5, shade(skin, 0.6))

def _mouse(r, col, f, sw, flap):
    col = col or (150, 150, 160); d = shade(col, 0.8)
    r.shadow(0, 90, 8)
    _tube(r, [(-70, -30), (-120, -20 + sw * 8), (-160, -50), (-176, -92 + sw * 6)], 9, 3.5, PINK)
    r.ell(-30, -14, 22, 9, d); r.ell(50, -8, 18, 8, d)
    r.sm([(-60, -10), (-78, -50), (-50, -86), (0, -102), (46, -92), (72, -62), (76, -40), (60, -14), (0, 0), (-40, 0)], col)
    r.sm([(30, -60), (60, -56), (90, -58), (120, -62), (110, -50), (70, -42), (36, -40)], shade(col, 1.2))                                          # pale belly
    r.ell(-20, -10, 24, 9, col); r.ell(64, -6, 20, 8, col)
    r.sm([(40, -96), (80, -102), (120, -82), (142, -62, 'k'), (122, -48), (80, -46)], col)
    for ex, cc, ic in ((50, d, shade(PINK, 0.9)), (76, col, PINK)): r.dot(ex, -112, 22, cc); r.dot(ex, -112, 13, ic)
    r.dot(142, -62, 5, PINK)
    for dy in (-5, 1, 7): r.line([(130, -60), (168, -62 + dy * 1.6)], shade(col, 0.55), 1.4)
    r.eye(96, -78, 8, 5.5)
