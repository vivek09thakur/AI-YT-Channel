"""story.py - The legend of Bhasmasura, Shiva, and Mohini in folk-art cartoon style."""
import math
from folk2d import *
from folk2d.timeline import Timeline

T = Timeline()
GY = 1560

SHOT_DEFS = [
    ("hook", "Lord Shiva grants an absolute power"),
    ("penance", "A demon named Bhasmasura starves"),
    ("boon", "Pleased by his devotion"),
    ("curse_demand", "The demon asks for a terrifying gift"),
    ("treachery", "Shiva blesses him"),
    ("chase", "The great god flees across the cosmos"),
    ("mohini_appears", "Suddenly, the enchantress Mohini"),
    ("dance_mimic", "Entranced by her beauty"),
    ("fatal_spin", "She spins"),
    ("destruction", "Blinded by lust, the demon copies"),
    ("outro", "Subscribe for a new story every day"),
]

_starts = [0] + [T.start(s) for _, s in SHOT_DEFS[1:]]
SHOTS = [(n, _starts[i], _starts[i + 1] if i + 1 < len(_starts) else T.total) for i, (n, _) in enumerate(SHOT_DEFS)]
FLASH_SHOTS = {"curse_demand", "treachery", "chase", "mohini_appears", "destruction"}

def shot_at(f):
    for n, a, b in SHOTS:
        if a <= f < b: return n, a, b
    return SHOTS[-1]

def cam(c, lf, n, z=(1.0, 1.0), x=(W / 2, W / 2), y=(1130, 1130), roll=0.0, kicks=()):
    p = smooth(lf / max(1, n)); creep = lf * 0.0004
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
        c.text(s, W / 2, y, size, col, INK, 8, scale=max(0.01, pop(f, f0)), alpha=a)

def talk(f, a, b):
    return 0.5 * abs(math.sin(f * 0.6)) if a <= f < b else 0.0

def sub(c, f):
    s, t = T.sub(f)
    if s: c.subtitle(s, t)

# ---------------- Shot functions ----------------

def s_hook(c, f, lf, n):
    t_prey = T.start("and instantly becomes its first prey")
    cam(c, lf, n, (1.0, 1.15), y=(1130, 1110), kicks=[(t_prey - _starts[0], 12)])
    sky(c, "fire" if f >= t_prey else "night")
    stars(c, f, 60, ymax=600)
    hills(c, 1440, 120, (60, 30, 70), 5, 0.45)
    ground(c, GY, (80, 45, 55))
    if f < t_prey:
        rays_burst(c, 340, 1120, f, 80, None, 16, (255, 230, 150, 50), 0.9, 0.4)
        draw_char(c, 340, GY, 1.45, "shiva", act(f, "bless", 1, hold="trident", expr="smile"))
        draw_char(c, 760, GY, 1.4, "demon", act(f, "namaste", 2, expr="stern"), flip=True)
        title(c, "THE BOON", f, _starts[0] + 6, 620, 120, GOLD, hold=50)
    else:
        fire(c, 740, GY - 100, 0.8, f)
        draw_char(c, 300, GY, 1.4, "shiva", act(f, "run", 1, hold="trident", expr="shock"))
        draw_char(c, 760, GY, 1.5, "demon", act(f, "strike", 2, expr="stern", armR=(30, 20)), flip=True)
        c.glow(700, 1260, 100, (255, 120, 30), 0.8, 1.0)
        sparks(c, 700, 1260, f, t_prey, 16, 4, (255, 180, 50), 200)
        title(c, "HUNTED GOD", f, t_prey + 4, 620, 110, (255, 90, 90), hold=45)

def s_penance(c, f, lf, n):
    cam(c, lf, n, (1.05, 1.15), y=(1130, 1100))
    sky(c, "dusk")
    mountain(c, 540, 1500, 1000, 500, (50, 40, 90), True, 0.35)
    hills(c, 1450, 100, (80, 50, 90), 4, 0.5)
    ground(c, GY, (100, 60, 70))
    fire(c, 540, GY, 1.1, f)
    draw_char(c, 540, GY, 1.35, "demon", act(f, "meditate", 3, expr="closed"))
    title(c, "BHASMASURA", f, _starts[1] + 8, 620, 120, (255, 200, 120), hold=60)

