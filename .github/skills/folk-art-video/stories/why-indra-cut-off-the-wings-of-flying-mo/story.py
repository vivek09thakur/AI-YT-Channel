"""story.py - "Why Indra Cut Off the Wings of Flying Mountains" in folk2d."""
import math
from folk2d import *
from folk2d.timeline import Timeline

T = Timeline()
GY = 1560

SHOT_DEFS = [
    ("hook", "Why did Indra clip"),
    ("wings", "In ancient days,"),
    ("soar", "They soared across"),
    ("land", "These restless stone peaks"),
    ("crush", "They crushed terrified villages"),
    ("shadow", "No human was safe"),
    ("beg", "Helpless mortals and trembling gods"),
    ("action", "He had to stop"),
    ("indra", "Indra raised his glowing thunderbolt"),
    ("fly", "He flew high"),
    ("swing", "He swung his heavy weapon"),
    ("slice", "One by one,"),
    ("tumble", "The heavy peaks tumbled down"),
    ("earth", "The whole earth shook hard"),
    ("today", "That is why mountains lost their wings today."),
    ("anchor", "They remain firmly anchored"),
    ("outro", "Subscribe for a new story every day."),
]

_starts = [0] + [T.start(s) for _, s in SHOT_DEFS[1:]]
SHOTS = [(n, _starts[i], _starts[i + 1] if i + 1 < len(_starts) else T.total) for i, (n, _) in enumerate(SHOT_DEFS)]
FLASH_SHOTS = {"hook", "indra", "slice", "today"}

def shot_at(f):
    for n, a, b in SHOTS:
        if a <= f < b: return n, a, b
    return SHOTS[-1]

def cam(c, lf, n, z=(1.0, 1.0), x=(W / 2, W / 2), y=(1130, 1130), roll=0.0, kicks=()):
    p = smooth(lf / max(1, n)); creep = lf * 0.0004
    kx = ky = 0.0
    for f0, amp in kicks:
        d = lf - f0
        if 0 <= d < 9: kx += amp * math.sin(d * 2.4) * (1 - d / 9); ky += amp * 0.6 * math.cos(d * 3.1) * (1 - d / 9)
    c.set_cam(lerp(x[0], x[1], p) + kx, lerp(y[0], y[1], p) + ky, lerp(z[0], z[1], p) + creep, roll)

def pop(f, f0, dur=9): return back(prog(f, f0, f0 + dur))
def title(c, s, f, f0, y=700, size=118, col=GOLD, hold=None):
    if f < f0: return
    a = 1.0 if hold is None else clamp(1 - (f - f0 - hold) / 12)
    if a > 0: c.text(s, W / 2, y, size, col, INK, 9, scale=max(0.01, pop(f, f0)), alpha=a)
def sub(c, f):
    s, t = T.sub(f)
    if s: c.subtitle(s, t)

# --- Shots ---
def s_hook(c, f, lf, n):
    cam(c, lf, n, (1.5, 1.6), y=(1100, 1100))
    sky(c, "heaven"); sun(c, 800, 500, 120, f, True, 0.2)
    mountain(c, 540, 1400, 700, 500, (120, 90, 140), True, 0.5)
    draw_char(c, 540, GY, 1.7, "indra", act(f, "raise", 1, hold="chakra", expr="stern"))
    sparks(c, 540, 1000, f, 0, 16, 3, (255, 230, 150), 200)

def s_wings(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.1))
    sky(c, "day"); sun(c, 200, 400, 100, f, True, 0.2)
    hills(c, 1400, 100, (80, 140, 100), 4, 0.5); ground(c, GY, (140, 100, 70))
    mountain(c, 540, 1100, 500, 350, (130, 100, 150), True, 0.6)
    c.poly([(320, 1000), (200, 850), (350, 920)], (200, 200, 220), INK, 4, 0.6)
    c.poly([(760, 1000), (880, 850), (730, 920)], (200, 200, 220), INK, 4, 0.6)
    draw_char(c, 200, GY, 0.8, "sage", act(f, "stand", 1, expr="smile"))

