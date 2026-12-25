import math
from folk2d import *
from folk2d.timeline import Timeline

T = Timeline()
GY = 1560

SHOT_DEFS = [
    ("hook", "Why did Rama aim"),
    ("camp", "The tired monkey army camps"),
    ("pray", "Rama spreads sacred grass"),
    ("silent", "The vast waters remain"),
    ("snap", "The patience of the prince"),
    ("rage", "Rama rises in sudden fury"),
    ("arrow", "He fits a burning celestial arrow"),
    ("dry", "The deep water begins"),
    ("creatures", "Terrified sea creatures"),
    ("god", "The trembling ocean god"),
    ("bridge", "and names Nala to build"),
    ("title", "Subscribe for a new story"),
]

_starts = [0] + [T.start(s) for _, s in SHOT_DEFS[1:]]
SHOTS = [(n, _starts[i], _starts[i + 1] if i + 1 < len(_starts) else T.total) for i, (n, _) in enumerate(SHOT_DEFS)]
FLASH_SHOTS = {"rage", "dry", "god"}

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
def sub(c, f):
    s, t = T.sub(f)
    if s: c.subtitle(s, t)

def s_hook(c, f, lf, n):
    cam(c, lf, n, (1.6, 1.6), x=(W/2, W/2), y=(1100, 1100))
    sky(c, "fire"); ocean(c, 1500, f); ground(c, GY, (190, 140, 90))
    draw_char(c, W / 2, GY, 1.7, "rama", act(f, "aim", 1, holdL="bow", expr="shock"))
    arrow(c, 600, 1150, -2, 250, 1.2, 1.0, (255, 200, 120))
    sparks(c, 600, 1150, f, 0, 14, 3, (255, 200, 120), 180)

def s_camp(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.15))
    sky(c, "day"); sun(c, 850, 500, 100, f, True, 0.25)
    ocean(c, 1500, f); ground(c, GY, (190, 140, 90))
    draw_char(c, 320, GY, 1.4, "rama", act(f, "sit", 1, hold="bow", expr="neutral"))
    draw_char(c, 520, GY, 1.3, "lakshmana", act(f, "sit", 2, hold="bow", expr="neutral"))
    for i, x in enumerate((720, 840, 960)): draw_animal(c, "monkey", x, GY, 0.55, f + i * 5)

def s_pray(c, f, lf, n):
    cam(c, lf, n, (1.2, 1.25), x=(W/2, W/2), y=(1120, 1120))
    sky(c, "dawn"); sun(c, 250, 450, 110, f, True, 0.25)
    ocean(c, 1500, f); ground(c, GY, (190, 140, 90))
    draw_char(c, W / 2, GY, 1.6, "rama", act(f, "meditate", 1, expr="closed"))
    c.rrect(W/2 - 120, GY - 10, W/2 + 120, GY + 10, 8, (60, 120, 70), INK, 4)

def s_silent(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.1))
    sky(c, "dusk"); stars(c, f, 30, ymax=600)
    ocean(c, 1500, f); ground(c, GY, (170, 120, 80))
    draw_char(c, 400, GY, 1.4, "rama", act(f, "meditate", 1, expr="closed"))
    draw_char(c, 680, GY, 1.3, "lakshmana", act(f, "stand", 2, expr="neutral"))

def s_snap(c, f, lf, n):
    cam(c, lf, n, (1.1, 1.2), kicks=[(0, 8)])
    sky(c, "dusk"); ocean(c, 1500, f); ground(c, GY, (170, 120, 80))
    draw_char(c, W / 2, GY, 1.5, "rama", act(f, "stand", 1, hold="bow", expr="stern"))

def s_rage(c, f, lf, n):
    cam(c, lf, n, (1.2, 1.3), kicks=[(0, 12)])
    sky(c, "fire"); ocean(c, 1500, f); ground(c, GY, (170, 120, 80))
    draw_char(c, W / 2, GY, 1.6, "rama", act(f, "raise", 1, hold="bow", expr="stern"))
    sparks(c, W / 2, 1150, f, 0, 20, 4, (255, 200, 120), 220)

def s_arrow(c, f, lf, n):
    cam(c, lf, n, (1.3, 1.4), x=(450, 480))
    sky(c, "fire"); ocean(c, 1500, f); ground(c, GY, (170, 120, 80))
    draw_char(c, 400, GY, 1.6, "rama", act(f, "aim", 1, holdL="bow", expr="stern"))
    arrow(c, 580, 1150, -2, 320, 1.3, 1.0, (255, 220, 120))
    sparks(c, 580, 1150, f, 0, 22, 5, (255, 220, 120), 280)

