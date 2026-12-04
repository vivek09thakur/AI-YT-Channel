"""story.py - Why Bali Was Sent to the Underworld by a Dwarf in folk2d."""
import math
from folk2d import *
from folk2d.timeline import Timeline

T = Timeline()
GY = 1560

SHOT_DEFS = [
    ("intro", "How do you conquer"),
    ("bali_rule", "King Bali rules the earth"),
    ("gods_worry", "Even the gods feel powerless"),
    ("vishnu_descends", "So Lord Vishnu descends"),
    ("vamana_arrives", "He appears as Vamana"),
    ("boon_asked", "Bali smiles at the little visitor"),
    ("three_paces", "Vamana asks only for"),
    ("cosmic_growth", "Suddenly, the tiny monk grows"),
    ("first_step", "His first step swallows"),
    ("second_step", "His second step claims"),
    ("surrender", "With nowhere left to place"),
    ("underworld", "A giant foot presses down"),
    ("glory", "Generosity brings ultimate glory"),
]

_starts = [0] + [T.start(s) for _, s in SHOT_DEFS[1:]]
SHOTS = [(n, _starts[i], _starts[i + 1] if i + 1 < len(_starts) else T.total) for i, (n, _) in enumerate(SHOT_DEFS)]
FLASH_SHOTS = {"vishnu_descends", "cosmic_growth", "underworld", "glory"}

def shot_at(f):
    for n, a, b in SHOTS:
        if a <= f < b:
            return n, a, b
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
    if f < f0:
        return
    a = 1.0 if hold is None else clamp(1 - (f - f0 - hold) / 12)
    if a > 0:
        c.text(s, W / 2, y, size, col, INK, 8, scale=max(0.01, pop(f, f0)), alpha=a)

def talk(f, a, b):
    return 0.5 * abs(math.sin(f * 0.6)) if a <= f < b else 0.0

def sub(c, f):
    s, t = T.sub(f)
    if s:
        c.subtitle(s, t)

# ---------------- SHOT FUNCTIONS ----------------

def s_intro(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.1), y=(1120, 1100))
    sky(c, "night")
    stars(c, f, 90, seed=12)
    moon(c, 240, 480, 80)
    mountain(c, 300, 1500, 900, 520, (40, 30, 80), True, 0.35)
    hills(c, 1480, 110, (50, 40, 95), 3, 0.5)
    ground(c, GY, (60, 45, 75))
    mandala(c, W / 2, 1100, 420, f, GOLD, 16, 0.85, 0.25)
    rays_burst(c, W / 2, 1100, f, 80, None, 18, (255, 220, 130, 45), 0.85, 0.4)
    draw_char(c, W / 2, GY, 1.45, "king", act(f, "stand", 1, hold="talwar", expr="stern"))
    t_w = T.start("the three worlds without")
    title(c, "THREE WORLDS", f, _starts[0] + 6, 620, 110, GOLD, hold=45)
    if f >= t_w:
        title(c, "NO WEAPONS", f, t_w + 4, 700, 95, (255, 230, 180), hold=45)

def s_bali_rule(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.12), x=(W / 2, 580))
    sky(c, "dawn")
    sun(c, 840, 560, 110, f, True, 0.25)
    hills(c, 1440, 100, (160, 80, 110), 4, 0.4)
    palace(c, 340, 1340, 0.8, 0.55, (170, 130, 90), GOLD)
    ground(c, GY, (160, 110, 80))
    t_gen = T.start("and heavens with unmatched")
    draw_char(c, 400, GY, 1.45, "king", act(f, "give" if f >= t_gen else "stand", 2, expr="smile", mouth=talk(f, _starts[1], T.end("King Bali rules"))))
    draw_char(c, 760, GY, 1.15, "villager", act(f, "namaste", 3, expr="smile"), flip=True)
    draw_char(c, 920, GY, 1.0, "devotee", act(f, "namaste", 4, expr="smile"), flip=True)
    if f >= t_gen:
        sparks(c, 480, 1260, f, t_gen, 22, 5, GOLD, 240)
        c.glow(480, 1260, 160, (255, 230, 140), 0.6, 1.0)
    title(c, "KING BALI", f, _starts[1] + 4, 620, 120, GOLD, hold=50)

