import math
from folk2d import *
from folk2d.timeline import Timeline

T = Timeline()
GY = 1560

SHOT_DEFS = [
    ("hook", "How did a mighty emperor fall from heaven into"),
    ("throne", "King Nahusha wins the empty throne of lord Indra."),
    ("bow", "All the gods"),
    ("pride", "Pride corrupts the heart of the temporary ruler completely."),
    ("palanquin", "He demands that holy sages carry his golden palanquin."),
    ("march", "Great rishis march beneath the heavy wooden transport poles."),
    ("kick", "He kicks sage Agastya right on his bent head."),
    ("curse", "Agastya flashes a blazing look of pure spiritual fury."),
    ("transform", "Nahusha loses his divine body and bright royal crown."),
    ("python", "He falls from the sky as a giant python."),
    ("crawl", "The fallen emperor crawls through"),
    ("outro", "Subscribe for a new story every day."),
]

_starts = [0] + [T.start(s) for _, s in SHOT_DEFS[1:]]
SHOTS = [(n, _starts[i], _starts[i + 1] if i + 1 < len(_starts) else T.total) for i, (n, _) in enumerate(SHOT_DEFS)]
FLASH_SHOTS = {"hook", "transform", "python"}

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
def sub(c, f):
    s, t = T.sub(f)
    if s: c.subtitle(s, t)

def s_hook(c, f, lf, n):
    cam(c, lf, n, (1.6, 1.6), y=(1100, 1100))
    sky(c, "heaven"); stars(c, f, 40)
    ground(c, GY, (50, 90, 60))
    draw_animal(c, "snake", W / 2, GY, 1.3, f)
    draw_char(c, W / 2, GY - 200, 1.2, "king", act(f, "cry", 1, expr="shock"), flip=True)

def s_throne(c, f, lf, n):
    cam(c, lf, n, (1.1, 1.1), y=(1130, 1130))
    sky(c, "heaven"); sun(c, 800, 450, 120, f, True, 0.3)
    throne(c, W / 2, GY, 1.2, 0.8)
    ground(c, GY, (180, 140, 80))
    draw_char(c, W / 2, GY, 1.6, "king", act(f, "sit", 1, expr="smile", hold="staff"))

def s_bow(c, f, lf, n):
    cam(c, lf, n, (1.2, 1.2), y=(1130, 1130))
    sky(c, "heaven")
    ground(c, GY, (180, 140, 80))
    throne(c, W / 2, GY, 1.2, 0.8)
    draw_char(c, W / 2, GY, 1.4, "king", act(f, "stand", 1, expr="smile"))
    draw_char(c, 300, GY, 1.2, "devotee", act(f, "namaste", 2, expr="smile"))
    draw_char(c, 780, GY, 1.2, "goddess", act(f, "namaste", 3, expr="smile"), flip=True)

def s_pride(c, f, lf, n):
    cam(c, lf, n, (1.2, 1.2), y=(1100, 1100))
    sky(c, "dusk"); sun(c, 540, 500, 150, f, True, 0.2)
    ground(c, GY, (140, 100, 60))
    draw_char(c, W / 2, GY, 1.6, "king", act(f, "hips", 1, expr="stern"))
    mandala(c, W / 2, 1150, 400, f, GOLD, 16, 0.9, 0.3)

def s_palanquin(c, f, lf, n):
    cam(c, lf, n, (1.1, 1.1), y=(1130, 1130))
    sky(c, "day"); ground(c, GY, (120, 150, 90))
    chariot(c, W / 2, GY, 1.2, f, 0.9)
    draw_char(c, W / 2, GY - 100, 1.4, "king", act(f, "sit", 1, expr="stern", hold="staff"))
    draw_char(c, 350, GY, 1.2, "sage", act(f, "walk", 2, expr="sad"))
    draw_char(c, 730, GY, 1.2, "sage", act(f, "walk", 3, expr="sad"), flip=True)

def s_march(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.0), y=(1130, 1130))
    sky(c, "day"); hills(c, 1420, 100, (80, 130, 90), 4, 0.5)
    ground(c, GY, (120, 150, 90))
    draw_char(c, 300, GY, 1.3, "sage", act(f, "walk", 1, expr="sad"))
    draw_char(c, 540, GY, 1.3, "sage", act(f, "walk", 2, expr="sad"))
    draw_char(c, 780, GY, 1.3, "sage", act(f, "walk", 3, expr="sad"))

