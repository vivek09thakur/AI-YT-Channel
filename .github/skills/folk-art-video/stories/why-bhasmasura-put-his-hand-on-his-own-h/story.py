"""story.py - The legend of Bhasmasura, Shiva's boon, and Mohini's dance."""
import math
from folk2d import *
from folk2d.timeline import Timeline

T = Timeline()
GY = 1560

SHOT_DEFS = [
    ("intro", "He asks for the power to turn anyone"),
    ("penance", "The demon Bhasmasura spends decades"),
    ("boon", "Whatever head he touches must burn to dust"),
    ("chase", "Instantly, the demon laughs and lunges"),
    ("mohini", "Then, a woman steps into the path"),
    ("dance", "Mesmerized, Bhasmasura matches her every step"),
    ("trick", "until Mohini rests"),
    ("ash", "A flash of blinding flame"),
]

_starts = [0] + [T.start(s) for _, s in SHOT_DEFS[1:]]
SHOTS = [(n, _starts[i], _starts[i + 1] if i + 1 < len(_starts) else T.total) for i, (n, _) in enumerate(SHOT_DEFS)]
FLASH_SHOTS = {"boon", "chase", "mohini", "ash"}

def shot_at(f):
    for n, a, b in SHOTS:
        if a <= f < b:
            return n, a, b
    return SHOTS[-1]

def cam(c, lf, n, z=(1.0, 1.0), x=(W / 2, W / 2), y=(1130, 1130), roll=0.0, kicks=()):
    p = smooth(lf / max(1, n))
    creep = lf * 0.0004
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
    a = 1.0 if hold is None else clamp(1 - (f - f0 - hold) / 12)
    if a > 0:
        c.text(s, W / 2, y, size, col, INK, 8, scale=max(0.01, pop(f, f0)), alpha=a)

def sub(c, f):
    s, t = T.sub(f)
    if s:
        c.subtitle(s, t)

# ---------------- Shot functions ----------------

def s_intro(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.12), y=(1140, 1100))
    sky(c, "fire")
    hills(c, 1420, 120, (80, 25, 30), 4, 0.4)
    ground(c, GY, (70, 30, 35))
    fire(c, 180, GY, 0.8, f)
    fire(c, 900, GY, 0.8, f)

    t_ash = T.start("to ash with a single touch")
    t_shi = T.start("and Shiva grants it")

    draw_char(c, 320, GY, 1.35, "demon", act(f, "point" if f < t_ash else "hips", 1, expr="stern"))
    draw_char(c, 760, GY, 1.45, "shiva", act(f, "stand" if f < t_shi else "bless", 2, hold="trident", expr="smile"), flip=True)

    if t_ash <= f < t_shi:
        c.glow(440, 1180, 140, (255, 180, 80), 0.7, 1.0)
        sparks(c, 440, 1180, f, t_ash, 18, 5, (255, 200, 100), 220)
        title(c, "ASH TOUCH", f, t_ash, 640, 105, (255, 160, 100), hold=35)

    if f >= t_shi:
        rays_burst(c, 760, 1120, f, 80, None, 14, (255, 230, 160, 60), 0.9, 0.5)
        title(c, "THE BOON", f, t_shi, 640, 110, GOLD, hold=30)

def s_penance(c, f, lf, n):
    t_app = T.start("When Shiva appears")
    t_dem = T.start("the demon demands absolute death")
    cam(c, lf, n, (1.05, 1.18), x=(W / 2, 580), y=(1160, 1120))
    sky(c, "night" if f < t_app else "dawn")
    mountain(c, 300, 1500, 900, 520, (50, 40, 80), True, 0.35)
    hills(c, 1440, 100, (60, 45, 90), 3, 0.5)
    ground(c, GY, (85, 55, 75))

    for x in (200, 520, 840):
        fire(c, x, GY, 0.7, f)

    if f < t_app:
        draw_char(c, 540, GY, 1.3, "demon", act(f, "meditate", 3, expr="closed"))
        title(c, "PENANCE", f, _starts[1] + 10, 630, 120, (255, 180, 90), hold=60)
    else:
        k = pop(f, t_app, 12)
        draw_char(c, 340, GY, 1.3, "demon", act(f, "kneel" if f < t_dem else "raise", 4, expr="stern"))
        draw_char(c, 780, GY, 1.45 * k, "shiva", act(f, "bless", 5, hold="trident", expr="smile"), flip=True) if k > 0.05 else None
        rays_burst(c, 780, 1100, f, 90, None, 16, (255, 240, 180, 60), 0.9, 0.5)
        if f >= t_dem:
            title(c, "DEADLY WISH", f, t_dem, 640, 95, (255, 110, 110), hold=45)

