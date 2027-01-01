"""story.py - "Why King Shibi Weighed His Own Flesh on a Scale" in folk2d."""
import math
from folk2d import *
from folk2d.timeline import Timeline

T = Timeline()
GY = 1560

SHOT_DEFS = [
    ("hook", "Why did a righteous king slice"),
    ("hall", "King Shishupala..."),
    ("dove", "Suddenly, a terrified dove flies down"),
    ("eagle", "An enormous eagle lands right behind the bird."),
    ("refuse", "Shibi refuses to surrender"),
    ("bargain", "The eagle offers a heavy bargain"),
    ("slice", "Shibi calmly picks up"),
    ("weigh", "Yet the metal pan refuses to sink."),
    ("more", "He cuts more"),
    ("scale", "Finally, Shibi steps onto the scale himself."),
    ("gods", "The gods reveal their true forms,"),
    ("title", "Subscribe for a new story every day."),
]
_starts = [0] + [T.start(s) for _, s in SHOT_DEFS[1:]]
SHOTS = [(n, _starts[i], _starts[i + 1] if i + 1 < len(_starts) else T.total) for i, (n, _) in enumerate(SHOT_DEFS)]
FLASH_SHOTS = {"hall", "bargain", "scale", "gods"}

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

def s_hook(c, f, lf, n):
    cam(c, lf, n, (1.6, 1.6), y=(1100, 1100)); sky(c, "fire"); hills(c, 1440, 120, (120, 50, 50), 4, 0.5); ground(c, GY, (90, 50, 50))
    draw_char(c, W / 2, GY, 1.7, "king", act(f, "strike", 1, hold="dagger", expr="shock"))
    sparks(c, W / 2, 1100, f, 0, 16, 3, (255, 220, 120), 220)

def s_hall(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.0), y=(1100, 1100)); sky(c, "day"); sun(c, 800, 500, 100, f, True, 0.25)
    palace(c, 540, 1300, 0.8, 0.5); ground(c, GY, (170, 110, 80))
    draw_char(c, W / 2, GY, 1.5, "king", act(f, "sit", 2, expr="smile", hold="sword"))

def s_dove(c, f, lf, n):
    t_d = T.start("Suddenly, a terrified dove flies down")
    cam(c, lf, n, (1.2, 1.2), y=(1100, 1100)); sky(c, "day"); ground(c, GY, (170, 110, 80))
    draw_char(c, 540, GY, 1.5, "king", act(f, "cradle", 1, expr="shock", hold="newborn"))
    q = prog(f, t_d, t_d + 20)
    draw_animal(c, "bird", lerp(200, 500, q), lerp(800, 1350, q), 0.7, f)

def s_eagle(c, f, lf, n):
    cam(c, lf, n, (1.1, 1.1), y=(1100, 1100)); sky(c, "day"); ground(c, GY, (170, 110, 80))
    draw_char(c, 380, GY, 1.4, "king", act(f, "cradle", 1, expr="stern", hold="newborn"))
    draw_animal(c, "eagle", 760, GY, 1.2, f, flip=True)

def s_refuse(c, f, lf, n):
    cam(c, lf, n, (1.2, 1.2), y=(1100, 1100)); sky(c, "dusk"); ground(c, GY, (150, 90, 70))
    draw_char(c, 380, GY, 1.4, "king", act(f, "raise", 1, expr="stern", hold="sword"))
    draw_animal(c, "eagle", 760, GY, 1.2, f, flip=True)

def s_bargain(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.0), y=(1100, 1100)); sky(c, "fire"); ground(c, GY, (140, 70, 60))
    draw_char(c, 380, GY, 1.4, "king", act(f, "stand", 1, expr="neutral"))
    draw_animal(c, "eagle", 760, GY, 1.2, f, flip=True)
    pillar(c, 560, GY, 400, 1.0, 0.9)

def s_slice(c, f, lf, n):
    cam(c, lf, n, (1.4, 1.4), y=(1100, 1100)); sky(c, "day"); ground(c, GY, (170, 110, 80))
    draw_char(c, W / 2, GY, 1.6, "king", act(f, "strike", 1, expr="stern", hold="dagger"))

