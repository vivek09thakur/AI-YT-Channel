"""story.py - The legend of Neelkanth: Shiva drinking the Halahala poison to save creation."""
import math
from folk2d import *
from folk2d.timeline import Timeline

T = Timeline()
GY = 1560

SHOT_DEFS = [
    ("churning", "The ocean of milk churns..."),
    ("vapor", "Instead, a black vapor billows"),
    ("halahala", "Halahala..."),
    ("terror", "No one can touch it."),
    ("shiva_steps", "Only Shiva steps forward."),
    ("drinking", "he scoops the sizzling venom"),
    ("parvati_rush", "Parvati rushes to his side."),
    ("blue_throat", "The venom stalls,"),
    ("neelkanth", "True strength does not destroy"),
]

_starts = [0] + [T.start(s) for _, s in SHOT_DEFS[1:]]
SHOTS = [(n, _starts[i], _starts[i + 1] if i + 1 < len(_starts) else T.total) for i, (n, _) in enumerate(SHOT_DEFS)]
FLASH_SHOTS = {"halahala", "shiva_steps", "blue_throat", "neelkanth"}

def shot_at(f):
    for n, a, b in SHOTS:
        if a <= f < b: return n, a, b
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
    if f < f0: return
    a = 1.0 if hold is None else clamp(1 - (f - f0 - hold) / 12)
    if a > 0:
        c.text(s, W / 2, y, size, col, INK, 8, scale=max(0.01, pop(f, f0)), alpha=a, par=0.0)

def sub(c, f):
    s, t = T.sub(f)
    if s: c.subtitle(s, t)

# ---------------- SHOTS ----------------

def s_churning(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.15), y=(1180, 1150))
    sky(c, "night")
    stars(c, f, 60, ymax=600)
    moon(c, 880, 420, 80)
    # Mandara mountain in the center of the ocean
    mountain(c, W / 2, 1420, 500, 600, (40, 50, 90), snow=False, par=0.5)
    ocean(c, 1400, f)
    ground(c, GY, (30, 40, 75))
    # Devas on left pulling, Asuras on right
    draw_char(c, 240, GY, 1.25, "indra", act(f, "fight", 1, expr="stern"))
    draw_char(c, 840, GY, 1.3, "demon", act(f, "fight", 2, expr="stern"), flip=True)
    # Giant serpent rope effect
    c.line([(250, 1380), (W / 2, 1360 + 15 * math.sin(f * 0.2)), (830, 1380)], (50, 180, 130), 18)
    title(c, "SAMUDRA MANTHAN", f, 30, 640, 90, GOLD, hold=55)

def s_vapor(c, f, lf, n):
    cam(c, lf, n, (1.05, 1.2), y=(1160, 1120))
    sky(c, "storm")
    ocean(c, 1420, f)
    ground(c, GY, (25, 30, 55))
    mountain(c, W / 2, 1400, 480, 550, (20, 20, 40), snow=False, par=0.6)
    # Dark billowing venom cloud from depths
    t_rise = T.start("Instead, a black vapor")
    p = prog(f, t_rise, t_rise + 40)
    for i in range(5):
        cx = W / 2 + math.sin(f * 0.1 + i) * 60
        cy = 1350 - i * 70 * p
        c.glow(cx, cy, 140 * p, (20, 15, 35), 0.85, 0.9)
        swirl(c, cx, cy, f, 1.2 * p, 0.9, (40, 25, 60))
    draw_char(c, 200, GY, 1.2, "indra", act(f, "shout", 1, expr="shock"))
    draw_char(c, 880, GY, 1.25, "demon", act(f, "cry", 2, expr="shock"), flip=True)

def s_halahala(c, f, lf, n):
    cam(c, lf, n, (1.1, 1.25), y=(1120, 1080), kicks=[(10, 12)])
    sky(c, "fire")
    ground(c, GY, (35, 15, 25))
    fire(c, 220, GY, 1.1, f)
    fire(c, 860, GY, 1.1, f)
    # Pulsing cosmic poison center
    t_h = T.start("Halahala...")
    c.glow(W / 2, 1100, 260, (20, 10, 30), 0.9, 0.9)
    ring_wave(c, W / 2, 1100, f, t_h, 500, (130, 40, 180))
    sparks(c, W / 2, 1100, f, t_h, 24, 8, (200, 100, 255), 280)
    draw_char(c, 240, GY, 1.2, "warrior", act(f, "cry", 3, expr="shock"))
    draw_char(c, 840, GY, 1.3, "demon", act(f, "cry", 4, expr="shock"), flip=True)
    title(c, "HALAHALA", f, t_h + 4, 620, 130, (220, 120, 255), hold=40)

