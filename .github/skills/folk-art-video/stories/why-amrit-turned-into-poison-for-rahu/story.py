import math
from folk2d import *
from folk2d.timeline import Timeline

T = Timeline()
GY = 1560

SHOT_DEFS = [
    ("intro", "Who sits among the immortal gods"),
    ("churning", "During the great churning"),
    ("war", "The gods and demons are ready"),
    ("mohini", "Vishnu transforms into Mohini"),
    ("serving", "She seats the gods"),
    ("infiltration", "But Rahu, a cunning demon"),
    ("sip", "The golden nectar touches"),
    ("betrayal", "Suddenly, the sun and moon"),
    ("beheading", "His head flies off"),
]

_starts = [0] + [T.start(s) for _, s in SHOT_DEFS[1:]]
SHOTS = [(n, _starts[i], _starts[i + 1] if i + 1 < len(_starts) else T.total) for i, (n, _) in enumerate(SHOT_DEFS)]

def shot_at(f):
    for n, a, b in SHOTS:
        if a <= f < b: return n, a, b
    return SHOTS[-1]

def cam(c, lf, n, z=(1.0, 1.0), x=(W / 2, W / 2), y=(1130, 1130)):
    p = smooth(lf / max(1, n))
    c.set_cam(lerp(x[0], x[1], p), lerp(y[0], y[1], p), lerp(z[0], z[1], p))

def pop(f, f0, dur=12): return back(prog(f, f0, f0 + dur))

def sub(c, f):
    s, t = T.sub(f)
    if s: c.subtitle(s, t)

def s_intro(c, f, lf, n):
    cam(c, lf, n, (1.2, 1.0), y=(1000, 1200))
    sky(c, "night"); stars(c, f, 80)
    draw_char(c, W/2, 1000, 1.2, "demon", act(f, "think", 1, expr="neutral"), par=1.0)
    c.text("RAHU", W/2, 700, 140, GOLD, INK, 8, scale=pop(f, 30))

def s_churning(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.1))
    sky(c, "dream"); ocean(c, GY, f, 0.5)
    mandala(c, W/2, GY-200, 300, f, CREAM, 12, 1.0, 0.5)
    draw_char(c, W/2, GY, 1.2, "vishnu", act(f, "stand", 1, expr="neutral"))
    c.text("OCEAN CHURNING", W/2, 600, 100, GOLD, INK, 6)

def s_war(c, f, lf, n):
    cam(c, lf, n, (1.1, 1.0))
    sky(c, "dusk"); hills(c, GY, 100, (140, 60, 60), 1)
    crowd(c, GY, f, 6, 100, 400, 1.0, 1, [(100, 100, 200), (200, 50, 50)])
    draw_char(c, 700, GY, 1.3, "demon", act(f, "fight", 2, hold="mace", expr="stern"))

def s_mohini(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.2))
    sky(c, "heaven"); sun(c, 800, 400, 100, f, True, 0.5)
    draw_char(c, W/2, GY, 1.5, "vishnu", act(f, "stand", 1, expr="smile"), par=1.0)
    c.text("MOHINI", W/2, 700, 120, SAFFRON, INK, 6, scale=pop(f, T.start("Vishnu transforms")))

def s_serving(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.0))
    sky(c, "day"); ground(c, GY, (200, 150, 100))
    draw_char(c, 300, GY, 1.3, "vishnu", act(f, "give", 1, hold="pot", expr="smile"))
    draw_char(c, 700, GY, 1.0, "devotee", act(f, "namaste", 2, expr="smile"))

def s_infiltration(c, f, lf, n):
    cam(c, lf, n, (1.2, 1.0))
    sky(c, "dusk"); stars(c, f, 20)
    draw_char(c, 500, GY, 1.3, "demon", act(f, "walk", 1, expr="stern"), flip=True)

def s_sip(c, f, lf, n):
    cam(c, lf, n, (1.5, 1.5))
    sky(c, "day")
    draw_char(c, W/2, GY, 1.5, "demon", act(f, "think", 1, holdL="bowl", expr="smile"))
    c.glow(540, 1000, 150, GOLD, 0.8, 1.0)

def s_betrayal(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.0), y=(1130, 1000))
    sky(c, "storm")
    draw_char(c, 300, GY, 1.1, "surya", act(f, "point", 1, expr="shock"))
    draw_char(c, 750, GY, 1.1, "chandra", act(f, "point", 2, expr="shock"))
    lightning(c, 540, 200, 1500, f, T.start("Suddenly"), 5)

def s_beheading(c, f, lf, n):
    cam(c, lf, n, (1.1, 1.1))
    sky(c, "night")
    draw_char(c, 500, GY, 1.4, "demon", act(f, "strike", 1, expr="shock"))
    c.arc(500, 900, 200, 200, 0, 360, CRIMSON, 20, 1.0)
    draw_char(c, 500, 500, 1.2, "demon", act(f, "idle", 2, expr="shock"))

FN = dict(intro=s_intro, churning=s_churning, war=s_war, mohini=s_mohini, serving=s_serving, infiltration=s_infiltration, sip=s_sip, betrayal=s_betrayal, beheading=s_beheading)

def render_frame(f):
    c = Canvas()
    name, a, b = shot_at(f)
    lf = f - a
    n = b - a
    FN[name](c, f, lf, n)
    sub(c, f)
    return c.finish()

CUES = [
    (T.start("During the great churning"), "rumble", 0.8),
    (T.start("Vishnu transforms"), "chime", 0.9),
    (T.start("But Rahu, a cunning demon"), "whoosh", 0.7),
    (T.start("The golden nectar touches"), "sparkle", 1.0),
    (T.start("Suddenly, the sun and moon"), "thunk", 0.9),
    (T.start("His head flies off"), "slice", 1.0),
    (T.start("glowing forever"), "magic", 0.8)
]
MUSIC = dict(style="bells")
