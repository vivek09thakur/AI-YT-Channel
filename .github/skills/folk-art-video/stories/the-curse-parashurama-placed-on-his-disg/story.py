"""story.py - "The Curse Parashurama Placed on His Disguised Student" in folk2d."""
import math
from folk2d import *
from folk2d.timeline import Timeline

T = Timeline()
GY = 1560

SHOT_DEFS = [
    ("hook", "Why did a mighty sage curse"),
    ("student", "Karna wants to learn advanced weapons from"),
    ("disguise", "He hides his true royal birth"),
    ("master", "The strict master accepts him"),
    ("rest", "One quiet afternoon,"),
    ("insect", "A giant insect bores"),
    ("blood", "Hot blood pours rapidly from"),
    ("loyalty", "The loyal student refuses"),
    ("wake", "Parashurama wakes up and touches"),
    ("truth", "Only a trained warrior can"),
    ("curse", "He curses Karna"),
    ("doom", "This bitter doom seals"),
    ("title", "Subscribe for a new story every day."),
]

_starts = [0] + [T.start(s) for _, s in SHOT_DEFS[1:]]
SHOTS = [(n, _starts[i], _starts[i + 1] if i + 1 < len(_starts) else T.total) for i, (n, _) in enumerate(SHOT_DEFS)]
FLASH_SHOTS = {"disguise", "insect", "curse", "title"}

def shot_at(f):
    for n, a, b in SHOTS:
        if a <= f < b: return n, a, b
    return SHOTS[-1]

def cam(c, lf, n, z=(1.0, 1.0), x=(W / 2, W / 2), y=(1130, 1130), roll=0.0, kicks=()):
    p = smooth(lf / max(1, n))
    kx = ky = 0.0
    for f0, amp in kicks:
        d = lf - f0
        if 0 <= d < 9: kx += amp * math.sin(d * 2.4) * (1 - d / 9); ky += amp * 0.6 * math.cos(d * 3.1) * (1 - d / 9)
    c.set_cam(lerp(x[0], x[1], p) + kx, lerp(y[0], y[1], p) + ky, lerp(z[0], z[1], p), roll)

def pop(f, f0, dur=9): return back(prog(f, f0, f0 + dur))
def title(c, s, f, f0, y=700, size=118, col=GOLD, hold=None):
    if f < f0: return
    a = 1.0 if hold is None else clamp(1 - (f - f0 - hold) / 12)
    if a > 0: c.text(s, W / 2, y, size, col, INK, 9, scale=max(0.01, pop(f, f0)), alpha=a)
def talk(f, a, b): return 0.5 * abs(math.sin(f * 0.6)) if a <= f < b else 0.0
def sub(c, f):
    s, t = T.sub(f)
    if s: c.subtitle(s, t)

def s_hook(c, f, lf, n):
    cam(c, lf, n, (1.6, 1.6), y=(1100, 1100), kicks=[(15, 12)])
    sky(c, "fire"); hills(c, 1440, 120, (120, 50, 50), 4, 0.5); ground(c, GY, (90, 50, 50))
    draw_char(c, W / 2, GY, 1.7, "parashurama", act(f, "shout", 1, hold="axe", expr="stern"))
    sparks(c, W / 2, 1100, f, 15, 16, 3, (255, 220, 120), 220)

def s_student(c, f, lf, n):
    cam(c, lf, n, (1.1, 1.1))
    sky(c, "day"); hills(c, 1420, 120, (80, 160, 120), 5, 0.5); ground(c, GY, (170, 120, 70))
    draw_char(c, 360, GY, 1.4, "karna", act(f, "namaste", 1, hold="bow", expr="smile"))
    draw_char(c, 720, GY, 1.5, "parashurama", act(f, "stand", 2, hold="axe", expr="neutral"), flip=True)

def s_disguise(c, f, lf, n):
    cam(c, lf, n, (1.2, 1.2))
    sky(c, "dusk"); hills(c, 1420, 120, (120, 90, 120), 6, 0.5); ground(c, GY, (150, 100, 70))
    draw_char(c, W / 2, GY, 1.6, "karna", act(f, "plead", 1, hold="bow", expr="closed"))
    mandala(c, W / 2, 1150, 350, f, GOLD, 12, 0.9, 0.3)

def s_master(c, f, lf, n):
    cam(c, lf, n, (1.1, 1.1))
    sky(c, "day"); tree(c, 200, GY, 1.2, 0.9); ground(c, GY, (160, 110, 70))
    draw_char(c, 400, GY, 1.4, "parashurama", act(f, "bless", 1, hold="axe", expr="smile"))
    draw_char(c, 680, GY, 1.4, "karna", act(f, "namaste", 2, hold="bow", expr="smile"), flip=True)

def s_rest(c, f, lf, n):
    cam(c, lf, n, (1.3, 1.3), y=(1200, 1200))
    sky(c, "day"); tree(c, 800, GY, 1.4, 0.9); ground(c, GY, (160, 110, 70))
    draw_char(c, 500, GY, 1.4, "karna", act(f, "sit", 1, expr="neutral"))
    draw_char(c, 560, GY - 100, 1.3, "parashurama", act(f, "meditate", 2, hold="axe", expr="closed"), flip=True)

def s_insect(c, f, lf, n):
    cam(c, lf, n, (1.5, 1.5), x=(480, 480), y=(1300, 1300))
    sky(c, "day"); ground(c, GY, (160, 110, 70))
    draw_char(c, 480, GY, 1.4, "karna", act(f, "sit", 1, expr="shock"))
    ax = lerp(520, 460, prog(f, T.start("A giant insect bores"), T.end("A giant insect bores")))
    c.ell(ax, GY - 120, 18, 12, (50, 40, 40), INK, 3)

