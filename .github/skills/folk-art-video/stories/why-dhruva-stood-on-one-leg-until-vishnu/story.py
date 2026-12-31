import math
from folk2d import *
from folk2d.timeline import Timeline

T = Timeline()
GY = 1560

SHOT_DEFS = [
    ("hook", "Why did a young prince stand"),
    ("gods_beg", "What made the gods beg Vishnu"),
    ("palace", "Stepmother Suruchi pushes Dhruva"),
    ("mock", "She mocks him in front"),
    ("queen", "She says only"),
    ("mother", "His weeping mother tells him"),
    ("forest", "The brave boy walks alone"),
    ("narada", "Sage Narada finds the child"),
    ("warn", "He warns of fierce beasts"),
    ("refuse", "Dhruva refuses to step back"),
    ("penance", "He stands on one foot"),
    ("sacred", "He repeats a sacred name"),
    ("breath", "His hard penance stops"),
    ("fright", "The frightened gods run"),
    ("appear", "Vishnu appears in a blinding"),
    ("touch", "He touches the boy's cheek"),
    ("star", "He places Dhruva forever"),
    ("outro", "Subscribe for a new story"),
]
_starts = [0] + [T.start(s) for _, s in SHOT_DEFS[1:]]
SHOTS = [(n, _starts[i], _starts[i + 1] if i + 1 < len(_starts) else T.total) for i, (n, _) in enumerate(SHOT_DEFS)]
FLASH_SHOTS = {"appear", "star"}

def shot_at(f):
    for n, a, b in SHOTS:
        if a <= f < b: return n, a, b
    return SHOTS[-1]

def cam(c, lf, n, z=(1.0, 1.0), x=(W / 2, W / 2), y=(1130, 1130), roll=0.0, kicks=()):
    p = smooth(lf / max(1, n))
    kx = ky = 0.0
    for f0, amp in kicks:
        d = lf - f0
        if 0 <= d < 9: kx += amp * math.sin(d * 2.4) * (1 - d / 9); ky += amp * 0.6 * math.cos(d * 3.1) * (1 - d / 9)
    c.set_cam(lerp(x[0], x[1], p) + kx, lerp(y[0], y[1], p) + ky, lerp(z[0], z[1], p), roll)

def pop(f, f0, dur=9): return back(prog(f, f0, f0 + dur))
def talk(f, a, b): return 0.5 * abs(math.sin(f * 0.6)) if a <= f < b else 0.0
def sub(c, f):
    s, t = T.sub(f)
    if s: c.subtitle(s, t)

def s_hook(c, f, lf, n, a, b):
    cam(c, lf, n, (1.6, 1.6), y=(1100, 1100))
    sky(c, "dawn")
    hills(c, 1440, 120, (120, 80, 50), 4, 0.5)
    ground(c, GY, (100, 60, 40))
    tree(c, 200, GY, 1.2, 0.8)
    tree(c, 880, GY, 1.3, 0.8)
    t_leg = T.word("on one leg", 1)
    pose_name = "meditate" if f >= t_leg else "stand"
    draw_char(c, W / 2, GY, 1.5, "child", act(f, pose_name, 1, expr="closed"))
    draw_animal(c, "deer", 750, GY, 0.6, f)

def s_gods_beg(c, f, lf, n, a, b):
    cam(c, lf, n, (1.1, 1.1))
    sky(c, "heaven")
    stars(c, f, 50)
    ground(c, GY, (60, 50, 100))
    draw_char(c, 360, GY, 1.3, "indra", act(f, "shout", 1, expr="shock"))
    draw_char(c, 720, GY, 1.3, "brahma", act(f, "namaste", 2, expr="stern"), flip=True)

def s_palace(c, f, lf, n, a, b):
    cam(c, lf, n, (1.2, 1.2))
    sky(c, "day")
    palace(c, 540, 1300, 0.8, 0.6)
    ground(c, GY, (160, 110, 80))
    throne(c, 540, GY, 1.0, 0.9)
    draw_char(c, 540, GY, 1.3, "king", act(f, "sit", 1, expr="neutral"))
    t_push = T.word("pushes Dhruva", 2)
    q = prog(f, t_push, t_push + 20)
    dx = lerp(500, 300, q)
    draw_char(c, dx, GY, 1.2, "child", act(f, "cry" if q > 0.5 else "stand", 2, expr="shock"))
    draw_char(c, 620, GY, 1.3, "queen", act(f, "raise" if q < 0.5 else "hips", 3, expr="stern"), flip=True)