def s_kick(c, f, lf, n):
    cam(c, lf, n, (1.3, 1.3), y=(1100, 1100), kicks=[(10, 15)])
    sky(c, "day"); ground(c, GY, (120, 150, 90))
    draw_char(c, 400, GY, 1.4, "king", act(f, "strike", 1, expr="stern"))
    draw_char(c, 680, GY, 1.3, "sage", act(f, "bow", 2, expr="shock"), flip=True)

def s_curse(c, f, lf, n):
    cam(c, lf, n, (1.2, 1.2), y=(1100, 1100))
    sky(c, "storm"); lightning(c, 680, 100, 1000, f, 10, 3)
    ground(c, GY, (80, 110, 70))
    draw_char(c, 680, GY, 1.5, "sage", act(f, "shout", 1, expr="stern"), flip=True)
    draw_char(c, 380, GY, 1.4, "king", act(f, "cry", 2, expr="shock"))
    sparks(c, 680, 1100, f, 10, 20, 4, (255, 100, 100), 200)

def s_transform(c, f, lf, n):
    cam(c, lf, n, (1.3, 1.3), y=(1100, 1100))
    sky(c, "storm"); ground(c, GY, (60, 90, 60))
    draw_char(c, W / 2, GY, 1.5, "king", act(f, "cry", 1, expr="shock"))
    ring_wave(c, W / 2, 1150, f, 10, 400, (255, 200, 100))
    sparks(c, W / 2, 1150, f, 10, 30, 5, (255, 220, 150), 300)

def s_python(c, f, lf, n):
    cam(c, lf, n, (1.2, 1.2), y=(1100, 1100))
    sky(c, "dusk"); ground(c, GY, (50, 90, 60))
    draw_animal(c, "snake", W / 2, GY, 1.6, f)

def s_crawl(c, f, lf, n):
    cam(c, lf, n, (1.1, 1.1), y=(1130, 1130))
    sky(c, "night"); stars(c, f, 50)
    ground(c, GY, (40, 70, 50))
    for x in (200, 880): tree(c, x, GY, 1.2, 1.0, (30, 60, 40))
    draw_animal(c, "snake", W / 2 + (lf * 0.5) % 100, GY, 1.4, f)

def s_outro(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.0), y=(1100, 1100))
    sky(c, "dawn"); sun(c, W / 2, 600, 180, f, True, 0.2)
    ground(c, GY, (60, 90, 60))
    draw_animal(c, "snake", W / 2, GY, 1.2, f)
    c.text("THE END", W / 2, 450, 140, GOLD, INK, 10, scale=pop(f, _starts[-1], 15))
    follow_button(c, W / 2, 1750, prog(f, _starts[-1] + 20, T.total - 10))

FN = dict(
    hook=s_hook, throne=s_throne, bow=s_bow, pride=s_pride, palanquin=s_palanquin,
    march=s_march, kick=s_kick, curse=s_curse, transform=s_transform, python=s_python,
    crawl=s_crawl, outro=s_outro
)

def render_frame(f):
    c = Canvas(); name, a, b = shot_at(f); lf = f - a; n = b - a
    FN[name](c, f, lf, n)
    c.vignette(0.35)
    if name in FLASH_SHOTS: c.flash(0.8 * max(0.0, 1 - lf / 6.0))
    sub(c, f)
    return c.finish()

CUES = [
    (0, "swell", 0.8),
    (T.start("King Nahusha wins"), "chime", 0.8),
    (T.start("All the gods"), "bell", 0.7),
    (T.start("Pride corrupts"), "rumble", 0.9),
    (T.start("He demands"), "dhol", 0.8),
    (T.start("Great rishis"), "whoosh", 0.7),
    (T.start("He kicks sage Agastya"), "thunk", 1.0),
    (T.start("Agastya flashes"), "riser", 0.9),
    (T.start("Nahusha loses"), "heart", 0.9),
    (T.start("He falls from the sky"), "whoosh", 1.0),
    (T.start("The fallen emperor"), "drip", 0.6),
    (T.start("Subscribe for a new story"), "chime", 1.0)
]
MUSIC = dict(style="bells", sa=146.83)
