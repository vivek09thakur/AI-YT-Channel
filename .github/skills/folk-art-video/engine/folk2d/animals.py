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
    globals()["_" + k](r, col, f, sw, flap)

# ============================================================ quadrupeds ============================================================
def _elephant(r, col, f, sw, flap):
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
    r.sm([(170, -424), (262, -444), (322, -402), (342, -330), (322, -268), (282, -248), (232, -258), (182, -302)], col)                     # head
    tr = [(330, -322), (352, -268), (356, -208), (344, -150), (322, -102), (298, -62), (282, -30 + sw * 6), (300, -14 + sw * 8)]
    cl = [(xx, yy, 60 - 42 * i / 17) for i, (xx, yy) in enumerate(_curve(tr, 18))]
    r.strip(cl, d, 8); r.strip(cl, col)                                                                                                    # trunk, dark rim so it reads against the chest
    for xx, yy, ww in cl[3:14:2]: r.line([(xx - ww / 2 + 3, yy), (xx + ww / 2 - 3, yy)], d, 2.5)
    r.sm([(288, -282), (332, -266), (386, -228, 'k'), (334, -254), (290, -266)], BONE)                                                       # tusk
    r.sm([(206, -428), (244, -402), (250, -330), (230, -262), (186, -252), (154, -302), (164, -392)], d); r.sm([(212, -404), (236, -384), (238, -330), (222, -284), (196, -280), (180, -316), (186, -376)], hl)   # ear fan
    for i in range(5): r.dot(214 + i * 6, -396 + i * 26, 5, GOLD)
    _cloth(r, -150, 90, -392, -220)
    r.poly([(246, -446), (272, -444), (300, -332), (280, -330)], GOLD, None, 0)                                                              # forehead jhul
    for i in range(4): r.dot(262 + i * 6, -430 + i * 26, 4, CRIMSON)
    r.eye(282, -348, 14, 9)

def _horse(r, col, f, sw, flap):
    col = col or (196, 118, 62); d = shade(col, 0.78); hair = shade(col, 0.55)
    r.shadow(-10, 190, 16)
    r.sm([(-172, -262), (-212, -246), (-242, -196 + sw * 8), (-238, -132 + sw * 14), (-214, -118), (-206, -168), (-196, -226), (-180, -250)], hair)
    _legs(r, col, d, [(-112, 0.0, False, True), (88, 1.0, False, False)], -230, 160, (26, 15), (13, 9), _hoof(14), f)
    r.sm([(-178, -212), (-186, -258), (-152, -300), (-60, -314), (40, -308), (110, -302), (142, -270), (152, -216), (122, -170), (20, -152), (-100, -156), (-166, -180)], col)
    _legs(r, col, d, [(-86, 0.5, True, True), (112, 1.5, True, False)], -230, 160, (26, 15), (13, 9), _hoof(14), f)
    r.sm([(78, -300), (150, -388), (214, -400), (228, -332), (150, -248)], col)                                                              # neck
    r.sm([(150, -402), (196, -414), (232, -398), (266, -362), (292, -330), (294, -312, 'k'), (270, -302), (236, -312), (204, -332), (160, -352)], col)
    r.sm([(88, -300), (104, -336), (128, -350), (140, -384), (166, -394), (174, -424), (200, -428), (214, -412), (196, -402), (176, -382), (150, -352), (124, -320)], hair, 2)   # mane
    r.sm([(196, -416), (214, -440), (236, -420), (226, -404)], hair)                                                                          # forelock
    r.sm([(186, -408), (196, -452, 'k'), (210, -410)], col); r.sm([(192, -412), (197, -440, 'k'), (205, -412)], d)
    _cloth(r, -120, 60, -300, -200)
    r.line([(290, -322), (236, -346), (210, -392)], GOLD, 3); r.dot(236, -346, 5, GOLD)                                                      # bridle
    r.eye(236, -368, 13, 8); r.dot(282, -330, 4, d); r.line([(268, -306), (292, -312)], d, 3)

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
    col = col or (246, 238, 224); d = shade(col, 0.82); patch = (196, 142, 92)
    r.shadow(-10, 175, 15)
    _tube(r, [(-172, -262), (-196, -220), (-206, -160 + sw * 8), (-200, -118 + sw * 12)], 14, 6, d); r.dot(-198, -110 + sw * 12, 12, INK)
    _legs(r, col, d, [(-110, 0.0, False, True), (90, 1.0, False, False)], -210, 140, (24, 14), (12, 9), _hoof(13), f, 0)
    r.sm([(-172, -196), (-178, -242), (-150, -278), (-60, -290), (60, -288), (128, -278), (152, -238), (152, -192), (122, -152), (20, -136), (-100, -142), (-160, -166)], col)
    r.sm([(-120, -280), (-40, -286), (-20, -240), (-60, -200), (-130, -220)], patch); r.sm([(40, -200), (100, -220), (110, -170), (60, -150)], patch)
    r.ell(-50, -134, 30, 18, PINK)
    _legs(r, col, d, [(-84, 0.5, True, True), (112, 1.5, True, False)], -210, 140, (24, 14), (12, 9), _hoof(13), f, 0)
    r.sm([(112, -290), (192, -322), (224, -282), (210, -226), (186, -196), (130, -212)], col)
    r.sm([(182, -332), (222, -338), (260, -312), (280, -272), (276, -240, 'k'), (246, -228), (216, -240), (190, -272)], col)
    r.ell(262, -252, 22, 16, PINK); r.dot(272, -254, 3.5, shade(PINK, 0.7))
    r.sm([(188, -332), (204, -358), (214, -396, 'k'), (206, -380), (194, -352), (182, -334)], shade(BONE, 0.85)); r.sm([(204, -332), (218, -356), (230, -392, 'k'), (222, -378), (210, -350), (198, -334)], BONE)
    r.sm([(186, -322), (150, -340), (144, -318, 'k'), (176, -306)], col); r.sm([(180, -320), (156, -332), (154, -318, 'k'), (176, -312)], PINK)
    r.eye(236, -298, 11, 7); r.dot(226, -322, 5, CRIMSON)
    r.line([(176, -232), (212, -212)], GOLD, 3); r.dot(194, -214, 11, GOLD); r.dot(194, -210, 4, INK)

