"""story.py - "Why Krishna Kept His Eyes Closed During the Great War" in folk2d."""
import math
from folk2d import *
from folk2d.timeline import Timeline

T = Timeline()
GY = 1560

SHOT_DEFS = [
    ("hook", "Krishna watched the war"),
    ("oath", "He swore an absolute oath"),
    ("battle", "the deadliest battle of the age"),
    ("arjuna", "Arjuna stares in mounting terror"),
    ("chariot", "motionless golden chariot"),
    ("cosmos", "to shatter the fragile balance"),
    ("promise", "Only an unbreakable divine promise"),
    ("wrath", "his terrible cosmic wrath"),
    ("stillness", "while absolute stillness decides"),
    ("outro", "Subscribe for a new story every day."),
]

_starts = [0] + [T.start(s) for _, s in SHOT_DEFS[1:]]
SHOTS = [(n, _starts[i], _starts[i + 1] if i + 1 < len(_starts) else T.total) for i, (n, _) in enumerate(SHOT_DEFS)]
FLASH_SHOTS = {"battle", "cosmos", "wrath"}

def shot_at(f):
    for n, a, b in SHOTS:
        if a <= f < b: return n, a, b
    return SHOTS[-1]

def cam(c, lf, n, z=(1.0, 1.0), x=(W/2, W/2), y=(1130, 1130), roll=0.0, kicks=()):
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
def talk(f, a, b): return 0.5 * abs(math.sin(f * 0.6)) if a <= f < b else 0.0
def sub(c, f):
    s, t = T.sub(f)
    if s: c.subtitle(s, t)

# --- Shots ---
def s_hook(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.15), y=(1100, 1130)); sky(c, "dusk"); sun(c, W/2, 600, 140, f, True, 0.2)
    hills(c, 1440, 120, (140, 70, 90), 4, 0.5); ground(c, GY, (130, 70, 70))
    chariot(c, W/2, GY, 1.1, f, False, 0.5)
    draw_char(c, W/2, GY, 1.6, "krishna", act(f, "meditate", 1, expr="closed"))
    title(c, "EYES CLOSED", f, 0, 560, 130)
    sparks(c, W/2, 1150, f, 2, 16, 3, (255, 230, 150), 200)

def s_oath(c, f, lf, n):
    cam(c, lf, n, (1.05, 1.15), x=(W/2, 600)); sky(c, "day"); sun(c, 820, 560, 110, f, True, 0.25)
    hills(c, 1420, 120, (190, 90, 120), 5, 0.4); ground(c, GY, (170, 110, 80))
    draw_char(c, W/2, GY, 1.5, "krishna", act(f, "stand", 1, expr="stern", mouth=talk(f, T.start("He swore an absolute oath"), T.end("to carry no weapon into"))))
    title(c, "NO WEAPON", f, T.start("He swore an absolute oath"), 560, 110)

def s_battle(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.25), kicks=[(0, 10)]); sky(c, "fire"); ground(c, GY, (80, 40, 50))
    for x in (200, 540, 880): fire(c, x, GY, 0.8, f)
    crowd(c, GY, f, 15, -200, W+200, 0.9, 4, ((150, 40, 60), (60, 60, 120), (170, 110, 40)))
    draw_char(c, W/2, GY, 1.4, "krishna", act(f, "meditate", 1, expr="closed"))
    title(c, "DEADLIEST WAR", f, T.start("the deadliest battle"), 520, 110, (255, 120, 80))

def s_arjuna(c, f, lf, n):
    cam(c, lf, n, (1.1, 1.2)); sky(c, "storm"); ground(c, GY, (70, 50, 60))
    draw_char(c, 600, GY, 1.4, "arjuna", act(f, "shout", 1, hold="bow", expr="shock"))
    title(c, "TERROR", f, T.start("Arjuna stares"), 560, 120, (255, 180, 120))

def s_chariot(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.1), y=(1130, 1110)); sky(c, "dusk"); ground(c, GY, (120, 70, 60))
    chariot(c, W/2, GY, 1.2, f, False, 0.5)
    draw_char(c, W/2, GY, 1.5, "krishna", act(f, "meditate", 1, expr="closed"))
    title(c, "MOTIONLESS", f, T.start("motionless golden chariot"), 560, 110)

