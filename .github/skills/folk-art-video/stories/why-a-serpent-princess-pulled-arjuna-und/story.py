"""story.py - "Why a Serpent Princess Pulled Arjuna Under the River" in folk2d.
Structure: SHOT_DEFS -> shot functions -> FN -> render_frame -> CUES / MUSIC.
"""

import math
from folk2d import *
from folk2d.timeline import Timeline

T = Timeline()
GY = 1560
W, H = 1080, 1920

SHOT_DEFS = [
    ("intro", "Why did a serpent princess pull sleeping Arjuna"),
    ("river", "to the bottom of a river?"),
    ("exile", "Arjuna walks by the Ganga during his twelve-year exile."),
    ("steps", "He steps into the cold water"),
    ("current", "A powerful current wraps around his ankles."),
    ("downstream", "It does not pull him downstream."),
    ("drags", "It drags him straight down into the deep riverbed."),
    ("palace", "Arjuna opens his eyes in a glowing underwater palace."),
    ("ulupi", "A Naga princess named Ulupi stands before him."),
    ("riverbank", "She saw him bathing from"),
    ("love", "the riverbank and fell instantly in love."),
    ("guards", "Her serpent guards carried him down while he prayed."),
    ("jewels", "Arjuna looks at the strange jewels"),
    ("water", "and the silent water."),
    ("vow", "He is a warrior bound"),
]

_starts = [0] + [T.start(s) for _, s in SHOT_DEFS[1:]]
SHOTS = [(n, _starts[i], _starts[i + 1] if i + 1 < len(_starts) else T.total) for i, (n, _) in enumerate(SHOT_DEFS)]


def shot_at(f):
    for n, a, b in SHOTS:
        if a <= f < b:
            return n, a, b
    return SHOTS[-1]


def cam(c, lf, n, z=(1.0, 1.0), x=(W / 2, W / 2), y=(1130, 1130), roll=0.0, kicks=()):
    p = smooth(lf / max(1, n))
    kx = ky = 0.0
    for f0, amp in kicks:
        d = lf - f0
        if 0 <= d < 9:
            kx += amp * math.sin(d * 2.4) * (1 - d / 9)
            ky += amp * 0.6 * math.cos(d * 3.1) * (1 - d / 9)
    c.set_cam(lerp(x[0], x[1], p) + kx, lerp(y[0], y[1], p) + ky, lerp(z[0], z[1], p), roll)


def pop(f, f0, dur=9):
    return back(prog(f, f0, f0 + dur))


def sub(c, f):
    s, t = T.sub(f)
    if s:
        c.subtitle(s, t)


def s_intro(c, f, lf, n):
    cam(c, lf, n, (1.5, 1.5), y=(1100, 1100))
    sky(c, "dream")
    hills(c, 1440, 110, (74, 44, 130), 3, 0.5)
    ground(c, GY, (90, 52, 80))
    draw_char(c, 540, GY, 1.7, "arjuna", act(f, "stand", 1, expr="closed", hold=None))


def s_river(c, f, lf, n):
    cam(c, lf, n, (1.3, 1.3), y=(1120, 1120))
    sky(c, "day")
    hills(c, 1420, 120, (190, 90, 120), 5, 0.4)
    ground(c, GY, (170, 110, 80))
    draw_char(c, 540, GY, 1.5, "arjuna", act(f, "stand", 1, expr="sad", hold=None))


def s_exile(c, f, lf, n):
    cam(c, lf, n, (1.2, 1.2), y=(1130, 1130))
    sky(c, "dusk")
    sun(c, 820, 560, 110, f, True, 0.25)
    hills(c, 1440, 120, (96, 50, 120), 4, 0.5)
    ground(c, GY, (130, 70, 70))
    draw_char(c, 420, GY, 1.4, "arjuna", act(f, "walk", 1, hold="bow", expr="neutral"))
    draw_char(c, 720, GY, 1.2, "sita", act(f, "walk", 2, expr="smile"), flip=True)


def s_steps(c, f, lf, n):
    cam(c, lf, n, (1.1, 1.1), y=(1130, 1110))
    sky(c, "storm")
    rain(c, f, 90)
    hills(c, 1430, 120, (60, 50, 90), 7, 0.45)
    ground(c, GY, (100, 70, 70))
    draw_char(c, 540, GY, 1.5, "arjuna", act(f, "walk", 1, hold="bow", expr="sad"))