def s_boon(c, f, lf, n):
    t_nod = T.start("Shiva nods")
    t_giv = T.start("The boon is given")
    cam(c, lf, n, (1.1, 1.25), y=(1120, 1100))
    sky(c, "dusk")
    mandala(c, 720, 1100, 420, f, GOLD, 16, 0.9, 0.25)
    hills(c, 1440, 110, (90, 50, 80), 5, 0.45)
    ground(c, GY, (100, 60, 65))

    draw_char(c, 360, GY, 1.35, "demon", act(f, "plead" if f < t_nod else "raise", 6, expr="stern"))
    draw_char(c, 760, GY, 1.5, "shiva", act(f, "bless", 7, hold="trident", expr="smile"), flip=True)

    if f >= t_nod:
        c.glow(560, 1220, 150, (255, 220, 140), 0.6, 1.0)
        ring_wave(c, 760, 1120, f, t_nod, 450, GOLD)

    if f >= t_giv:
        sparks(c, 560, 1200, f, t_giv, 24, 7, (255, 210, 110), 260)
        title(c, "BOON GRANTED", f, t_giv, 630, 95, GOLD, hold=35)

def s_chase(c, f, lf, n):
    t_flee = T.start("Shiva flees")
    t_pur = T.start("pursued through mountains")
    t_ter = T.start("the terror of his own generosity")
    cam(c, lf, n, (1.0, 1.15), x=(500, 620), kicks=[(0, 12)])
    sky(c, "storm")
    lightning(c, 320, 80, 950, f, _starts[3] + 8, 3)
    mountain(c, 500, 1500, 950, 580, (40, 30, 65), True, 0.3)
    hills(c, 1420, 120, (50, 35, 70), 8, 0.5)
    ground(c, GY, (75, 45, 60))

    q = prog(f, _starts[3], SHOTS[3][2])
    sx = lerp(680, 880, q)
    dx = lerp(220, 480, q)

    draw_char(c, sx, GY, 1.4, "shiva", act(f, "run", 8, hold="trident", expr="stern"), flip=False)
    draw_char(c, dx, GY, 1.45, "demon", act(f, "run", 9, hold="torch", expr="stern"), flip=False)

    if f < t_flee:
        title(c, "TREACHERY", f, _starts[3] + 4, 630, 105, (255, 100, 90), hold=40)
    elif f >= t_pur and f < t_ter:
        title(c, "THE CHASE", f, t_pur, 640, 110, (255, 200, 120), hold=40)

def s_mohini(c, f, lf, n):
    t_name = T.start("Her name is Mohini")
    t_vish = T.start("Vishnu in disguise")
    cam(c, lf, n, (1.05, 1.2), x=(W / 2, 540), y=(1130, 1090))
    sky(c, "heaven")
    rays_burst(c, 640, 1120, f, 90, None, 18, (255, 240, 180, 60), 0.9, 0.4)
    hills(c, 1430, 110, (70, 90, 120), 4, 0.45)
    ground(c, GY, (130, 110, 80))
    tree(c, 120, GY, 1.15, 0.9)
    tree(c, 980, GY, 1.15, 0.9)

    draw_char(c, 260, GY, 1.35, "demon", act(f, "stand" if f < t_name else "stand", 10, expr="stern"))
    draw_char(c, 680, GY, 1.45, "radha", act(f, "wave" if f < t_vish else "stand", 11, expr="smile"), flip=True)

    if f < t_name:
        title(c, "AN ENCHANTRESS", f, _starts[4] + 6, 640, 90, (255, 230, 170), hold=40)
    elif f >= t_name and f < t_vish:
        mandala(c, 680, 1120, 380, f, GOLD, 14, 0.9, 0.25)
        title(c, "MOHINI", f, t_name, 640, 130, (255, 200, 220), hold=35)
    else:
        mandala(c, 680, 1120, 440, f, (255, 220, 140), 16, 0.9, 0.3)
        title(c, "AVATAR", f, t_vish, 640, 115, GOLD, hold=45)

