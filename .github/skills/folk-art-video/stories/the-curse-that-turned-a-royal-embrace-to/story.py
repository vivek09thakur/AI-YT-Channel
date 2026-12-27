"""story.py - "The Curse That Turned a Royal Embrace to Death" in folk2d."""
import math
from folk2d import *
from folk2d.timeline import Timeline

T = Timeline()
GY = 1560

SHOT_DEFS = [
    ("hook", "Why did King Pandu die instantly"),
    ("hunt", "King Pandu hunts in"),
    ("shoot", "He shoots a pair"),
    ("transform", "The wounded deer suddenly transforms"),
    ("curse", "The dying sage curses"),
    ("doom", "The strict curse states that Pandu will die"),
    ("guilt", "Stricken with deep guilt,"),
    ("crown", "He hands his crown to his brother Dhritarashtra."),
    ("sorrow", "Years pass while the king struggles"),
    ("temptation", "He tries his best"),
    ("spring", "One spring day,"),
    ("embrace", "Pandu forgets the warning and embraces his wife Madri."),
    ("death", "Death strikes him down immediately,"),
    ("outro", "Subscribe for a new story every day."),
]

_starts = [0] + [T.start(s) for _, s in SHOT_DEFS[1:]]
SHOTS = [(n, _starts[i], _starts[i + 1] if i + 1 < len(_starts) else T.total) for i, (n, _) in enumerate(SHOT_DEFS)]
FLASH_SHOTS = {"transform", "doom", "death"}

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

# ---------------- shots ----------------
def s_hook(c, f, lf, n):
    cam(c, lf, n, (1.6, 1.6), y=(1100, 1100))
    sky(c, "dusk"); hills(c, 1440, 120, (54, 44, 120), 3, 0.5); ground(c, GY, (90, 60, 50))
    draw_char(c, W / 2, GY, 1.6, "king", act(f, "cry", 1, hold="bow", expr="shock"))

def s_hunt(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.0), y=(1130, 1150))
    sky(c, "day"); mountain(c, 300, 1500, 900, 520, (54, 84, 100), True, 0.35); ground(c, GY, (90, 120, 80))
    for x in (100, 400, 900): tree(c, x, GY, 1.2, 0.8)
    draw_char(c, 330, GY, 1.4, "king", act(f, "walk", 1, hold="bow", expr="stern"))
    draw_animal(c, "deer", 750, GY, 0.9, f)
    draw_animal(c, "deer", 880, GY, 0.8, f + 10, flip=True)

def s_shoot(c, f, lf, n):
    t_shoot = T.start("He shoots a pair")
    cam(c, lf, n, (1.2, 1.2), x=(540, 600), kicks=[(t_shoot, 8)])
    sky(c, "dusk"); ground(c, GY, (90, 100, 70))
    tree(c, 200, GY, 1.3, 0.8); tree(c, 900, GY, 1.1, 0.8)
    draw_char(c, 300, GY, 1.5, "king", act(f, "aim", 1, holdL="bow", expr="stern"))
    draw_animal(c, "deer", 800, GY, 0.9, f, flip=True)
    if f >= t_shoot:
        arrow(c, lerp(420, 760, prog(f, t_shoot, t_shoot + 12)), 1180, 0.0, 200, 1.0, 1.0, (255, 200, 120))
        sparks(c, 800, 1180, f, t_shoot + 12, 16, 2, (255, 200, 120), 180)

def s_transform(c, f, lf, n):
    t_trans = T.start("The wounded deer suddenly transforms")
    cam(c, lf, n, (1.2, 1.2), kicks=[(t_trans, 10)])
    sky(c, "fire"); ground(c, GY, (100, 70, 60))
    if f < t_trans:
        draw_animal(c, "deer", 700, GY, 1.0, f, flip=True)
        draw_char(c, 300, GY, 1.4, "king", act(f, "stand", 1, hold="bow", expr="shock"))
    else:
        k = pop(f, t_trans, 12)
        draw_char(c, 700, GY, 1.4 * k, "sage", act(f, "shout", 2, expr="stern"))
        draw_char(c, 300, GY, 1.4, "king", act(f, "kneel", 1, hold="bow", expr="shock"))
        sparks(c, 700, 1150, f, t_trans, 24, 5, (255, 220, 120), 250)

def s_curse(c, f, lf, n):
    t_curse = T.start("The dying sage curses")
    cam(c, lf, n, (1.1, 1.1))
    sky(c, "storm"); ground(c, GY, (70, 50, 50))
    draw_char(c, 720, GY, 1.4, "sage", act(f, "raise", 1, hold="staff", expr="stern"), flip=True)
    draw_char(c, 360, GY, 1.4, "king", act(f, "kneel", 2, expr="shock"))
    if f >= t_curse:
        ring_wave(c, 720, 1150, f, t_curse, 450, (255, 100, 100))

