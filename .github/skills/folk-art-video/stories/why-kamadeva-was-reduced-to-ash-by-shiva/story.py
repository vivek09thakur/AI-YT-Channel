import math
from folk2d import *
from folk2d.timeline import Timeline

T = Timeline()
GY = 1560

SHOT_DEFS = [
    ("intro", "How do you shoot an arrow"),
    ("crisis", "The universe is in grave danger"),
    ("shiva_grief", "But Shiva is lost in deep"),
    ("kamadeva", "Enter Kamadeva, the god of love"),
    ("aim", "He takes aim at the meditating"),
    ("fire", "He fires"),
    ("third_eye", "A warm breeze touches Shiva's skin"),
    ("ash", "In a single second"),
    ("truth", "Desire is destroyed"),
    ("title", "True love cannot be forced"),
]

_starts = [0] + [T.start(s) for _, s in SHOT_DEFS[1:]]
SHOTS = [(n, _starts[i], _starts[i + 1] if i + 1 < len(_starts) else T.total) for i, (n, _) in enumerate(SHOT_DEFS)]
FLASH_SHOTS = {"third_eye", "ash", "title"}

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
def sub(c, f):
    s, t = T.sub(f)
    if s: c.subtitle(s, t)

def s_intro(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.15), y=(1060, 1130))
    sky(c, "heaven"); stars(c, f, 60); moon(c, 220, 480, 80)
    mountain(c, 540, 1500, 900, 520, (54, 44, 120), True, 0.4)
    ground(c, GY, (50, 40, 80))
    draw_char(c, W / 2, GY, 1.5, "kamadeva", act(f, "aim", 1, hold="bow", expr="smile"))
    title(c, "KAMADEVA", f, T.start("How do you shoot"), 560, 130, GOLD, hold=30)

def s_crisis(c, f, lf, n):
    cam(c, lf, n, (1.05, 1.15), x=(W / 2, 600))
    sky(c, "storm"); rain(c, f, 60)
    hills(c, 1420, 120, (70, 40, 60), 5, 0.4)
    ground(c, GY, (60, 40, 50))
    draw_char(c, 540, GY, 1.4, "demon", act(f, "shout", 1, hold="mace", expr="stern"))
    title(c, "GRAVE DANGER", f, T.start("The universe is in grave danger"), 560, 120, CRIMSON, hold=30)

def s_shiva_grief(c, f, lf, n):
    cam(c, lf, n, (1.1, 1.2), y=(1130, 1100))
    sky(c, "night"); stars(c, f, 40)
    mountain(c, 540, 1500, 1000, 550, (40, 40, 70), True, 0.4)
    ground(c, GY, (50, 50, 70))
    draw_char(c, 540, GY, 1.5, "shiva", act(f, "meditate", 1, hold="trident", expr="sad"))
    title(c, "DEEP GRIEF", f, T.start("But Shiva is lost in deep"), 560, 120, (180, 180, 220), hold=30)

def s_kamadeva(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.1), x=(400, 540))
    sky(c, "dawn"); sun(c, 800, 500, 100, f, True, 0.2)
    hills(c, 1420, 110, (120, 160, 120), 6, 0.5)
    ground(c, GY, (120, 150, 90))
    draw_char(c, 540, GY, 1.4, "kamadeva", act(f, "stand", 1, hold="bow", expr="smile"))
    title(c, "GOD OF LOVE", f, T.start("Enter Kamadeva"), 560, 120, GOLD, hold=30)

def s_aim(c, f, lf, n):
    cam(c, lf, n, (1.1, 1.25), x=(300, 600))
    sky(c, "day"); sun(c, 800, 500, 100, f, True, 0.2)
    ground(c, GY, (120, 150, 90))
    draw_char(c, 300, GY, 1.3, "kamadeva", act(f, "aim", 1, hold="bow", expr="stern"))
    draw_char(c, 850, GY, 1.3, "shiva", act(f, "meditate", 2, hold="trident", expr="closed"))
    arrow(c, 420, 1200, 0, 200, 1.2, 1.0, (255, 200, 200))