def s_dance(c, f, lf, n):
    t_lost = T.start("lost in rhythm and desire")
    t_spin = T.start("Faster they spin")
    cam(c, lf, n, (1.1, 1.25), y=(1140, 1100), roll=1.2 * math.sin(lf * 0.08))
    sky(c, "dusk")
    mandala(c, W / 2, 1150, 480, f, (255, 210, 140), 20, 0.85, 0.35)
    hills(c, 1440, 100, (110, 60, 90), 6, 0.45)
    ground(c, GY, (140, 90, 80))

    bounce = 18 * math.sin(lf * 0.35)
    draw_char(c, 360, GY + bounce, 1.35, "demon", act(f, "wave", 12, expr="smile"))
    draw_char(c, 720, GY - bounce, 1.4, "radha", act(f, "wave", 13, expr="smile"), flip=True)

    if f < t_lost:
        title(c, "HYPNOTIC DANCE", f, _starts[5] + 6, 630, 95, (255, 220, 160), hold=50)
    elif f < t_spin:
        title(c, "MESMERIZED", f, t_lost, 630, 110, (255, 180, 200), hold=40)
    else:
        title(c, "FASTER", f, t_spin, 630, 125, (255, 240, 150), hold=40)

def s_trick(c, f, lf, n):
    t_crown = T.start("her hand delicately upon her own crown")
    t_copy = T.start("Without thinking")
    cam(c, lf, n, (1.15, 1.32), x=(W / 2, 540), y=(1130, 1100))
    sky(c, "night")
    stars(c, f, 60, ymax=600)
    moon(c, 880, 430, 75)
    hills(c, 1440, 110, (50, 45, 90), 5, 0.45)
    ground(c, GY, (85, 60, 80))

    mohini_crown = f >= t_crown
    draw_char(c, 720, GY, 1.45, "radha", act(f, "raise" if mohini_crown else "wave", 14, expr="smile"), flip=True)

    if f < t_copy:
        draw_char(c, 340, GY, 1.35, "demon", act(f, "wave", 15, expr="smile"))
    else:
        draw_char(c, 340, GY, 1.35, "demon", act(f, "raise", 16, expr="stern"))
        c.glow(340, 980, 140, (255, 120, 60), 0.7, 1.0)
        sparks(c, 340, 980, f, t_copy, 16, 6, (255, 160, 90), 200)

    if f < t_crown:
        title(c, "THE TRAP", f, _starts[6] + 4, 630, 110, (255, 200, 120), hold=30)
    elif f < t_copy:
        title(c, "HAND ON CROWN", f, t_crown, 640, 90, GOLD, hold=35)
    else:
        title(c, "FATAL TOUCH", f, t_copy, 630, 105, (255, 100, 90), hold=40)

