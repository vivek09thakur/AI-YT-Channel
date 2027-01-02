"""story.py - "The Flower Garland That Broke Indra's Kingdom" in folk2d."""
import math
from folk2d import *
from folk2d.timeline import Timeline

T = Timeline()
GY = 1560

SHOT_DEFS = [
    ("hook", "Why did an angry sage curse"),
    ("sage", "Sage Durvasa wandered the earth"),
    ("meet", "He met Indra riding his"),
    ("offer", "Durvasa offered the fragrant"),
    ("accept", "Indra accepted the gift"),
    ("elephant", "He placed the heavy garland"),
    ("annoy", "The royal animal grew annoyed"),
    ("throw", "It threw the sacred garland"),
    ("rage", "Durvasa watched the fallen"),
    ("curse", "He cursed Indra and all"),
    ("fall", "Prosperity and wealth immediately"),
    ("defeat", "Demons quickly conquered"),
    ("vishnu", "The gods begged Vishnu for help"),
    ("outro", "Subscribe for a new story every day"),
]

_starts = [0] + [T.start(s) for _, s in SHOT_DEFS[1:]]
SHOTS = [(n, _starts[i], _starts[i + 1] if i + 1 < len(_starts) else T.total) for i, (n, _) in enumerate(SHOT_DEFS)]
FLASH_SHOTS = {"sage", "rage", "curse", "fall"}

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
def title(c, s, f, f0, y=700, size=118, col=GOLD, hold=None):
    if f < f0: return
    a = 1.0 if hold is None else clamp(1 - (f - f0 - hold) / 12)
    if a > 0: c.text(s, W / 2, y, size, col, INK, 9, scale=max(0.01, pop(f, f0)), alpha=a)
def sub(c, f):
    s, t = T.sub(f)
    if s: c.subtitle(s, t)

# --- shots ---
def s_hook(c, f, lf, n):
    t_c = T.word("curse Indra", 4)
    cam(c, lf, n, (1.6, 1.6), y=(1100, 1100), kicks=[(t_c, 12)]); sky(c, "fire"); hills(c, 1440, 120, (120, 50, 50), 4, 0.5); ground(c, GY, (90, 50, 50))
    draw_char(c, W / 2, GY, 1.7, "indra", act(f, "shock" if f >= t_c else "shout", 1, hold="lotus", expr="shock" if f >= t_c else "stern"))
    if f >= t_c: sparks(c, W / 2, 1100, f, t_c, 20, 3, (255, 220, 120), 220)

def s_sage(c, f, lf, n):
    cam(c, lf, n, (1.1, 1.1)); sky(c, "dawn"); sun(c, 800, 500, 120, f, True, 0.25)
    hills(c, 1420, 120, (190, 90, 120), 5, 0.4); ground(c, GY, (170, 110, 80))
    draw_char(c, W / 2, GY, 1.5, "sage", act(f, "walk", 1, hold="lotus", expr="stern"))
    mandala(c, W / 2, 1150, 380, f, GOLD, 16, 0.9, 0.3)

def s_meet(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.0)); sky(c, "heaven"); sun(c, 200, 400, 100, f, True, 0.2)
    palace(c, 700, 1300, 0.8, 0.5); ground(c, GY, (180, 150, 100))
    draw_char(c, 300, GY, 1.4, "sage", act(f, "stand", 1, hold="lotus", expr="stern"))
    draw_char(c, 750, GY, 1.4, "indra", act(f, "stand", 2, expr="smile"))
    draw_animal(c, "elephant", 780, GY, 0.9, f)

def s_offer(c, f, lf, n):
    cam(c, lf, n, (1.2, 1.2), x=(540, 500)); sky(c, "heaven"); ground(c, GY, (180, 150, 100))
    draw_char(c, 380, GY, 1.5, "sage", act(f, "give", 1, hold="lotus", expr="smile"))
    draw_char(c, 700, GY, 1.5, "indra", act(f, "stand", 2, expr="smile"), flip=True)

def s_accept(c, f, lf, n):
    cam(c, lf, n, (1.3, 1.3)); sky(c, "heaven"); ground(c, GY, (180, 150, 100))
    draw_char(c, W / 2, GY, 1.6, "indra", act(f, "stand", 1, hold="lotus", expr="stern"))

def s_elephant(c, f, lf, n):
    cam(c, lf, n, (1.2, 1.2)); sky(c, "heaven"); ground(c, GY, (180, 150, 100))
    draw_char(c, 300, GY, 1.4, "indra", act(f, "stand", 1, expr="neutral"), flip=True)
    draw_animal(c, "elephant", 720, GY, 1.1, f)