def s_gods_worry(c, f, lf, n):
    cam(c, lf, n, (1.05, 1.18), y=(1130, 1100))
    sky(c, "storm")
    rain(c, f, 60)
    hills(c, 1420, 110, (50, 45, 80), 6, 0.45)
    temple(c, 540, GY, 0.85, 0.7)
    ground(c, GY, (80, 65, 85))
    draw_char(c, 300, GY, 1.35, "indra", act(f, "plead", 7, expr="sad"))
    draw_char(c, 780, GY, 1.35, "surya", act(f, "think", 8, expr="shock"), flip=True)
    c.glow(540, 1100, 240, (140, 80, 160), 0.45, 1.0)
    title(c, "GODS IN FEAR", f, _starts[2] + 6, 630, 105, (255, 190, 190), hold=60)

def s_vishnu_descends(c, f, lf, n):
    cam(c, lf, n, (1.08, 1.25), y=(1130, 1100))
    sky(c, "heaven")
    stars(c, f, 80, seed=33)
    mandala(c, W / 2, 1080, 460, f, GOLD, 18, 0.9, 0.3)
    rays_burst(c, W / 2, 1080, f, 100, None, 20, (255, 240, 180, 60), 0.9, 0.5)
    mountain(c, 540, 1550, 950, 480, (60, 50, 110), True, 0.4)
    ground(c, GY, (90, 60, 100))
    draw_char(c, W / 2, GY, 1.55, "vishnu", act(f, "bless", 10, hold="conch", holdL="chakra", expr="smile"))
    c.glow(W / 2, 1100, 320, (255, 240, 180), 0.7, 1.0)
    sparks(c, W / 2, 1100, f, _starts[3], 24, 8, (255, 230, 150), 260)
    title(c, "LORD VISHNU", f, _starts[3] + 8, 620, 115, GOLD, hold=50)

def s_vamana_arrives(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.15), x=(W / 2, 500))
    sky(c, "day")
    sun(c, 220, 460, 95, f, True, 0.25)
    hills(c, 1440, 100, (90, 150, 110), 5, 0.5)
    tree(c, 160, GY, 1.15, 0.95)
    tree(c, 940, GY, 1.1, 0.9)
    ground(c, GY, (140, 115, 75))
    q = ease_out(prog(f, _starts[4], _starts[4] + 45))
    vx = lerp(120, 460, q)
    draw_char(c, vx, GY, 1.0, "vamana", act(f, "walk" if q < 0.98 else "stand", 12, hold="staff", expr="smile"))
    title(c, "VAMANA", f, _starts[4] + 8, 630, 120, SAFFRON, hold=55)

def s_boon_asked(c, f, lf, n):
    t_g = T.start("and offers him any gift")
    cam(c, lf, n, (1.05, 1.18), x=(520, 540))
    sky(c, "dawn")
    palace(c, 540, 1360, 0.85, 0.6, (170, 130, 90), GOLD)
    ground(c, GY, (160, 120, 80))
    flag(c, 160, GY, 0.9, f, 0.95)
    flag(c, 920, GY, 0.9, f, 0.95)
    draw_char(c, 340, GY, 0.95, "vamana", act(f, "stand" if f < t_g else "namaste", 15, hold="staff", expr="smile"))
    draw_char(c, 740, GY, 1.45, "king", act(f, "stand" if f < t_g else "give", 16, expr="smile", mouth=talk(f, _starts[5], T.end("Bali smiles at the little visitor"))), flip=True)
    if f >= t_g:
        c.glow(660, 1260, 180, (255, 230, 140), 0.6, 1.0)
        sparks(c, 660, 1260, f, t_g, 20, 6, GOLD, 220)
    title(c, "ASK ANY GIFT", f, _starts[5] + 6, 620, 105, GOLD, hold=50)

def s_three_paces(c, f, lf, n):
    t_paces = T.start("the land he can cover in just")
    cam(c, lf, n, (1.1, 1.25), x=(480, 520))
    sky(c, "dusk")
    sun(c, 760, 560, 110, f, True, 0.25)
    hills(c, 1450, 100, (110, 60, 100), 5, 0.5)
    palace(c, 860, 1360, 0.65, 0.55)
    ground(c, GY, (140, 90, 80))
    draw_char(c, 360, GY, 1.0, "vamana", act(f, "point" if f < t_paces else "raise", 18, hold="staff", expr="smile", mouth=talk(f, _starts[6], T.end("Vamana asks only for"))))
    draw_char(c, 780, GY, 1.45, "king", act(f, "stand", 19, expr="smile"), flip=True)
    if f >= t_paces:
        mandala(c, 360, 1200, 320, f, GOLD, 14, 0.9, 0.3)
        sparks(c, 360, 1200, f, t_paces, 18, 9, (255, 240, 160), 240)
    title(c, "THREE PACES", f, t_paces + 6, 620, 115, SAFFRON, hold=55)