def s_terror(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.12), x=(500, 580), y=(1150, 1130))
    sky(c, "storm")
    hills(c, 1440, 90, (30, 25, 50), 4, 0.5)
    ground(c, GY, (35, 30, 55))
    # Brahma and gods falling back in terror
    draw_char(c, 340, GY, 1.35, "brahma", act(f, "plead", 1, expr="shock"))
    draw_char(c, 680, GY, 1.3, "indra", act(f, "plead", 2, expr="shock"))
    draw_char(c, 920, GY, 1.1, "sage", act(f, "bow", 3, expr="shock"), flip=True)
    for x in (120, 500, 900):
        swirl(c, x, 1200, f, 0.8, 0.8, (50, 20, 60))
    title(c, "NO HOPE", f, T.start("No one can touch it."), 640, 100, (230, 180, 180), hold=40)

def s_shiva_steps(c, f, lf, n):
    cam(c, lf, n, (1.1, 1.25), y=(1130, 1100))
    sky(c, "night")
    stars(c, f, 70, ymax=600)
    moon(c, 240, 480, 80)
    mountain(c, W / 2, 1480, 800, 500, (30, 40, 80), snow=True, par=0.4)
    ground(c, GY, (40, 35, 60))
    mandala(c, W / 2, 1100, 380, f, GOLD, 16, 0.9, 0.2)
    rays_burst(c, W / 2, 1100, f, 90, None, 18, (255, 230, 160, 45), 0.9, 0.3)
    # Calm ascetic Shiva stands tall with trident
    draw_char(c, W / 2, GY, 1.6, "shiva", act(f, "walk", 1, hold="trident", expr="closed"))
    title(c, "SHIVA", f, T.start("Only Shiva steps forward.") + 4, 620, 140, GOLD, hold=50)

def s_drinking(c, f, lf, n):
    cam(c, lf, n, (1.2, 1.4), y=(1100, 1070), kicks=[(T.start("his bare palms") - _starts[5], 10)])
    sky(c, "dusk")
    ground(c, GY, (50, 30, 45))
    t_scoop = T.start("he scoops the sizzling venom")
    t_swallow = T.start("his bare palms and swallows")
    # Shiva drinking posture
    p_pose = "cradle" if f < t_swallow else "hold"
    draw_char(c, W / 2, GY, 1.65, "shiva", act(f, p_pose, 1, expr="stern"))
    # Dark poisonous sizzling sphere in his palms
    bx, by = W / 2, 1180
    c.glow(bx, by, 90, (140, 30, 200), 0.9, 1.0)
    c.ell(bx, by, 32, 32, (30, 10, 40), (160, 60, 220), 4, 1.0)
    sparks(c, bx, by, f, t_scoop, 16, 3, (180, 100, 255), 180)
    if f >= t_swallow:
        ring_wave(c, bx, 1050, f, t_swallow, 350, (120, 50, 220))
    title(c, "THE SACRIFICE", f, t_scoop + 5, 640, 95, (255, 210, 140), hold=45)

def s_parvati_rush(c, f, lf, n):
    cam(c, lf, n, (1.2, 1.35), x=(520, 560), y=(1120, 1090))
    sky(c, "fire")
    ground(c, GY, (55, 30, 45))
    t_neck = T.start("She grasps his neck")
    t_lock = T.start("locking the poison in")
    # Shiva standing while poison starts burning his throat
    draw_char(c, 450, GY, 1.6, "shiva", act(f, "stand", 1, expr="closed"))
    # Parvati rushes close, reaching hands to his neck
    parv_x = lerp(820, 620, ease_out(prog(f, _starts[6], _starts[6] + 25)))
    draw_char(c, parv_x, GY, 1.5, "parvati", act(f, "give" if f >= t_neck else "run", 2, expr="shock"), flip=True)
    # Throat area glowing purple-blue under her hold
    if f >= t_neck:
        c.glow(450, 1040, 110, (80, 140, 255), 0.85, 1.0)
        sparks(c, 450, 1040, f, t_neck, 18, 5, (100, 200, 255), 160)
    if f >= t_lock:
        ring_wave(c, 450, 1040, f, t_lock, 400, (60, 180, 255))
    title(c, "PARVATI", f, _starts[6] + 6, 640, 110, (255, 200, 180), hold=40)