def _bull(r, col, f, sw, flap):
    col = col or (236, 234, 228); d = shade(col, 0.8)
    r.shadow(-10, 185, 16)
    _tube(r, [(-184, -270), (-210, -226), (-220, -168 + sw * 8), (-214, -122 + sw * 12)], 16, 7, d); r.dot(-212, -112 + sw * 12, 13, INK)
    _legs(r, col, d, [(-120, 0.0, False, True), (96, 1.0, False, False)], -225, 150, (28, 16), (14, 10), _hoof(14), f, 0)
    r.sm([(-184, -202), (-190, -252), (-156, -290), (-50, -300), (40, -304), (96, -336), (136, -328), (164, -286), (168, -224), (142, -172), (20, -152), (-110, -158), (-172, -178)], col)
    _legs(r, col, d, [(-94, 0.5, True, True), (120, 1.5, True, False)], -225, 150, (28, 16), (14, 10), _hoof(14), f, 0)
    r.sm([(118, -318), (206, -346), (244, -300), (228, -236), (196, -200), (140, -214)], col)                                                 # neck with dewlap
    r.sm([(190, -358), (236, -364), (276, -336), (296, -292), (290, -258, 'k'), (256, -244), (226, -256), (200, -292)], col)
    r.ell(278, -270, 22, 16, (214, 190, 190)); r.dot(288, -272, 3.5, (150, 120, 130))
    r.sm([(200, -356), (218, -386), (232, -432, 'k'), (226, -412), (210, -378), (194, -358)], shade(BONE, 0.85)); r.sm([(220, -356), (242, -384), (258, -428, 'k'), (250, -410), (232, -376), (212, -358)], BONE)
    r.sm([(206, -348), (170, -368), (162, -346, 'k'), (196, -332)], col)
    _cloth(r, -130, 60, -302, -206)
    for i in range(7): r.dot(134 + i * 17, -262 + 44 * math.sin(math.pi * i / 6), 7, SAFFRON if i % 2 == 0 else GOLD)                           # garland
    r.dot(208, -204, 12, GOLD); r.dot(208, -200, 4, INK)
    r.eye(250, -320, 11, 7); r.dot(240, -344, 5, CRIMSON)

