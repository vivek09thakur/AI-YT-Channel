"""story.py - Krishna reveals Vishwaroopa to Arjuna on the battlefield of Kurukshetra."""
import math
from folk2d import *
from folk2d.timeline import Timeline

T = Timeline()
GY = 1560

SHOT_DEFS = [
    ("hook", "Arjuna begs to see God"),
    ("sight", "Between two armies"),
    ("fire", "The charioteer expands"),
    ("faces", "Thousands of blazing faces"),
    ("eyes", "Suns and moons burn"),
    ("teeth", "Countless sharp teeth crush"),
    ("time", "Time itself marches"),
    ("tremble", "Arjuna trembles"),
    ("friend", "He weeps, pleading"),
    ("truth", "He wanted truth"),
    ("outro", "Subscribe for a new story"),
]

_starts = [0] + [T.start(s) for _, s in SHOT_DEFS[1:]]
SHOTS = [(n, _starts[i], _starts[i + 1] if i + 1 < len(_starts) else T.total) for i, (n, _) in enumerate(SHOT_DEFS)]
FLASH_SHOTS = {"fire", "faces", "teeth", "tremble", "truth"}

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
        if 0 <= d < 10:
            kx += amp * math.sin(d * 2.5) * (1 - d / 10)
            ky += amp * 0.6 * math.cos(d * 3.2) * (1 - d / 10)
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

# ----------------- shot functions -----------------

def s_hook(c, f, lf, n):
    cam(c, lf, n, (1.25, 1.4), x=(540, 500), y=(1120, 1080), kicks=[(12, 14)])
    sky(c, "fire")
    hills(c, 1430, 120, (60, 24, 40), 5, 0.45)
    ground(c, GY, (80, 36, 40))
    for x in (120, 960):
        fire(c, x, GY, 0.9, f)
    rays_burst(c, 680, 960, f, 120, None, 22, (255, 200, 80, 70), 0.9, 0.5)
    c.glow(680, 960, 340, (255, 130, 50), 0.7, 1.0)
    sparks(c, 680, 1050, f, 8, 24, 11, (255, 230, 140), 280)
    ring_wave(c, 680, 1050, f, 10, 600, (255, 180, 70))
    # Arjuna terrified, screaming at God's terrifying form
    draw_char(c, 360, GY, 1.55, "arjuna", act(f, "shout", 2, expr="shock", mouth=talk(f, 25, 86)))
    draw_char(c, 740, GY, 1.75, "vishnu", act(f, "raise", 1, hold="chakra", holdL="mace", expr="stern"))
    title(c, "GOD UNVEILED", f, 6, 620, 120, (255, 110, 80), hold=40)

def s_sight(c, f, lf, n):
    cam(c, lf, n, (1.05, 1.15), x=(540, 560), y=(1130, 1110))
    sky(c, "dusk")
    hills(c, 1440, 110, (110, 50, 70), 6, 0.5)
    flag(c, 100, GY, 1.1, f, 0.9)
    flag(c, 980, GY, 1.1, f, 0.9)
    chariot(c, 480, GY, 1.1, f, flip=False, par=0.95)
    ground(c, GY, (140, 90, 70))
    t_div = T.start("Between two armies, Krishna grants him divine sight.") + 40
    # Krishna blessing / giving divine eye, Arjuna with hands joined
    draw_char(c, 680, GY, 1.5, "krishna", act(f, "bless", 1, expr="smile", mouth=talk(f, _starts[1], t_div)))
    draw_char(c, 380, GY, 1.45, "arjuna", act(f, "namaste", 2, hold="bow", expr="closed" if f < t_div else "shock"))
    if f >= t_div:
        c.glow(380, 980, 180, (255, 240, 160), 0.8, 1.0)
        rays_burst(c, 380, 980, f, 40, None, 14, (255, 230, 150, 60), 0.9, 0.4)
        ring_wave(c, 380, 980, f, t_div, 400, GOLD)
        title(c, "DIVINE SIGHT", f, t_div + 4, 620, 100, GOLD, hold=50)

