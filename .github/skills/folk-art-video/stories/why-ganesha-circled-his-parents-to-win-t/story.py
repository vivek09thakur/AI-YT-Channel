"""story.py - Why Ganesha Circled His Parents to Win the Universe."""
import math
from folk2d import *
from folk2d.timeline import Timeline

T = Timeline()
GY = 1560

SHOT_DEFS = [
    ("challenge", "Two divine brothers are offered"),
    ("kartikeya_flight", "Kartikeya does not hesitate."),
    ("ganesha_dilemma", "Ganesha looks down at"),
    ("wisdom_realized", "He cannot win with speed."),
    ("circumambulation", "He bows before his parents"),
    ("return_kartikeya", "When Kartikeya returns,"),
    ("universe_truth", "to a child,"),
]

_starts = [0] + [T.start(s) for _, s in SHOT_DEFS[1:]]
SHOTS = [(n, _starts[i], _starts[i + 1] if i + 1 < len(_starts) else T.total) for i, (n, _) in enumerate(SHOT_DEFS)]
FLASH_SHOTS = {"challenge", "kartikeya_flight", "ganesha_dilemma", "circumambulation", "return_kartikeya", "universe_truth"}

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

def title(c, s, f, f0, y=650, size=100, col=GOLD, hold=None):
    if f < f0: return
    a = 1.0 if hold is None else clamp(1 - (f - f0 - hold) / 12)
    if a > 0:
        c.text(s, W / 2, y, size, col, INK, 8, scale=max(0.01, pop(f, f0)), alpha=a, par=0)

def sub(c, f):
    s, t = T.sub(f)
    if s: c.subtitle(s, t)

def golden_mango(c, x, y, s=1.0, f=0, par=1.0):
    c.glow(x, y, 60 * s, GOLD, 0.7 + 0.2 * math.sin(f * 0.1), par)
    c.ell(x, y, 26 * s, 34 * s, (255, 195, 25), INK, 4, par)
    c.arc(x - 6 * s, y - 10 * s, 12 * s, 20 * s, 0.2, 2.8, (255, 235, 120), 5, par)
    c.poly([(x, y - 32 * s), (x + 14 * s, y - 48 * s), (x + 4 * s, y - 30 * s)], (60, 150, 60), INK, 3, par)

# ---------------- Shot Functions ----------------

def s_challenge(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.1), y=(1100, 1120))
    sky(c, "dawn")
    mountain(c, 240, 1500, 700, 560, (190, 205, 235), True, 0.3)
    mountain(c, 840, 1500, 800, 620, (170, 190, 225), True, 0.35)
    hills(c, 1480, 100, (120, 140, 190), 2, 0.45)
    ground(c, GY, (135, 150, 175))
    
    t_fruit = T.start("a golden fruit of supreme wisdom.")
    t_circle = T.start("the universe first can taste it.")
    
    mandala(c, 540, 1050, 280, f, GOLD, 14, 0.9, 0.2)
    draw_char(c, 460, GY, 1.25, "shiva", act(f, "bless", 1, hold="trident", expr="smile"))
    draw_char(c, 620, GY, 1.2, "parvati", act(f, "give", 2, expr="smile"), flip=True)
    draw_char(c, 180, GY, 1.25, "ganesha", act(f, "namaste" if f < t_fruit else "stand", 3, expr="smile"))
    draw_char(c, 900, GY, 1.3, "kartikeya", act(f, "hips" if f < t_circle else "raise", 4, hold="spear", expr="stern"), flip=True)
    
    golden_mango(c, 540, 1140, 1.2, f)
    if f >= t_fruit:
        title(c, "THE DIVINE FRUIT", f, t_fruit + 4, 620, 84, GOLD, hold=50)
    if f >= t_circle:
        ring_wave(c, 540, 1140, f, t_circle, 650, GOLD)

def s_kartikeya_flight(c, f, lf, n):
    t_blaze = T.start("and blazes across the cosmos,")
    t_stars = T.start("racing past stars and oceans")
    t_speed = T.start("at the speed of thought.")
    
    cam(c, lf, n, (1.05, 1.22), y=(1050, 950), kicks=[(t_blaze - _starts[1], 12)])
    sky(c, "night")
    stars(c, f, 140)
    sun(c, 920, 500, 110, f, True, 0.2)
    ocean(c, 1540, f, 0.8)
    
    q = prog(f, _starts[1], T.end("at the speed of thought."))
    kx = lerp(120, 960, q)
    ky = 1100 - 180 * math.sin(q * math.pi * 2)
    
    rays_burst(c, kx, ky - 60, f, 80, 260, 16, (100, 220, 255, 60), 0.95, 0.8)
    draw_animal(c, "peacock", kx, ky, 1.15, f, flip=False)
    draw_char(c, kx - 20, ky - 60, 1.15, "kartikeya", act(f, "fly", 1, hold="spear", expr="stern"))
    
    if f >= t_blaze:
        sparks(c, kx - 80, ky - 40, f, f - 2, 8, 3, (120, 230, 255), 140)
    if f >= t_stars:
        title(c, "ACROSS COSMOS", f, t_stars + 2, 600, 80, (150, 230, 255), hold=45)
    if f >= t_speed:
        ring_wave(c, kx, ky, f, t_speed, 500, (130, 220, 255))

