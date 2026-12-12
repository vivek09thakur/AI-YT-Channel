import math
from folk2d import *
from folk2d.timeline import Timeline

T = Timeline()
GY = 1560

SHOT_DEFS = [
    ("birth", "A newborn child looks"),
    ("leap", "He leaps."),
    ("flight", "The baby does not crawl..."),
    ("rahu", "Down on Earth, the shadow spreads."),
    ("indra", "Indra panics."),
    ("vajra", "He hurls his lightning bolt,"),
    ("fall", "The infant crashes down"),
    ("vayu", "Then the wind stops blowing."),
    ("boons", "To save creation,"),
    ("awake", "The baby who chased breakfast"),
]

_starts = [0] + [T.start(s) for _, s in SHOT_DEFS[1:]]
SHOTS = [(n, _starts[i], _starts[i + 1] if i + 1 < len(_starts) else T.total) for i, (n, _) in enumerate(SHOT_DEFS)]
FLASH_SHOTS = {"leap", "vajra", "fall", "vayu", "awake"}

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
        if 0 <= d < 10:
            kx += amp * math.sin(d * 2.4) * (1 - d / 10)
            ky += amp * 0.6 * math.cos(d * 3.1) * (1 - d / 10)
    c.set_cam(lerp(x[0], x[1], p) + kx, lerp(y[0], y[1], p) + ky, lerp(z[0], z[1], p) + creep, roll)

def pop(f, f0, dur=9):
    return back(prog(f, f0, f0 + dur))

def title(c, s, f, f0, y=660, size=110, col=GOLD, hold=None):
    if f < f0:
        return
    a = 1.0 if hold is None else clamp(1.0 - (f - f0 - hold) / 12.0)
    if a > 0:
        c.text(s, W / 2, y, size, col, INK, 8, scale=max(0.01, pop(f, f0)), alpha=a, par=0)

def sub(c, f):
    s, t = T.sub(f)
    if s:
        c.subtitle(s, t)

# ----------------- Shot functions -----------------

def s_birth(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.12), x=(540, 500), y=(1100, 1080))
    sky(c, "dawn")
    sun(c, 820, 520, 120, f, rays=True, par=0.3)
    hills(c, 1420, 100, (190, 100, 110), 4, 0.45)
    tree(c, 160, GY, 1.2, 0.9, leaf=(30, 120, 60))
    ground(c, GY, (160, 110, 70))
    t_m = T.start("and sees a ripe mango")
    c.glow(820, 520, 220, (255, 200, 80), 0.5, par=0.3)
    draw_char(c, 460, GY, 1.35, "hanuman", act(f, "cradle" if f < t_m else "point", 1, expr="smile", look=15))
    if f >= t_m:
        title(c, "GOLDEN MANGO", f, t_m + 4, 620, 96, GOLD, hold=50)
        c.glow(820, 520, 280, (255, 170, 40), 0.8, par=0.3)

def s_leap(c, f, lf, n):
    cam(c, lf, n, (1.05, 1.22), x=(540, 560), y=(1100, 1050), kicks=[(4, 12)])
    sky(c, "dawn")
    sun(c, 880, 440, 140, f, rays=True, par=0.3)
    hills(c, 1460, 120, (180, 80, 100), 5, 0.45)
    ground(c, GY, (140, 90, 60))
    p = prog(f, _starts[1], _starts[1] + 25)
    hx = lerp(340, 680, ease_out(p))
    hy = lerp(GY, 960, ease_out(p))
    ring_wave(c, 340, GY - 40, f, _starts[1], 450, GOLD)
    sparks(c, 340, GY - 30, f, _starts[1], 22, 10, (255, 220, 100), 220)
    draw_char(c, hx, hy, 1.25, "hanuman", act(f, "fly", 2, expr="smile", armR=(-60, 20)))
    title(c, "THE LEAP", f, _starts[1] + 3, 620, 118, GOLD, hold=25)