def s_fire(c, f, lf, n):
    cam(c, lf, n, (1.1, 1.35), x=(540, 540), y=(1100, 1040), kicks=[(14, 18)])
    sky(c, "fire")
    hills(c, 1420, 130, (80, 20, 30), 8, 0.45)
    ground(c, GY, (70, 30, 35))
    expand_k = 1.3 + 0.5 * prog(f, _starts[2], _starts[2] + 45)
    rays_burst(c, 540, 980, f, 120, None, 24, (255, 190, 60, 80), 0.9, 0.7)
    c.glow(540, 960, 420, (255, 120, 40), 0.8, 1.0)
    for x in (180, 900):
        fire(c, x, GY, 1.0, f)
    lightning(c, 320, 60, 1000, f, _starts[2] + 8, 2)
    lightning(c, 780, 80, 1050, f, _starts[2] + 16, 3)
    # Arjuna standing in awe at edge
    draw_char(c, 240, GY, 1.25, "arjuna", act(f, "kneel", 2, expr="shock"), flip=True)
    draw_char(c, 580, GY, expand_k, "narasimha", act(f, "raise", 1, hold="chakra", holdL="trident", expr="stern"))
    ring_wave(c, 580, 1100, f, _starts[2] + 6, 750, (255, 200, 80))
    sparks(c, 580, 1000, f, _starts[2] + 10, 26, 7, (255, 220, 130), 300)
    title(c, "COSMIC FIRE", f, _starts[2] + 8, 620, 130, (255, 220, 100), hold=45)

def s_faces(c, f, lf, n):
    cam(c, lf, n, (1.1, 1.25), x=(540, 520), y=(1120, 1080))
    sky(c, "storm")
    hills(c, 1430, 130, (40, 20, 50), 9, 0.45)
    ground(c, GY, (60, 30, 40))
    mandala(c, 540, 960, 460, f, GOLD, 18, 0.9, 0.4)
    # multiple divine avatar heads/figures across the cosmic form
    draw_char(c, 240, GY, 1.2, "arjuna", act(f, "shout", 4, expr="shock"), flip=True)
    # Ghostly overlapping faces of Vishwaroopa
    draw_char(c, 440, GY, 1.4, "varaha", act(f, "strike", 5, expr="stern"))
    draw_char(c, 680, GY, 1.4, "bhairava", act(f, "fight", 6, expr="stern"), flip=True)
    draw_char(c, 560, GY, 1.75, "vishnu", act(f, "raise", 1, hold="chakra", expr="stern"))
    lightning(c, 540, 40, 900, f, _starts[3] + 12, 5)
    sparks(c, 540, 950, f, _starts[3] + 14, 28, 4, (255, 170, 70), 320)
    title(c, "BLAZING FACES", f, _starts[3] + 6, 620, 110, (255, 180, 80), hold=45)

def s_eyes(c, f, lf, n):
    cam(c, lf, n, (1.2, 1.35), x=(540, 540), y=(1100, 1060))
    sky(c, "night")
    stars(c, f, 120, seed=12)
    hills(c, 1460, 100, (40, 20, 60), 4, 0.45)
    ground(c, GY, (60, 35, 60))
    # Sun and Moon burning like eyes behind Vishwaroopa
    sun(c, 400, 720, 100, f, True, 0.8)
    moon(c, 680, 720, 80)
    rays_burst(c, 400, 720, f, 70, None, 16, (255, 210, 80, 70), 0.85, 0.5)
    rays_burst(c, 680, 720, f, 60, None, 14, (200, 220, 255, 60), 0.85, -0.4)
    c.glow(540, 950, 360, (255, 180, 90), 0.6, 1.0)
    draw_char(c, 540, GY, 1.8, "vishnu", act(f, "hips", 1, hold="conch", holdL="chakra", expr="stern"))
    draw_char(c, 240, GY, 1.15, "arjuna", act(f, "kneel", 2, expr="shock"), flip=True)
    title(c, "SUNS & MOONS", f, _starts[4] + 6, 620, 110, (255, 230, 150), hold=40)

def s_teeth(c, f, lf, n):
    cam(c, lf, n, (1.15, 1.3), x=(540, 560), y=(1110, 1070), kicks=[(10, 16)])
    sky(c, "fire")
    hills(c, 1430, 120, (60, 20, 30), 8, 0.45)
    ground(c, GY, (70, 30, 40))
    for x in (160, 920):
        fire(c, x, GY, 0.9, f)
    # Terrifying jaws / warriors being crushed into ash
    draw_char(c, 620, GY, 1.8, "narasimha", act(f, "strike", 1, expr="stern"))
    # Kings and warriors tumbling
    t_kings = T.start("kings, and heroes into ash.")
    w_act = "cry" if f < t_kings else "bow"
    draw_char(c, 340, GY, 1.25, "tyrant", act(f, w_act, 3, expr="shock"))
    draw_char(c, 840, GY, 1.2, "warrior", act(f, w_act, 4, hold="sword", expr="shock"), flip=True)
    sparks(c, 620, 1150, f, _starts[5] + 8, 30, 9, (255, 200, 100), 300)
    ring_wave(c, 620, 1150, f, _starts[5] + 10, 500, (255, 100, 60))
    if f < t_kings:
        title(c, "CRUSHED", f, _starts[5] + 6, 620, 120, (255, 100, 80), hold=35)
    else:
        title(c, "INTO ASH", f, t_kings + 4, 620, 120, (255, 210, 120), hold=30)