def _dog(r, col, f, sw, flap):
    col = col or (150, 100, 60); d = shade(col, 0.78)
    r.shadow(0, 120, 12)
    _tube(r, [(-112, -176), (-140, -196), (-156, -230 + sw * 8), (-148, -262 + sw * 10), (-128, -270 + sw * 10)], 16, 7, col)
    _legs(r, col, d, [(-80, 0.0, False, True), (64, 1.0, False, False)], -150, 95, (18, 10), (9, 6), _paw(9), f)
    r.sm([(-112, -130), (-122, -170), (-92, -202), (-10, -208), (60, -200), (96, -176), (102, -136), (82, -106), (0, -96), (-80, -102), (-106, -116)], col)
    r.sm([(60, -190), (96, -176), (100, -136), (70, -112), (50, -150)], IVORY)
    _legs(r, col, d, [(-56, 0.5, True, True), (86, 1.5, True, False)], -150, 95, (18, 10), (9, 6), _paw(9), f)
    r.sm([(60, -200), (108, -250), (146, -256), (152, -204), (96, -166)], col)
    r.sm([(110, -268), (150, -278), (186, -262), (216, -236), (224, -220, 'k'), (202, -210), (166, -216), (130, -230)], col)
    r.sm([(166, -246), (200, -250), (222, -226), (214, -212), (176, -218)], IVORY)
    r.sm([(196, -212), (210, -210), (206, -196), (196, -198)], TONGUE)
    r.dot(220, -230, 6, INK)
    r.sm([(118, -274), (136, -284), (144, -236), (128, -216), (106, -240)], d)
    r.poly([(96, -214), (150, -242), (152, -230), (100, -202)], CRIMSON, None, 0)
    for i in range(3): r.dot(110 + i * 16, -216 - i * 8, 4, GOLD)
    r.eye(170, -252, 9, 6)

def _lion(r, col, f, sw, flap):
    col = col or (224, 168, 78); d = shade(col, 0.78); mane = (158, 86, 40)
    r.shadow(-10, 175, 15)
    _tube(r, [(-166, -240), (-206, -222), (-232, -180), (-236, -138 + sw * 14)], 16, 9, col); r.dot(-238, -126 + sw * 14, 17, mane)
    _legs(r, col, d, [(-110, 0.0, False, True), (80, 1.0, False, False)], -200, 135, (26, 15), (14, 10), _paw(11), f)
    r.sm([(-162, -190), (-172, -236), (-142, -272), (-50, -282), (40, -276), (100, -264), (122, -216), (112, -174), (62, -150), (-40, -146), (-120, -152), (-156, -170)], col)
    r.sm([(-110, -176), (-40, -160), (60, -164), (104, -186), (94, -168), (40, -150), (-40, -144), (-124, -156)], shade(col, 1.16))
    _legs(r, col, d, [(-82, 0.5, True, True), (106, 1.5, True, False)], -200, 135, (26, 15), (14, 10), _paw(11), f)
    r.poly(_star(150, -300, 92, 72, 20, 1.0), mane); r.poly(_star(150, -300, 74, 58, 20, 1.0), shade(mane, 1.18))
    r.sm([(108, -336), (150, -352), (192, -342), (226, -316), (242, -290), (240, -272, 'k'), (216, -262), (190, -266), (150, -276), (114, -300)], col)
    r.dot(118, -350, 12, col); r.dot(118, -350, 6, d)
    r.sm([(190, -300), (236, -302), (244, -282), (230, -266, 'k'), (194, -270)], shade(col, 1.12))
    r.poly([(230, -304), (246, -296), (234, -286)], NOSE); r.line([(226, -278), (240, -284)], d, 3)
    for dy in (-6, 0, 6): r.line([(224, -288), (262, -292 + dy * 1.3)], shade(col, 0.7), 1.5)
    r.eye(196, -318, 12, 7)

