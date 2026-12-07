"""story.py - "Why Shiva Cut Off Brahma's Fifth Head" in folk2d."""
import math
from folk2d import *
from folk2d.timeline import Timeline

T = Timeline()
GY = 1560

SHOT_DEFS = [
    ("intro", "What drives a supreme creator"),
    ("argument", "In the beginning,"),
    ("pillar", "Suddenly, a blazing pillar"),
    ("ascent", "Brahma flies upward"),
    ("deception", "Desperate for victory,"),
    ("emergence", "Shiva emerges"),
    ("wrath", "Enraged by the creator's"),
    ("sever", "With a single swift stroke,"),
    ("aftermath", "The liar is punished,"),
]

_starts = [0] + [T.start(s) for _, s in SHOT_DEFS[1:]]
SHOTS = [(n, _starts[i], _starts[i + 1] if i + 1 < len(_starts) else T.total) for i, (n, _) in enumerate(SHOT_DEFS)]
FLASH_SHOTS = {"pillar", "emergence", "sever"}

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

def s_intro(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.15), y=(1060, 1130)); sky(c, "night"); stars(c, f, 80); moon(c, 220, 480, 80)
    rays_burst(c, W / 2, 1150, f, 100, None, 20, (255, 214, 120, 40), 0.9, 0.3)
    mountain(c, 300, 1500, 900, 520, (54, 44, 120), True, 0.35); ground(c, GY, (90, 52, 80))
    mandala(c, W / 2, 1150, 420, f, GOLD, 18, 0.9, 0.3)
    draw_char(c, 360, GY, 1.4, "brahma", act(f, "stand", 1, expr="stern"))
    draw_char(c, 720, GY, 1.4, "shiva", act(f, "meditate", 2, hold="trident", expr="neutral"), flip=True)
    title(c, "COSMIC PRIDE", f, T.start("What drives a supreme creator"), 560, 110)

def s_argument(c, f, lf, n):
    cam(c, lf, n, (1.05, 1.15), x=(W / 2, 540)); sky(c, "day"); sun(c, 820, 560, 110, f, True, 0.25)
    hills(c, 1420, 120, (190, 90, 120), 5, 0.4); ground(c, GY, (170, 110, 80))
    draw_char(c, 340, GY, 1.4, "brahma", act(f, "shout", 1, expr="stern", mouth=talk(f, T.start("Brahma and Vishnu"), T.end("ultimate supremacy."))))
    draw_char(c, 740, GY, 1.4, "vishnu", act(f, "raise", 2, hold="chakra", expr="stern", mouth=talk(f, T.start("Brahma and Vishnu"), T.end("ultimate supremacy."))), flip=True)

def s_pillar(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.3), y=(1130, 950), kicks=[(0, 15)]); sky(c, "fire"); ground(c, GY, (80, 40, 50))
    pillar(c, 540, GY, 800, 1.5, 1.0)
    rays_burst(c, 540, 950, f, 120, None, 24, (255, 220, 100, 70), 0.9, 0.5)
    ring_wave(c, 540, 950, f, 0, 700, (255, 200, 100))
    draw_char(c, 540, GY, 1.3, "shiva", act(f, "stand", 1, expr="neutral"), par=0.5)
    title(c, "INFINITE LIGHT", f, T.start("Suddenly, a blazing pillar"), 560, 120, GOLD, hold=40)

def s_ascent(c, f, lf, n):
    cam(c, lf, n, (1.1, 1.25), y=(1100, 800)); sky(c, "heaven"); stars(c, f, 60, ymax=900)
    pillar(c, 540, GY + 400, 1200, 1.2, 0.8)
    q = prog(f, T.start("Brahma flies upward as a swan for ages,"), T.end("failing to reach the top."))
    by = lerp(GY, 400, q)
    draw_animal(c, "swan", 540, by, 1.2, f)
    title(c, "THE ASCENT", f, T.start("Brahma flies upward"), 560, 100, (255, 230, 170), hold=40)

def s_deception(c, f, lf, n):
    cam(c, lf, n, (1.1, 1.2), x=(540, 600)); sky(c, "dusk"); sun(c, 800, 500, 100, f, True, 0.2)
    hills(c, 1420, 110, (120, 80, 110), 4, 0.5); ground(c, GY, (140, 90, 80))
    draw_char(c, 380, GY, 1.4, "brahma", act(f, "plead", 1, expr="cry"))
    draw_animal(c, "bird", 680, GY - 300, 1.0, f)
    title(c, "DECEPTION", f, T.start("Desperate for victory,"), 560, 110, (255, 180, 120), hold=40)