def s_weigh(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.0), y=(1100, 1100)); sky(c, "day"); ground(c, GY, (170, 110, 80))
    draw_char(c, 300, GY, 1.4, "king", act(f, "give", 1, expr="sad", hold="bowl"))
    draw_animal(c, "bird", 750, GY - 120, 0.8, f)

def s_more(c, f, lf, n):
    cam(c, lf, n, (1.2, 1.2), y=(1100, 1100)); sky(c, "fire"); ground(c, GY, (120, 60, 60))
    draw_char(c, W / 2, GY, 1.5, "king", act(f, "strike", 1, expr="weep", hold="dagger"))
    sparks(c, W / 2, 1200, f, 0, 14, 5, (255, 180, 100), 200)

def s_scale(c, f, lf, n):
    cam(c, lf, n, (1.1, 1.1), y=(1100, 1100)); sky(c, "dawn"); ground(c, GY, (150, 100, 80))
    draw_char(c, 540, GY, 1.5, "king", act(f, "kneel", 1, expr="shock"))
    draw_animal(c, "bird", 540, GY - 250, 0.9, f)

def s_gods(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.0), y=(1100, 1100)); sky(c, "heaven"); sun(c, 540, 500, 180, f, True, 0.2)
    rays_burst(c, 540, 1100, f, 120, None, 20, (255, 240, 180, 60), 0.9, 0.5)
    ground(c, GY, (180, 140, 90))
    draw_char(c, 400, GY, 1.4, "indra", act(f, "bless", 1, expr="smile"))
    draw_char(c, 680, GY, 1.4, "agni", act(f, "bless", 2, expr="smile", hold="torch"), flip=True)

def s_title(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.0), y=(1100, 1100)); sky(c, "dawn"); sun(c, W / 2, 600, 150, f, True, 0.2)
    ground(c, GY, (170, 110, 80))
    draw_char(c, W / 2, GY, 1.5, "king", act(f, "bless", 1, expr="smile"))
    title(c, "SHIBI", f, _starts[-1], 500, 160, GOLD, hold=None)
    if f >= _starts[-1] + 30: follow_button(c, W / 2, 1750, prog(f, _starts[-1] + 30, T.total - 10))

FN = dict(hook=s_hook, hall=s_hall, dove=s_dove, eagle=s_eagle, refuse=s_refuse, bargain=s_bargain, slice=s_slice, weigh=s_weigh, more=s_more, scale=s_scale, gods=s_gods, title=s_title)

def render_frame(f):
    c = Canvas(); name, a, b = shot_at(f); lf = f - a; n = b - a
    FN[name](c, f, lf, n)
    c.vignette(0.38)
    if name in FLASH_SHOTS: c.flash(0.85 * max(0.0, 1 - lf / 6.0))
    sub(c, f)
    return c.finish()

def _cues():
    C = [(0, "swell", 0.8), (T.start("King Shishupala..."), "chime", 0.7), (T.start("Suddenly, a terrified dove flies down"), "whoosh", 0.7),
         (T.start("An enormous eagle lands right behind the bird."), "thunk", 0.8), (T.start("The fierce predator demands"), "dhol", 0.8),
         (T.start("The eagle offers a heavy bargain"), "riser", 0.7), (T.start("Shibi calmly picks up"), "slice", 0.9),
         (T.start("He slices meat from his own arm"), "thunk", 0.8), (T.start("Yet the metal pan refuses to sink."), "heart", 0.8),
         (T.start("He cuts more"), "slice", 0.9), (T.start("Still, the tiny dove outweighs the bleeding monarch entirely."), "rumble", 0.9),
         (T.start("Finally, Shibi steps onto the scale himself."), "dhol", 0.9), (T.start("The gods reveal their true forms,"), "sparkle", 1.0),
         (T.start("Subscribe for a new story every day."), "chime", 1.0)]
    return sorted(C)
CUES = _cues()
MUSIC = dict(stop=T.start("He cuts more"), back=T.start("Finally, Shibi steps onto the scale himself."), sa=146.83, mood="calm", tempo=72)
