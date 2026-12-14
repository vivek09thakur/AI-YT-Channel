"""story.py - Why Hanuman Forgot His Own Divine Powers in folk2d."""
import math
from folk2d import *
from folk2d.timeline import Timeline

T = Timeline()
GY = 1560

SHOT_DEFS = [
    ("shore", "A god who could swallow"),
    ("leap", "As a fearless child, Hanuman"),
    ("gods", "The terrified gods tremble"),
    ("curse", "To protect the universe"),
    ("forget", "Hanuman will keep his celestial"),
    ("ordinary", "For centuries, he lives"),
    ("release", "The curse has only one release"),
    ("jambavan", "Faced with a roaring sea"),
    ("awakened", "True strength never dies"),
]

_starts = [0] + [T.start(s) for _, s in SHOT_DEFS[1:]]
SHOTS = [(n, _starts[i], _starts[i + 1] if i + 1 < len(_starts) else T.total) for i, (n, _) in enumerate(SHOT_DEFS)]
FLASH_SHOTS = {"leap", "curse", "ordinary", "jambavan", "awakened"}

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

def title(c, s, f, f0, y=680, size=110, col=GOLD, hold=None):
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

# ---------------- shots ----------------

def s_shore(c, f, lf, n):
    t_weep = T.start("the sun sits weeping on the ocean shore")
    cam(c, lf, n, (1.05, 1.15), x=(W / 2, 580), y=(1180, 1140))
    sky(c, "night")
    stars(c, f, 70, ymax=600)
    moon(c, 880, 480, 65)
    hills(c, 1420, 90, (30, 25, 60), 3, 0.45)
    ocean(c, 1480, f)
    ground(c, GY, (40, 50, 75))
    draw_char(c, 540, GY, 1.45, "hanuman", act(f, "cry" if f >= t_weep else "sit", 1, expr="sad" if f >= t_weep else "closed"))
    title(c, "FORGOTTEN GOD", f, _starts[0] + 6, 620, 95, (255, 200, 140), hold=40)

def s_leap(c, f, lf, n):
    t_fruit = T.start("mistaking the blazing sun")
    cam(c, lf, n, (1.0, 1.12), y=(1050, 1000))
    sky(c, "dawn")
    sun(c, 780, 520, 170, f, True, 0.3)
    rays_burst(c, 780, 520, f, 120, None, 18, (255, 210, 80, 70), 0.3, 0.4)
    hills(c, 1500, 120, (140, 70, 90), 5, 0.4)
    ground(c, GY, (180, 110, 70))
    q = ease_io(prog(f, _starts[1], T.end("mistaking the blazing sun for a ripe fruit.")))
    hx = lerp(260, 680, q)
    hy = lerp(GY, 820, q) - 260 * math.sin(q * math.pi)
    draw_char(c, hx, hy, 1.35, "hanuman", act(f, "fly", 2, expr="smile", hold=None))
    c.glow(hx, hy - 180, 160, (255, 220, 130), 0.65, 1.0)
    title(c, "THE CHILD LEAPS", f, _starts[1] + 6, 640, 85, GOLD, hold=50)
    if f >= t_fruit:
        title(c, "SOLAR FRUIT", f, t_fruit + 4, 640, 95, (255, 160, 70), hold=45)

def s_gods(c, f, lf, n):
    t_fire = T.start("but at an infant playing with cosmic fire")
    cam(c, lf, n, (1.1, 1.22), y=(1100, 1070), kicks=[(t_fire - _starts[2], 12)])
    sky(c, "fire" if f >= t_fire else "heaven")
    hills(c, 1450, 110, (120, 50, 70), 7, 0.4)
    ground(c, GY, (130, 60, 60))
    draw_char(c, 240, GY, 1.35, "indra", act(f, "plead", 4, expr="shock"))
    draw_char(c, 520, GY, 1.4, "brahma", act(f, "shout" if f >= t_fire else "plead", 5, expr="shock"))
    draw_char(c, 820, GY, 1.35, "surya", act(f, "plead", 6, expr="shock"), flip=True)
    if f >= t_fire:
        ring_wave(c, 540, 960, f, t_fire, 550, (255, 190, 80))
        sparks(c, 540, 960, f, t_fire, 24, 7, (255, 220, 120), 280)
        title(c, "COSMIC FIRE", f, t_fire + 4, 620, 100, (255, 140, 90), hold=40)