def s_flight(c, f, lf, n):
    cam(c, lf, n, (1.1, 1.3), x=(500, 580), y=(1050, 980))
    sky(c, "fire")
    sun(c, 860, 460, 210, f, rays=True, par=0.3)
    rays_burst(c, 860, 460, f, 140, 550, 24, (255, 230, 120, 70), 0.3, spin=0.4)
    hills(c, 1580, 80, (110, 40, 50), 3, 0.5)
    ground(c, GY + 100, (80, 30, 40))
    t_blaze = T.start("the blazing sphere")
    q = prog(f, _starts[2], SHOTS[2][2])
    hx = lerp(260, 740, ease_io(q))
    hy = lerp(1200, 620, ease_io(q))
    swirl(c, hx - 80, hy + 60, f, 0.9, 1.0, (255, 180, 90))
    draw_char(c, hx, hy, 1.3, "hanuman", act(f, "fly", 3, expr="smile"))
    if f >= t_blaze:
        title(c, "BLAZING SUN", f, t_blaze + 4, 640, 100, (255, 220, 130), hold=40)

def s_rahu(c, f, lf, n):
    cam(c, lf, n, (1.05, 1.15), x=(540, 510), y=(1080, 1080))
    sky(c, "storm")
    stars(c, f, 40, ymax=600)
    hills(c, 1460, 110, (50, 40, 70), 6, 0.45)
    ground(c, GY, (60, 45, 60))
    t_rahu = T.start("Rahu flees in terror")
    t_out = T.start("the child outruns him")
    p = prog(f, _starts[3], SHOTS[3][2])
    hx = lerp(220, 720, p)
    hy = lerp(1100, 900, p)
    draw_char(c, hx, hy, 1.15, "hanuman", act(f, "fly", 11, expr="smile"))
    rx = lerp(700, 980, ease_in(p))
    draw_char(c, rx, 1160, 1.3, "demon", act(f, "run" if f >= t_rahu else "hips", 12, expr="shock"), flip=True)
    if f >= t_rahu:
        title(c, "RAHU FLEES", f, t_rahu + 4, 620, 105, (255, 140, 140), hold=40)
    if f >= t_out:
        sparks(c, hx, hy, f, t_out, 18, 8, (255, 210, 120), 160)

def s_indra(c, f, lf, n):
    cam(c, lf, n, (1.08, 1.22), x=(540, 520), y=(1120, 1090), kicks=[(T.start("The cosmic order is cracking.") - _starts[4], 8)])
    sky(c, "storm")
    rain(c, f, 45)
    hills(c, 1480, 120, (60, 50, 90), 8, 0.45)
    ground(c, GY, (70, 50, 75))
    t_crack = T.start("The cosmic order is cracking.")
    draw_animal(c, "elephant", 500, GY, 1.35, f, flip=False)
    draw_char(c, 520, GY - 170, 1.3, "indra", act(f, "shout" if f >= t_crack else "point", 14, expr="stern", hold="spear"))
    if f >= t_crack:
        lightning(c, 360, 100, 1100, f, t_crack + 4, 4)
        title(c, "INDRA PANICS", f, t_crack + 4, 620, 104, (255, 210, 100), hold=45)

def s_vajra(c, f, lf, n):
    t_strike = T.start("the Vajra, straight into")
    cam(c, lf, n, (1.12, 1.35), x=(540, 540), y=(1050, 1020), kicks=[(t_strike - _starts[5], 16)])
    sky(c, "storm")
    hills(c, 1470, 120, (50, 30, 60), 4, 0.45)
    ground(c, GY, (75, 45, 55))
    draw_char(c, 240, GY, 1.35, "indra", act(f, "strike", 15, expr="stern", hold="spear"))
    draw_char(c, 820, 1050, 1.25, "hanuman", act(f, "fly" if f < t_strike else "cry", 16, expr="shock"), flip=True)
    lightning(c, 560, 200, 1150, f, _starts[5] + 8, 5)
    if f >= t_strike:
        sparks(c, 780, 980, f, t_strike, 30, 14, (255, 230, 150), 340)
        ring_wave(c, 780, 980, f, t_strike, 600, (255, 240, 180))
        title(c, "VAJRA STRIKES", f, t_strike + 3, 620, 102, (255, 110, 110), hold=40)
    else:
        arrow(c, 380, 1080, 5, 260, 1.2, 1.0, (255, 240, 160))