def s_boon(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.12), x=(500, 540), y=(1130, 1110))
    sky(c, "heaven")
    rays_burst(c, 340, 1100, f, 90, None, 18, (255, 240, 170, 60), 0.9, 0.5)
    hills(c, 1440, 110, (70, 70, 130), 5, 0.45)
    ground(c, GY, (110, 80, 110))
    draw_char(c, 340, GY, 1.45, "shiva", act(f, "bless", 1, hold="trident", expr="smile", mouth=talk(f, _starts[2], T.end("Pleased by his devotion, Shiva offers any boon."))))
    draw_char(c, 760, GY, 1.25, "demon", act(f, "kneel", 2, expr="smile"), flip=True)
    mandala(c, 340, 1100, 360, f, GOLD, 14, 0.9, 0.3)
    title(c, "SHIVA APPEARS", f, _starts[2] + 6, 620, 100, GOLD, hold=50)

def s_curse_demand(c, f, lf, n):
    t_touch = T.start("whoever he touches on the crown")
    t_ash = T.start("of the head must burn to ash")
    cam(c, lf, n, (1.1, 1.25), y=(1100, 1080), kicks=[(t_ash - _starts[3], 14)])
    sky(c, "fire" if f >= t_ash else "storm")
    hills(c, 1420, 120, (50, 25, 55), 7, 0.45)
    ground(c, GY, (75, 40, 50))
    draw_char(c, 540, GY, 1.55, "demon", act(f, "shout" if f >= t_ash else "point", 3, expr="stern", mouth=talk(f, _starts[3], T.end("of the head must burn to ash."))))
    c.glow(660, 1140, 120 if f < t_ash else 220, (255, 100, 30), 0.8, 1.0)
    sparks(c, 660, 1140, f, t_touch, 20, 5, (255, 180, 70), 220)
    if f < t_ash:
        title(c, "FATAL TOUCH", f, t_touch + 4, 620, 115, (255, 140, 70), hold=40)
    else:
        ring_wave(c, 660, 1140, f, t_ash, 500, (255, 140, 50))
        title(c, "BURN TO ASH", f, t_ash + 4, 620, 130, (255, 80, 80))

def s_treachery(c, f, lf, n):
    t_greed = T.start("But the demon's eyes flare with greed")
    t_test = T.start("To test the curse and claim heaven")
    t_lunge = T.start("he lunges to touch Shiva himself!")
    cam(c, lf, n, (1.05, 1.25), x=(W / 2, 460), y=(1130, 1090), kicks=[(t_lunge - _starts[4], 15)])
    sky(c, "storm" if f >= t_greed else "heaven")
    hills(c, 1430, 120, (60, 35, 75), 6, 0.45)
    ground(c, GY, (85, 45, 60))
    if f < t_greed:
        draw_char(c, 340, GY, 1.45, "shiva", act(f, "bless", 1, hold="trident", expr="smile"))
        draw_char(c, 740, GY, 1.35, "demon", act(f, "namaste", 2, expr="smile"), flip=True)
    elif f < t_lunge:
        draw_char(c, 340, GY, 1.45, "shiva", act(f, "stand", 1, hold="trident", expr="shock"))
        draw_char(c, 740, GY, 1.45, "demon", act(f, "hips", 2, expr="stern"), flip=True)
        c.glow(680, 1200, 130, (255, 80, 30), 0.9, 1.0)
        title(c, "GREED FLARES", f, t_greed + 4, 620, 110, (255, 120, 80), hold=45)
    else:
        draw_char(c, 240, GY, 1.4, "shiva", act(f, "run", 1, hold="trident", expr="shock"))
        draw_char(c, 620, GY, 1.5, "demon", act(f, "strike", 2, expr="stern", armR=(40, 20)), flip=True)
        c.glow(540, 1150, 200, (255, 90, 20), 0.9, 1.0)
        lightning(c, 620, 80, 950, f, t_lunge, 4)
        title(c, "DEADLY LUNGE", f, t_lunge + 4, 620, 120, (255, 70, 70))

def s_chase(c, f, lf, n):
    t_hunted = T.start("hunted by his own mercy")
    cam(c, lf, n, (1.0, 1.15), x=(W / 2, 580), y=(1130, 1110), kicks=[(t_hunted - _starts[5], 10)])
    sky(c, "storm")
    stars(c, f, 50, ymax=600)
    mountain(c, 300, 1500, 900, 520, (40, 30, 70), True, 0.35)
    mountain(c, 900, 1520, 800, 440, (50, 35, 80), True, 0.4)
    hills(c, 1460, 120, (55, 30, 65), 7, 0.5)
    ground(c, GY, (70, 40, 50))
    p = prog(lf, 0, n)
    sx = lerp(180, 420, p)
    dx = lerp(560, 820, p)
    draw_char(c, sx, GY, 1.4, "shiva", act(f, "run", 1, hold="trident", expr="shock"))
    draw_char(c, dx, GY, 1.45, "demon", act(f, "run", 2, expr="stern", armR=(35, 20)))
    c.glow(dx - 50, 1200, 140, (255, 100, 30), 0.8, 1.0)
    sparks(c, dx - 50, 1200, f, _starts[5] + 15, 14, 3, (255, 160, 50), 180)
    if f >= t_hunted:
        title(c, "HUNTED GOD", f, t_hunted + 4, 620, 120, (255, 110, 110), hold=40)

