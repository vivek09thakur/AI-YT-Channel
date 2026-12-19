"""story.py - Why Vishnu Became a Dwarf to Trick an Emperor.
Folk-art animation of the Vamana avatar story using folk2d.
"""
import math
from folk2d import *
from folk2d.timeline import Timeline

T = Timeline()
GY = 1560

SHOT_DEFS = [
    ("conquest", "A demon king conquered the three worlds"),
    ("lost", "yet lost everything to three tiny steps"),
    ("mahabali", "Emperor Mahabali rules with righteous pride"),
    ("vamana_arrives", "Then walks in Vamana"),
    ("boon_granted", "Mahabali laughs and grants it"),
    ("step_one", "With the first step"),
    ("step_two", "With the second, he claims the heavens"),
    ("third_step", "Where do I place my third step"),
    ("surrender", "King Mahabali bows low, offering his own crown"),
    ("moral", "Pride ruled the universe"),
]

_starts = [0] + [T.start(s) for _, s in SHOT_DEFS[1:]]
SHOTS = [(n, _starts[i], _starts[i + 1] if i + 1 < len(_starts) else T.total) for i, (n, _) in enumerate(SHOT_DEFS)]
FLASH_SHOTS = {"lost", "vamana_arrives", "step_one", "step_two", "surrender"}

def shot_at(f):
    for n, a, b in SHOTS:
        if a <= f < b:
            return n, a, b
    return SHOTS[-1]

def cam(c, lf, n, z=(1.0, 1.0), x=(W / 2, W / 2), y=(1130, 1130), roll=0.0, kicks=()):
    p = smooth(lf / max(1, n))
    creep = lf * 0.0003
    kx = ky = 0.0
    for f0, amp in kicks:
        d = lf - f0
        if 0 <= d < 9:
            kx += amp * math.sin(d * 2.4) * (1 - d / 9)
            ky += amp * 0.6 * math.cos(d * 3.1) * (1 - d / 9)
    c.set_cam(lerp(x[0], x[1], p) + kx, lerp(y[0], y[1], p) + ky, lerp(z[0], z[1], p) + creep, roll)

def pop(f, f0, dur=9):
    return back(prog(f, f0, f0 + dur))

def title(c, s, f, f0, y=660, size=110, col=GOLD, hold=None):
    if f < f0:
        return
    a = 1.0 if hold is None else clamp(1.0 - (f - f0 - hold) / 12.0)
    if a > 0:
        c.text(s, W / 2, y, size, col, INK, 8, scale=max(0.01, pop(f, f0)), alpha=a)

def talk(f, a, b):
    return 0.5 * abs(math.sin(f * 0.6)) if a <= f < b else 0.0

def sub(c, f):
    s, t = T.sub(f)
    if s:
        c.subtitle(s, t)

# ---------------- Shot functions ----------------

def s_conquest(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.15), x=(W / 2, 540), y=(1150, 1100))
    sky(c, "fire")
    hills(c, 1420, 100, (140, 40, 40), 2, 0.4)
    palace(c, 540, 1340, 0.85, 0.6, (180, 50, 40), (255, 180, 50))
    ground(c, GY, (100, 30, 30))
    fire(c, 180, GY, 0.8, f)
    fire(c, 900, GY, 0.8, f)
    draw_char(c, 540, GY, 1.5, "king", act(f, "raise", 1, hold="sword", expr="stern", mouth=talk(f, _starts[0], T.end(0))))
    draw_char(c, 220, GY, 1.0, "warrior", act(f, "namaste", 2, expr="neutral"), flip=False)
    draw_char(c, 860, GY, 1.0, "warrior", act(f, "namaste", 3, expr="neutral"), flip=True)
    title(c, "THREE WORLDS", f, _starts[0] + 12, 640, 105, (255, 210, 120), hold=45)

def s_lost(c, f, lf, n):
    t_start = _starts[1]
    cam(c, lf, n, (1.1, 1.25), y=(1120, 1100))
    sky(c, "dusk")
    stars(c, f, 60, ymax=700)
    hills(c, 1440, 90, (70, 40, 90), 4, 0.5)
    ground(c, GY, (80, 50, 70))
    rays_burst(c, 360, 1100, f, 60, None, 14, (255, 220, 150, 45), 0.9, 0.5)
    draw_char(c, 360, GY, 0.95, "vamana", act(f, "walk", 1, hold="lamp", expr="smile"))
    draw_char(c, 760, GY, 1.45, "king", act(f, "shout", 2, expr="sad"), flip=True)
    title(c, "THREE STEPS", f, t_start + 10, 650, 110, GOLD, hold=50)