def s_soar(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.2), y=(1000, 1100))
    sky(c, "storm"); rain(c, f, 60)
    for x in (200, 800): cloud(c, (x + f * 2) % W, 400, 1.0, 0.4)
    mx = 300 + lf * 4
    mountain(c, mx, 900, 400, 300, (110, 90, 130), True, 0.5)
    c.poly([(mx - 220, 800), (mx - 350, 650), (mx - 180, 720)], (220, 220, 240), INK, 4, 0.5)
    c.poly([(mx + 220, 800), (mx + 350, 650), (mx + 180, 720)], (220, 220, 240), INK, 4, 0.5)
    draw_char(c, 540, GY, 0.8, "garuda", act(f, "fly", 1, expr="smile"))

def s_land(c, f, lf, n):
    cam(c, lf, n, (1.1, 1.2))
    sky(c, "day"); ground(c, GY, (130, 90, 60))
    tree(c, 200, GY, 1.0, 0.8); tree(c, 880, GY, 1.2, 0.8)
    mountain(c, 540, 1200 + math.sin(f*0.2)*20, 450, 320, (130, 100, 150), True, 0.6)
    draw_char(c, 300, GY, 0.8, "villager", act(f, "stand", 1, expr="neutral"))

def s_crush(c, f, lf, n):
    cam(c, lf, n, (1.2, 1.3), kicks=[(10, 10)])
    sky(c, "fire"); ground(c, GY, (100, 60, 50))
    draw_char(c, 300, GY, 1.2, "villager", act(f, "cry", 1, expr="shock"), flip=True)
    draw_char(c, 780, GY, 1.2, "woman", act(f, "cry", 2, expr="shock"))
    mountain(c, 540, 1000 + lf * 3, 500, 350, (110, 80, 120), True, 0.7)
    sparks(c, 540, GY, f, 0, 15, 4, (255, 150, 100), 180)

def s_shadow(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.1))
    sky(c, "dusk"); ground(c, GY, (80, 50, 50))
    c.glow(540, 800, 400, (40, 30, 50), 0.7, 0.5)
    draw_char(c, 540, GY, 1.4, "villager", act(f, "kneel", 3, expr="sad"))

def s_beg(c, f, lf, n):
    cam(c, lf, n, (1.1, 1.2))
    sky(c, "heaven"); ground(c, GY, (120, 90, 60))
    draw_char(c, 350, GY, 1.3, "devotee", act(f, "namaste", 1, expr="sad"))
    draw_char(c, 730, GY, 1.3, "sage", act(f, "plead", 2, expr="sad"), flip=True)

def s_action(c, f, lf, n):
    cam(c, lf, n, (1.2, 1.3))
    sky(c, "heaven"); sun(c, 540, 400, 150, f, True, 0.3)
    ground(c, GY, (120, 90, 60))
    draw_char(c, 540, GY, 1.5, "indra", act(f, "raise", 1, hold="chakra", expr="stern"))

def s_indra(c, f, lf, n):
    cam(c, lf, n, (1.3, 1.4), kicks=[(5, 12)])
    sky(c, "storm"); lightning(c, 540, 50, 1100, f, 0, 3)
    draw_char(c, 540, GY, 1.6, "indra", act(f, "shout", 2, hold="chakra", expr="stern"))
    sparks(c, 540, 1000, f, 0, 25, 5, (255, 240, 180), 250)

def s_fly(c, f, lf, n):
    cam(c, lf, n, (1.2, 1.3))
    sky(c, "night"); stars(c, f, 50); moon(c, 200, 300, 80)
    fy = 1100 - lf * 2
    draw_char(c, 540, fy, 1.4, "indra", act(f, "fly", 1, hold="chakra", expr="stern"))

def s_swing(c, f, lf, n):
    cam(c, lf, n, (1.3, 1.4), kicks=[(10, 15)])
    sky(c, "storm")
    draw_char(c, 540, 900, 1.6, "indra", act(f, "strike", 3, hold="chakra", expr="stern"))

def s_slice(c, f, lf, n):
    a_frame = _starts[11]
    b_frame = _starts[12]
    cam(c, lf, n, (1.4, 1.5), kicks=[(0, 10), (20, 10)])
    sky(c, "storm")
    draw_char(c, 540, 900, 1.6, "indra", act(f, "strike", 1, hold="chakra", expr="stern"))
    arrow(c, lerp(200, 800, prog(f, a_frame, b_frame)), 1000, -0.5, 200, 1.5, 1.0, (255, 250, 200))
    sparks(c, 600, 1000, f, 0, 20, 2, (255, 200, 100), 220)