def s_curse(c, f, lf, n):
    t_dec = T.start("the sages cast a strange decree")
    cam(c, lf, n, (1.05, 1.15), y=(1140, 1120))
    sky(c, "dusk")
    mandala(c, W / 2, 850, 380, f, GOLD, 16, 0.5, 0.3)
    hills(c, 1450, 100, (70, 45, 90), 4, 0.5)
    ground(c, GY, (90, 65, 80))
    draw_char(c, 260, GY, 1.3, "sage", act(f, "raise" if f >= t_dec else "stand", 7, expr="stern", hold="staff"))
    draw_char(c, 820, GY, 1.3, "sage", act(f, "raise" if f >= t_dec else "stand", 8, expr="stern", hold="staff"), flip=True)
    draw_char(c, 540, GY, 1.2, "hanuman", act(f, "bow" if f >= t_dec else "stand", 9, expr="closed"))
    title(c, "THE SAGES' DECREE", f, _starts[3] + 6, 620, 85, GOLD, hold=50)

def s_forget(c, f, lf, n):
    t_for = T.start("but forget it ever existed")
    cam(c, lf, n, (1.1, 1.2), y=(1120, 1100), kicks=[(t_for - _starts[4], 10)])
    sky(c, "dream")
    stars(c, f, 60, ymax=650)
    hills(c, 1440, 110, (50, 40, 90), 8, 0.45)
    ground(c, GY, (75, 55, 85))
    if f < t_for:
        rays_burst(c, 540, 1120, f, 80, None, 16, (255, 230, 140, 60), 0.9, 0.4)
        draw_char(c, 540, GY, 1.45, "hanuman", act(f, "bless", 10, hold="mace", expr="smile"))
        title(c, "BOUNDLESS POWER", f, _starts[4] + 4, 620, 85, GOLD, hold=40)
    else:
        draw_char(c, 540, GY, 1.4, "hanuman", act(f, "think", 11, expr="sad"))
        swirl(c, 540, 1100, f, 1.1, 0.9, (120, 140, 220))
        title(c, "FORGOTTEN", f, t_for + 4, 620, 110, (190, 200, 240), hold=40)

def s_ordinary(c, f, lf, n):
    t_storm = T.start("blind to the storm sleeping inside his chest")
    cam(c, lf, n, (1.0, 1.1), y=(1150, 1120))
    sky(c, "day" if f < t_storm else "storm")
    hills(c, 1440, 120, (80, 150, 110), 6, 0.5)
    for x in (120, 940):
        tree(c, x, GY, 1.2, 0.9)
    ground(c, GY, (140, 110, 70))
    draw_animal(c, "monkey", 280, GY, 0.7, f)
    draw_animal(c, "monkey", 800, GY, 0.65, f + 10, flip=True)
    draw_char(c, 540, GY, 1.35, "hanuman", act(f, "walk" if f < t_storm else "stand", 12, expr="neutral"))
    if f >= t_storm:
        c.glow(540, 1200, 140, (255, 180, 80), 0.7 + 0.2 * math.sin(f * 0.4), 1.0)
        title(c, "SLEEPING STORM", f, t_storm + 4, 620, 90, (255, 200, 130), hold=45)

def s_release(c, f, lf, n):
    t_spk = T.start("someone must speak his glory aloud")
    cam(c, lf, n, (1.05, 1.15), y=(1130, 1110))
    sky(c, "night")
    stars(c, f, 80)
    moon(c, 820, 430, 70)
    hills(c, 1430, 110, (40, 35, 80), 3, 0.5)
    ground(c, GY, (70, 60, 90))
    mandala(c, 540, 1120, 420, f, (255, 220, 140), 14, 0.9, 0.25)
    draw_char(c, 540, GY, 1.45, "hanuman", act(f, "meditate", 13, expr="closed"))
    title(c, "ONE RELEASE", f, _starts[6] + 4, 620, 100, GOLD, hold=40)
    if f >= t_spk:
        title(c, "SPEAK HIS GLORY", f, t_spk + 4, 620, 85, (255, 220, 170), hold=45)

def s_jambavan(c, f, lf, n):
    t_whis = T.start("old Jambavan whispers what")
    t_born = T.start("the boy was born to do")
    cam(c, lf, n, (1.0, 1.15), x=(W / 2, 580), y=(1180, 1140))
    sky(c, "night")
    ocean(c, 1480, f)
    ground(c, GY, (45, 55, 80))
    draw_char(c, 340, GY, 1.45, "jambavan", act(f, "point" if f >= t_whis else "stand", 14, expr="stern", mouth=talk(f, t_whis, T.end("the boy was born to do"))))
    draw_char(c, 740, GY, 1.4, "hanuman", act(f, "kneel" if f < t_born else "stand", 15, expr="neutral" if f < t_born else "shock"), flip=True)
    title(c, "ROARING OCEAN", f, _starts[7] + 4, 620, 85, (180, 210, 255), hold=40)
    if f >= t_whis:
        title(c, "REMEMBER", f, t_whis + 4, 620, 110, GOLD, hold=40)
    if f >= t_born:
        c.glow(740, 1180, 190, (255, 210, 110), 0.7, 1.0)
        sparks(c, 740, 1180, f, t_born, 20, 8, (255, 230, 140), 220)