def s_time(c, f, lf, n):
    cam(c, lf, n, (1.1, 1.25), x=(540, 520), y=(1100, 1080))
    sky(c, "storm")
    stars(c, f, 60, seed=33)
    hills(c, 1440, 120, (50, 20, 60), 6, 0.5)
    ground(c, GY, (60, 35, 50))
    mandala(c, 540, 950, 480, f * 1.5, (255, 140, 60), 20, 0.9, 0.6)
    rays_burst(c, 540, 950, f, 90, None, 20, (255, 120, 40, 70), 0.9, 0.7)
    # The mouth of Time (Kala) consuming creation
    draw_char(c, 540, GY, 1.75, "bhairava", act(f, "raise", 1, hold="trident", expr="stern"))
    draw_char(c, 240, GY, 1.2, "arjuna", act(f, "plead", 2, expr="shock"), flip=True)
    lightning(c, 540, 40, 950, f, _starts[6] + 8, 7)
    sparks(c, 540, 1050, f, _starts[6] + 12, 24, 5, (255, 220, 140), 260)
    title(c, "TIME ITSELF", f, _starts[6] + 6, 620, 120, (255, 150, 70), hold=45)

def s_tremble(c, f, lf, n):
    cam(c, lf, n, (1.2, 1.35), x=(500, 460), y=(1130, 1110), kicks=[(8, 10)])
    sky(c, "fire")
    hills(c, 1440, 110, (80, 30, 40), 7, 0.5)
    ground(c, GY, (90, 45, 50))
    # Arjuna dropping bow, trembling
    draw_char(c, 420, GY, 1.55, "arjuna", act(f, "cry", 1, expr="shock", lean=0.08 * math.sin(f * 0.9)))
    # Bow dropped on ground
    c.arc(580, GY - 40, 40, 90, -40, 40, GOLD, 8)
    c.line([(580, GY - 130), (580, GY + 50)], (220, 220, 240), 3)
    # Krishna looming vast in background
    draw_char(c, 780, GY, 1.6, "vishnu", act(f, "stand", 2, hold="chakra", expr="stern"), flip=True)
    c.glow(780, 1050, 260, (255, 150, 60), 0.6, 1.0)
    sparks(c, 580, GY - 20, f, _starts[7] + 8, 16, 2, GOLD, 180)
    title(c, "WEAPONS FALL", f, _starts[7] + 6, 620, 110, (255, 190, 140), hold=45)

def s_friend(c, f, lf, n):
    cam(c, lf, n, (1.15, 1.25), x=(520, 540), y=(1120, 1100))
    sky(c, "dusk")
    sun(c, 540, 700, 140, f, True, 0.3)
    hills(c, 1430, 110, (110, 60, 80), 5, 0.5)
    ground(c, GY, (130, 80, 70))
    t_ret = _starts[8] + 45
    mandala(c, 680, 1120, 380, f, GOLD, 14, 0.9, 0.2)
    draw_char(c, 360, GY, 1.45, "arjuna", act(f, "plead", 2, expr="sad", mouth=talk(f, _starts[8], T.end("He weeps, pleading for his gentle friend to return..."))))
    # Krishna transitioning back to gentle friend
    if f < t_ret:
        draw_char(c, 700, GY, 1.55, "vishnu", act(f, "bless", 1, hold="chakra", expr="smile"), flip=True)
        c.glow(700, 1100, 220, (255, 200, 120), 0.5, 1.0)
    else:
        k = pop(f, t_ret, 12)
        draw_char(c, 700, GY, 1.5 * k, "krishna", act(f, "bless", 1, hold="flute", expr="smile"), flip=True) if k > 0.05 else None
        c.glow(700, 1100, 260, (255, 230, 150), 0.7, 1.0)
        rays_burst(c, 700, 1100, f, 60, None, 14, (255, 240, 170, 50), 0.9, 0.4)
    title(c, "GENTLE FRIEND", f, _starts[8] + 8, 620, 110, GOLD, hold=50)