def s_ganesha_dilemma(c, f, lf, n):
    t_belly = T.start("his heavy belly and his tiny mount...")
    t_mouse = T.start("a humble mouse.")
    t_impos = T.start("A physical race across creation is impossible.")
    
    cam(c, lf, n, (1.2, 1.35), x=(W / 2, 510), y=(1180, 1220))
    sky(c, "dawn")
    mountain(c, 540, 1500, 950, 580, (190, 205, 230), True, 0.35)
    ground(c, GY, (140, 150, 175))
    
    draw_char(c, 460, GY, 1.45, "ganesha", act(f, "think" if f < t_impos else "bow", 1, expr="sad" if f < t_impos else "closed"))
    draw_animal(c, "mouse", 680, GY, 0.9, f, flip=True)
    
    if f >= t_belly:
        c.glow(460, 1300, 90, (255, 210, 140), 0.5, 1.0)
    if f >= t_mouse:
        title(c, "HUMBLE MOUSE", f, t_mouse + 3, 620, 82, (255, 210, 150), hold=40)
    if f >= t_impos:
        title(c, "IMPOSSIBLE RACE", f, t_impos + 4, 620, 84, (240, 140, 140), hold=60)

def s_wisdom_realized(c, f, lf, n):
    t_hands = T.start("Instead, Ganesha folds his hands.")
    
    cam(c, lf, n, (1.1, 1.25), y=(1130, 1100))
    sky(c, "dream")
    stars(c, f, 60, ymax=700)
    mandala(c, 540, 1100, 420, f, GOLD, 16, 0.85, 0.25)
    ground(c, GY, (120, 90, 140))
    
    rays_burst(c, 540, 1120, f, 120, None, 18, (255, 230, 140, 60), 0.9, 0.3)
    draw_char(c, 540, GY, 1.5, "ganesha", act(f, "namaste" if f >= t_hands else "think", 2, expr="smile" if f >= t_hands else "neutral"))
    draw_animal(c, "mouse", 760, GY, 0.75, f, flip=True)
    
    if f < t_hands:
        title(c, "NOT BY SPEED", f, _starts[3] + 4, 630, 84, (255, 190, 150), hold=50)
    else:
        title(c, "TRUE WISDOM", f, t_hands + 4, 630, 90, GOLD, hold=55)
        ring_wave(c, 540, 1150, f, t_hands, 550, GOLD)

def s_circumambulation(c, f, lf, n):
    t_slow = T.start("and slowly walks in")
    t_circle = T.start("a circle around them three times.")
    
    cam(c, lf, n, (1.0, 1.15), y=(1120, 1140))
    sky(c, "heaven")
    mountain(c, 540, 1500, 1000, 640, (210, 225, 245), True, 0.3)
    hills(c, 1480, 100, (150, 175, 215), 5, 0.45)
    ground(c, GY, (160, 170, 195))
    
    mandala(c, 540, 1100, 460, f, (255, 215, 120), 20, 0.9, 0.15)
    draw_char(c, 460, GY, 1.25, "shiva", act(f, "bless", 1, hold="trident", expr="smile"))
    draw_char(c, 620, GY, 1.2, "parvati", act(f, "bless", 2, expr="smile"), flip=True)
    
    # Ganesha circumambulating in an ellipse around the parents
    t_walk = T.start("and slowly walks in")
    if f < t_walk:
        draw_char(c, 240, GY, 1.2, "ganesha", act(f, "bow", 3, expr="smile"))
    else:
        phase = (f - t_walk) * 0.045
        gx = 540 - 320 * math.cos(phase)
        gy_off = 45 * math.sin(phase)
        flip_g = math.sin(phase) < 0
        depth = 1.05 if math.sin(phase) >= 0 else 0.95
        draw_char(c, gx, GY + gy_off, 1.2 * depth, "ganesha", act(f, "walk", 3, expr="smile"), flip=flip_g, par=depth)
        sparks(c, gx, GY - 100, f, f - 3, 4, 1, GOLD, 80)
    
    if f >= t_circle:
        title(c, "THREE CIRCLES", f, t_circle + 4, 620, 84, GOLD, hold=50)