def s_mohini_appears(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.18), x=(W / 2, 540), y=(1130, 1100))
    sky(c, "heaven")
    sun(c, W / 2, 540, 140, f, True, 0.2)
    hills(c, 1420, 110, (70, 110, 160), 6, 0.45)
    tree(c, 120, GY, 1.1, 0.9)
    tree(c, 960, GY, 1.1, 0.9)
    ground(c, GY, (90, 140, 100))
    rays_burst(c, 540, 1100, f, 100, None, 20, (255, 230, 170, 65), 0.9, 0.4)
    mandala(c, 540, 1100, 400, f, GOLD, 16, 0.9, 0.25)
    draw_char(c, 540, GY, 1.5, "woman", act(f, "namaste", 4, expr="smile", hold="lotus"))
    sparks(c, 540, 1100, f, _starts[6] + 8, 24, 7, (255, 240, 180), 260)
    title(c, "MOHINI", f, _starts[6] + 8, 620, 150, GOLD, hold=55)

def s_dance_mimic(c, f, lf, n):
    t_forgets = T.start("Bhasmasura forgets the chase")
    t_mirror = T.start("and mirrors her every dance move")
    cam(c, lf, n, (1.05, 1.15), y=(1130, 1110))
    sky(c, "dawn")
    hills(c, 1430, 100, (110, 130, 170), 5, 0.45)
    tree(c, 80, GY, 1.0, 0.9)
    ground(c, GY, (120, 140, 100))
    draw_char(c, 360, GY, 1.45, "woman", act(f, "hips" if f < t_mirror else "wave", 4, expr="smile"))
    draw_char(c, 740, GY, 1.4, "demon", act(f, "stand" if f < t_forgets else "wave", 2, expr="shock" if f < t_forgets else "smile"), flip=True)
    c.glow(700, 1200, 80, (255, 120, 40), 0.5, 1.0)
    if f >= t_mirror:
        title(c, "THE DANCE", f, t_mirror + 4, 620, 130, (255, 220, 140), hold=45)

def s_fatal_spin(c, f, lf, n):
    t_leaps = T.start("She leaps")
    t_rests = T.start("Then Mohini rests")
    t_head = T.start("her hand gently upon her own head")
    cam(c, lf, n, (1.1, 1.25), y=(1120, 1090))
    sky(c, "dusk")
    hills(c, 1440, 110, (120, 80, 120), 6, 0.45)
    ground(c, GY, (110, 80, 80))
    if f < t_leaps:
        draw_char(c, 360, GY, 1.45, "woman", act(f, "raise", 4, expr="smile"))
        draw_char(c, 740, GY, 1.4, "demon", act(f, "raise", 2, expr="smile"), flip=True)
        title(c, "SPIN", f, _starts[8] + 2, 620, 120, GOLD, hold=25)
    elif f < t_rests:
        draw_char(c, 360, GY - 40, 1.45, "woman", act(f, "fly", 4, expr="smile"))
        draw_char(c, 740, GY - 40, 1.4, "demon", act(f, "fly", 2, expr="smile"), flip=True)
        title(c, "LEAP", f, t_leaps + 2, 620, 120, (255, 200, 130), hold=25)
    else:
        draw_char(c, 360, GY, 1.45, "woman", act(f, "stand", 4, expr="smile", armR=(75, 45)))
        draw_char(c, 740, GY, 1.4, "demon", act(f, "think", 2, expr="neutral"), flip=True)
        c.glow(360, 940, 90, GOLD, 0.7, 1.0)
        title(c, "HAND ON HEAD", f, t_head + 2, 620, 105, (255, 240, 160), hold=45)

