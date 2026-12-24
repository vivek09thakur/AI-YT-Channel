"""story.py - "Why Babruvahana Killed His Own Father Arjuna" in folk2d."""
import math
from folk2d import *
from folk2d.timeline import Timeline

T = Timeline()
GY = 1560

SHOT_DEFS = [
    ("hook", "Why did a brave young king kill"),
    ("truth", "He fought Arjuna without knowing"),
    ("horse", "Arjuna leads a sacred horse"),
    ("realm", "The white beast wanders into"),
    ("stops", "Young King Babruvahana stops"),
    ("defend", "He wants to defend his borders"),
    ("guessed", "He never guessed the archer"),
    ("war", "A fierce war begins on"),
    ("aims", "Babruvahana aims a sharp"),
    ("strikes", "The heavy weapon strikes"),
    ("falls", "The mighty Pandava hero falls"),
    ("rushes", "Queen Ulupi rushes forward"),
    ("gemstone", "She carries a glowing divine"),
    ("healing", "She places the healing jewel"),
    ("wakes", "Arjuna wakes up and opens"),
    ("hugs", "He proudly hugs the son"),
    ("sub", "Subscribe for a new story"),
]

_starts = [0] + [T.start(s) for _, s in SHOT_DEFS[1:]]
SHOTS = [(n, _starts[i], _starts[i + 1] if i + 1 < len(_starts) else T.total) for i, (n, _) in enumerate(SHOT_DEFS)]
FLASH_SHOTS = {"war", "strikes", "gemstone"}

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
    cam(c, lf, n, (1.6, 1.6), x=(540, 540), y=(1100, 1100))
    sky(c, "fire"); hills(c, 1440, 120, (120, 50, 50), 4, 0.5); ground(c, GY, (90, 50, 50))
    draw_char(c, 540, GY, 1.7, "arjuna", act(f, "cry", 1, hold="bow", expr="shock"))
    sparks(c, 540, 1100, f, 0, 14, 3, (255, 200, 120), 200)

def s_truth(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.15))
    sky(c, "dusk"); hills(c, 1420, 110, (90, 50, 80), 5, 0.5); ground(c, GY, (110, 60, 60))
    draw_char(c, 400, GY, 1.4, "arjuna", act(f, "stand", 1, hold="bow", expr="stern"))
    draw_char(c, 680, GY, 1.4, "king", act(f, "fight", 2, hold="sword", expr="stern"), flip=True)

def s_horse(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.2), x=(500, 600))
    sky(c, "day"); sun(c, 850, 500, 100, f, True, 0.25)
    hills(c, 1430, 100, (80, 150, 110), 3, 0.5); ground(c, GY, (150, 110, 70))
    draw_char(c, 350, GY, 1.4, "arjuna", act(f, "walk", 1, hold="bow", expr="smile"))
    draw_animal(c, "horse", 720, GY, 1.0, f)

def s_realm(c, f, lf, n):
    cam(c, lf, n, (1.1, 1.2))
    sky(c, "dawn"); sun(c, 200, 450, 90, f, True, 0.25)
    hills(c, 1420, 120, (170, 90, 120), 6, 0.4); palace(c, 850, 1300, 0.7, 0.5); ground(c, GY, (160, 110, 80))
    draw_animal(c, "horse", 400, GY, 1.0, f)

def s_stops(c, f, lf, n):
    cam(c, lf, n, (1.2, 1.3), x=(540, 540))
    sky(c, "day"); hills(c, 1420, 110, (80, 150, 110), 3, 0.5); ground(c, GY, (150, 110, 70))
    draw_char(c, 540, GY, 1.6, "king", act(f, "point", 1, hold="sword", expr="stern"))

def s_defend(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.1))
    sky(c, "day"); hills(c, 1420, 110, (80, 150, 110), 3, 0.5); ground(c, GY, (150, 110, 70))
    draw_char(c, 450, GY, 1.4, "king", act(f, "shout", 1, hold="sword", expr="stern"))
    draw_animal(c, "horse", 750, GY, 1.0, f, flip=True)

def s_guessed(c, f, lf, n):
    cam(c, lf, n, (1.5, 1.5), x=(540, 540), y=(1050, 1050))
    sky(c, "dusk"); hills(c, 1420, 110, (90, 50, 80), 5, 0.5); ground(c, GY, (110, 60, 60))
    draw_char(c, 540, GY, 1.6, "king", act(f, "think", 1, hold="sword", expr="sad"))

def s_war(c, f, lf, n):
    cam(c, lf, n, (1.1, 1.3), kicks=[(0, 12)])
    sky(c, "storm"); ground(c, GY, (70, 50, 50))
    draw_char(c, 320, GY, 1.4, "arjuna", act(f, "fight", 1, hold="bow", expr="stern"))
    draw_char(c, 760, GY, 1.4, "king", act(f, "fight", 2, hold="sword", expr="stern"), flip=True)
    sparks(c, 540, 1200, f, 0, 18, 4, (255, 220, 120), 240)

def s_aims(c, f, lf, n):
    cam(c, lf, n, (1.2, 1.4))
    sky(c, "dusk"); ground(c, GY, (110, 60, 60))
    draw_char(c, 540, GY, 1.6, "king", act(f, "aim", 1, hold="bow", expr="stern"))

