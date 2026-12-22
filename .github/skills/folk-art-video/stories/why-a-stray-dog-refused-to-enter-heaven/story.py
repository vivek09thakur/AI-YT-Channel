"""story.py - "Why A Stray Dog Refused to Enter Heaven" in folk2d."""
import math
from folk2d import *
from folk2d.timeline import Timeline

T = Timeline()
GY = 1560

SHOT_DEFS = [
    ("gates", "King Yudhishthira reached"),
    ("refused", "Yet he refused"),
    ("indra", "Lord Indra greeted"),
    ("stand", "Yudhishthira stood firm"),
    ("loyalty", "He said true loyalty"),
    ("warn", "Indra warned him"),
    ("turn", "But Yudhishthira turned"),
    ("promise", "He chose"),
    ("hell", "He declared he would"),
    ("vanish", "Suddenly, the humble dog"),
    ("dharma", "The radiant god"),
    ("compassion", "True compassion proved"),
    ("title", "Subscribe for a new"),
]

_starts = [0] + [T.start(s) for _, s in SHOT_DEFS[1:]]
SHOTS = [(n, _starts[i], _starts[i + 1] if i + 1 < len(_starts) else T.total) for i, (n, _) in enumerate(SHOT_DEFS)]
FLASH_SHOTS = {"indra", "vanish", "dharma"}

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

def s_gates(c, f, lf, n):
    cam(c, lf, n, (1.6, 1.7), y=(1130, 1100)); sky(c, "heaven"); sun(c, W / 2, 500, 140, f, True, 0.3)
    temple(c, W / 2, GY, 1.2, 0.8); ground(c, GY, (160, 130, 90))
    draw_char(c, W / 2, GY, 1.6, "yudhishthira", act(f, "stand", 1, hold="staff", expr="stern"))
    draw_animal(c, "dog", W / 2 + 180, GY, 1.0, f)

def s_refused(c, f, lf, n):
    cam(c, lf, n, (1.2, 1.3), x=(W / 2, 450)); sky(c, "heaven"); ground(c, GY, (160, 130, 90))
    draw_char(c, 360, GY, 1.5, "yudhishthira", act(f, "plead", 1, hold="staff", expr="sad"))
    draw_animal(c, "dog", 620, GY, 1.0, f)

def s_indra(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.15)); sky(c, "heaven"); palace(c, W / 2, 1280, 0.8, 0.7); ground(c, GY, (170, 140, 100))
    draw_char(c, 300, GY, 1.4, "indra", act(f, "bless", 1, expr="smile"))
    draw_char(c, 700, GY, 1.4, "yudhishthira", act(f, "stand", 2, hold="staff", expr="stern"), flip=True)
    draw_animal(c, "dog", 880, GY, 0.9, f)

def s_stand(c, f, lf, n):
    cam(c, lf, n, (1.3, 1.4), y=(1120, 1090)); sky(c, "heaven"); ground(c, GY, (170, 140, 100))
    draw_char(c, 400, GY, 1.5, "yudhishthira", act(f, "shout", 1, hold="staff", expr="stern"))
    draw_char(c, 780, GY, 1.3, "indra", act(f, "point", 2, expr="stern"), flip=True)
    draw_animal(c, "dog", 580, GY, 0.9, f)

def s_loyalty(c, f, lf, n):
    cam(c, lf, n, (1.1, 1.2)); sky(c, "heaven"); ground(c, GY, (170, 140, 100))
    draw_char(c, 450, GY, 1.4, "yudhishthira", act(f, "give", 1, expr="smile"))
    draw_animal(c, "dog", 650, GY, 1.0, f)

def s_warn(c, f, lf, n):
    cam(c, lf, n, (1.2, 1.15)); sky(c, "dawn"); ground(c, GY, (150, 120, 90))
    draw_char(c, 320, GY, 1.4, "indra", act(f, "point", 1, expr="stern"))
    draw_char(c, 740, GY, 1.4, "yudhishthira", act(f, "stand", 2, hold="staff", expr="neutral"), flip=True)

