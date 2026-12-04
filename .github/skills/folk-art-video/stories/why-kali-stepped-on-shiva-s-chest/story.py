import math
from folk2d import *
from folk2d.timeline import Timeline

T = Timeline()
GY = 1560

SHOT_DEFS = [
    ("rampage", "A goddess of raw fury"),
    ("rage", "But the taste of blood"),
    ("eyes", "Her eyes burn crimson"),
    ("shaking", "With every stamping footstep"),
    ("shiva", "Only one being dares"),
    ("impact", "Blind with frenzy"),
    ("shock", "Kali freezes"),
    ("stillness", "Even the wildest fury"),
]

_starts = [0] + [T.start(s) for _, s in SHOT_DEFS[1:]]
SHOTS = [(n, _starts[i], _starts[i + 1] if i + 1 < len(_starts) else T.total) for i, (n, _) in enumerate(SHOT_DEFS)]
FLASH_SHOTS = {"rampage", "shaking", "shiva", "impact", "shock"}

def shot_at(f):
    for n, a, b in SHOTS:
        if a <= f < b: return n, a, b
    return SHOTS[-1]

def cam(c, lf, n, z=(1.0, 1.0), x=(W / 2, W / 2), y=(1130, 1130), roll=0.0):
    p = smooth(lf / max(1, n)); creep = lf * 0.0002
    c.set_cam(lerp(x[0], x[1], p), lerp(y[0], y[1], p), lerp(z[0], z[1], p) + creep, roll)

def pop(f, f0, dur=9): return back(prog(f, f0, f0 + dur))

def title(c, s, f, f0, y=650, size=110, col=CRIMSON):
    if f < f0: return
    c.text(s, W / 2, y, size, col, INK, 8, scale=max(0.01, pop(f, f0)))

def sub(c, f):
    s, t = T.sub(f)
    if s: c.subtitle(s, t)

def s_rampage(c, f, lf, n):
    cam(c, lf, n, (1.2, 1.1), y=(1150, 1150)); sky(c, "storm"); ground(c, GY, CRIMSON)
    draw_char(c, 540 + math.sin(f * 0.1) * 100, GY, 1.4, "kali", act(f, "walk", 1, hold="sword", expr="shout"))
    sparks(c, 540, 1200, f, 0, 12, 1, (255, 100, 100), 200)

def s_rage(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.0), y=(1150, 1150)); sky(c, "storm"); ground(c, GY, CRIMSON)
    draw_char(c, 540, GY, 1.6, "kali", act(f, "shout", 2, hold="sword", expr="shout"))
    if f >= T.start("But the taste of blood"): title(c, "UNSTOPPABLE", f, T.start("But the taste of blood"), 650, 120)

def s_eyes(c, f, lf, n):
    cam(c, lf, n, (1.5, 1.5), y=(1000, 1000)); sky(c, "storm")
    c.glow(540, 900, 250, CRIMSON, 0.6, 1.0)
    draw_char(c, 540, GY, 2.0, "kali", act(f, "idle", 3, expr="shock"))
    if f >= T.start("Her eyes burn crimson"): title(c, "RAGE", f, T.start("Her eyes burn crimson"), 600, 140)

def s_shaking(c, f, lf, n):
    cam(c, lf, n, (1.1, 1.2), y=(1100, 1100), roll=math.sin(f * 0.4) * 2); sky(c, "storm"); ground(c, GY, CRIMSON)
    draw_char(c, 540, GY, 1.5, "kali", act(f, "strike", 4, hold="sword", expr="shout"))
    ring_wave(c, 540, GY, f, T.start("With every stamping footstep"), 500, (255, 50, 50))

def s_shiva(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.1), y=(1150, 1150)); sky(c, "heaven"); ground(c, GY, (180, 180, 200))
    draw_char(c, 540, GY, 1.3, "shiva", act(f, "meditate", 1, hold="trident", expr="neutral"))
    title(c, "STILLNESS", f, T.start("Only one being dares"), 650, 130, GOLD)

def s_impact(c, f, lf, n):
    cam(c, lf, n, (1.2, 1.3), y=(1000, 1000)); sky(c, "storm"); ground(c, GY, CRIMSON)
    t_start = T.start("Blind with frenzy")
    draw_char(c, 540, GY, 1.5, "shiva", act(f, "sit", 5, expr="neutral"))
    draw_char(c, 540 + math.sin(f * 0.2) * 50, GY - 300, 1.4, "kali", act(f, "strike", 6, hold="sword", expr="shout"))
    if f >= T.start("she feels the silent chest"):
        sparks(c, 540, 1400, f, T.start("she feels the silent chest"), 20, 2, (255, 255, 255), 200)

def s_shock(c, f, lf, n):
    cam(c, lf, n, (1.3, 1.3), y=(1000, 1000)); sky(c, "dream")
    draw_char(c, 540, GY, 1.5, "shiva", act(f, "sit", 5, expr="neutral"))
    draw_char(c, 540, GY, 1.5, "kali", act(f, "think", 7, hold="sword", expr="shock", mouth=0.3))
    title(c, "REGRET", f, T.start("Kali freezes"), 600, 140, GOLD)

def s_stillness(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.05), y=(1150, 1150)); sky(c, "heaven"); ground(c, GY, (200, 200, 220))
    draw_char(c, 400, GY, 1.3, "shiva", act(f, "meditate", 8, hold="trident", expr="smile"))
    draw_char(c, 700, GY, 1.3, "kali", act(f, "kneel", 9, expr="smile"), flip=True)
    title(c, "ABSOLUTE PEACE", f, T.start("dissolves when met"), 700, 100, GOLD)

FN = dict(rampage=s_rampage, rage=s_rage, eyes=s_eyes, shaking=s_shaking, shiva=s_shiva, impact=s_impact, shock=s_shock, stillness=s_stillness)

def render_frame(f):
    c = Canvas(); name, a, b = shot_at(f); lf = f - a; n = b - a
    FN[name](c, f, lf, n)
    c.vignette(0.4)
    if name in FLASH_SHOTS: c.flash(0.6 * max(0.0, 1 - lf / 15.0))
    sub(c, f)
    return c.finish()

def _cues():
    return [
        (T.start("A goddess of raw fury"), "whoosh", 0.9),
        (T.start("Demons lie slaughtered"), "thunk", 0.8),
        (T.start("unstoppable rage inside Goddess Kali"), "riser", 0.9),
        (T.start("Her eyes burn crimson"), "drip", 0.7),
        (T.start("With every stamping footstep"), "dhol", 1.0),
        (T.start("The gods tremble"), "chime", 0.8),
        (T.start("Only one being dares to step in her way"), "swell", 0.9),
        (T.start("Lord Shiva walks onto the field"), "whoosh", 0.8),
        (T.start("Blind with frenzy"), "dhol", 1.0),
        (T.start("she feels the silent chest"), "chime", 1.0),
        (T.start("Kali freezes"), "pop", 0.9),
        (T.start("Her bright red tongue"), "heart", 0.8),
        (T.start("dissolves when met with absolute stillness"), "bell", 1.0)
    ]

CUES = _cues()
MUSIC = dict(style="bells", sa=146.83)
