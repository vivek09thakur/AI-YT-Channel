"""story.py - "Why Garuda Had to Steal the Golden Mangoes" in folk2d."""
import math
from folk2d import *
from folk2d.timeline import Timeline

T = Timeline()
GY = 1560

SHOT_DEFS = [
    ("hook", "Why did the eagle Garuda have"),
    ("mount", "Garuda is the mount of Lord Vishnu."),
    ("famine", "Yet his mother Vinata faces a terrible famine."),
    ("flight", "The eagle flies north to the snowy peaks."),
    ("treasury", "He reaches the hidden treasury of Kubera,"),
    ("mangoes", "Golden trees stand in the high courtyard."),
    ("guards", "Yaksha guards rush out"),
    ("wings", "Garuda beats his wings"),
    ("pluck", "He plucks the heavy golden mangoes"),
    ("return", "He carries the stolen prize swiftly back"),
    ("vishnu", "Lord Vishnu stops him with a gentle smile."),
    ("title", "Subscribe for a new story every day."),
]

_starts = [0] + [T.start(s) for _, s in SHOT_DEFS[1:]]
SHOTS = [(n, _starts[i], _starts[i + 1] if i + 1 < len(_starts) else T.total) for i, (n, _) in enumerate(SHOT_DEFS)]
FLASH_SHOTS = {"treasury", "mangoes", "guards", "vishnu", "title"}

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

# ---------------- shots ----------------
def s_hook(c, f, lf, n):
    cam(c, lf, n, (1.6, 1.6), y=(1100, 1100)); sky(c, "fire"); sun(c, W / 2, 700, 180, f, True, 0.2)
    mountain(c, W / 2, 1500, 1000, 500, (120, 50, 50), True, 0.3)
    ground(c, GY, (90, 40, 40))
    draw_char(c, W / 2, GY, 1.6, "garuda", act(f, "raise", 1, hold="bowl", expr="shock"))
    for i in range(3):
        c.ell(W / 2 + (i - 1) * 120, 1000, 30, 30, GOLD, INK, 4)

def s_mount(c, f, lf, n):
    cam(c, lf, n, (1.1, 1.2)); sky(c, "heaven"); sun(c, 800, 500, 100, f, True, 0.25)
    hills(c, 1420, 110, (190, 140, 90), 5, 0.4); ground(c, GY, (170, 120, 80))
    draw_char(c, 360, GY, 1.4, "vishnu", act(f, "bless", 1, hold="chakra", expr="smile"))
    draw_char(c, 720, GY, 1.3, "garuda", act(f, "stand", 2, expr="smile"), flip=True)

def s_famine(c, f, lf, n):
    cam(c, lf, n, (1.2, 1.2)); sky(c, "dusk"); stars(c, f, 30, ymax=600)
    mountain(c, W / 2, 1500, 900, 450, (60, 50, 80), True, 0.35); ground(c, GY, (80, 60, 70))
    draw_char(c, W / 2, GY, 1.5, "woman", act(f, "plead", 1, expr="sad"))

def s_flight(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.1)); sky(c, "night"); stars(c, f, 80); moon(c, 200, 400, 80)
    mountain(c, W / 2, 1500, 1000, 550, (40, 40, 70), True, 0.3); ground(c, GY, (50, 50, 70))
    q = prog(f, 0, n)
    draw_char(c, lerp(200, 880, q), lerp(1200, 800, q), 1.3, "garuda", act(f, "fly", 1, expr="stern"))

def s_treasury(c, f, lf, n):
    cam(c, lf, n, (1.1, 1.2)); sky(c, "dawn"); sun(c, 850, 450, 120, f, True, 0.2)
    mountain(c, W / 2, 1500, 1000, 500, (140, 120, 80), True, 0.3)
    palace(c, W / 2, 1350, 0.9, 0.6, (180, 150, 80), GOLD); ground(c, GY, (160, 140, 90))
    draw_char(c, W / 2, GY, 1.4, "garuda", act(f, "stand", 1, expr="stern"))

def s_mangoes(c, f, lf, n):
    cam(c, lf, n, (1.2, 1.3)); sky(c, "fire"); sun(c, W / 2, 500, 150, f, True, 0.2)
    tree(c, W / 2, GY, 1.6, 1.0, (255, 200, 100), (120, 80, 50))
    ground(c, GY, (100, 80, 60))
    draw_char(c, W / 2, GY, 1.5, "garuda", act(f, "stand", 1, expr="smile"))
    for i in range(5):
        c.ell(W / 2 + (i - 2) * 80, 1100 + (i % 2) * 40, 35, 45, GOLD, CRIMSON, 4)

def s_guards(c, f, lf, n):
    cam(c, lf, n, (1.2, 1.3), kicks=[(0, 12)]); sky(c, "storm"); rain(c, f, 60)
    ground(c, GY, (70, 70, 90))
    draw_char(c, 300, GY, 1.3, "warrior", act(f, "fight", 1, hold="spear", expr="stern"))
    draw_char(c, 780, GY, 1.3, "warrior", act(f, "fight", 2, hold="sword", expr="stern"), flip=True)