def s_mahabali(c, f, lf, n):
    t_hev = T.start("Even the heavens bow to him")
    t_beg = T.start("No beggar leaves his court empty-handed")
    cam(c, lf, n, (1.0, 1.15), x=(500, 580), y=(1140, 1120))
    sky(c, "dawn")
    palace(c, 300, 1300, 0.9, 0.5, (190, 80, 50), (255, 210, 80))
    hills(c, 1440, 80, (180, 100, 80), 5, 0.4)
    ground(c, GY, (160, 100, 60))
    throne(c, 360, GY, 1.1)
    draw_char(c, 360, GY, 1.4, "king", act(f, "give" if f >= t_beg else "sit", 1, expr="smile", mouth=talk(f, _starts[2], T.end(2))))
    if f < t_beg:
        draw_char(c, 780, GY, 1.15, "indra", act(f, "bow" if f >= t_hev else "namaste", 2, expr="stern"), flip=True)
    else:
        draw_char(c, 780, GY, 1.1, "sage", act(f, "namaste", 3, expr="smile"), flip=True)
        draw_char(c, 940, GY, 0.9, "villager", act(f, "kneel", 4, expr="smile"), flip=True)
    title(c, "MAHABALI", f, _starts[2] + 8, 640, 120, GOLD, hold=50)

def s_vamana_arrives(c, f, lf, n):
    t_ask = T.start("asking only for three paces of land")
    cam(c, lf, n, (1.05, 1.2), x=(500, 540), y=(1130, 1110))
    sky(c, "day")
    temple(c, 180, GY, 0.85, 0.6)
    palace(c, 880, 1320, 0.75, 0.5)
    ground(c, GY, (150, 110, 70))
    c.glow(360, 1280, 180, (255, 230, 160), 0.5, 1.0)
    draw_char(c, 360, GY, 0.9, "vamana", act(f, "plead" if f >= t_ask else "walk", 1, hold="lamp", expr="smile", mouth=talk(f, t_ask, T.end(7))))
    draw_char(c, 780, GY, 1.45, "king", act(f, "stand", 2, expr="smile"), flip=True)
    title(c, "VAMANA", f, _starts[3] + 6, 640, 125, (255, 230, 130), hold=40)

def s_boon_granted(c, f, lf, n):
    t_warn = T.start("His guru warns him")
    t_sacred = T.start("but an emperor cannot break his sacred word")
    cam(c, lf, n, (1.1, 1.22), x=(540, 500), y=(1120, 1100))
    sky(c, "dusk")
    palace(c, 540, 1320, 0.8, 0.5, (170, 70, 60), (255, 190, 70))
    ground(c, GY, (140, 85, 60))
    draw_char(c, 240, GY, 0.9, "vamana", act(f, "stand", 1, hold="lamp", expr="smile"))
    draw_char(c, 560, GY, 1.45, "king", act(f, "give" if f < t_warn else "shout", 2, hold="pot", expr="smile" if f < t_warn else "stern", mouth=talk(f, t_sacred, T.end(10))))
    draw_char(c, 840, GY, 1.25, "sage", act(f, "point", 3, expr="stern", mouth=talk(f, t_warn, t_sacred)), flip=True)
    if f >= t_warn:
        sparks(c, 700, 1250, f, t_warn, 15, 3, (255, 200, 100), 180)
    title(c, "SACRED VOW", f, t_sacred + 6, 650, 105, GOLD, hold=45)

def s_step_one(c, f, lf, n):
    t_earth = T.start("the dwarf covers the entire earth")
    cam(c, lf, n, (1.0, 1.25), x=(W / 2, 480), y=(1100, 1050), kicks=[(t_earth - _starts[5], 10)])
    sky(c, "storm")
    mountain(c, 200, 1500, 900, 500, (40, 70, 110), True, 0.4)
    mountain(c, 850, 1520, 800, 450, (50, 80, 120), True, 0.45)
    hills(c, 1460, 120, (60, 90, 130), 3, 0.5)
    ground(c, GY, (70, 90, 70))
    rays_burst(c, 420, 900, f, 60, None, 14, (120, 200, 255, 55), 0.9, 0.6)
    ring_wave(c, 420, 1300, f, _starts[5] + 5, 550, (140, 220, 255))
    draw_char(c, 420, GY, 1.7, "vishnu", act(f, "walk", 1, hold="chakra", expr="stern"))
    draw_char(c, 860, GY, 1.1, "king", act(f, "shout", 2, expr="sad"), flip=True)
    title(c, "FIRST STEP: EARTH", f, _starts[5] + 6, 640, 85, (160, 230, 255), hold=45)

def s_step_two(c, f, lf, n):
    t_tremble = T.start("The cosmos trembles")
    cam(c, lf, n, (1.1, 1.3), y=(1080, 1040), kicks=[(t_tremble - _starts[6], 14)])
    sky(c, "night")
    stars(c, f, 120, seed=7, ymax=1000)
    moon(c, 860, 420, 75)
    mandala(c, 540, 950, 420, f, GOLD, 16, 0.9, 0.25)
    ground(c, GY, (50, 40, 80))
    if f >= t_tremble:
        lightning(c, 300, 80, 900, f, t_tremble, 4)
        lightning(c, 780, 100, 950, f, t_tremble + 6, 5)
    draw_char(c, 440, GY, 1.75, "vishnu", act(f, "raise", 1, hold="conch", expr="stern"))
    draw_char(c, 860, GY, 1.05, "king", act(f, "kneel", 2, expr="sad"), flip=True)
    title(c, "SECOND STEP: HEAVENS", f, _starts[6] + 6, 640, 75, GOLD, hold=45)