def s_truth(c, f, lf, n):
    cam(c, lf, n, (1.1, 1.2), x=(540, 540), y=(1120, 1100))
    c.gradient([(0, (30, 20, 60)), (0.5, (120, 50, 70)), (1, (40, 20, 30))])
    border(c, 960, f, GOLD)
    border(c, 960, f, CRIMSON, 0.0, True)
    rays_burst(c, 540, 950, f, 90, None, 20, (255, 230, 160, 50), 0.0, 0.4)
    draw_char(c, 360, GY, 1.45, "arjuna", act(f, "bow", 2, expr="sad"), flip=True)
    draw_char(c, 680, GY, 1.55, "krishna", act(f, "bless", 1, hold="flute", expr="smile"))
    mandala(c, 680, 1120, 360, f, GOLD, 16, 0.9, 0.3)
    c.glow(680, 1100, 240, (255, 230, 150), 0.6, 1.0)
    t_div = T.word("He wanted truth, but divinity without mercy is terror.", 4)
    title(c, "TRUTH", f, _starts[9] + 6, 600, 130, GOLD, hold=35)
    if f >= t_div:
        title(c, "DIVINE TERROR", f, t_div + 4, 720, 100, (255, 110, 90))

def s_outro(c, f, lf, n):
    cam(c, lf, n, (1.05, 1.15), x=(540, 540), y=(1120, 1100))
    sky(c, "dusk")
    sun(c, 540, 780, 180, f, True, 0.25)
    hills(c, 1440, 110, (100, 50, 80), 5, 0.5)
    ground(c, GY, (130, 80, 70))
    mandala(c, 540, 1100, 440, f, GOLD, 18, 0.9, 0.3)
    rays_burst(c, 540, 1100, f, 80, None, 18, (255, 230, 150, 60), 0.9, 0.5)
    draw_char(c, 420, GY, 1.45, "arjuna", act(f, "namaste", 2, expr="smile"))
    draw_char(c, 660, GY, 1.5, "krishna", act(f, "bless", 1, hold="flute", expr="smile"), flip=True)
    title(c, "VISHWAROOPA", f, _starts[10] + 4, 600, 120, GOLD, hold=None)
    follow_button(c, W / 2, 1740, prog(f, _starts[10] + 20, T.total - 10))

FN = dict(
    hook=s_hook,
    sight=s_sight,
    fire=s_fire,
    faces=s_faces,
    eyes=s_eyes,
    teeth=s_teeth,
    time=s_time,
    tremble=s_tremble,
    friend=s_friend,
    truth=s_truth,
    outro=s_outro,
)

def render_frame(f):
    c = Canvas()
    name, a, b = shot_at(f)
    lf = f - a
    n = b - a
    FN[name](c, f, lf, n)
    c.vignette(0.38)
    if name in FLASH_SHOTS:
        c.flash(0.8 * max(0.0, 1 - lf / 6.0))
    sub(c, f)
    return c.finish()

# ----------------- audio cues -----------------

def _cues():
    C = [
        (0, "swell", 0.9),
        (T.start("Arjuna begs to see God") + 10, "rumble", 0.9),
        (T.word("Arjuna begs to see God, then screams.", 6), "slice", 1.0),
        (T.start("Between two armies"), "bell", 0.8),
        (T.start("Between two armies") + 45, "sparkle", 0.9),
        (T.start("The charioteer expands"), "thunk", 1.0),
        (T.start("The charioteer expands") + 12, "rumble", 0.9),
        (T.start("Thousands of blazing faces"), "riser", 0.8),
        (T.start("Thousands of blazing faces") + 14, "dhol", 0.9),
        (T.start("Suns and moons burn"), "chime", 0.9),
        (T.start("Countless sharp teeth crush"), "slice", 1.0),
        (T.start("Countless sharp teeth crush") + 6, "thunk", 0.9),
        (T.start("kings, and heroes into ash."), "dhol", 0.9),
        (T.start("Time itself marches"), "rumble", 1.0),
        (T.start("Arjuna trembles"), "heart", 1.0),
        (T.word("Arjuna trembles, dropping his weapons in horror.", 3), "thunk", 0.8),
        (T.start("He weeps, pleading"), "heart", 0.9),
        (T.start("He weeps, pleading") + 45, "chime", 0.9),
        (T.start("He wanted truth"), "swell", 0.9),
        (T.word("He wanted truth, but divinity without mercy is terror.", 4), "dhol", 0.9),
        (T.start("Subscribe for a new story"), "bell", 0.9),
        (T.start("Subscribe for a new story") + 25, "pop", 0.8),
    ]
    return sorted(C)

CUES = _cues()
MUSIC = dict(style="bells", sa=146.83)