def s_fall(c, f, lf, n):
    cam(c, lf, n, (1.08, 1.18), x=(540, 530), y=(1180, 1140))
    sky(c, "dusk")
    mountain(c, 540, 1500, 920, 520, (70, 50, 85), False, 0.35)
    ground(c, GY, (90, 60, 70))
    t_broken = T.start("jaw broken, lying cold")
    draw_char(c, 540, GY, 1.3, "hanuman", act(f, "kneel" if f < t_broken else "meditate", 17, expr="closed"))
    c.glow(540, GY - 160, 120, (255, 100, 100), 0.4, 1.0)
    if f >= t_broken:
        title(c, "BROKEN JAW", f, t_broken + 4, 620, 106, (230, 190, 190), hold=60)

def s_vayu(c, f, lf, n):
    cam(c, lf, n, (1.1, 1.25), x=(540, 520), y=(1120, 1090), kicks=[(T.start("Gods begin to choke.") - _starts[7], 10)])
    sky(c, "night")
    stars(c, f, 60, ymax=600)
    hills(c, 1460, 120, (40, 40, 70), 5, 0.45)
    ground(c, GY, (60, 50, 75))
    t_breath = T.start("pulls the breath out")
    t_choke = T.start("Gods begin to choke.")
    draw_char(c, 360, GY, 1.45, "vayu", act(f, "raise" if f < t_breath else "shout", 18, expr="stern"))
    draw_char(c, 560, GY, 1.0, "hanuman", act(f, "meditate", 19, expr="closed"))
    draw_char(c, 840, GY, 1.2, "indra", act(f, "stand" if f < t_choke else "kneel", 20, expr="shock"), flip=True)
    swirl(c, 360, 1100, f, 1.2, 1.0, (180, 220, 240))
    if f >= t_breath:
        title(c, "VAYU'S WRATH", f, t_breath + 4, 620, 96, (200, 230, 255), hold=50)

def s_boons(c, f, lf, n):
    cam(c, lf, n, (1.05, 1.15), x=(540, 540), y=(1140, 1110))
    sky(c, "heaven")
    hills(c, 1460, 110, (130, 80, 120), 4, 0.45)
    ground(c, GY, (140, 95, 75))
    t_boon = T.start("pouring boons into his")
    t_fire = T.start("fire will not burn him,")
    rays_burst(c, 540, GY - 160, f, 60, 380, 18, (255, 230, 140, 50), 1.0, spin=0.3)
    draw_char(c, 240, GY, 1.25, "brahma", act(f, "bless", 21, expr="smile"))
    draw_char(c, 380, GY, 1.25, "indra", act(f, "namaste", 22, expr="smile"))
    draw_char(c, 540, GY, 1.2, "hanuman", act(f, "meditate", 23, expr="closed"))
    draw_char(c, 700, GY, 1.25, "shiva", act(f, "bless", 24, expr="smile", hold="trident"), flip=True)
    draw_char(c, 850, GY, 1.25, "vishnu", act(f, "bless", 25, expr="smile", hold="chakra"), flip=True)
    c.glow(540, GY - 160, 180, (255, 220, 120), 0.7, 1.0)
    if f >= t_boon:
        title(c, "DIVINE BOONS", f, t_boon + 4, 620, 102, GOLD, hold=50)
    if f >= t_fire:
        sparks(c, 540, GY - 160, f, t_fire, 24, 7, (255, 210, 130), 220)

