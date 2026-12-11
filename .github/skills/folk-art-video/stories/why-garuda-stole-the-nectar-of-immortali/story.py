import math
from folk2d import *
from folk2d.timeline import Timeline

T = Timeline()
GY = 1560

SHOT_DEFS = [
    ("mother", "How do you free your enslaved mother from"),
    ("wager", "Vinata loses a foolish wager"),
    ("ransom", "Her mighty son, Garuda,"),
    ("price", "The serpents sneer and name the impossible price"),
    ("storm", "Garuda spreads his golden wings"),
    ("return_", "On his return,"),
    ("boon", "Garuda asks for no immortality for himself,"),
    ("lesson", "a son's devotion is more powerful than"),
]

_starts = [0] + [T.start(s) for _, s in SHOT_DEFS[1:]]
SHOTS = [(n, _starts[i], _starts[i + 1] if i + 1 < len(_starts) else T.total) for i, (n, _) in enumerate(SHOT_DEFS)]
FLASH_SHOTS = {"ransom", "storm", "return_", "lesson"}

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
def title(c, s, f, f0, y=560, size=118, col=GOLD, hold=None):
    if f < f0: return
    a = 1.0 if hold is None else clamp(1 - (f - f0 - hold) / 12)
    if a > 0: c.text(s, W / 2, y, size, col, INK, 9, scale=max(0.01, pop(f, f0)), alpha=a)

def sub(c, f):
    s, t = T.sub(f)
    if s: c.subtitle(s, t)

def s_mother(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.15), y=(1060, 1130)); sky(c, "night"); stars(c, f, 80); moon(c, 220, 480, 80)
    ground(c, GY, (60, 40, 50))
    draw_char(c, 400, GY, 1.3, "queen", act(f, "weep", 1, expr="sad"))
    draw_animal(c, "snake", 700, GY, 1.0, f)
    title(c, "CAPTIVE", f, T.start("How do you free your enslaved mother from"), 560, 110)

def s_wager(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.1)); sky(c, "day"); ground(c, GY, (140, 100, 70))
    draw_char(c, 400, GY, 1.3, "queen", act(f, "plead", 1, expr="sad"))
    draw_char(c, 700, GY, 1.3, "woman", act(f, "stand", 2, expr="stern"), flip=True)
    draw_animal(c, "snake", 820, GY, 1.0, f)
    title(c, "WAGER", f, T.start("Vinata loses a foolish wager"), 560, 110)

def s_ransom(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.2)); sky(c, "dusk"); ground(c, GY, (100, 60, 60))
    draw_char(c, 360, GY, 1.5, "garuda", act(f, "shout", 1, expr="stern", hold="mace"))
    draw_animal(c, "snake", 740, GY, 1.2, f)
    draw_animal(c, "snake", 860, GY, 1.0, f, flip=True)
    title(c, "RANSOM", f, T.start("Her mighty son, Garuda,"), 560, 120)

def s_price(c, f, lf, n):
    cam(c, lf, n, (1.1, 1.25)); sky(c, "heaven"); ground(c, GY, (80, 50, 90))
    draw_char(c, 300, GY, 1.4, "garuda", act(f, "stand", 1, expr="neutral", hold="mace"))
    draw_animal(c, "snake", 700, GY, 1.2, f)
    draw_animal(c, "snake", 850, GY, 1.2, f, flip=True)
    title(c, "AMRITA", f, T.start("The serpents sneer and name the impossible price"), 560, 130, GOLD)

def s_storm(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.3), kicks=[(0, 15)]); sky(c, "storm"); rain(c, f, 60); ground(c, GY, (50, 40, 60))
    draw_char(c, W / 2, GY, 1.6, "garuda", act(f, "fly", 1, expr="stern", hold="mace"))
    rays_burst(c, W / 2, 1000, f, 120, None, 16, (255, 220, 120, 50), 0.9, 0.5)
    title(c, "THE FLIGHT", f, T.start("Garuda spreads his golden wings"), 560, 120)

def s_return_(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.2)); sky(c, "heaven"); ground(c, GY, (90, 70, 110))
    draw_char(c, 340, GY, 1.5, "garuda", act(f, "stand", 1, expr="smile", hold="pot"))
    draw_char(c, 740, GY, 1.4, "vishnu", act(f, "bless", 2, expr="smile", hold="chakra"), flip=True)
    title(c, "VISHNU", f, T.start("On his return,"), 560, 120, GOLD)

def s_boon(c, f, lf, n):
    cam(c, lf, n, (1.1, 1.25)); sky(c, "dawn"); sun(c, 800, 500, 120, f, True, 0.2); ground(c, GY, (120, 90, 80))
    draw_char(c, 360, GY, 1.4, "garuda", act(f, "namaste", 1, expr="smile"))
    draw_char(c, 720, GY, 1.4, "vishnu", act(f, "bless", 2, expr="smile", hold="chakra"), flip=True)
    title(c, "ETERNAL MOUNT", f, T.start("Garuda asks for no immortality for himself,"), 560, 110, (255, 220, 150))

def s_lesson(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.15)); sky(c, "dusk"); sun(c, W / 2, 700, 180, f, True, 0.25); ground(c, GY, (100, 70, 70))
    draw_char(c, W / 2, GY, 1.6, "garuda", act(f, "bless", 1, expr="smile", hold="mace"))
    rays_burst(c, W / 2, 1150, f, 90, None, 18, (255, 240, 170, 60), 0.9, 0.6)
    title(c, "DEVOTION", f, T.start("a son's devotion is more powerful than"), 560, 120, GOLD)

FN = dict(mother=s_mother, wager=s_wager, ransom=s_ransom, price=s_price, storm=s_storm, return_=s_return_, boon=s_boon, lesson=s_lesson)

def render_frame(f):
    c = Canvas(); name, a, b = shot_at(f); lf = f - a; n = b - a
    FN[name](c, f, lf, n)
    c.vignette(0.38)
    if name in FLASH_SHOTS: c.flash(0.85 * max(0.0, 1 - lf / 6.0))
    sub(c, f)
    return c.finish()

CUES = [
    (0, "swell", 0.8),
    (T.start("How do you free your enslaved mother from"), "chime", 0.7),
    (T.start("Vinata loses a foolish wager"), "whoosh", 0.7),
    (T.start("Her mighty son, Garuda,"), "dhol", 0.9),
    (T.start("the divine nectar of immortality"), "sparkle", 0.8),
    (T.start("Garuda spreads his golden wings"), "riser", 0.8),
    (T.start("On his return,"), "bell", 0.8),
    (T.start("Garuda asks for no immortality for himself,"), "chime", 0.8),
    (T.start("a son's devotion is more powerful than"), "swell", 0.9),
]

MUSIC = dict(style="bells", sa=146.83)