def s_current(c, f, lf, n):
    cam(c, lf, n, (1.1, 1.1), y=(1120, 1120))
    sky(c, "fire")
    hills(c, 1430, 130, (60, 30, 60), 9, 0.45)
    ground(c, GY, (80, 40, 50))
    draw_char(c, 540, GY, 1.5, "arjuna", act(f, "stand", 1, expr="shock"))


def s_downstream(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.0), y=(1130, 1130))
    sky(c, "day")
    ground(c, GY, (170, 110, 80))
    draw_char(c, 540, GY, 1.5, "arjuna", act(f, "stand", 1, expr="stern"))


def s_drags(c, f, lf, n):
    cam(c, lf, n, (1.2, 1.2), y=(1130, 1130))
    sky(c, "storm")
    ground(c, GY, (100, 70, 70))
    draw_char(c, 540, GY, 1.5, "arjuna", act(f, "kneel", 1, expr="shock"))


def s_palace(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.0), y=(1130, 1130))
    sky(c, "heaven")
    ground(c, GY, (90, 52, 80))
    draw_char(c, 540, GY, 1.5, "arjuna", act(f, "stand", 1, expr="closed"))


def s_ulupi(c, f, lf, n):
    cam(c, lf, n, (1.1, 1.1), y=(1130, 1130))
    sky(c, "dawn")
    ground(c, GY, (170, 110, 80))
    draw_char(c, 360, GY, 1.4, "arjuna", act(f, "stand", 1, expr="neutral"))
    draw_char(c, 720, GY, 1.4, "goddess", act(f, "bless", 2, expr="smile"), flip=True)


def s_riverbank(c, f, lf, n):
    cam(c, lf, n, (1.2, 1.2), y=(1130, 1130))
    sky(c, "day")
    ground(c, GY, (170, 110, 80))
    draw_char(c, 540, GY, 1.5, "arjuna", act(f, "stand", 1, expr="smile"))


def s_love(c, f, lf, n):
    cam(c, lf, n, (1.1, 1.1), y=(1130, 1130))
    sky(c, "heaven")
    ground(c, GY, (90, 52, 80))
    draw_char(c, 540, GY, 1.5, "goddess", act(f, "bless", 1, expr="smile"))


def s_guards(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.0), y=(1130, 1130))
    sky(c, "night")
    ground(c, GY, (90, 52, 80))
    draw_char(c, 540, GY, 1.5, "arjuna", act(f, "meditate", 1, expr="closed"))


def s_jewels(c, f, lf, n):
    cam(c, lf, n, (1.2, 1.2), y=(1130, 1130))
    sky(c, "heaven")
    ground(c, GY, (90, 52, 80))
    draw_char(c, 540, GY, 1.5, "arjuna", act(f, "stand", 1, expr="neutral"))


def s_water(c, f, lf, n):
    cam(c, lf, n, (1.1, 1.1), y=(1130, 1130))
    sky(c, "heaven")
    ground(c, GY, (90, 52, 80))
    draw_char(c, 540, GY, 1.5, "arjuna", act(f, "stand", 1, expr="closed"))


def s_vow(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.0), y=(1130, 1130))
    sky(c, "day")
    ground(c, GY, (170, 110, 80))
    draw_char(c, 540, GY, 1.5, "arjuna", act(f, "stand", 1, hold="bow", expr="stern"))


FN = {
    "intro": s_intro,
    "river": s_river,
    "exile": s_exile,
    "steps": s_steps,
    "current": s_current,
    "downstream": s_downstream,
    "drags": s_drags,
    "palace": s_palace,
    "ulupi": s_ulupi,
    "riverbank": s_riverbank,
    "love": s_love,
    "guards": s_guards,
    "jewels": s_jewels,
    "water": s_water,
    "vow": s_vow,
}


def render_frame(f):
    c = Canvas()
    name, a, b = shot_at(f)
    lf = f - a
    n = b - a
    FN[name](c, f, lf, n)
    c.vignette(0.38)
    sub(c, f)
    return c.finish()


CUES = [(0, "swell", 0.8)]
MUSIC = dict(style="bells", sa=146.83)