def s_dry(c, f, lf, n):
    cam(c, lf, n, (1.1, 1.2))
    sky(c, "fire"); ground(c, GY, (190, 140, 90))
    c.gradient([(0, (220, 140, 60)), (0.7, (200, 150, 90)), (1, (140, 100, 60))])
    draw_char(c, 300, GY, 1.4, "rama", act(f, "aim", 1, holdL="bow", expr="stern"))
    for i in range(5):
        c.ell(600 + i * 80, 1580 + (i%2)*20, 40, 15, (120, 90, 60), INK, 3)

def s_creatures(c, f, lf, n):
    cam(c, lf, n, (1.2, 1.3))
    sky(c, "fire"); ground(c, GY, (190, 140, 90))
    draw_char(c, 200, GY, 1.3, "rama", act(f, "aim", 1, holdL="bow", expr="stern"))
    for i, x in enumerate((600, 720, 840, 950)):
        draw_animal(c, "fish", x, 1580 + (i%2)*30, 0.8, f + i * 6)

def s_god(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.15), kicks=[(0, 10)])
    sky(c, "dusk"); ocean(c, 1500, f); ground(c, GY, (170, 120, 80))
    draw_char(c, 260, GY, 1.3, "rama", act(f, "stand", 1, hold="bow", expr="shock"))
    draw_char(c, 760, GY - 100, 1.6, "king", act(f, "plead", 2, expr="sad"), flip=True)
    sparks(c, 760, 1300, f, 0, 16, 7, (100, 200, 220), 200)

def s_bridge(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.1))
    sky(c, "day"); sun(c, 850, 500, 100, f, True, 0.25)
    ocean(c, 1500, f); ground(c, GY, (170, 120, 80))
    bridge(c, 300, 1000, 1540, f, 1.0)
    draw_char(c, 300, GY, 1.3, "rama", act(f, "bless", 1, expr="smile"))
    draw_animal(c, "monkey", 600, GY, 0.6, f)

def s_title(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.05))
    sky(c, "day"); sun(c, W/2, 600, 150, f, True, 0.25)
    ocean(c, 1500, f); ground(c, GY, (170, 120, 80))
    draw_char(c, W/2, GY, 1.5, "rama", act(f, "bless", 1, hold="bow", expr="smile"))
    c.text("RAMAYAN", W/2, 450, 160, GOLD, INK, 10, scale=pop(f, _starts[-1], 12))
    follow_button(c, W/2, 1750, prog(f, _starts[-1] + 20, T.total - 10))

FN = dict(hook=s_hook, camp=s_camp, pray=s_pray, silent=s_silent, snap=s_snap, rage=s_rage, arrow=s_arrow, dry=s_dry, creatures=s_creatures, god=s_god, bridge=s_bridge, title=s_title)

def render_frame(f):
    c = Canvas(); name, a, b = shot_at(f); lf = f - a; n = b - a
    FN[name](c, f, lf, n)
    c.vignette(0.3)
    if name in FLASH_SHOTS: c.flash(0.7 * max(0.0, 1 - lf / 6.0))
    sub(c, f)
    return c.finish()

def _cues():
    C = [(0, "swell", 0.8), (T.start("Why did Rama aim"), "dhol", 0.9), (T.start("The tired monkey army camps"), "chime", 0.7),
         (T.start("Rama spreads sacred grass"), "bell", 0.8), (T.start("The vast waters remain"), "whoosh", 0.7),
         (T.start("The patience of the prince"), "thunk", 0.8), (T.start("Rama rises in sudden fury"), "riser", 0.8),
         (T.start("He fits a burning celestial arrow"), "slice", 1.0), (T.start("He threatens to dry up"), "rumble", 0.9),
         (T.start("The deep water begins"), "whoosh", 0.7), (T.start("Terrified sea creatures"), "heart", 0.8),
         (T.start("The trembling ocean god"), "swell", 0.9), (T.start("He begs for mercy"), "bell", 0.8),
         (T.start("Subscribe for a new story"), "chime", 1.0)]
    return sorted(C)
CUES = _cues()
MUSIC = dict(style="bells", sa=146.83)