def s_awake(c, f, lf, n):
    cam(c, lf, n, (1.08, 1.25), x=(540, 540), y=(1120, 1060))
    sky(c, "dawn")
    sun(c, 540, 680, 200, f, rays=True, par=0.3)
    mandala(c, 540, 1120, 430, f, GOLD, 16, 1.0, spin=0.25)
    hills(c, 1450, 110, (140, 70, 90), 4, 0.45)
    ground(c, GY, (130, 80, 65))
    t_immortal = T.start("an immortal, born from")
    draw_char(c, 540, GY, 1.6, "hanuman", act(f, "raise" if f >= t_immortal else "stand", 26, expr="smile", hold="mace"))
    rays_burst(c, 540, 1080, f, 120, 600, 20, (255, 230, 150, 60), 1.0, spin=0.3)
    title(c, "HANUMAN", f, _starts[9] + 6, 620, 140, GOLD, hold=50)
    if f >= t_immortal:
        title(c, "THE IMMORTAL", f, t_immortal + 4, 620, 94, (255, 220, 160), hold=None)
        ring_wave(c, 540, 1120, f, t_immortal, 620, GOLD)

FN = {
    "birth": s_birth,
    "leap": s_leap,
    "flight": s_flight,
    "rahu": s_rahu,
    "indra": s_indra,
    "vajra": s_vajra,
    "fall": s_fall,
    "vayu": s_vayu,
    "boons": s_boons,
    "awake": s_awake,
}

def render_frame(f):
    c = Canvas()
    name, a, b = shot_at(f)
    lf = f - a
    n = b - a
    FN[name](c, f, lf, n)
    c.vignette(0.35)
    if name in FLASH_SHOTS:
        c.flash(0.85 * max(0.0, 1.0 - lf / 7.0))
    sub(c, f)
    return c.finish()

# ----------------- Audio cues -----------------

def _cues():
    C = [
        (0, "chime", 0.8),
        (T.start("and sees a ripe mango"), "sparkle", 0.85),
        (T.start("He leaps."), "whoosh", 1.0),
        (T.start("He leaps.") + 4, "dhol", 0.9),
        (T.start("he flies straight toward"), "riser", 0.8),
        (T.start("the blazing sphere"), "swell", 0.9),
        (T.start("Down on Earth, the shadow spreads."), "rumble", 0.85),
        (T.start("Rahu flees in terror"), "thunk", 0.85),
        (T.start("the child outruns him"), "whoosh", 0.8),
        (T.start("Indra panics."), "heart", 0.9),
        (T.start("The cosmic order is cracking."), "rumble", 0.95),
        (T.start("He hurls his lightning bolt,"), "riser", 0.95),
        (T.start("the Vajra, straight into"), "slice", 1.0),
        (T.start("the Vajra, straight into") + 3, "thunk", 1.0),
        (T.start("The infant crashes down"), "rumble", 0.9),
        (T.start("jaw broken, lying cold"), "heart", 0.85),
        (T.start("Then the wind stops blowing."), "whoosh", 0.8),
        (T.start("pulls the breath out"), "rumble", 0.9),
        (T.start("Gods begin to choke."), "thunk", 0.85),
        (T.start("To save creation,"), "bell", 0.8),
        (T.start("every god rushes to the broken child,"), "swell", 0.85),
        (T.start("pouring boons into his"), "sparkle", 0.95),
        (T.start("fire will not burn him,"), "chime", 0.85),
        (T.start("The baby who chased breakfast"), "dhol", 0.9),
        (T.start("The baby who chased breakfast") + 6, "bell", 0.95),
        (T.start("an immortal, born from"), "swell", 1.0),
    ]
    return sorted(C)

CUES = _cues()
MUSIC = dict(style="bells", sa=146.83)
