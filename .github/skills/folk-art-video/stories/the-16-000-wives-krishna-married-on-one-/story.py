"""story.py - "The 16,000 Wives Krishna Married on One Night" in folk2d."""
import math
from folk2d import *
from folk2d.timeline import Timeline

T = Timeline()
GY = 1560

SHOT_DEFS = [
    ("hook", "How did Krishna marry"),
    ("narada_visit", "Sage Narada visits Dwarka"),
    ("test", "He wants to test"),
    ("hall1", "He walks into the first grand hall"),
    ("hall2", "Narada rushes to the next open room"),
    ("city", "In every single home"),
    ("multitask", "He talks to a different queen"),
    ("shock", "Narada runs through thousands"),
    ("form", "Krishna multiplies"),
    ("demon", "A defeated demon had imprisoned"),
    ("rescue", "They had no homes left"),
    ("honor", "So Krishna married them all"),
    ("title", "Subscribe for a new story"),
]
_starts = [0] + [T.start(s) for _, s in SHOT_DEFS[1:]]
SHOTS = [(n, _starts[i], _starts[i + 1] if i + 1 < len(_starts) else T.total) for i, (n, _) in enumerate(SHOT_DEFS)]
FLASH_SHOTS = {"hook", "city", "shock", "form", "honor"}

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
def talk(f, a, b): return 0.5 * abs(math.sin(f * 0.6)) if a <= f < b else 0.0

def sub(c, f):
    s, t = T.sub(f)
    if s: c.subtitle(s, t)

def s_hook(c, f, lf, n):
    cam(c, lf, n, (1.3, 1.4), y=(1050, 1050)); sky(c, "heaven"); sun(c, W / 2, 600, 120, f, True, 0.25)
    hills(c, 1440, 120, (80, 50, 120), 4, 0.5); ground(c, GY, (120, 70, 70))
    mandala(c, W / 2, 1100, 380, f, GOLD, 16, 0.9, 0.3)
    draw_char(c, W / 2, GY, 1.7, "krishna", act(f, "bless", 1, hold="flute", expr="smile"))
    sparks(c, W / 2, 1100, f, 0, 20, 3, (255, 220, 120), 240)

def s_narada_visit(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.15), x=(540, 600)); sky(c, "dusk"); stars(c, f, 40, ymax=600)
    hills(c, 1420, 120, (60, 40, 90), 5, 0.4); palace(c, 540, 1320, 0.8, 0.5); ground(c, GY, (100, 70, 70))
    draw_char(c, 400, GY, 1.4, "narada", act(f, "walk", 1, hold="staff", expr="smile"))

def s_test(c, f, lf, n):
    cam(c, lf, n, (1.1, 1.2)); sky(c, "day"); sun(c, 850, 450, 100, f, True, 0.25)
    hills(c, 1420, 110, (80, 160, 120), 6, 0.5); palace(c, 540, 1300, 0.85, 0.6); ground(c, GY, (150, 110, 70))
    draw_char(c, 540, GY, 1.5, "narada", act(f, "think", 1, hold="staff", expr="neutral"))

def s_hall1(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.1)); sky(c, "day"); palace(c, 540, 1300, 0.9, 0.6); ground(c, GY, (150, 110, 70))
    draw_char(c, 330, GY, 1.4, "narada", act(f, "walk", 1, hold="staff", expr="surprise"))
    draw_char(c, 740, GY, 1.4, "krishna", act(f, "cradle", 2, hold="newborn", expr="smile"))
    draw_char(c, 920, GY, 1.1, "child", act(f, "sit", 3, expr="smile"))

def s_hall2(c, f, lf, n):
    cam(c, lf, n, (1.1, 1.2)); sky(c, "dream"); stars(c, f, 30, ymax=500)
    palace(c, 540, 1300, 0.9, 0.6); ground(c, GY, (110, 70, 90))
    draw_char(c, 300, GY, 1.4, "narada", act(f, "walk", 1, hold="staff", expr="shock"))
    draw_char(c, 740, GY, 1.5, "krishna", act(f, "meditate", 2, expr="closed"))

def s_city(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.15)); sky(c, "heaven"); sun(c, 200, 400, 90, f, True, 0.25)
    palace(c, 300, 1300, 0.6, 0.5); palace(c, 780, 1300, 0.6, 0.5); ground(c, GY, (140, 100, 70))
    draw_char(c, 300, GY, 1.3, "krishna", act(f, "stand", 1, hold="flute", expr="smile"))
    draw_char(c, 780, GY, 1.3, "krishna", act(f, "give", 2, hold="lamp", expr="smile"))