def s_strikes(c, f, lf, n):
    cam(c, lf, n, (1.3, 1.5), kicks=[(0, 15)])
    sky(c, "fire"); ground(c, GY, (90, 40, 40))
    draw_char(c, 680, GY, 1.5, "arjuna", act(f, "cry", 1, hold="bow", expr="shock"), flip=True)
    arrow(c, 300, 1180, 0, 300, 1.2, 1.0, (255, 200, 120))
    sparks(c, 680, 1180, f, 0, 20, 5, (255, 230, 150), 300)

def s_falls(c, f, lf, n):
    cam(c, lf, n, (1.4, 1.4), y=(1150, 1200))
    sky(c, "night"); stars(c, f, 40); ground(c, GY, (60, 40, 50))
    draw_char(c, 540, GY + 100, 1.5, "arjuna", act(f, "kneel", 1, expr="sad"))

def s_rushes(c, f, lf, n):
    cam(c, lf, n, (1.2, 1.3))
    sky(c, "night"); stars(c, f, 40); ground(c, GY, (60, 40, 50))
    draw_char(c, 450, GY + 100, 1.4, "arjuna", act(f, "kneel", 1, expr="sad"))
    draw_char(c, 750, GY, 1.4, "sati", act(f, "walk", 2, expr="shock"), flip=True)

def s_gemstone(c, f, lf, n):
    cam(c, lf, n, (1.4, 1.4), x=(600, 600))
    sky(c, "night"); ground(c, GY, (60, 40, 50))
    draw_char(c, 420, GY + 100, 1.3, "arjuna", act(f, "kneel", 1, expr="sad"))
    draw_char(c, 680, GY, 1.4, "sati", act(f, "give", 2, hold="lamp", expr="neutral"), flip=True)
    c.glow(620, 1200, 180, (100, 255, 150), 0.7, 1.0)
    sparks(c, 620, 1200, f, 0, 16, 6, (120, 255, 160), 200)

def s_healing(c, f, lf, n):
    cam(c, lf, n, (1.5, 1.5), x=(540, 540), y=(1150, 1150))
    sky(c, "night"); ground(c, GY, (60, 40, 50))
    draw_char(c, 540, GY + 100, 1.4, "arjuna", act(f, "kneel", 1, expr="closed"))
    c.glow(540, 1180, 220, (120, 255, 160), 0.8, 1.0)

def s_wakes(c, f, lf, n):
    cam(c, lf, n, (1.3, 1.3))
    sky(c, "dawn"); sun(c, 800, 500, 100, f, True, 0.25)
    hills(c, 1420, 110, (170, 90, 120), 6, 0.4); ground(c, GY, (150, 110, 70))
    draw_char(c, 540, GY, 1.5, "arjuna", act(f, "stand", 1, hold="bow", expr="smile"))

def s_hugs(c, f, lf, n):
    cam(c, lf, n, (1.4, 1.4), x=(540, 540))
    sky(c, "day"); hills(c, 1420, 110, (80, 150, 110), 3, 0.5); ground(c, GY, (150, 110, 70))
    draw_char(c, 460, GY, 1.4, "arjuna", act(f, "bless", 1, expr="smile"))
    draw_char(c, 620, GY, 1.4, "king", act(f, "namaste", 2, expr="smile"), flip=True)

def s_sub(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.1))
    sky(c, "dusk"); hills(c, 1420, 110, (90, 50, 80), 5, 0.5); ground(c, GY, (110, 60, 60))
    draw_char(c, 540, GY, 1.5, "arjuna", act(f, "bless", 1, hold="bow", expr="smile"))
    if f >= _starts[16] + 20: follow_button(c, W / 2, 1750, prog(f, _starts[16] + 20, T.total - 10))

FN = dict(hook=s_hook, truth=s_truth, horse=s_horse, realm=s_realm, stops=s_stops,
          defend=s_defend, guessed=s_guessed, war=s_war, aims=s_aims, strikes=s_strikes,
          falls=s_falls, rushes=s_rushes, gemstone=s_gemstone, healing=s_healing,
          wakes=s_wakes, hugs=s_hugs, sub=s_sub)

def render_frame(f):
    c = Canvas(); name, a, b = shot_at(f); lf = f - a; n = b - a
    FN[name](c, f, lf, n)
    c.vignette(0.38)
    if name in FLASH_SHOTS: c.flash(0.85 * max(0.0, 1 - lf / 6.0))
    sub(c, f)
    return c.finish()

def _cues():
    C = [(0, "swell", 0.8), (T.start("He fought Arjuna"), "whoosh", 0.7),
         (T.start("Arjuna leads a sacred horse"), "chime", 0.8), (T.start("The white beast wanders into"), "pop", 0.7),
         (T.start("Young King Babruvahana stops"), "dhol", 0.8), (T.start("He wants to defend"), "whoosh", 0.7),
         (T.start("He never guessed"), "heart", 0.8), (T.start("A fierce war begins"), "rumble", 0.9),
         (T.start("Babruvahana aims a sharp"), "riser", 0.7), (T.start("The heavy weapon strikes"), "thunk", 1.0),
         (T.start("The mighty Pandava hero falls"), "heart", 0.9), (T.start("Queen Ulupi rushes forward"), "whoosh", 0.7),
         (T.start("She carries a glowing divine"), "sparkle", 0.9), (T.start("She places the healing jewel"), "chime", 1.0),
         (T.start("Arjuna wakes up"), "bell", 0.8), (T.start("He proudly hugs"), "swell", 0.9),
         (T.start("Subscribe for a new story"), "pop", 0.8)]
    return sorted(C)

CUES = _cues()
MUSIC = dict(style="bells", sa=146.83)