def s_return_kartikeya(c, f, lf, n):
    t_breathless = T.start("breathless and exhausted from orbiting the galaxies,")
    t_prize = T.start("the prize is already in Ganesha's hands.")
    t_cries = T.start("Kartikeya cries foul.")
    
    cam(c, lf, n, (1.05, 1.2), y=(1130, 1110), kicks=[(t_cries - _starts[5], 10)])
    sky(c, "dawn")
    mountain(c, 540, 1500, 950, 600, (190, 205, 230), True, 0.35)
    ground(c, GY, (145, 155, 180))
    
    draw_char(c, 440, GY, 1.25, "shiva", act(f, "bless", 1, hold="trident", expr="smile"))
    draw_char(c, 580, GY, 1.2, "parvati", act(f, "bless", 2, expr="smile"), flip=True)
    
    draw_char(c, 220, GY, 1.35, "ganesha", act(f, "raise" if f >= t_prize else "stand", 3, expr="smile"))
    golden_mango(c, 250, 1180 if f >= t_prize else 1280, 1.15, f)
    
    draw_char(c, 880, GY, 1.3, "kartikeya", act(f, "shout" if f >= t_cries else ("bow" if f >= t_breathless else "stand"), 4, hold="spear", expr="shock" if f >= t_cries else "neutral"), flip=True)
    draw_animal(c, "peacock", 990, GY, 0.85, f, flip=True)
    
    if f >= t_prize and f < t_cries:
        rays_burst(c, 250, 1180, f, 70, 220, 14, (255, 225, 100, 60), 0.95, 0.4)
        title(c, "GANESHA WINS", f, t_prize + 4, 620, 84, GOLD, hold=45)
    elif f >= t_cries:
        title(c, "DISBELIEF", f, t_cries + 4, 620, 86, (255, 130, 110), hold=40)

def s_universe_truth(c, f, lf, n):
    t_parents = T.start("the parents who gave them life are")
    t_univ = T.start("the entire universe.")
    t_wisdom = T.start("Wisdom will always outrun raw speed.")
    
    cam(c, lf, n, (1.0, 1.18), y=(1110, 1080))
    sky(c, "heaven")
    stars(c, f, 80, ymax=650)
    
    mandala(c, 540, 1080, 520, f, GOLD, 18, 0.9, 0.2)
    rays_burst(c, 540, 1080, f, 140, 480, 20, (255, 235, 150, 70), 0.9, 0.3)
    ground(c, GY, (140, 120, 160))
    
    draw_char(c, 450, GY, 1.35, "shiva", act(f, "bless", 1, hold="trident", expr="smile"))
    draw_char(c, 630, GY, 1.3, "parvati", act(f, "bless", 2, expr="smile"), flip=True)
    
    draw_char(c, 210, GY, 1.35, "ganesha", act(f, "namaste", 3, expr="smile"))
    golden_mango(c, 220, 1220, 1.1, f)
    
    draw_char(c, 880, GY, 1.25, "kartikeya", act(f, "namaste", 4, hold="spear", expr="smile"), flip=True)
    
    if f < t_univ:
        title(c, "TO A CHILD...", f, _starts[6] + 2, 620, 82, (255, 230, 180), hold=40)
    elif f < t_wisdom:
        title(c, "THE ENTIRE UNIVERSE", f, t_univ + 2, 620, 80, GOLD, hold=50)
    else:
        title(c, "WISDOM PREVAILS", f, t_wisdom + 4, 620, 82, (255, 235, 170), hold=None)
        ring_wave(c, 540, 1080, f, t_wisdom, 750, GOLD)

FN = {
    "challenge": s_challenge,
    "kartikeya_flight": s_kartikeya_flight,
    "ganesha_dilemma": s_ganesha_dilemma,
    "wisdom_realized": s_wisdom_realized,
    "circumambulation": s_circumambulation,
    "return_kartikeya": s_return_kartikeya,
    "universe_truth": s_universe_truth,
}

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

# ---------------- Sound ----------------

def _cues():
    C = [
        (0, "bell", 0.9),
        (T.start("a golden fruit of supreme wisdom."), "chime", 0.9),
        (T.start("the universe first can taste it."), "swell", 0.8),
        (T.start("Kartikeya does not hesitate."), "whoosh", 0.9),
        (T.start("and blazes across the cosmos,"), "riser", 0.8),
        (T.start("racing past stars and oceans"), "sparkle", 0.7),
        (T.start("at the speed of thought."), "whoosh", 1.0),
        (T.start("Ganesha looks down at"), "heart", 0.8),
        (T.start("a humble mouse."), "pop", 0.6),
        (T.start("A physical race across creation is impossible."), "thunk", 0.8),
        (T.start("He cannot win with speed."), "heart", 0.7),
        (T.start("Instead, Ganesha folds his hands."), "chime", 0.9),
        (T.start("He bows before his parents, Shiva and Parvati,"), "bell", 0.9),
        (T.start("a circle around them three times."), "sparkle", 0.85),
        (T.start("When Kartikeya returns,"), "whoosh", 0.8),
        (T.start("the prize is already in Ganesha's hands."), "chime", 1.0),
        (T.start("Kartikeya cries foul."), "thunk", 0.9),
        (T.start("But the ancient scriptures hold the truth..."), "riser", 0.8),
        (T.start("to a child,"), "bell", 0.85),
        (T.start("the entire universe."), "swell", 1.0),
        (T.start("Wisdom will always outrun raw speed."), "chime", 1.0),
    ]
    return sorted(C)

CUES = _cues()
MUSIC = dict(style="bells", sa=146.83)