def s_awakened(c, f, lf, n):
    t_wait = T.start("it only waits to be awakened")
    cam(c, lf, n, (1.15, 1.3), y=(1120, 1070), kicks=[(t_wait - _starts[8], 15)])
    sky(c, "heaven")
    stars(c, f, 60, ymax=600)
    sun(c, W / 2, 680, 180, f, True, 0.25)
    hills(c, 1440, 110, (100, 60, 110), 5, 0.5)
    ocean(c, 1500, f)
    ground(c, GY, (120, 80, 80))
    for i, r in enumerate((440, 600)):
        mandala(c, W / 2, 1100, r, f * (1 if i % 2 else -1), GOLD, 16 + i * 4, 0.9, 0.35)
    rays_burst(c, W / 2, 1100, f, 100, None, 20, (255, 235, 150, 70), 0.9, 0.5)
    draw_char(c, W / 2, GY, 1.65, "hanuman", act(f, "raise" if f >= t_wait else "stand", 16, hold="mace", expr="smile"))
    if f >= t_wait:
        ring_wave(c, W / 2, 1100, f, t_wait, 700, (255, 220, 130), 1.0, 40)
        sparks(c, W / 2, 1100, f, t_wait, 30, 14, (255, 240, 170), 340)
    title(c, "TRUE STRENGTH", f, _starts[8] + 4, 620, 85, GOLD, hold=45)
    if f >= t_wait:
        title(c, "AWAKENED", f, t_wait + 4, 620, 120, (255, 235, 170))
    if f >= T.end("it only waits to be awakened") + 15:
        follow_button(c, W / 2, 1740, prog(f, T.end("it only waits to be awakened") + 15, T.total - 10))

FN = dict(
    shore=s_shore,
    leap=s_leap,
    gods=s_gods,
    curse=s_curse,
    forget=s_forget,
    ordinary=s_ordinary,
    release=s_release,
    jambavan=s_jambavan,
    awakened=s_awakened,
)

def render_frame(f):
    c = Canvas()
    name, a, b = shot_at(f)
    lf = f - a
    n = b - a
    FN[name](c, f, lf, n)
    c.vignette(0.36)
    if name in FLASH_SHOTS:
        c.flash(0.85 * max(0.0, 1 - lf / 6.0))
    sub(c, f)
    return c.finish()

# ---------------- sound ----------------

def _cues():
    C = [
        (0, "swell", 0.8),
        (T.start("the sun sits weeping on the ocean shore"), "heart", 0.9),
        (T.start("As a fearless child, Hanuman"), "whoosh", 0.9),
        (T.start("mistaking the blazing sun for a ripe fruit"), "sparkle", 0.8),
        (T.start("The terrified gods tremble"), "rumble", 0.9),
        (T.start("but at an infant playing with cosmic fire"), "thunk", 1.0),
        (T.start("To protect the universe"), "bell", 0.8),
        (T.start("the sages cast a strange decree"), "chime", 0.9),
        (T.start("Hanuman will keep his celestial strength"), "swell", 0.8),
        (T.start("but forget it ever existed"), "thunk", 0.9),
        (T.start("For centuries, he lives as an ordinary monkey"), "pop", 0.7),
        (T.start("blind to the storm sleeping inside his chest"), "rumble", 0.8),
        (T.start("The curse has only one release"), "chime", 0.8),
        (T.start("someone must speak his glory aloud"), "bell", 0.9),
        (T.start("Faced with a roaring sea to save Sita"), "whoosh", 0.8),
        (T.start("old Jambavan whispers what"), "sparkle", 0.9),
        (T.start("the boy was born to do"), "riser", 0.9),
        (T.start("True strength never dies"), "chime", 1.0),
        (T.start("it only waits to be awakened"), "dhol", 1.0),
        (T.start("it only waits to be awakened") + 10, "sparkle", 0.9),
    ]
    return sorted(C)

CUES = _cues()
MUSIC = dict(style="bells", sa=146.83)