def _tiger(r, col, f, sw, flap):
    col = col or (236, 140, 46); d = shade(col, 0.78)
    r.shadow(-10, 185, 15)
    tail = _tube(r, [(-176, -226), (-226, -210), (-262, -170), (-272, -120 + sw * 14)], 16, 10, col)
    for xx, yy in tail[4::3]: r.dot(xx, yy, 7, STRIPE)
    _legs(r, col, d, [(-118, 0.0, False, True), (88, 1.0, False, False)], -200, 130, (26, 15), (14, 10), _paw(11), f)
    r.sm([(-172, -186), (-182, -230), (-152, -266), (-50, -276), (50, -270), (116, -258), (136, -214), (126, -174), (72, -150), (-40, -146), (-130, -152), (-166, -166)], col)
    r.sm([(-120, -170), (-40, -156), (60, -160), (100, -180), (90, -166), (40, -148), (-40, -142), (-130, -152)], IVORY)
    for i, x0 in enumerate(range(-140, 100, 40)): r.sm([(x0 - 4, -272 + abs(i - 3) * 2), (x0 + 16, -268), (x0 + 8, -200, 'k'), (x0 - 12, -236)], STRIPE, 2)
    _legs(r, col, d, [(-90, 0.5, True, True), (112, 1.5, True, False)], -200, 130, (26, 15), (14, 10), _paw(11), f)
    r.sm([(92, -262), (150, -300), (196, -306), (202, -250), (132, -214)], col)
    r.sm([(146, -336), (190, -346), (230, -326), (256, -290), (252, -262, 'k'), (222, -252), (186, -258), (150, -280)], col)
    for ex in (158, 190): r.dot(ex, -346, 13, col); r.dot(ex, -346, 6, IVORY)
    r.sm([(170, -344), (186, -340), (176, -300, 'k')], STRIPE); r.sm([(150, -322), (164, -326), (166, -290, 'k')], STRIPE)
    r.ell(232, -276, 20, 15, IVORY); r.poly([(244, -290), (258, -282), (246, -272)], NOSE)
    for dy in (-5, 0, 5): r.line([(236, -280), (270, -284 + dy * 1.4)], shade(col, 0.7), 1.5)
    r.eye(206, -316, 11, 7)

def _boar(r, col, f, sw, flap):
    col = col or (88, 66, 72); d = shade(col, 0.78); br = shade(col, 0.6)
    r.shadow(0, 150, 12)
    r.line([(-150, -190), (-176, -176 + sw * 6), (-186, -150 + sw * 8), (-176, -134)], d, 5)
    _legs(r, col, d, [(-96, 0.0, False, True), (76, 1.0, False, False)], -140, 95, (20, 11), (10, 7), _hoof(9), f, 8)
    r.sm([(-150, -130), (-165, -170), (-140, -215), (-50, -235), (50, -240), (110, -230), (140, -190), (140, -140), (110, -105), (0, -95), (-100, -100), (-140, -112)], col)
    r.poly([(-136, -212)] + [q for i in range(7) for q in ((-120 + i * 36, -238), (-104 + i * 36, -258 + (i % 2) * 6))] + [(120, -228)], br, None, 0)   # bristle ridge
    _legs(r, col, d, [(-70, 0.5, True, True), (100, 1.5, True, False)], -140, 95, (20, 11), (10, 7), _hoof(9), f, 8)
    r.sm([(110, -250), (160, -262), (210, -240), (250, -200), (262, -180, 'k'), (240, -166), (200, -170), (160, -182), (120, -205)], col)
    r.ell(255, -183, 12, 14, shade(col, 1.3)); r.dot(252, -188, 2.6, PUPIL); r.dot(252, -178, 2.6, PUPIL)
    r.sm([(210, -176), (226, -186), (236, -206, 'k'), (228, -194), (214, -184)], BONE)
    r.sm([(134, -262), (150, -296, 'k'), (164, -258)], d)
    r.eye(196, -222, 8, 5.5)