def s_cosmos(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.2), kicks=[(0, 12)]); sky(c, "storm"); rain(c, f, 80)
    hills(c, 1400, 120, (40, 34, 70), 8, 0.45); ground(c, GY, (60, 44, 60))
    lightning(c, 300, 40, 1000, f, 0, 3)
    draw_char(c, W/2, GY, 1.4, "krishna", act(f, "meditate", 1, expr="closed"))
    title(c, "COSMOS", f, T.start("to shatter the fragile balance"), 560, 120, (255, 110, 110))

def s_promise(c, f, lf, n):
    cam(c, lf, n, (1.05, 1.15)); sky(c, "night"); stars(c, f, 70); moon(c, 860, 420, 70)
    ground(c, GY, (90, 60, 80))
    draw_char(c, W/2, GY, 1.5, "krishna", act(f, "meditate", 1, expr="closed"))
    mandala(c, W/2, 1150, 400, f, GOLD, 16, 0.9, 0.3)
    title(c, "DIVINE PROMISE", f, T.start("Only an unbreakable divine promise"), 560, 110)

def s_wrath(c, f, lf, n):
    cam(c, lf, n, (1.1, 1.3), kicks=[(0, 15)]); sky(c, "fire"); ground(c, GY, (80, 40, 50))
    rays_burst(c, W/2, 1150, f, 100, None, 20, (255, 200, 100, 60), 0.9, 0.4)
    draw_char(c, W/2, GY, 1.6, "krishna", act(f, "shout", 1, expr="stern"))
    title(c, "COSMIC WRATH", f, T.start("his terrible cosmic wrath"), 520, 120, (255, 90, 90))

def s_stillness(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.05)); sky(c, "dusk"); ground(c, GY, (110, 60, 70))
    chariot(c, W/2, GY, 1.1, f, False, 0.5)
    draw_char(c, W/2, GY, 1.5, "krishna", act(f, "meditate", 1, expr="closed"))
    title(c, "STILLNESS", f, T.start("while absolute stillness decides"), 560, 110)

def s_outro(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.0)); sky(c, "heaven"); stars(c, f, 50); ground(c, GY, (110, 60, 70))
    draw_char(c, W/2, GY, 1.5, "krishna", act(f, "bless", 1, expr="smile"))
    c.text("SUBSCRIBE", W/2, 480, 150, GOLD, INK, 10, scale=pop(f, T.start("Subscribe for a new story every day."), 12))
    follow_button(c, W/2, 1750, prog(f, T.start("Subscribe for a new story every day.") + 20, T.total - 10))

FN = dict(hook=s_hook, oath=s_oath, battle=s_battle, arjuna=s_arjuna, chariot=s_chariot, cosmos=s_cosmos, promise=s_promise, wrath=s_wrath, stillness=s_stillness, outro=s_outro)

def render_frame(f):
    c = Canvas(); name, a, b = shot_at(f); lf = f - a; n = b - a
    FN[name](c, f, lf, n)
    c.vignette(0.38)
    if name in FLASH_SHOTS: c.flash(0.85 * max(0.0, 1 - lf / 6.0))
    sub(c, f)
    return c.finish()

CUES = [
    (0, "swell", 0.8),
    (T.start("He swore an absolute oath"), "chime", 0.7),
    (T.start("the deadliest battle of the age"), "dhol", 0.9),
    (T.start("Arjuna stares in mounting terror"), "whoosh", 0.7),
    (T.start("motionless golden chariot"), "bell", 0.8),
    (T.start("to shatter the fragile balance"), "rumble", 0.9),
    (T.start("Only an unbreakable divine promise"), "sparkle", 0.8),
    (T.start("his terrible cosmic wrath"), "riser", 0.9),
    (T.start("while absolute stillness decides"), "chime", 0.8),
    (T.start("Subscribe for a new story every day."), "pop", 0.8),
]
MUSIC = dict(style="bells", sa=146.83)