def s_blue_throat(c, f, lf, n):
    cam(c, lf, n, (1.3, 1.5), x=(480, 480), y=(1080, 1060))
    sky(c, "night")
    stars(c, f, 80, ymax=650)
    moon(c, 840, 380, 90)
    ground(c, GY, (35, 30, 55))
    # Intense celestial blue throat glow
    t_blue = T.start("staining his pale throat")
    c.glow(480, 1010, 160, (40, 120, 255), 0.95, 1.0)
    mandala(c, 480, 1010, 320, f, (80, 180, 255), 14, 0.9, 0.25)
    draw_char(c, 480, GY, 1.7, "shiva", act(f, "bless", 1, hold="trident", expr="smile"))
    draw_char(c, 760, GY, 1.45, "parvati", act(f, "namaste", 2, expr="smile"), flip=True)
    if f >= t_blue:
        sparks(c, 480, 1010, f, t_blue, 24, 7, (120, 220, 255), 240)
    title(c, "NEELKANTH", f, t_blue + 4, 630, 130, (130, 210, 255), hold=None)

def s_neelkanth(c, f, lf, n):
    cam(c, lf, n, (1.1, 1.2), y=(1130, 1100))
    sky(c, "heaven")
    stars(c, f, 70, ymax=600)
    sun(c, W / 2, 700, 200, f, True, 0.2)
    mountain(c, W / 2, 1460, 900, 520, (50, 45, 90), snow=True, par=0.4)
    ground(c, GY, (60, 50, 75))
    mandala(c, W / 2, 1120, 440, f, GOLD, 18, 0.9, 0.2)
    rays_burst(c, W / 2, 1120, f, 110, None, 20, (255, 235, 170, 50), 0.9, 0.4)
    # Divine seated Shiva in meditative calm
    draw_char(c, W / 2, GY, 1.6, "shiva", act(f, "meditate", 1, hold="trident", expr="closed"))
    draw_char(c, 180, GY, 1.25, "brahma", act(f, "namaste", 2, expr="smile"))
    draw_char(c, 900, GY, 1.25, "parvati", act(f, "namaste", 3, expr="smile"), flip=True)
    c.glow(W / 2, 1320, 120, (60, 150, 255), 0.9, 1.0)
    t_end = T.start("it bears it alone.")
    title(c, "BEAR IT ALONE", f, t_end + 3, 640, 100, GOLD, hold=None)

FN = dict(
    churning=s_churning,
    vapor=s_vapor,
    halahala=s_halahala,
    terror=s_terror,
    shiva_steps=s_shiva_steps,
    drinking=s_drinking,
    parvati_rush=s_parvati_rush,
    blue_throat=s_blue_throat,
    neelkanth=s_neelkanth,
)

def render_frame(f):
    c = Canvas()
    name, a, b = shot_at(f)
    lf = f - a
    n = b - a
    FN[name](c, f, lf, n)
    c.vignette(0.35)
    if name in FLASH_SHOTS:
        c.flash(0.75 * max(0.0, 1 - lf / 7.0))
    sub(c, f)
    return c.finish()

# ---------------- SOUND ----------------

def _cues():
    C = [
        (0, "swell", 0.8),
        (T.start("The ocean of milk churns..."), "rumble", 0.8),
        (T.start("but immortality does not rise"), "heart", 0.7),
        (T.start("Instead, a black vapor"), "rumble", 0.9),
        (T.start("Halahala..."), "thunk", 1.0),
        (T.start("the deadlist poison in existence"), "dhol", 0.9),
        (T.start("demons, and the very air"), "slice", 0.8),
        (T.start("No one can touch it."), "riser", 0.8),
        (T.start("Even the creators fall back"), "heart", 0.8),
        (T.start("Only Shiva steps forward."), "bell", 1.0),
        (T.start("With a calm gaze,"), "chime", 0.8),
        (T.start("he scoops the sizzling venom"), "whoosh", 0.8),
        (T.start("his bare palms and swallows"), "rumble", 1.0),
        (T.start("Parvati rushes to his side."), "riser", 0.9),
        (T.start("She grasps his neck with"), "thunk", 0.9),
        (T.start("locking the poison in"), "slice", 0.8),
        (T.start("The venom stalls,"), "chime", 0.9),
        (T.start("staining his pale throat"), "sparkle", 1.0),
        (T.start("True strength does not destroy"), "bell", 0.9),
        (T.start("it bears it alone."), "swell", 1.0),
    ]
    return sorted(C)

CUES = _cues()
MUSIC = dict(style="bells", sa=146.83)