def s_tumble(c, f, lf, n):
    cam(c, lf, n, (1.1, 1.2))
    sky(c, "storm"); ground(c, GY, (100, 70, 50))
    ty = 800 + lf * 8
    mountain(c, 540, ty, 400, 300, (120, 90, 140), True, 0.6)
    for i in range(5):
        wx = 300 + (f * (5 + i)) % 500
        wy = 500 + i * 50
        c.poly([(wx, wy), (wx - 30, wy - 30), (wx + 10, wy + 10)], (200, 200, 220), INK, 2, 0.5)
    draw_char(c, 200, GY, 0.8, "villager", act(f, "shock", 1, expr="shock"))

def s_earth(c, f, lf, n):
    cam(c, lf, n, (1.2, 1.3), kicks=[(0, 18)])
    sky(c, "storm"); ground(c, GY, (100, 70, 50))
    mountain(c, 540, GY, 500, 380, (120, 90, 140), True, 0.8)
    sparks(c, 540, GY, f, 0, 30, 6, (255, 200, 100), 300)
    draw_char(c, 800, GY, 0.8, "villager", act(f, "shock", 1, expr="shock"))

def s_today(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.1))
    sky(c, "day"); sun(c, 800, 400, 100, f, True, 0.2)
    hills(c, 1400, 120, (90, 150, 100), 3, 0.5); ground(c, GY, (130, 90, 60))
    mountain(c, 540, GY, 600, 450, (110, 130, 110), True, 0.7)
    draw_char(c, 200, GY, 0.8, "sage", act(f, "stand", 1, expr="smile"))

def s_anchor(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.0))
    sky(c, "day")
    hills(c, 1380, 140, (80, 140, 90), 2, 0.4)
    hills(c, 1460, 100, (70, 130, 80), 5, 0.5)
    ground(c, GY, (120, 90, 60))
    mountain(c, 300, GY, 450, 350, (100, 120, 100), True, 0.6)
    mountain(c, 780, GY, 500, 400, (110, 130, 110), True, 0.7)
    draw_char(c, 540, GY, 0.8, "villager", act(f, "stand", 1, expr="smile"))

def s_outro(c, f, lf, n):
    a_frame = _starts[16]
    b_frame = T.total
    cam(c, lf, n, (1.0, 1.0))
    sky(c, "dawn"); sun(c, 540, 500, 160, f, True, 0.2)
    ground(c, GY, (120, 90, 60))
    mountain(c, 540, GY, 600, 450, (110, 130, 110), True, 0.7)
    draw_char(c, 540, GY, 1.2, "sage", act(f, "bless", 1, expr="smile"))
    follow_button(c, W / 2, 1650, prog(f, a_frame + 10, b_frame - 10))

FN = dict(
    hook=s_hook, wings=s_wings, soar=s_soar, land=s_land, crush=s_crush,
    shadow=s_shadow, beg=s_beg, action=s_action, indra=s_indra, fly=s_fly,
    swing=s_swing, slice=s_slice, tumble=s_tumble, earth=s_earth, today=s_today,
    anchor=s_anchor, outro=s_outro
)

def render_frame(f):
    c = Canvas(); name, a, b = shot_at(f); lf = f - a; n = b - a
    FN[name](c, f, lf, n)
    c.vignette(0.35)
    if name in FLASH_SHOTS: c.flash(0.8 * max(0.0, 1 - lf / 6.0))
    sub(c, f)
    return c.finish()

CUES = [
    (0, "swell", 0.8),
    (T.start("In ancient days,"), "chime", 0.7),
    (T.start("They soared across"), "whoosh", 0.8),
    (T.start("They crushed terrified"), "thunk", 0.9),
    (T.start("Helpless mortals"), "heart", 0.8),
    (T.start("Indra raised his glowing"), "riser", 0.8),
    (T.start("He swung his heavy"), "slice", 1.0),
    (T.start("The whole earth shook"), "dhol", 1.0),
    (T.start("Subscribe for a new story"), "bell", 0.9)
]
MUSIC = dict(style="bells", sa=146.83)