def s_mock(c, f, lf, n, a, b):
    cam(c, lf, n, (1.3, 1.3))
    sky(c, "day")
    palace(c, 540, 1300, 0.8, 0.6)
    ground(c, GY, (160, 110, 80))
    draw_char(c, 360, GY, 1.2, "child", act(f, "cry", 1, expr="sad"))
    draw_char(c, 720, GY, 1.3, "queen", act(f, "shout", 2, expr="stern", mouth=talk(f, a, b)), flip=True)

def s_queen(c, f, lf, n, a, b):
    cam(c, lf, n, (1.2, 1.2))
    sky(c, "day")
    ground(c, GY, (160, 110, 80))
    draw_char(c, 400, GY, 1.3, "queen", act(f, "point", 1, expr="stern", mouth=talk(f, a, b)))
    draw_char(c, 700, GY, 1.2, "child", act(f, "sad", 2, expr="sad"))

def s_mother(c, f, lf, n, a, b):
    cam(c, lf, n, (1.2, 1.2))
    sky(c, "dawn")
    ground(c, GY, (140, 90, 70))
    draw_char(c, 380, GY, 1.3, "queen", act(f, "cradle", 1, expr="sad", mouth=talk(f, a, b)))
    draw_char(c, 700, GY, 1.2, "child", act(f, "stand", 2, expr="neutral"), flip=True)

def s_forest(c, f, lf, n, a, b):
    cam(c, lf, n, (1.1, 1.1), x=(400, 700))
    sky(c, "storm")
    hills(c, 1420, 120, (50, 40, 60), 3, 0.5)
    ground(c, GY, (50, 60, 50))
    tree(c, 200, GY, 1.3, 0.8)
    tree(c, 900, GY, 1.4, 0.8)
    q = prog(f, a, b)
    draw_char(c, lerp(200, 800, q), GY, 1.3, "child", act(f, "walk", 1, expr="stern"))
    draw_animal(c, "tiger", 850, GY, 0.7, f, flip=True)

def s_narada(c, f, lf, n, a, b):
    cam(c, lf, n, (1.2, 1.2))
    sky(c, "dusk")
    ground(c, GY, (90, 70, 60))
    tree(c, 800, GY, 1.3, 0.8)
    draw_char(c, 380, GY, 1.4, "narada", act(f, "bless", 1, hold="staff", expr="smile", mouth=talk(f, a, b)))
    draw_char(c, 720, GY, 1.2, "child", act(f, "namaste", 2, expr="neutral"), flip=True)

def s_warn(c, f, lf, n, a, b):
    cam(c, lf, n, (1.2, 1.2))
    sky(c, "dusk")
    ground(c, GY, (90, 70, 60))
    draw_char(c, 380, GY, 1.4, "narada", act(f, "point", 1, hold="staff", expr="stern", mouth=talk(f, a, b)))
    draw_char(c, 720, GY, 1.2, "child", act(f, "stand", 2, expr="stern"), flip=True)
    draw_animal(c, "snake", 550, GY, 0.5, f)

def s_refuse(c, f, lf, n, a, b):
    cam(c, lf, n, (1.3, 1.3))
    sky(c, "dusk")
    ground(c, GY, (90, 70, 60))
    draw_char(c, W / 2, GY, 1.5, "child", act(f, "stand", 1, expr="stern"))

def s_penance(c, f, lf, n, a, b):
    cam(c, lf, n, (1.4, 1.4))
    sky(c, "night")
    stars(c, f, 60)
    ground(c, GY, (40, 40, 60))
    tree(c, 300, GY, 1.3, 0.8)
    tree(c, 800, GY, 1.3, 0.8)
    draw_char(c, W / 2, GY, 1.5, "child", act(f, "meditate", 1, expr="closed"))

def s_sacred(c, f, lf, n, a, b):
    cam(c, lf, n, (1.4, 1.4))
    sky(c, "night")
    stars(c, f, 80)
    ground(c, GY, (40, 40, 60))
    draw_char(c, W / 2, GY, 1.5, "child", act(f, "meditate", 1, expr="closed", mouth=talk(f, a, b)))
    mandala(c, W / 2, 1150, 300, f, GOLD, 12, 0.8, 0.3)

def s_breath(c, f, lf, n, a, b):
    cam(c, lf, n, (1.2, 1.2))
    sky(c, "storm")
    ground(c, GY, (50, 50, 70))
    draw_char(c, W / 2, GY, 1.5, "child", act(f, "meditate", 1, expr="closed"))
    ring_wave(c, W / 2, 1150, f, a, 500, (200, 200, 255))