def s_fire(c, f, lf, n):
    cam(c, lf, n, (1.2, 1.3), kicks=[(0, 10)])
    sky(c, "day"); ground(c, GY, (120, 150, 90))
    draw_char(c, 850, GY, 1.3, "shiva", act(f, "meditate", 1, hold="trident", expr="neutral"))
    arrow(c, 600, 1200, 0, 150, 1.2, 1.0, (255, 150, 180))
    sparks(c, 820, 1200, f, 0, 15, 3, (255, 180, 200), 100)

def s_third_eye(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.4), kicks=[(0, 20)])
    sky(c, "heaven"); rays_burst(c, 540, 1150, f, 100, None, 20, (255, 255, 255, 80), 0.9, 0.6)
    ground(c, GY, (100, 100, 120))
    draw_char(c, 540, GY, 1.6, "shiva", act(f, "stand", 1, hold="trident", expr="shock"))
    title(c, "COSMIC FURY", f, T.start("but in blinding, cosmic fury"), 560, 140, (255, 255, 255), hold=30)

def s_ash(c, f, lf, n):
    cam(c, lf, n, (1.2, 1.1), kicks=[(0, 15)])
    sky(c, "fire"); ground(c, GY, (70, 50, 50))
    draw_char(c, 540, GY, 1.5, "shiva", act(f, "stand", 1, hold="trident", expr="stern"))
    c.glow(750, 1350, 120, (200, 200, 200), 0.7, 1.0)
    title(c, "REDUCED TO ASH", f, T.start("Kamadeva is reduced to a pile"), 560, 120, (220, 220, 220), hold=40)

def s_truth(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.08))
    sky(c, "dusk"); stars(c, f, 50)
    ground(c, GY, (80, 60, 70))
    draw_char(c, 540, GY, 1.5, "shiva", act(f, "meditate", 1, hold="trident", expr="neutral"))
    title(c, "PATIENCE AND PAIN", f, T.start("it must be earned through patience"), 560, 110, GOLD, hold=50)

def s_title(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.05))
    sky(c, "heaven"); stars(c, f, 60)
    ground(c, GY, (80, 60, 70))
    draw_char(c, 540, GY, 1.5, "shiva", act(f, "meditate", 1, hold="trident", expr="neutral"))
    c.text("KAMADEVA", W / 2, 500, 160, GOLD, INK, 10, scale=pop(f, _starts[9], 14))

FN = dict(intro=s_intro, crisis=s_crisis, shiva_grief=s_shiva_grief, kamadeva=s_kamadeva,
          aim=s_aim, fire=s_fire, third_eye=s_third_eye, ash=s_ash, truth=s_truth, title=s_title)

def render_frame(f):
    c = Canvas(); name, a, b = shot_at(f); lf = f - a; n = b - a
    FN[name](c, f, lf, n)
    c.vignette(0.4)
    if name in FLASH_SHOTS: c.flash(0.8 * max(0.0, 1 - lf / 8.0))
    sub(c, f)
    return c.finish()

CUES = [
    (0, "swell", 0.8),
    (T.start("The universe is in grave danger"), "rumble", 0.8),
    (T.start("But Shiva is lost in deep"), "heart", 0.8),
    (T.start("Enter Kamadeva, the god of love"), "chime", 0.8),
    (T.start("He takes aim at the meditating"), "whoosh", 0.7),
    (T.start("He fires"), "pop", 0.9),
    (T.start("A warm breeze touches Shiva's skin"), "sparkle", 0.8),
    (T.start("His eyes snap open"), "thunk", 0.9),
    (T.start("but in blinding, cosmic fury"), "riser", 0.9),
    (T.start("Between his brows, the third eye unseals"), "boom", 1.0),
    (T.start("A beam of white-hot fire tears"), "slice", 1.0),
    (T.start("Kamadeva is reduced to a pile"), "rumble", 0.9),
    (T.start("Desire is destroyed"), "chime", 0.8),
    (T.start("it must be earned through patience"), "swell", 0.9),
]
MUSIC = dict(style="bells")