def s_cosmic_growth(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.25), y=(1130, 1050), kicks=[(8, 14)])
    sky(c, "night")
    stars(c, f, 120, seed=42)
    moon(c, 840, 420, 80)
    ground(c, GY, (50, 40, 70))
    q = ease_io(prog(f, _starts[7], _starts[7] + 45))
    s = lerp(1.1, 1.8, q)
    draw_char(c, 520, GY, s, "vishnu", act(f, "raise", 21, hold="conch", holdL="chakra", expr="stern"))
    draw_char(c, 860, GY, 1.15, "king", act(f, "plead", 22, expr="shock"), flip=True)
    c.glow(520, 1000, 360, (255, 230, 140), 0.7, 1.0)
    rays_burst(c, 520, 1000, f, 120, None, 22, (255, 240, 180, 50), 0.9, 0.5)
    ring_wave(c, 520, 1150, f, _starts[7] + 6, 650, GOLD)
    title(c, "COSMIC FORM", f, _starts[7] + 6, 600, 110, GOLD, hold=50)

def s_first_step(c, f, lf, n):
    cam(c, lf, n, (1.1, 1.28), x=(500, 560), y=(1100, 1060))
    sky(c, "fire")
    hills(c, 1460, 110, (80, 35, 50), 7, 0.45)
    c.ell(540, 1560, 420, 140, (50, 140, 110), INK, 5)
    c.text("EARTH", 540, 1560, 80, CREAM, INK, 6)
    ground(c, GY, (70, 35, 45))
    draw_char(c, 420, GY - 100, 1.7, "vishnu", act(f, "walk", 25, hold="chakra", expr="stern"))
    draw_char(c, 880, GY, 1.05, "king", act(f, "plead", 26, expr="shock"), flip=True)
    c.glow(420, 1000, 300, (255, 200, 100), 0.6, 1.0)
    title(c, "STEP 1: EARTH", f, _starts[8] + 6, 610, 105, GOLD, hold=55)

def s_second_step(c, f, lf, n):
    cam(c, lf, n, (1.15, 1.3), y=(1080, 1040))
    sky(c, "heaven")
    stars(c, f, 100, seed=51)
    sun(c, 240, 480, 110, f, True, 0.25)
    cloud(c, 300, 720, 1.1, 0.4)
    cloud(c, 820, 680, 1.0, 0.4)
    hills(c, 1500, 80, (60, 45, 90), 4, 0.5)
    ground(c, GY, (60, 40, 70))
    mandala(c, 480, 980, 480, f, GOLD, 20, 0.9, 0.3)
    draw_char(c, 480, GY - 140, 1.75, "vishnu", act(f, "fly", 28, hold="conch", holdL="chakra", expr="stern"))
    draw_char(c, 880, GY, 1.05, "king", act(f, "kneel", 29, expr="shock"), flip=True)
    title(c, "STEP 2: HEAVENS", f, _starts[9] + 6, 610, 100, (255, 240, 200), hold=50)

def s_surrender(c, f, lf, n):
    t_head = T.start("Bali offers his own head")
    cam(c, lf, n, (1.08, 1.2), x=(520, 520), y=(1120, 1100))
    sky(c, "night")
    stars(c, f, 90, seed=77)
    moon(c, 860, 440, 75)
    ground(c, GY, (70, 50, 75))
    draw_char(c, 380, GY, 1.75, "vishnu", act(f, "bless", 31, hold="chakra", expr="stern"))
    draw_char(c, 780, GY, 1.25, "king", act(f, "bow" if f >= t_head else "kneel", 32, expr="sad" if f < t_head else "closed"), flip=True)
    if f >= t_head:
        c.glow(780, 1340, 160, GOLD, 0.65, 1.0)
        sparks(c, 780, 1340, f, t_head, 20, 10, GOLD, 200)
    title(c, "SURRENDER", f, _starts[10] + 6, 620, 110, GOLD, hold=50)
    if f >= t_head:
        title(c, "OFFERS HIS HEAD", f, t_head + 4, 700, 85, CREAM, hold=45)