# ============================================================ monkey ============================================================
def _monkey(r, col, f, sw, flap):
    col = col or (176, 104, 56); d = shade(col, 0.8); face = (238, 190, 150)
    r.shadow(20, 120, 12)
    r.strip([(-40, -120, 22)] + [(xx, yy, 18 - 10 * i / 11) for i, (xx, yy) in enumerate(_curve([(-70, -132), (-120, -170 + sw * 15), (-152, -250), (-128, -312 + sw * 8), (-84, -304)], 12))], d)
    r.cap((-30, -140), (50, -124), 26, 18, d); r.cap((50, -124), (34, -16), 16, 12, d); r.ell(48, -10, 34, 12, d)                             # far leg
    r.cap((20, -270), (76, -214), 15, 11, d); r.cap((76, -214), (96, -124), 11, 9, d); r.ell(98, -118, 16, 12, d)                             # far arm
    r.sm([(-64, -126), (-84, -204), (-58, -282), (0, -304), (56, -288), (82, -214), (62, -130), (0, -104)], col)
    r.sm([(-30, -170), (-40, -236), (-10, -270), (30, -260), (46, -200), (30, -150), (0, -134)], shade(col, 1.25))                              # pale belly
    r.cap((-20, -132), (60, -118), 26, 18, col); r.cap((60, -118), (40, -14), 16, 12, col); r.ell(56, -8, 36, 12, col)                         # near leg
    r.poly([(-66, -150), (64, -140), (66, -118), (-62, -124)], CRIMSON, None, 0); r.dot(0, -134, 7, GOLD)                                       # loincloth
    r.cap((40, -272), (92, -212), 16, 12, col); r.cap((92, -212), (112, -120), 12, 10, col); r.ell(114, -114, 17, 13, col)                   # near arm
    r.dot(-24, -346, 18, col); r.dot(-22, -346, 10, face)                                                                                     # ear
    r.ell(30, -348, 60, 58, col)
    for i, (dx, h) in enumerate(((-18, 26), (0, 34), (18, 26))): r.poly([(30 + dx - 7, -400), (30 + dx + 7, -400), (30 + dx * 1.4, -400 - h)], d if i % 2 == 0 else shade(col, 1.2), None, 0)
    r.sm([(14, -382), (56, -384), (80, -356), (84, -322), (66, -300), (40, -294), (14, -312), (4, -348)], face)
    r.sm([(10, -368), (36, -378), (62, -372), (80, -354), (70, -356), (44, -364), (18, -360)], col, 2)                                           # brow ridge
    r.ell(66, -318, 20, 15, shade(face, 1.08)); r.dot(70, -322, 2.6, PUPIL); r.dot(78, -320, 2.6, PUPIL); r.line([(56, -306), (76, -306)], d, 2.5)
    r.eye(30, -350, 9, 6); r.eye(60, -350, 8, 5.5)

# ============================================================ birds ============================================================
def _bird(r, col, f, sw, flap):
    col = col or (70, 150, 220); d = shade(col, 0.8); fl = flap * 30
    r.shadow(0, 70, 8)
    _wing(r, (-84, -214 + fl), d, -122, -192, 80, 16, 5, (-14, -150), (34, 22))
    _wing(r, (-88, -108), d, 152, 186, 70, 16, 3)                                                                                              # tail fan
    r.sm([(-96, -116), (-70, -156), (-10, -176), (50, -170), (86, -140), (90, -104), (62, -66), (0, -50), (-60, -58), (-94, -84)], col)
    r.sm([(20, -150), (76, -136), (84, -100), (60, -66), (10, -60)], shade(col, 1.25))
    _wing(r, (-56, -226 + fl), col, -116, -188, 92, 18, 5, (6, -148), (40, 26))
    r.ell(74, -200, 32, 30, col); r.poly([(100, -204), (136, -196), (100, -188)], BEAK); r.poly([(60, -226), (74, -248), (84, -224)], d, None, 0)
    r.eye(80, -206, 8, 5)
    for lx in (-6, 14): r.line([(lx, -62), (lx - 4, -10)], BEAK, 5); r.line([(lx - 18, -4), (lx - 4, -10), (lx + 12, -4)], BEAK, 4)