def s_third_step(c, f, lf, n):
    cam(c, lf, n, (1.15, 1.35), x=(W / 2, 520), y=(1090, 1060))
    sky(c, "heaven")
    stars(c, f, 80, seed=12, ymax=900)
    rays_burst(c, 400, 900, f, 90, None, 20, (255, 230, 150, 60), 0.9, 0.5)
    ground(c, GY, (70, 50, 90))
    ring_wave(c, 400, 1100, f, _starts[7] + 8, 600, GOLD)
    draw_char(c, 380, GY, 1.75, "vishnu", act(f, "aim", 1, hold="chakra", expr="stern", mouth=talk(f, _starts[7], T.end(15))))
    draw_char(c, 820, GY, 1.25, "king", act(f, "shout", 2, expr="sad"), flip=True)
    title(c, "WHERE IS THE THIRD?", f, _starts[7] + 8, 650, 75, (255, 210, 120), hold=60)

def s_surrender(c, f, lf, n):
    cam(c, lf, n, (1.1, 1.22), x=(540, 520), y=(1130, 1110))
    sky(c, "dream")
    stars(c, f, 70, seed=15, ymax=800)
    mandala(c, 360, 1050, 360, f, GOLD, 14, 0.9, 0.2)
    ground(c, GY, (80, 50, 80))
    draw_char(c, 360, GY, 1.6, "vishnu", act(f, "bless", 1, hold="chakra", expr="smile"))
    draw_char(c, 740, GY, 1.3, "king", act(f, "bow", 2, expr="closed"), flip=True)
    c.poly([(740, 1480), (710, 1445), (730, 1455), (740, 1420), (750, 1455), (770, 1445)], GOLD, INK, 4)
    title(c, "TOTAL SURRENDER", f, _starts[8] + 8, 640, 85, GOLD, hold=50)

def s_moral(c, f, lf, n):
    t_grace = T.start("but surrender won the god's eternal grace")
    t_sub = T.start("Subscribe for a new story every day")
    cam(c, lf, n, (1.0, 1.12), y=(1130, 1120))
    sky(c, "heaven")
    sun(c, W / 2, 700, 180, f, True, 0.25)
    stars(c, f, 50, seed=20, ymax=700)
    hills(c, 1460, 90, (120, 70, 110), 6, 0.45)
    ground(c, GY, (100, 60, 80))
    mandala(c, W / 2, 1050, 480, f, GOLD, 18, 0.9, 0.3)
    draw_char(c, 360, GY, 1.5, "vishnu", act(f, "bless", 1, hold="chakra", expr="smile"))
    draw_char(c, 720, GY, 1.3, "king", act(f, "namaste", 2, expr="smile"), flip=True)
    if f >= t_grace and f < t_sub:
        title(c, "ETERNAL GRACE", f, t_grace + 4, 640, 90, (255, 235, 170), hold=45)
    if f >= t_sub:
        follow_button(c, W / 2, 1740, prog(f, t_sub, T.total - 10))

FN = dict(
    conquest=s_conquest,
    lost=s_lost,
    mahabali=s_mahabali,
    vamana_arrives=s_vamana_arrives,
    boon_granted=s_boon_granted,
    step_one=s_step_one,
    step_two=s_step_two,
    third_step=s_third_step,
    surrender=s_surrender,
    moral=s_moral,
)

def render_frame(f):
    c = Canvas()
    name, a, b = shot_at(f)
    lf = f - a
    n = b - a
    FN[name](c, f, lf, n)
    c.vignette(0.35)
    if name in FLASH_SHOTS:
        c.flash(0.8 * max(0.0, 1.0 - lf / 7.0))
    sub(c, f)
    return c.finish()

# ---------------- Sound cues ----------------
def _cues():
    C = [
        (0, "swell", 0.8),
        (T.start(0), "dhol", 0.9),
        (T.start(1), "whoosh", 0.8),
        (T.start(1) + 15, "thunk", 0.8),
        (T.start(2), "bell", 0.8),
        (T.start(3), "chime", 0.7),
        (T.start(4), "sparkle", 0.7),
        (T.start(5), "chime", 0.85),
        (T.start(6), "sparkle", 0.8),
        (T.start(7), "whoosh", 0.7),
        (T.start(8), "bell", 0.8),
        (T.start(9), "rumble", 0.85),
        (T.start(10), "thunk", 0.9),
        (T.start(11), "riser", 0.9),
        (T.start(12), "dhol", 1.0),
        (T.start(13), "rumble", 0.95),
        (T.start(14), "thunk", 1.0),
        (T.start(14) + 10, "slice", 0.8),
        (T.start(15), "swell", 0.9),
        (T.start(16), "heart", 0.9),
        (T.start(17), "bell", 0.85),
        (T.start(18), "sparkle", 0.9),
        (T.start(19), "pop", 0.8),
    ]
    return sorted(C)

CUES = _cues()
MUSIC = dict(style="bells", sa=146.83)