def s_turn(c, f, lf, n):
    cam(c, lf, n, (1.3, 1.4)); sky(c, "dawn"); ground(c, GY, (150, 120, 90))
    draw_char(c, 540, GY, 1.5, "yudhishthira", act(f, "walk", 1, hold="staff", expr="stern"), flip=True)
    draw_animal(c, "dog", 720, GY, 1.0, f)

def s_promise(c, f, lf, n):
    cam(c, lf, n, (1.1, 1.2)); sky(c, "dusk"); ground(c, GY, (140, 110, 80))
    draw_char(c, 480, GY, 1.4, "yudhishthira", act(f, "give", 1, hold="staff", expr="stern"))
    draw_animal(c, "dog", 680, GY, 1.0, f)

def s_hell(c, f, lf, n):
    cam(c, lf, n, (1.2, 1.3)); sky(c, "fire"); ground(c, GY, (80, 50, 50))
    draw_char(c, 540, GY, 1.5, "yudhishthira", act(f, "shout", 1, hold="staff", expr="stern"))

def s_vanish(c, f, lf, n):
    cam(c, lf, n, (1.4, 1.5)); sky(c, "heaven"); ground(c, GY, (160, 130, 90))
    draw_char(c, 450, GY, 1.4, "yudhishthira", act(f, "stand", 1, hold="staff", expr="shock"))
    draw_animal(c, "dog", 650, GY, 1.0, f)
    sparks(c, 650, 1400, f, _starts[9], 15, 3, (255, 230, 150), 200)

def s_dharma(c, f, lf, n):
    cam(c, lf, n, (1.2, 1.3)); sky(c, "heaven"); rays_burst(c, 650, 1150, f, 80, None, 16, (255, 240, 170, 60), 0.9, 0.5)
    ground(c, GY, (160, 130, 90))
    draw_char(c, 420, GY, 1.4, "yudhishthira", act(f, "namaste", 1, hold="staff", expr="smile"))
    draw_char(c, 680, GY, 1.5, "brahma", act(f, "bless", 2, expr="smile"), flip=True)

def s_compassion(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.15)); sky(c, "heaven"); sun(c, W / 2, 500, 120, f, True, 0.3)
    ground(c, GY, (160, 130, 90))
    draw_char(c, W / 2, GY, 1.5, "yudhishthira", act(f, "bless", 1, hold="staff", expr="smile"))

def s_title(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.0)); sky(c, "heaven"); sun(c, W / 2, 500, 160, f, True, 0.3)
    ground(c, GY, (160, 130, 90))
    draw_char(c, W / 2, GY, 1.5, "yudhishthira", act(f, "bless", 1, hold="staff", expr="smile"))
    title(c, "DHARMA", f, _starts[12], 640, 120, GOLD)
    if f >= T.end("Subscribe for a new story every day.") - 40:
        follow_button(c, W / 2, 1750, prog(f, T.end("Subscribe for a new story every day.") - 40, T.total - 10))

FN = dict(gates=s_gates, refused=s_refused, indra=s_indra, stand=s_stand, loyalty=s_loyalty, warn=s_warn, turn=s_turn, promise=s_promise, hell=s_hell, vanish=s_vanish, dharma=s_dharma, compassion=s_compassion, title=s_title)

def render_frame(f):
    c = Canvas(); name, a, b = shot_at(f); lf = f - a; n = b - a
    FN[name](c, f, lf, n)
    c.vignette(0.38)
    if name in FLASH_SHOTS: c.flash(0.85 * max(0.0, 1 - lf / 6.0))
    sub(c, f)
    return c.finish()

CUES = [
    (0, "swell", 0.8),
    (T.start("Yet he refused"), "chime", 0.7),
    (T.start("Lord Indra greeted"), "bell", 0.8),
    (T.start("Yudhishthira stood firm"), "thunk", 0.9),
    (T.start("Indra warned him"), "whoosh", 0.7),
    (T.start("But Yudhishthira turned"), "heart", 0.8),
    (T.start("He declared he would"), "rumble", 0.9),
    (T.start("Suddenly, the humble dog"), "sparkle", 1.0),
    (T.start("The radiant god"), "chime", 0.9),
    (T.start("True compassion proved"), "swell", 0.8),
    (T.start("Subscribe for a new"), "pop", 0.9),
]
MUSIC = dict(style="bells", sa=146.83)