def s_emergence(c, f, lf, n):
    cam(c, lf, n, (1.2, 1.0), y=(1000, 1130), kicks=[(0, 18)]); sky(c, "fire"); ground(c, GY, (90, 40, 40))
    pillar(c, 540, GY, 700, 1.5, 0.5)
    draw_char(c, 540, GY, 1.6, "shiva", act(f, "stand", 1, hold="trident", expr="stern"))
    ring_wave(c, 540, 1150, f, 0, 800, (255, 100, 100))
    title(c, "SHIVA", f, T.start("Shiva emerges"), 560, 130, GOLD, hold=40)

def s_wrath(c, f, lf, n):
    cam(c, lf, n, (1.1, 1.3), y=(1130, 1100), roll=1.0 * math.sin(lf * 0.05)); sky(c, "storm"); ground(c, GY, (60, 40, 50))
    draw_char(c, 360, GY, 1.4, "brahma", act(f, "bow", 1, expr="cry"))
    draw_char(c, 720, GY, 1.6, "shiva", act(f, "shout", 2, hold="trident", expr="stern"), flip=True)
    title(c, "WRATH", f, T.start("Enraged by the creator's"), 560, 120, (255, 100, 100), hold=40)

def s_sever(c, f, lf, n):
    cam(c, lf, n, (1.3, 1.5), x=(540, 540), y=(1100, 1050), kicks=[(T.start("With a single swift stroke,") - T.start("With a single swift stroke,"), 25)])
    sky(c, "fire"); ground(c, GY, (80, 30, 30))
    draw_char(c, 400, GY, 1.4, "brahma", act(f, "cry", 1, expr="cry"))
    draw_char(c, 700, GY, 1.6, "shiva", act(f, "strike", 2, hold="trident", expr="stern"), flip=True)
    sparks(c, 400, 1100, f, T.start("With a single swift stroke,"), 30, 5, (255, 230, 150), 300)
    ring_wave(c, 400, 1100, f, T.start("With a single swift stroke,"), 600, (255, 200, 100))
    title(c, "THE STROKE", f, T.start("With a single swift stroke,"), 520, 140, CRIMSON, hold=30)

def s_aftermath(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.1), y=(1130, 1130)); sky(c, "dusk"); ground(c, GY, (100, 70, 70))
    draw_char(c, 380, GY, 1.4, "brahma", act(f, "bow", 1, expr="cry"))
    draw_char(c, 720, GY, 1.4, "shiva", act(f, "bless", 2, hold="trident", expr="neutral"), flip=True)
    title(c, "PRIDE BROKEN", f, T.start("Brahma's pride is broken forever."), 560, 110, GOLD, hold=None)

FN = dict(intro=s_intro, argument=s_argument, pillar=s_pillar, ascent=s_ascent, deception=s_deception, emergence=s_emergence, wrath=s_wrath, sever=s_sever, aftermath=s_aftermath)

def render_frame(f):
    c = Canvas(); name, a, b = shot_at(f); lf = f - a; n = b - a
    FN[name](c, f, lf, n)
    c.vignette(0.38)
    if name in FLASH_SHOTS: c.flash(0.85 * max(0.0, 1 - lf / 6.0))
    sub(c, f)
    return c.finish()

def _cues():
    C = [(0, "swell", 0.8), (T.start("What drives a supreme creator"), "chime", 0.7),
         (T.start("In the beginning,"), "bell", 0.8), (T.start("Suddenly, a blazing pillar"), "riser", 0.9),
         (T.start("Suddenly, a blazing pillar") + 5, "whoosh", 0.9), (T.start("Brahma flies upward"), "whoosh", 0.7),
         (T.start("Desperate for victory,"), "heart", 0.8), (T.start("Shiva emerges"), "rumble", 1.0),
         (T.start("Enraged by the creator's"), "dhol", 0.9), (T.start("With a single swift stroke,"), "slice", 1.0),
         (T.start("With a single swift stroke,") + 4, "thunk", 1.0), (T.start("The liar is punished,"), "chime", 0.8),
         (T.start("Brahma's pride is broken forever."), "swell", 0.9)]
    return sorted(C)
CUES = _cues()
MUSIC = dict(style="bells", sa=146.83)