def s_blood(c, f, lf, n):
    cam(c, lf, n, (1.5, 1.5), x=(480, 480), y=(1300, 1300))
    sky(c, "day"); ground(c, GY, (160, 110, 70))
    draw_char(c, 480, GY, 1.4, "karna", act(f, "sit", 1, expr="sad"))
    c.ell(460, GY - 110, 24, 16, CRIMSON, INK, 3)
    for i in range(3):
        cy = lerp(GY - 100, GY - 20, (f * 0.1 + i * 0.3) % 1.0)
        c.dots([(450 + i * 10, cy)], 6, CRIMSON)

def s_loyalty(c, f, lf, n):
    cam(c, lf, n, (1.4, 1.4), y=(1200, 1200))
    sky(c, "day"); ground(c, GY, (160, 110, 70))
    draw_char(c, 500, GY, 1.4, "karna", act(f, "sit", 1, expr="closed"))
    draw_char(c, 560, GY - 100, 1.3, "parashurama", act(f, "meditate", 2, hold="axe", expr="closed"), flip=True)

def s_wake(c, f, lf, n):
    cam(c, lf, n, (1.3, 1.3), y=(1200, 1200))
    sky(c, "day"); ground(c, GY, (160, 110, 70))
    draw_char(c, 500, GY, 1.4, "karna", act(f, "sit", 1, expr="shock"))
    draw_char(c, 560, GY, 1.4, "parashurama", act(f, "stand", 2, hold="axe", expr="shock"), flip=True)

def s_truth(c, f, lf, n):
    cam(c, lf, n, (1.2, 1.2))
    sky(c, "day"); ground(c, GY, (160, 110, 70))
    draw_char(c, 400, GY, 1.4, "parashurama", act(f, "shout", 1, hold="axe", expr="stern"))
    draw_char(c, 700, GY, 1.4, "karna", act(f, "kneel", 2, expr="sad"), flip=True)

def s_curse(c, f, lf, n):
    cam(c, lf, n, (1.3, 1.3), kicks=[(5, 15)])
    sky(c, "storm"); ground(c, GY, (80, 40, 50))
    draw_char(c, 400, GY, 1.5, "parashurama", act(f, "raise", 1, hold="axe", expr="stern"))
    draw_char(c, 700, GY, 1.4, "karna", act(f, "kneel", 2, expr="shock"), flip=True)
    ring_wave(c, 400, 1100, f, T.start("He curses Karna"), 600, (255, 100, 100))
    sparks(c, 400, 1100, f, T.start("He curses Karna"), 20, 4, (255, 100, 100), 250)

def s_doom(c, f, lf, n):
    cam(c, lf, n, (1.2, 1.2))
    sky(c, "night"); stars(c, f, 50); ground(c, GY, (50, 30, 40))
    draw_char(c, W / 2, GY, 1.6, "karna", act(f, "kneel", 1, expr="sad"))
    mandala(c, W / 2, 1150, 400, f, (200, 80, 80), 16, 0.9, 0.3)

def s_title(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.0))
    sky(c, "dawn"); sun(c, W / 2, 700, 180, f, True, 0.2); ground(c, GY, (110, 60, 70))
    draw_char(c, W / 2, GY, 1.6, "parashurama", act(f, "bless", 1, hold="axe", expr="smile"))
    c.text("PARASHURAMA'S CURSE", W / 2, 500, 120, GOLD, INK, 10, scale=pop(f, _starts[12], 12))
    if f >= T.end("Subscribe for a new story every day.") - 30:
        follow_button(c, W / 2, 1750, prog(f, T.end("Subscribe for a new story every day.") - 30, T.total - 10))

FN = dict(
    hook=s_hook, student=s_student, disguise=s_disguise, master=s_master,
    rest=s_rest, insect=s_insect, blood=s_blood, loyalty=s_loyalty,
    wake=s_wake, truth=s_truth, curse=s_curse, doom=s_doom, title=s_title
)

def render_frame(f):
    c = Canvas()
    name, a, b = shot_at(f)
    lf = f - a
    n = b - a
    FN[name](c, f, lf, n)
    c.vignette(0.38)
    if name in FLASH_SHOTS: c.flash(0.85 * max(0.0, 1 - lf / 6.0))
    sub(c, f)
    return c.finish()

def _cues():
    C = [
        (0, "swell", 0.8),
        (T.start("Why did a mighty sage curse"), "dhol", 0.9),
        (T.start("Karna wants to learn advanced weapons from"), "chime", 0.7),
        (T.start("He hides his true royal birth"), "whoosh", 0.7),
        (T.start("The strict master accepts him"), "bell", 0.8),
        (T.start("One quiet afternoon,"), "sparkle", 0.7),
        (T.start("A giant insect bores"), "thunk", 0.9),
        (T.start("Hot blood pours rapidly from"), "drip", 0.8),
        (T.start("The loyal student refuses"), "heart", 0.8),
        (T.start("Parashurama wakes up and touches"), "riser", 0.8),
        (T.start("Only a trained warrior can"), "chime", 0.7),
        (T.start("The furious teacher realizes"), "rumble", 0.9),
        (T.start("He curses Karna"), "boom", 1.0),
        (T.start("This bitter doom seals"), "heart", 0.8),
        (T.start("Subscribe for a new story every day."), "bell", 1.0)
    ]
    return sorted(C)

CUES = _cues()
MUSIC = dict(style="bells", sa=146.83, mood="dark", tempo=72)