def s_annoy(c, f, lf, n):
    cam(c, lf, n, (1.2, 1.2), roll=1.0 * math.sin(lf * 0.2)); sky(c, "heaven"); ground(c, GY, (180, 150, 100))
    draw_animal(c, "elephant", 600, GY, 1.2, f)
    for i in range(5): c.dots([(500 + i * 30 + int(10 * math.sin(f + i)), 1000 + int(15 * math.cos(f * 0.5 + i)))], 6, GOLD, 1.0)

def s_throw(c, f, lf, n):
    t_th = T.word("threw", 1)
    cam(c, lf, n, (1.2, 1.2), kicks=[(t_th, 8)]); sky(c, "heaven"); ground(c, GY, (180, 150, 100))
    draw_animal(c, "elephant", 600, GY, 1.2, f)
    q = prog(f, t_th, t_th + 15)
    if f >= t_th: c.ell(lerp(600, 540, q), lerp(1100, GY - 20, q), 20, 12, GOLD, INK, 3)

def s_rage(c, f, lf, n):
    cam(c, lf, n, (1.4, 1.4), kicks=[(0, 10)]); sky(c, "fire"); ground(c, GY, (100, 40, 40))
    draw_char(c, W / 2, GY, 1.6, "sage", act(f, "shout", 1, expr="shock"))
    sparks(c, W / 2, 1100, f, 0, 24, 5, (255, 100, 50), 300)

def s_curse(c, f, lf, n):
    cam(c, lf, n, (1.3, 1.3)); sky(c, "storm"); ground(c, GY, (80, 30, 30))
    draw_char(c, 300, GY, 1.4, "sage", act(f, "shout", 1, expr="stern"))
    draw_char(c, 780, GY, 1.4, "indra", act(f, "kneel", 2, expr="shock"), flip=True)
    lightning(c, 540, 60, 1100, f, 0, 3)

def s_fall(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.0)); sky(c, "storm"); ground(c, GY, (60, 60, 60))
    palace(c, 540, 1300, 0.8, 0.5, (100, 100, 100), (80, 80, 80))
    draw_char(c, W / 2, GY, 1.5, "indra", act(f, "kneel", 1, expr="sad"))

def s_defeat(c, f, lf, n):
    cam(c, lf, n, (1.1, 1.1)); sky(c, "storm"); ground(c, GY, (50, 50, 50))
    draw_char(c, 330, GY, 1.4, "demon", act(f, "fight", 1, hold="sword", expr="stern"))
    draw_char(c, 750, GY, 1.3, "indra", act(f, "kneel", 2, expr="sad"), flip=True)

def s_vishnu(c, f, lf, n):
    cam(c, lf, n, (1.2, 1.2)); sky(c, "heaven"); ground(c, GY, (120, 100, 80))
    draw_char(c, 300, GY, 1.4, "indra", act(f, "kneel", 1, expr="sad"))
    draw_char(c, 750, GY, 1.5, "vishnu", act(f, "bless", 2, hold="chakra", expr="smile"), flip=True)

def s_outro(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.0)); sky(c, "dawn"); ground(c, GY, (150, 100, 80))
    draw_char(c, W / 2, GY, 1.6, "vishnu", act(f, "bless", 1, hold="conch", expr="smile"))
    if f >= T.start("Subscribe for a new story every day"): follow_button(c, W / 2, 1750, prog(f, T.start("Subscribe for a new story every day"), T.total - 10))

FN = dict(
    hook=s_hook, sage=s_sage, meet=s_meet, offer=s_offer, accept=s_accept,
    elephant=s_elephant, annoy=s_annoy, throw=s_throw, rage=s_rage,
    curse=s_curse, fall=s_fall, defeat=s_defeat, vishnu=s_vishnu, outro=s_outro
)

def render_frame(f):
    c = Canvas(); name, a, b = shot_at(f); lf = f - a; n = b - a
    FN[name](c, f, lf, n)
    c.vignette(0.38)
    if name in FLASH_SHOTS: c.flash(0.85 * max(0.0, 1 - lf / 6.0))
    sub(c, f)
    return c.finish()

CUES = [
    (0, "swell", 0.8),
    (T.start("Why did an angry sage"), "dhol", 0.9),
    (T.start("Sage Durvasa wandered"), "chime", 0.7),
    (T.start("He met Indra riding"), "whoosh", 0.7),
    (T.start("Indra accepted the gift"), "pop", 0.7),
    (T.start("The royal animal grew"), "dhol", 0.8),
    (T.start("Durvasa watched the fallen"), "thunk", 1.0),
    (T.start("He cursed Indra and all"), "rumble", 0.9),
    (T.start("Prosperity and wealth"), "heart", 0.9),
    (T.start("Demons quickly conquered"), "dhol", 0.9),
    (T.start("The gods begged Vishnu"), "bell", 0.9),
    (T.start("Subscribe for a new story"), "chime", 1.0),
]
MUSIC = dict(style="bells", sa=146.83)