def s_fright(c, f, lf, n, a, b):
    cam(c, lf, n, (1.1, 1.1))
    sky(c, "heaven")
    stars(c, f, 40)
    ground(c, GY, (60, 50, 100))
    draw_char(c, 360, GY, 1.3, "indra", act(f, "shout", 1, expr="shock"))
    draw_char(c, 720, GY, 1.3, "brahma", act(f, "shout", 2, expr="shock"), flip=True)

def s_appear(c, f, lf, n, a, b):
    cam(c, lf, n, (1.3, 1.3))
    sky(c, "heaven")
    rays_burst(c, 540, 1150, f, 100, None, 20, (255, 240, 180, 80), 0.9, 0.5)
    ground(c, GY, (80, 70, 100))
    draw_char(c, 360, GY, 1.4, "vishnu", act(f, "bless", 1, hold="conch", expr="smile"))
    draw_char(c, 720, GY, 1.2, "child", act(f, "namaste", 2, expr="shock"), flip=True)
    sparks(c, 540, 1150, f, a, 25, 5, (255, 230, 150), 300)

def s_touch(c, f, lf, n, a, b):
    cam(c, lf, n, (1.4, 1.4))
    sky(c, "heaven")
    ground(c, GY, (80, 70, 100))
    draw_char(c, 420, GY, 1.4, "vishnu", act(f, "give", 1, hold="conch", expr="smile"))
    draw_char(c, 680, GY, 1.2, "child", act(f, "kneel", 2, expr="smile"), flip=True)

def s_star(c, f, lf, n, a, b):
    cam(c, lf, n, (1.1, 1.1))
    sky(c, "night")
    stars(c, f, 100)
    moon(c, 540, 400, 120)
    ground(c, GY, (20, 20, 40))
    draw_char(c, W / 2, GY, 1.5, "vishnu", act(f, "bless", 1, hold="chakra", expr="smile"))
    c.glow(540, 300, 80, (255, 255, 200), 1.0, 1.0)

def s_outro(c, f, lf, n, a, b):
    cam(c, lf, n, (1.0, 1.0))
    sky(c, "dawn")
    stars(c, f, 40)
    ground(c, GY, (100, 80, 60))
    draw_char(c, W / 2, GY, 1.5, "child", act(f, "bless", 1, expr="smile"))
    if f >= a + 20: follow_button(c, W / 2, 1750, prog(f, a + 20, T.total - 10))

FN = dict(
    hook=s_hook, gods_beg=s_gods_beg, palace=s_palace, mock=s_mock, queen=s_queen,
    mother=s_mother, forest=s_forest, narada=s_narada, warn=s_warn, refuse=s_refuse,
    penance=s_penance, sacred=s_sacred, breath=s_breath, fright=s_fright, appear=s_appear,
    touch=s_touch, star=s_star, outro=s_outro
)

def render_frame(f):
    c = Canvas()
    name, a, b = shot_at(f)
    lf = f - a
    n = b - a
    FN[name](c, f, lf, n, a, b)
    c.vignette(0.38)
    if name in FLASH_SHOTS: c.flash(0.85 * max(0.0, 1 - lf / 6.0))
    sub(c, f)
    return c.finish()

CUES = [
    (0, "swell", 0.8),
    (T.start("Why did a young prince"), "chime", 0.7),
    (T.start("What made the gods"), "bell", 0.7),
    (T.start("Stepmother Suruchi pushes"), "thunk", 0.8),
    (T.start("She mocks him"), "pop", 0.7),
    (T.start("His weeping mother"), "heart", 0.8),
    (T.start("The brave boy walks"), "whoosh", 0.7),
    (T.start("Sage Narada finds"), "chime", 0.8),
    (T.start("He warns of fierce"), "rumble", 0.8),
    (T.start("Dhruva refuses"), "thunk", 0.9),
    (T.start("He stands on one foot"), "riser", 0.7),
    (T.start("He repeats a sacred"), "sparkle", 0.8),
    (T.start("His hard penance"), "rumble", 0.9),
    (T.start("The frightened gods"), "dhol", 0.9),
    (T.start("Vishnu appears"), "swell", 1.0),
    (T.start("He touches the boy's"), "sparkle", 0.9),
    (T.start("He places Dhruva"), "chime", 1.0),
    (T.start("Subscribe for a new"), "pop", 0.8),
]
MUSIC = dict(style="bells", sa=146.83)