def s_ash(c, f, lf, n):
    t_ash_rem = T.start("and only ash remains")
    t_greed = T.start("Greed always burns the hand")
    cam(c, lf, n, (1.05, 1.15), y=(1140, 1110), kicks=[(0, 16)])
    sky(c, "fire" if f < t_ash_rem else "dusk")
    hills(c, 1440, 110, (70, 35, 50), 6, 0.45)
    ground(c, GY, (70, 45, 55))

    if f < t_ash_rem:
        ring_wave(c, 340, 1200, f, _starts[7], 600, (255, 160, 80))
        sparks(c, 340, 1200, f, _starts[7], 35, 12, (255, 220, 110), 340)
        draw_char(c, 740, GY, 1.45, "radha", act(f, "bless", 17, expr="smile"), flip=True)
        title(c, "IN FLAMES", f, _starts[7] + 4, 630, 120, (255, 120, 80), hold=40)
    else:
        c.ell(340, GY - 10, 130, 45, (130, 130, 135), INK, 4)
        c.ell(340, GY - 25, 90, 35, (170, 170, 175), INK, 3)
        c.dots([(310, GY - 45), (350, GY - 50), (370, GY - 30)], 10, (190, 190, 195))

        draw_char(c, 740, GY, 1.45, "vishnu", act(f, "bless", 18, hold="chakra", expr="smile"), flip=True)
        rays_burst(c, 740, 1100, f, 80, None, 16, (255, 230, 160, 60), 0.9, 0.4)

        if f < t_greed:
            title(c, "ONLY ASH", f, t_ash_rem, 640, 115, (220, 220, 225), hold=40)
        else:
            title(c, "DHARMA PREVAILS", f, t_greed, 640, 85, GOLD)

    if f >= T.total - 70:
        follow_button(c, W / 2, 1740, prog(f, T.total - 70, T.total - 10))

FN = dict(
    intro=s_intro,
    penance=s_penance,
    boon=s_boon,
    chase=s_chase,
    mohini=s_mohini,
    dance=s_dance,
    trick=s_trick,
    ash=s_ash,
)

def render_frame(f):
    c = Canvas()
    name, a, b = shot_at(f)
    lf = f - a
    n = b - a
    FN[name](c, f, lf, n)
    c.vignette(0.36)
    if name in FLASH_SHOTS:
        c.flash(0.8 * max(0.0, 1 - lf / 7.0))
    sub(c, f)
    return c.finish()

# ---------------- Sound cues ----------------

def _cues():
    C = [
        (0, "swell", 0.8),
        (T.start("to ash with a single touch"), "thunk", 0.9),
        (T.start("and Shiva grants it"), "chime", 0.8),
        (T.start("The demon Bhasmasura spends decades"), "bell", 0.7),
        (T.start("When Shiva appears"), "sparkle", 0.9),
        (T.start("the demon demands absolute death"), "rumble", 0.8),
        (T.start("Whatever head he touches must burn to dust"), "dhol", 0.9),
        (T.start("Shiva nods"), "bell", 0.8),
        (T.start("The boon is given"), "swell", 0.9),
        (T.start("Instantly, the demon laughs and lunges"), "thunk", 1.0),
        (T.start("Shiva flees"), "whoosh", 0.9),
        (T.start("pursued through mountains and skies by"), "rumble", 0.8),
        (T.start("Then, a woman steps into the path"), "sparkle", 1.0),
        (T.start("Her name is Mohini"), "chime", 0.9),
        (T.start("Vishnu in disguise, radiant and smiling"), "swell", 0.9),
        (T.start("She does not fight"), "pop", 0.7),
        (T.start("She dances, moving with hypnotic, fluid grace"), "bell", 0.8),
        (T.start("Mesmerized, Bhasmasura matches her every step"), "dhol", 0.7),
        (T.start("Faster they spin, mirror to mirror"), "whoosh", 0.8),
        (T.start("until Mohini rests"), "chime", 0.8),
        (T.start("her hand delicately upon her own crown"), "sparkle", 0.9),
        (T.start("Without thinking, the demon copies her"), "riser", 0.9),
        (T.start("A flash of blinding flame"), "slice", 1.0),
        (T.start("A flash of blinding flame") + 4, "thunk", 1.0),
        (T.start("and only ash remains"), "heart", 0.8),
        (T.start("Greed always burns the hand that holds it"), "chime", 1.0),
    ]
    return sorted(C)

CUES = _cues()
MUSIC = dict(style="bells", sa=146.83)