def s_doom(c, f, lf, n):
    cam(c, lf, n, (1.2, 1.2))
    sky(c, "night"); stars(c, f, 50); ground(c, GY, (60, 50, 60))
    draw_char(c, W / 2, GY, 1.5, "king", act(f, "kneel", 1, expr="sad"))
    title(c, "THE CURSE", f, _starts[5], 560, 130, (255, 100, 100), hold=40)

def s_guilt(c, f, lf, n):
    cam(c, lf, n, (1.1, 1.1))
    sky(c, "dusk"); ground(c, GY, (90, 70, 60))
    draw_char(c, W / 2, GY, 1.5, "king", act(f, "meditate", 1, expr="sad"))

def s_crown(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.0))
    sky(c, "day"); ground(c, GY, (140, 100, 70))
    draw_char(c, 360, GY, 1.4, "king", act(f, "give", 1, expr="sad"))
    draw_char(c, 720, GY, 1.4, "warrior", act(f, "stand", 2, expr="neutral"), flip=True)

def s_sorrow(c, f, lf, n):
    cam(c, lf, n, (1.2, 1.2))
    sky(c, "dusk"); ground(c, GY, (80, 60, 60))
    draw_char(c, W / 2, GY, 1.5, "king", act(f, "meditate", 1, expr="sad"))

def s_temptation(c, f, lf, n):
    cam(c, lf, n, (1.1, 1.1))
    sky(c, "day"); ground(c, GY, (120, 90, 70))
    draw_char(c, W / 2, GY, 1.5, "king", act(f, "meditate", 1, expr="neutral"))

def s_spring(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.0))
    sky(c, "dawn"); sun(c, 800, 500, 100, f, True, 0.3)
    hills(c, 1420, 120, (120, 180, 120), 4, 0.5); ground(c, GY, (100, 150, 80))
    tree(c, 200, GY, 1.3, 0.9); tree(c, 900, GY, 1.2, 0.9)
    draw_char(c, W / 2, GY, 1.4, "king", act(f, "stand", 1, expr="smile"))

def s_embrace(c, f, lf, n):
    t_emb = T.start("Pandu forgets the warning and embraces his wife Madri.")
    cam(c, lf, n, (1.2, 1.2), kicks=[(t_emb, 10)])
    sky(c, "dawn"); ground(c, GY, (100, 150, 80))
    draw_char(c, 460, GY, 1.4, "king", act(f, "cradle", 1, expr="shock"))
    draw_char(c, 620, GY, 1.4, "queen", act(f, "cradle", 2, expr="shock"), flip=True)

def s_death(c, f, lf, n):
    t_death = T.start("Death strikes him down immediately,")
    cam(c, lf, n, (1.2, 1.2), kicks=[(t_death, 15)])
    sky(c, "storm"); ground(c, GY, (60, 40, 40))
    draw_char(c, 540, GY, 1.5, "king", act(f, "cry", 1, expr="shock"))
    if f >= t_death:
        lightning(c, 540, 50, 1000, f, t_death, 3)
        ring_wave(c, 540, 1150, f, t_death, 500, (255, 100, 100))

def s_outro(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.0))
    sky(c, "dusk"); ground(c, GY, (90, 60, 50))
    draw_char(c, W / 2, GY, 1.5, "king", act(f, "meditate", 1, expr="neutral"))
    title(c, "THE TRAGIC FATE", f, _starts[13], 600, 100, GOLD, hold=None)
    if f >= T.end("Subscribe for a new story every day.") - 30:
        follow_button(c, W / 2, 1750, prog(f, T.end("Subscribe for a new story every day.") - 30, T.total - 10))

FN = dict(
    hook=s_hook, hunt=s_hunt, shoot=s_shoot, transform=s_transform, curse=s_curse,
    doom=s_doom, guilt=s_guilt, crown=s_crown, sorrow=s_sorrow, temptation=s_temptation,
    spring=s_spring, embrace=s_embrace, death=s_death, outro=s_outro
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
    (T.start("King Pandu hunts in"), "whoosh", 0.7),
    (T.start("He shoots a pair"), "thunk", 0.9),
    (T.start("The wounded deer suddenly transforms"), "riser", 0.8),
    (T.start("The dying sage curses"), "rumble", 0.9),
    (T.start("The strict curse states that Pandu will die"), "chime", 0.8),
    (T.start("One spring day,"), "sparkle", 0.8),
    (T.start("Pandu forgets the warning and embraces his wife Madri."), "heart", 0.9),
    (T.start("Death strikes him down immediately,"), "dhol", 1.0),
]
MUSIC = dict(style="bells", sa=146.83)