def s_underworld(c, f, lf, n):
    cam(c, lf, n, (1.1, 1.3), y=(1140, 1100), kicks=[(10, 16)])
    sky(c, "fire")
    ground(c, GY, (50, 20, 30))
    for x in (180, 900):
        fire(c, x, GY, 0.9, f)
    q = ease_in(prog(f, _starts[11], _starts[11] + 40))
    by = lerp(GY, GY + 180, q)
    draw_char(c, 460, GY - 100, 1.75, "vishnu", act(f, "strike", 35, hold="chakra", expr="stern"))
    draw_char(c, 760, by, 1.2, "king", act(f, "bow", 36, expr="closed"), flip=True)
    ring_wave(c, 760, 1380, f, _starts[11] + 8, 550, (255, 120, 60))
    sparks(c, 760, 1380, f, _starts[11] + 8, 24, 11, (255, 180, 90), 280)
    title(c, "TO PATALA", f, _starts[11] + 8, 620, 115, (255, 150, 90), hold=55)

def s_glory(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.15), y=(1110, 1120))
    sky(c, "heaven")
    stars(c, f, 70, seed=88)
    sun(c, W / 2, 800, 220, f, True, 0.22)
    hills(c, 1460, 120, (90, 60, 110), 5, 0.5)
    ground(c, GY, (120, 85, 95))
    mandala(c, W / 2, 1140, 460, f, GOLD, 18, 0.9, 0.3)
    rays_burst(c, W / 2, 1140, f, 90, None, 20, (255, 240, 180, 60), 0.9, 0.5)
    draw_char(c, 360, GY, 1.5, "vishnu", act(f, "bless", 40, hold="chakra", expr="smile"))
    draw_char(c, 740, GY, 1.35, "king", act(f, "namaste", 41, expr="smile"), flip=True)
    title(c, "ETERNAL GLORY", f, _starts[12] + 8, 620, 110, GOLD)
    if f >= T.end("Generosity brings ultimate glory") - 20:
        follow_button(c, W / 2, 1720, prog(f, T.end("Generosity brings ultimate glory") - 20, T.total - 10))

FN = {
    "intro": s_intro,
    "bali_rule": s_bali_rule,
    "gods_worry": s_gods_worry,
    "vishnu_descends": s_vishnu_descends,
    "vamana_arrives": s_vamana_arrives,
    "boon_asked": s_boon_asked,
    "three_paces": s_three_paces,
    "cosmic_growth": s_cosmic_growth,
    "first_step": s_first_step,
    "second_step": s_second_step,
    "surrender": s_surrender,
    "underworld": s_underworld,
    "glory": s_glory,
}

def render_frame(f):
    c = Canvas()
    name, a, b = shot_at(f)
    lf = f - a
    n = b - a
    FN[name](c, f, lf, n)
    c.vignette(0.35)
    if name in FLASH_SHOTS:
        c.flash(0.75 * max(0.0, 1 - lf / 6.0))
    sub(c, f)
    return c.finish()

# ---------------- SOUND & MUSIC ----------------

def _cues():
    C = [
        (0, "swell", 0.8),
        (T.start("King Bali rules the earth"), "dhol", 0.9),
        (T.start("and heavens with unmatched"), "chime", 0.8),
        (T.start("Even the gods feel powerless"), "thunder", 0.85),
        (T.start("So Lord Vishnu descends"), "sparkle", 0.9),
        (T.start("He appears as Vamana"), "bell", 0.85),
        (T.start("humble brahmin student"), "pop", 0.7),
        (T.start("Bali smiles at the little visitor"), "chime", 0.75),
        (T.start("and offers him any gift"), "sparkle", 0.8),
        (T.start("Vamana asks only for"), "bell", 0.85),
        (T.start("the land he can cover in just"), "riser", 0.8),
        (T.start("Suddenly, the tiny monk grows"), "thunk", 1.0),
        (T.start("Suddenly, the tiny monk grows") + 10, "rumble", 0.9),
        (T.start("His first step swallows"), "dhol", 0.9),
        (T.start("His second step claims"), "whoosh", 0.9),
        (T.start("With nowhere left to place"), "heart", 0.85),
        (T.start("Bali offers his own head"), "chime", 0.9),
        (T.start("A giant foot presses down"), "thunk", 1.0),
        (T.start("pushing the king deep into"), "rumble", 0.95),
        (T.start("Generosity brings ultimate glory"), "bell", 0.9),
        (T.start("Generosity brings ultimate glory") + 25, "swell", 0.9),
    ]
    return sorted(C)

CUES = _cues()
MUSIC = dict(style="bells", sa=146.83)