def _eagle(r, col, f, sw, flap):
    col = col or (150, 90, 50); d = shade(col, 0.78); hl = shade(col, 1.25); fl = flap * 50
    r.shadow(0, 120, 12)
    _wing(r, (-86, -296 + fl * 0.5), d, 118, 168, 92, 26, 5)                                                                                   # far secondaries
    _wing(r, (-150, -352 + fl), d, -112, -196, 170, 32, 7, (-20, -240), (76, 48))
    _wing(r, (-66, -118), d, 98, 168, 110, 24, 5)                                                                                              # tail
    r.sm([(-100, -150), (-80, -230), (-20, -280), (50, -280), (100, -240), (110, -180), (80, -110), (20, -80), (-50, -90), (-96, -120)], col)
    for row in range(4):
        for j in range(4): r.dot(-16 + j * 24 - row * 6, -236 + row * 30, 8, hl if (j + row) % 2 else shade(col, 1.1))                       # breast scallops
    _wing(r, (100, -300 + fl * 0.5), shade(col, 0.92), 14, 62, 92, 26, 5)                                                                       # near secondaries
    _wing(r, (170, -360 + fl), col, -66, 16, 180, 36, 7, (30, -240), (80, 50))
    for lx in (-10, 32): r.cap((lx, -100), (lx - 6, -30), 16, 10, col); [r.line([(lx - 6, -30), (lx - 18 + i * 12, -2)], BEAK, 6) for i in range(3)]
    r.poly([(60, -282), (132, -278), (130, -262), (60, -266)], GOLD, None, 0)
    for i in range(4): r.dot(72 + i * 16, -272, 3.5, CRIMSON)
    r.sm([(56, -342), (100, -354), (132, -338), (152, -306), (148, -280), (120, -264), (80, -268), (54, -298)], IVORY)                          # head
    r.poly([(136, -322), (176, -306), (182, -294), (168, -280), (158, -290), (140, -298)], BEAK); r.poly([(140, -298), (158, -290), (150, -282)], shade(BEAK, 0.75))
    for pts, cc in (([(78, -348), (92, -358), (40, -400)], d), ([(74, -344), (84, -354), (30, -378)], hl), ([(70, -340), (80, -350), (28, -356)], d)): r.poly(pts, cc, None, 0)
    r.eye(112, -318, 11, 7)

def _peacock(r, col, f, sw, flap):
    col = col or (22, 116, 190); green = (30, 150, 110); eyeb = (24, 80, 200)
    r.shadow(0, 110, 10)
    for ring, (n, L, es) in enumerate(((11, 330, 1.0), (8, 225, 0.72))):
        for i in range(n):
            t = (i - (n - 1) / 2) / ((n - 1) / 2); a = math.radians(-90 + t * 80); Li = L + 6 * math.sin(f * 0.1 + i)
            tx, ty = math.cos(a) * Li, -120 + math.sin(a) * Li
            r.strip([(0, -120, 8), (tx * 0.5, -120 + (ty + 120) * 0.5, 14 * es), (tx, ty, 22 * es)], shade(green, 1.0 if i % 2 else 1.18))
            r.ell(tx, ty, 30 * es, 22 * es, eyeb); r.ell(tx, ty, 20 * es, 14 * es, (40, 170, 120)); r.dot(tx, ty, 8 * es, GOLD); r.dot(tx + 3 * es, ty, 4 * es, INK)
    r.sm([(-90, -120), (-60, -170), (0, -190), (60, -180), (96, -146), (98, -104), (70, -64), (10, -50), (-50, -60), (-88, -90)], col)
    r.sm([(-50, -160), (30, -176), (70, -146), (40, -100), (-40, -96), (-80, -120)], (120, 90, 60))
    for row in range(3):
        for j in range(4): r.dot(-50 + j * 28 + row * 6, -150 + row * 20, 4.5, IVORY)
    _tube(r, [(60, -180), (80, -230), (84, -280), (78, -320)], 46, 32, col); _tube(r, [(68, -186), (90, -232), (92, -280), (86, -318)], 16, 10, shade(col, 1.3))
    r.ell(82, -338, 26, 24, col); r.poly([(104, -342), (136, -334), (104, -326)], BEAK); r.ell(92, -346, 12, 8, IVORY); r.eye(90, -344, 8, 5)
    for i in range(5):
        a = math.radians(-130 + i * 20); tx, ty = 84 + math.cos(a) * 42, -356 + math.sin(a) * 42
        r.line([(84, -356), (tx, ty)], col, 2); r.dot(tx, ty, 6, (40, 170, 120)); r.dot(tx, ty, 2.5, GOLD)
    for lx in (-10, 20): r.line([(lx, -62), (lx - 2, -8)], (120, 100, 80), 6); r.line([(lx - 16, -3), (lx - 2, -8), (lx + 14, -3)], (120, 100, 80), 5)