def s_multitask(c, f, lf, n):
    cam(c, lf, n, (1.1, 1.2)); sky(c, "dusk"); palace(c, 540, 1300, 0.8, 0.5); ground(c, GY, (120, 80, 70))
    draw_char(c, 360, GY, 1.4, "krishna", act(f, "talk" if hasattr(c, 'talk') else "stand", 1, hold="flute", expr="smile"))
    draw_char(c, 720, GY, 1.3, "queen", act(f, "namaste", 2, expr="smile"), flip=True)

def s_shock(c, f, lf, n):
    cam(c, lf, n, (1.2, 1.3), kicks=[(0, 12)]); sky(c, "storm"); rain(c, f, 60)
    palace(c, 540, 1300, 0.9, 0.6); ground(c, GY, (70, 50, 70))
    draw_char(c, 540, GY, 1.6, "narada", act(f, "shout", 1, hold="staff", expr="shock"))

def s_form(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.2)); sky(c, "heaven"); sun(c, 540, 500, 140, f, True, 0.25)
    mandala(c, 540, 1150, 450, f, GOLD, 18, 0.9, 0.4); ground(c, GY, (130, 80, 80))
    draw_char(c, 540, GY, 1.6, "krishna", act(f, "bless", 1, hold="chakra", expr="smile"))
    sparks(c, 540, 1150, f, 0, 25, 5, (255, 230, 150), 300)

def s_demon(c, f, lf, n):
    cam(c, lf, n, (1.1, 1.2)); sky(c, "storm"); cave(c, 540, GY, 1.0, 0.9); ground(c, GY, (60, 44, 60))
    draw_char(c, 340, GY, 1.4, "demon", act(f, "strike", 1, hold="sword", expr="stern"))
    draw_char(c, 760, GY, 1.3, "queen", act(f, "sad", 2, expr="sad"), flip=True)

def s_rescue(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.1)); sky(c, "dusk"); palace(c, 540, 1300, 0.8, 0.5); ground(c, GY, (100, 70, 70))
    draw_char(c, 540, GY, 1.4, "queen", act(f, "kneel", 1, expr="sad"))

def s_honor(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.2)); sky(c, "heaven"); sun(c, W / 2, 550, 130, f, True, 0.25)
    palace(c, 540, 1300, 0.9, 0.6); ground(c, GY, (140, 90, 80))
    draw_char(c, 380, GY, 1.4, "krishna", act(f, "bless", 1, hold="flute", expr="smile"))
    draw_char(c, 700, GY, 1.3, "queen", act(f, "namaste", 2, expr="smile"), flip=True)
    sparks(c, 540, 1150, f, 0, 20, 4, (255, 220, 120), 250)

def s_title(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.05)); sky(c, "dawn"); sun(c, W / 2, 700, 180, f, True, 0.2)
    hills(c, 1440, 120, (110, 60, 100), 4, 0.5); ground(c, GY, (130, 80, 80))
    draw_char(c, W / 2, GY, 1.6, "krishna", act(f, "bless", 1, hold="flute", expr="smile"))
    c.text("KRISHNA", W / 2, 500, 170, GOLD, INK, 10, scale=pop(f, _starts[12]))
    follow_button(c, W / 2, 1750, prog(f, _starts[12] + 20, T.total - 10))

FN = dict(hook=s_hook, narada_visit=s_narada_visit, test=s_test, hall1=s_hall1, hall2=s_hall2,
          city=s_city, multitask=s_multitask, shock=s_shock, form=s_form, demon=s_demon,
          rescue=s_rescue, honor=s_honor, title=s_title)

def render_frame(f):
    c = Canvas(); name, a, b = shot_at(f); lf = f - a; n = b - a
    FN[name](c, f, lf, n)
    c.vignette(0.35)
    if name in FLASH_SHOTS: c.flash(0.8 * max(0.0, 1 - lf / 6.0))
    sub(c, f)
    return c.finish()

def _cues():
    C = [(0, "swell", 0.8), (T.start("How did Krishna marry"), "dhol", 0.9),
         (T.start("Sage Narada visits Dwarka"), "chime", 0.7), (T.start("He wants to test"), "whoosh", 0.7),
         (T.start("He walks into the first grand hall"), "bell", 0.8), (T.start("Narada rushes to the next open room"), "whoosh", 0.7),
         (T.start("In every single home across the crowded city"), "swell", 0.8), (T.start("He talks to a different queen"), "pop", 0.7),
         (T.start("Narada runs through thousands of doors in total shock"), "thunk", 0.9), (T.start("Krishna multiplies"), "riser", 0.8),
         (T.start("A defeated demon had imprisoned all these helpless women"), "rumble", 0.9), (T.start("So Krishna married them all"), "sparkle", 0.9),
         (T.start("Subscribe for a new story every day."), "chime", 1.0)]
    return sorted(C)
CUES = _cues()
MUSIC = dict(style="bells", sa=146.83)