def s_destruction(c, f, lf, n):
    t_ash = T.start("and burns himself to cinder")
    cam(c, lf, n, (1.15, 1.35), x=(W / 2, 620), y=(1110, 1080), kicks=[(t_ash - _starts[9], 18)])
    sky(c, "fire" if f >= t_ash else "storm")
    hills(c, 1430, 120, (60, 30, 60), 8, 0.45)
    ground(c, GY, (80, 45, 50))
    draw_char(c, 280, GY, 1.35, "woman", act(f, "bless", 4, expr="smile"))
    if f < t_ash:
        draw_char(c, 680, GY, 1.45, "demon", act(f, "stand", 2, expr="shock", armR=(75, 45)), flip=True)
        c.glow(680, 960, 160, (255, 120, 30), 0.9, 1.0)
        sparks(c, 680, 960, f, _starts[9] + 10, 18, 5, (255, 200, 60), 200)
    else:
        fire(c, 680, GY, 1.5, f)
        ring_wave(c, 680, 1100, f, t_ash, 700, (255, 150, 50))
        sparks(c, 680, 1100, f, t_ash, 36, 11, (255, 220, 100), 380)
        title(c, "BURNED TO ASH", f, t_ash + 4, 620, 115, (255, 90, 80))

def s_outro(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.08), y=(1120, 1130))
    sky(c, "dusk")
    sun(c, W / 2, 700, 180, f, True, 0.2)
    stars(c, f, 60, ymax=600)
    hills(c, 1440, 110, (90, 50, 110), 6, 0.5)
    ground(c, GY, (100, 60, 70))
    mandala(c, W / 2, 1100, 420, f, GOLD, 16, 0.9, 0.25)
    draw_char(c, 320, GY, 1.45, "shiva", act(f, "bless", 1, hold="trident", expr="smile"))
    draw_char(c, 760, GY, 1.4, "vishnu", act(f, "bless", 5, hold="chakra", expr="smile"), flip=True)
    title(c, "DHARMA PREVAILS", f, _starts[10] + 4, 620, 95, GOLD)
    follow_button(c, W / 2, 1750, prog(f, _starts[10] + 15, T.total - 10))

FN = dict(
    hook=s_hook,
    penance=s_penance,
    boon=s_boon,
    curse_demand=s_curse_demand,
    treachery=s_treachery,
    chase=s_chase,
    mohini_appears=s_mohini_appears,
    dance_mimic=s_dance_mimic,
    fatal_spin=s_fatal_spin,
    destruction=s_destruction,
    outro=s_outro,
)

def render_frame(f):
    c = Canvas()
    name, a, b = shot_at(f)
    lf = f - a
    n = b - a
    FN[name](c, f, lf, n)
    c.vignette(0.35)
    if name in FLASH_SHOTS:
        c.flash(0.85 * max(0.0, 1 - lf / 6.0))
    sub(c, f)
    return c.finish()

# ---------------- Sound cues ----------------
def _cues():
    C = [
        (T.start("Lord Shiva grants an absolute power"), "bell", 0.9),
        (T.start("and instantly becomes its first prey"), "thunk", 1.0),
        (T.start("A demon named Bhasmasura starves"), "rumble", 0.8),
        (T.start("Pleased by his devotion"), "chime", 0.9),
        (T.start("The demon asks for a terrifying gift"), "swell", 0.7),
        (T.start("whoever he touches on the crown"), "riser", 0.8),
        (T.start("of the head must burn to ash"), "rumble", 1.0),
        (T.start("Shiva blesses him"), "bell", 0.8),
        (T.start("But the demon's eyes flare with greed"), "heart", 0.8),
        (T.start("he lunges to touch Shiva himself!"), "slice", 1.0),
        (T.start("The great god flees across the cosmos"), "whoosh", 0.9),
        (T.start("hunted by his own mercy"), "dhol", 0.9),
        (T.start("Suddenly, the enchantress Mohini"), "sparkle", 1.0),
        (T.start("Entranced by her beauty"), "chime", 0.8),
        (T.start("Bhasmasura forgets the chase"), "pop", 0.7),
        (T.start("and mirrors her every dance move"), "bell", 0.7),
        (T.start("She spins"), "whoosh", 0.7),
        (T.start("She leaps"), "whoosh", 0.8),
        (T.start("Then Mohini rests"), "heart", 0.8),
        (T.start("Blinded by lust, the demon copies"), "riser", 0.9),
        (T.start("and burns himself to cinder"), "thunk", 1.0),
        (T.start("and burns himself to cinder") + 4, "slice", 0.9),
        (T.start("Subscribe for a new story every day"), "chime", 0.9),
    ]
    return sorted(C)

CUES = _cues()
MUSIC = dict(style="bells")