def _swan(r, col, f, sw, flap):
    col = col or (250, 248, 240); d = shade(col, 0.86)
    r.shadow(0, 130, 10)
    r.sm([(-110, -120), (-150, -150), (-170, -200, 'k'), (-150, -170), (-120, -130)], col); r.sm([(-100, -130), (-146, -140), (-182, -170, 'k'), (-140, -148), (-108, -124)], d)
    for lx in (-20, 20): r.poly([(lx - 10, -70), (lx + 10, -70), (lx + 20, -4), (lx - 24, -4)], BEAK, None, 0)
    r.sm([(-130, -120), (-110, -160), (-40, -184), (50, -184), (110, -160), (126, -124), (106, -86), (40, -66), (-50, -66), (-116, -86)], col)
    r.sm([(-100, -170), (0, -190), (90, -170), (100, -140), (40, -120), (-50, -118), (-110, -140)], d)
    for row, yy in enumerate((-172, -156, -140)):
        for j in range(7): r.ell(-98 + j * 28 + (row % 2) * 14, yy, 13, 7, col)
    _tube(r, [(74, -176), (104, -216), (120, -258), (116, -296), (100, -326)], 52, 32, d); _tube(r, [(70, -180), (100, -220), (116, -262), (112, -300), (96, -330)], 52, 32, col)
    r.sm([(74, -354), (100, -364), (126, -352), (146, -336), (150, -324, 'k'), (130, -320), (104, -324), (80, -332)], col)
    r.poly([(140, -340), (188, -326), (186, -318), (140, -322)], GOLD); r.dot(146, -334, 2.5, shade(GOLD, 0.6))
    for i in range(5): r.dot(68 + i * 12, -258 - i * 14 + (i % 2) * 6, 4, GOLD)
    r.eye(116, -340, 8, 5); r.dot(104, -352, 4, CRIMSON)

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
    col = col or (56, 150, 96); d = shade(col, 0.72); hl = shade(col, 1.25)
    r.shadow(-20, 240, 10)
    ctrl = [(-252, -14), (-196, -54), (-126, -22), (-54, -62), (20, -26), (84, -58), (132, -118), (166, -200), (186, -290)]
    ctrl = [(xx, yy + (5 * math.sin(f * 0.1 + i) if 0 < i < 6 else 0)) for i, (xx, yy) in enumerate(ctrl)]
    pts = _curve(ctrl, 30)
    def wd(t): return 8 + 28 * min(1.0, t / 0.35) if t < 0.35 else 36 - 10 * (t - 0.35) / 0.65
    cl = [(xx, yy, wd(i / 29)) for i, (xx, yy) in enumerate(pts)]
    r.strip(cl, d, 8); r.strip(cl, col)
    r.strip([(xx, yy + ww * 0.22, ww * 0.34) for xx, yy, ww in cl[3:-2]], hl)                                                                   # belly band
    for xx, yy, ww in cl[4:-5:2]: r.poly([(xx, yy - ww * 0.42), (xx + 9, yy - ww * 0.12), (xx, yy + ww * 0.14), (xx - 9, yy - ww * 0.12)], GOLD, None, 0)
    r.sm([(140, -250), (134, -312), (164, -364), (204, -378), (240, -360), (264, -310), (254, -250), (222, -228), (172, -232)], col)             # hood
    r.sm([(154, -262), (150, -310), (174, -348), (204, -358), (232, -346), (248, -306), (242, -258), (218, -240), (176, -242)], hl, 3)
    for sd in (-1, 1): r.ell(200 + sd * 16, -298, 9, 11, IVORY); r.dot(200 + sd * 16, -298, 4, INK)                                            # spectacle mark
    r.line([(186, -306), (200, -316), (214, -306)], IVORY, 3)
    r.sm([(186, -382), (232, -390), (264, -368), (272, -348, 'k'), (254, -334), (214, -336), (188, -354)], col)                                  # head
    r.line([(268, -350), (292, -344 + sw * 4)], CRIMSON, 3); r.line([(292, -344 + sw * 4), (300, -352 + sw * 4)], CRIMSON, 2.5); r.line([(292, -344 + sw * 4), (302, -338 + sw * 4)], CRIMSON, 2.5)
    r.eye(236, -366, 10, 6.5)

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