def s_wings(c, f, lf, n):
    cam(c, lf, n, (1.2, 1.3), kicks=[(0, 15)]); sky(c, "storm"); lightning(c, W / 2, 50, 1000, f, 0, 3)
    ground(c, GY, (70, 70, 90))
    draw_char(c, W / 2, GY, 1.6, "garuda", act(f, "raise", 1, hold="mace", expr="stern"))
    for i in range(4):
        c.ell(200 + i * 200, 1200 + (i % 2) * 50, 40, 20, (200, 200, 200), INK, 3)

def s_pluck(c, f, lf, n):
    cam(c, lf, n, (1.4, 1.4)); sky(c, "fire"); tree(c, W / 2, GY, 1.4, 1.0, (255, 200, 100), (120, 80, 50))
    ground(c, GY, (100, 80, 60))
    draw_char(c, W / 2, GY, 1.6, "garuda", act(f, "raise", 1, hold="bowl", expr="smile"))
    c.ell(W / 2, 1050, 40, 50, GOLD, CRIMSON, 4)

def s_return(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.1)); sky(c, "dusk"); stars(c, f, 40, ymax=600)
    hills(c, 1420, 110, (110, 80, 100), 5, 0.4); ground(c, GY, (100, 70, 70))
    draw_char(c, 300, GY, 1.3, "garuda", act(f, "fly", 1, hold="bowl", expr="smile"))
    draw_char(c, 780, GY, 1.3, "woman", act(f, "give", 2, expr="smile"), flip=True)

def s_vishnu(c, f, lf, n):
    cam(c, lf, n, (1.2, 1.3)); sky(c, "heaven"); sun(c, 800, 500, 120, f, True, 0.25)
    hills(c, 1420, 110, (190, 140, 90), 5, 0.4); ground(c, GY, (170, 120, 80))
    draw_char(c, 360, GY, 1.4, "vishnu", act(f, "bless", 1, hold="chakra", expr="smile"))
    draw_char(c, 720, GY, 1.3, "garuda", act(f, "bow", 2, hold="bowl", expr="sad"), flip=True)

def s_title(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.05)); sky(c, "heaven"); sun(c, W / 2, 700, 180, f, True, 0.2)
    hills(c, 1420, 110, (190, 140, 90), 5, 0.4); ground(c, GY, (170, 120, 80))
    draw_char(c, W / 2, GY, 1.5, "garuda", act(f, "bless", 1, hold="bowl", expr="smile"))
    title(c, "GARUDA", f, _starts[11], 560, 160, GOLD, hold=40)
    if f >= T.end("Subscribe for a new story every day.") - 40:
        follow_button(c, W / 2, 1750, prog(f, T.end("Subscribe for a new story every day.") - 40, T.total - 10))

FN = {
    "hook": s_hook,
    "mount": s_mount,
    "famine": s_famine,
    "flight": s_flight,
    "treasury": s_treasury,
    "mangoes": s_mangoes,
    "guards": s_guards,
    "wings": s_wings,
    "pluck": s_pluck,
    "return": s_return,
    "vishnu": s_vishnu,
    "title": s_title
}

def render_frame(f):
    c = Canvas(); name, a, b = shot_at(f); lf = f - a; n = b - a
    FN[name](c, f, lf, n)
    c.vignette(0.38)
    if name in FLASH_SHOTS: c.flash(0.85 * max(0.0, 1 - lf / 6.0))
    sub(c, f)
    return c.finish()

# ---------------- sound ----------------
def _cues():
    C = [
        (0, "swell", 0.8),
        (T.start("Why did the eagle Garuda have"), "chime", 0.7),
        (T.start("Garuda is the mount of Lord Vishnu."), "bell", 0.8),
        (T.start("Yet his mother Vinata faces a terrible famine."), "heart", 0.9),
        (T.start("The eagle flies north to the snowy peaks."), "whoosh", 0.7),
        (T.start("He reaches the hidden treasury of Kubera,"), "thunk", 0.8),
        (T.start("Golden trees stand in the high courtyard."), "sparkle", 0.9),
        (T.start("Yaksha guards rush out"), "dhol", 0.9),
        (T.start("Garuda beats his wings"), "whoosh", 0.9),
        (T.start("He plucks the heavy golden mangoes"), "chime", 0.9),
        (T.start("He carries the stolen prize swiftly back"), "whoosh", 0.7),
        (T.start("Lord Vishnu stops him with a gentle smile."), "bell", 0.9),
        (T.start("Subscribe for a new story every day."), "chime", 1.0)
    ]
    return sorted(C)

CUES = _cues()
MUSIC = dict(style="bells", sa=146.83)
