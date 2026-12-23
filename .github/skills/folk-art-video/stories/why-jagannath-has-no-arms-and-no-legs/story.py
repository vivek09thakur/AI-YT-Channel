import math
from folk2d import *
from folk2d.timeline import Timeline

T = Timeline()
GY = 1560

SHOT_DEFS = [
    ("hook", "Why do Jagannath's idols have no arms"),
    ("king", "King Indradyumna rules ancient Odisha."),
    ("dream", "He dreams of a blue god named Nila Madhava."),
    ("priest", "He sends a priest to find him."),
    ("tribal", "a tribal chief who worships the god secretly."),
    ("temple", "The king builds a grand temple in Puri."),
    ("vishwakarma", "He calls the divine architect Vishwakarma."),
    ("carpenter", "An old carpenter arrives and accepts the task."),
    ("privacy", "He demands twenty-one days of total privacy."),
    ("seal", "The king seals the workshop doors."),
    ("impatient", "The queen grows impatient."),
    ("break_scene", "The king breaks the seal and enters."),
    ("forms", "Three wooden forms lie on the floor."),
    ("voice", "A voice from the sky commands"),
    ("purana", "The Skanda Purana tells this origin"),
]

_starts = [0] + [T.start(s) for _, s in SHOT_DEFS[1:]]
SHOTS = [(n, _starts[i], _starts[i+1] if i+1 < len(_starts) else T.total) for i, (n, _) in enumerate(SHOT_DEFS)]
FLASH_SHOTS = {"dream", "temple", "vishwakarma", "break_scene", "voice", "purana"}

def shot_at(f):
    for n, a, b in SHOTS:
        if a <= f < b:
            return n, a, b
    return SHOTS[-1]

def cam(c, lf, n, z=(1.0, 1.0), x=(W/2, W/2), y=(1130, 1130), roll=0.0, kicks=()):
    p = smooth(lf / max(1, n))
    creep = lf * 0.0004
    kx = ky = 0.0
    for f0, amp in kicks:
        d = lf - f0
        if 0 <= d < 9:
            kx += amp * math.sin(d * 2.4) * (1 - d/9)
            ky += amp * 0.6 * math.cos(d * 3.1) * (1 - d/9)
    c.set_cam(lerp(x[0], x[1], p) + kx, lerp(y[0], y[1], p) + ky, lerp(z[0], z[1], p) + creep, roll)

def pop(f, f0, dur=9):
    return back(prog(f, f0, f0 + dur))

def talk(f, a, b):
    return 0.5 * abs(math.sin(f * 0.6)) if a <= f < b else 0.0

def sub(c, f):
    s, t = T.sub(f)
    if s:
        c.subtitle(s, t)

# ---------------- shots ----------------
def s_hook(c, f, lf, n):
    cam(c, lf, n, (1.7, 1.75), y=(1100, 1080))
    sky(c, "heaven")
    temple(c, 540, 1300, 0.8, 0.7)
    ground(c, GY, (120, 100, 80))
    draw_char(c, 540, GY, 1.8, "krishna", act(f, "stand", 1, expr="smile", hold="flute"))
    c.glow(540, 1100, 180, (255, 240, 200), 0.4, 1.0)

def s_king(c, f, lf, n):
    t_rule = T.start("King Indradyumna rules ancient Odisha.")
    cam(c, lf, n, (1.3, 1.4), x=(540, 480), y=(1150, 1120))
    sky(c, "day")
    sun(c, 900, 500, 100, f, True, 0.25)
    hills(c, 1420, 110, (80, 160, 120), 6, 0.5)
    palace(c, 540, 1300, 0.9, 0.6)
    ground(c, GY, (170, 120, 70))
    draw_char(c, 420, GY, 1.5, "king", act(f, "sit", 1, expr="stern", hold="sword"))
    if f >= t_rule + 20:
        draw_char(c, 660, GY, 1.3, "queen", act(f, "sit", 2, expr="smile"), flip=True)

def s_dream(c, f, lf, n):
    t_dream = T.start("He dreams of a blue god named Nila Madhava.")
    cam(c, lf, n, (1.2, 1.3), y=(1150, 1100), kicks=[(t_dream - _starts[2], 12)])
    sky(c, "night" if f < t_dream else "dream")
    stars(c, f, 60, ymax=800)
    moon(c, 860, 420, 80)
    hills(c, 1440, 120, (54, 44, 120), 3, 0.5)
    palace(c, 540, 1300, 0.7, 0.5)
    ground(c, GY, (90, 60, 80))
    draw_char(c, 330, GY, 1.4, "king", act(f, "meditate", 1, expr="closed", head=10))
    if f >= t_dream:
        k = pop(f, t_dream, 12)
        draw_char(c, 760, 900, 1.2 * k, "vishnu", act(f, "bless", 2, hold="chakra", expr="smile")) if k > 0.05 else None
        rays_burst(c, 760, 900, f, 80, None, 16, (100, 180, 255, 80), 0.9, 0.4)
        sparks(c, 760, 900, f, t_dream, 18, 5, (100, 200, 255), 200)

def s_priest(c, f, lf, n):
    t_send = T.start("He sends a priest to find him.")
    cam(c, lf, n, (1.2, 1.25), x=(500, 600))
    sky(c, "day")
    sun(c, 200, 450, 90, f, True, 0.25)
    hills(c, 1420, 110, (80, 160, 120), 6, 0.5)
    palace(c, 540, 1300, 0.8, 0.6)
    ground(c, GY, (170, 120, 70))
    draw_char(c, 330, GY, 1.4, "king", act(f, "point" if f >= t_send else "stand", 1, expr="stern"))
    draw_char(c, 660, GY, 1.3, "brahmin", act(f, "namaste" if f >= t_send else "stand", 2, expr="smile"), flip=True)
    if f >= t_send:
        sparks(c, 500, 1200, f, t_send, 12, 3, (255, 220, 150), 150)

def s_tribal(c, f, lf, n):
    t_meet = T.start("a tribal chief who worships the god secretly.")
    cam(c, lf, n, (1.1, 1.15), x=(540, 480))
    sky(c, "day")
    for x in (-100, 200, 900, 1200):
        tree(c, x, GY, 1.2, 1.0)
    ground(c, GY, (140, 100, 60))
    draw_char(c, 330, GY, 1.3, "brahmin", act(f, "walk", 1, expr="neutral"))
    draw_char(c, 700, GY, 1.3, "warrior", act(f, "stand", 2, hold="bow", expr="stern"), flip=True)
    if f >= t_meet:
        draw_char(c, 700, GY, 1.3, "warrior", act(f, "point", 2, hold="bow", expr="smile"), flip=True)
        c.glow(850, 1300, 120, (100, 200, 100), 0.5, 1.0)

def s_temple(c, f, lf, n):
    t_build = T.start("The king builds a grand temple in Puri.")
    cam(c, lf, n, (1.0, 1.18), y=(1150, 1100), kicks=[(t_build - _starts[5], 10)])
    sky(c, "day")
    sun(c, 880, 480, 100, f, True, 0.25)
    hills(c, 1420, 100, (80, 160, 120), 6, 0.5)
    q = ease_io(prog(f, t_build, T.end("The king builds a grand temple in Puri.")))
    palace(c, 540, 1300, 0.5 + 0.5 * q, 0.4 + 0.4 * q)
    ground(c, GY, (170, 120, 70))
    draw_char(c, 330, GY, 1.3, "king", act(f, "point", 1, expr="stern"))
    for i, x in enumerate((500, 650, 800)):
        draw_char(c, x, GY, 1.0, "villager", act(f, "walk", 2+i, hold="staff", expr="neutral"))

def s_vishwakarma(c, f, lf, n):
    t_call = T.start("He calls the divine architect Vishwakarma.")
    cam(c, lf, n, (1.15, 1.25), y=(1130, 1100), kicks=[(t_call - _starts[6], 14)])
    sky(c, "heaven" if f >= t_call else "day")
    if f >= t_call:
        stars(c, f, 40, ymax=600)
    hills(c, 1440, 120, (90, 50, 120), 4, 0.5)
    palace(c, 540, 1300, 0.8, 0.6)
    ground(c, GY, (130, 70, 70))
    draw_char(c, 330, GY, 1.4, "king", act(f, "namaste" if f >= t_call else "stand", 1, expr="smile"))
    if f >= t_call:
        k = pop(f, t_call, 12)
        draw_char(c, 760, GY, 1.4 * k, "brahma", act(f, "bless", 2, hold="staff", expr="smile"), flip=True) if k > 0.05 else None
        rays_burst(c, 760, 1150, f, 80, None, 16, (255, 240, 170, 60), 0.9, 0.5)
        sparks(c, 760, 1150, f, t_call, 20, 6, (255, 230, 150), 220)

def s_carpenter(c, f, lf, n):
    t_arrive = T.start("An old carpenter arrives and accepts the task.")
    cam(c, lf, n, (1.1, 1.15), x=(540, 480))
    sky(c, "day")
    hills(c, 1420, 110, (80, 160, 120), 6, 0.5)
    hut(c, 560, GY, 1.0, 0.95)
    ground(c, GY, (150, 110, 70))
    draw_char(c, 330, GY, 1.3, "king", act(f, "stand", 1, expr="smile"))
    if f >= t_arrive:
        k = pop(f, t_arrive, 12)
        draw_char(c, 760, GY, 1.3 * k, "sage", act(f, "namaste", 2, expr="smile"), flip=True) if k > 0.05 else None
        sparks(c, 540, 1200, f, t_arrive, 12, 4, (200, 220, 180), 150)

def s_privacy(c, f, lf, n):
    t_demand = T.start("He demands twenty-one days of total privacy.")
    cam(c, lf, n, (1.2, 1.25), x=(540, 600))
    sky(c, "day")
    hills(c, 1420, 110, (80, 160, 120), 6, 0.5)
    hut(c, 560, GY, 1.0, 0.95)
    ground(c, GY, (150, 110, 70))
    draw_char(c, 560, GY, 1.4, "sage", act(f, "point" if f >= t_demand else "stand", 1, expr="stern", hold="staff"))
    draw_char(c, 330, GY, 1.3, "king", act(f, "namaste" if f >= t_demand else "stand", 2, expr="smile"))
    if f >= t_demand:
        c.glow(560, 1100, 150, (255, 200, 100), 0.5, 1.0)

def s_seal(c, f, lf, n):
    t_seal = T.start("The king seals the workshop doors.")
    t_pass = T.start("Fifteen days pass.")
    cam(c, lf, n, (1.0, 1.05), y=(1150, 1150))
    sky(c, "day" if f < t_pass else "dusk")
    if f >= t_pass:
        stars(c, f, 30, ymax=700)
    hills(c, 1420, 110, (80, 160, 120), 6, 0.5)
    hut(c, 560, GY, 1.0, 0.95)
    ground(c, GY, (150, 110, 70))
    c.rrect(480, 1200, 680, 1560, 10, (80, 60, 40), INK, 4)
    if f >= t_seal:
        c.ell(580, 1300, 30, 20, CRIMSON, GOLD, 3)
    draw_char(c, 330, GY, 1.3, "king", act(f, "stand", 1, expr="stern"))
    draw_char(c, 760, GY, 1.3, "queen", act(f, "stand", 2, expr="neutral"), flip=True)

def s_impatient(c, f, lf, n):
    t_impatient = T.start("The queen grows impatient.")
    t_beg = T.start("She begs the king to open the doors.")
    cam(c, lf, n, (1.1, 1.2), x=(500, 600))
    sky(c, "dusk")
    sun(c, 800, 600, 120, f, True, 0.2)
    hills(c, 1420, 110, (80, 160, 120), 6, 0.5)
    palace(c, 540, 1300, 0.8, 0.6)
    ground(c, GY, (170, 120, 70))
    draw_char(c, 330, GY, 1.4, "king", act(f, "think" if f < t_beg else "plead", 1, expr="stern" if f < t_beg else "sad"))
    draw_char(c, 660, GY, 1.3, "queen", act(f, "stand" if f < t_impatient else ("point" if f < t_beg else "raise"), 2, expr="sad" if f < t_impatient else ("stern" if f < t_beg else "smile")), flip=True)
    if f >= t_beg:
        sparks(c, 500, 1200, f, t_beg, 10, 2, (255, 150, 150), 120)

def s_break_scene(c, f, lf, n):
    t_break = T.start("The king breaks the seal and enters.")
    t_empty = T.start("The workshop is empty.")
    t_vanish = T.start("The carpenter has vanished.")
    cam(c, lf, n, (1.0, 1.15), x=(540, 540), y=(1150, 1130), kicks=[(t_break - _starts[11], 16)])
    sky(c, "dusk" if f < t_empty else "storm")
    if f >= t_empty:
        rain(c, f, 50)
    hills(c, 1400, 120, (40, 34, 70), 8, 0.45)
    hut(c, 560, GY, 1.0, 0.95)
    ground(c, GY, (100, 70, 70))
    if f >= t_break:
        c.rrect(480, 1200, 680, 1560, 10, (60, 40, 30), INK, 4)
        for i in range(5):
            c.poly([(500+i*40, 1400), (510+i*40, 1380), (520+i*40, 1400)], (80, 60, 40), INK, 2)
    draw_char(c, 330 if f < t_break else 450, GY, 1.4, "king", act(f, "walk" if f >= t_break else "stand", 1, expr="stern" if f < t_empty else "shock"))
    if f >= t_empty:
        for i, x in enumerate((400, 540, 680)):
            c.rrect(x-50, 1450, x+50, 1560, 5, (130, 100, 60), INK, 3)
            c.ell(x, 1380, 60, 50, (130, 100, 60), INK, 3)
            c.ell(x-18, 1380, 12, 14, (255, 255, 255), INK, 2)
            c.ell(x+18, 1380, 12, 14, (255, 255, 255), INK, 2)
            c.ell(x-18, 1380, 6, 8, INK, INK, 0)
            c.ell(x+18, 1380, 6, 8, INK, INK, 0)
            c.arc(x, 1410, 20, 10, 0, math.pi, CRIMSON, 3)
        sparks(c, 540, 1380, f, t_empty, 16, 4, (255, 220, 150), 180)

def s_forms(c, f, lf, n):
    t_eyes = T.start("They have round eyes and smiling faces.")
    t_nolimbs = T.start("But they have no arms and no legs.")
    cam(c, lf, n, (1.1, 1.2), y=(1130, 1100))
    sky(c, "storm")
    rain(c, f, 40)
    hills(c, 1400, 120, (40, 34, 70), 8, 0.45)
    hut(c, 560, GY, 1.0, 0.95)
    ground(c, GY, (100, 70, 70))
    for i, x in enumerate((400, 540, 680)):
        c.rrect(x-50, 1450, x+50, 1560, 5, (130, 100, 60), INK, 3)
        c.ell(x, 1380, 60, 50, (130, 100, 60), INK, 3)
        c.ell(x-18, 1380, 12, 14, (255, 255, 255), INK, 2)
        c.ell(x+18, 1380, 12, 14, (255, 255, 255), INK, 2)
        c.ell(x-18, 1380, 6, 8, INK, INK, 0)
        c.ell(x+18, 1380, 6, 8, INK, INK, 0)
        c.arc(x, 1410, 20, 10, 0, math.pi, CRIMSON, 3)
    draw_char(c, 330, GY, 1.3, "king", act(f, "kneel" if f >= t_nolimbs else "stand", 1, expr="shock" if f >= t_eyes else "stern"))
    if f >= t_nolimbs:
        ring_wave(c, 540, 1380, f, t_nolimbs, 400, (255, 200, 100), 1.0, 30)

def s_voice(c, f, lf, n):
    t_voice = T.start("A voice from the sky commands")
    cam(c, lf, n, (1.15, 1.3), y=(1130, 1080), kicks=[(t_voice - _starts[13], 18)])
    sky(c, "heaven")
    stars(c, f, 80)
    sun(c, 540, 500, 150, f, True, 0.3)
    hills(c, 1440, 120, (90, 40, 110), 7, 0.5)
    ground(c, GY, (110, 60, 70))
    draw_char(c, 540, GY, 1.5, "king", act(f, "kneel", 1, expr="closed", head=-10))
    if f >= t_voice:
        rays_burst(c, 540, 600, f, 100, None, 20, (255, 240, 170, 80), 0.0, 0.6)
        ring_wave(c, 540, 1150, f, t_voice, 600, (255, 230, 150), 1.0, 40)
        sparks(c, 540, 1150, f, t_voice, 30, 10, (255, 240, 200), 300)

def s_purana(c, f, lf, n):
    t_sub = T.start("Subscribe for a new story every day.")
    cam(c, lf, n, (1.0, 1.08), y=(1100, 1130))
    sky(c, "dusk")
    sun(c, W/2, 820, 240, f, True, 0.2)
    stars(c, f, 50, ymax=600)
    hills(c, 1450, 130, (90, 40, 110), 7, 0.5)
    temple(c, 540, 1300, 1.0, 0.7)
    ground(c, GY, (110, 60, 70))
    for i, x in enumerate((380, 540, 700)):
        c.rrect(x-60, 1400, x+60, 1560, 5, (130, 100, 60), INK, 3)
        c.ell(x, 1320, 70, 60, (130, 100, 60), INK, 3)
        c.ell(x-22, 1320, 14, 16, (255, 255, 255), INK, 2)
        c.ell(x+22, 1320, 14, 16, (255, 255, 255), INK, 2)
        c.ell(x-22, 1320, 7, 9, INK, INK, 0)
        c.ell(x+22, 1320, 7, 9, INK, INK, 0)
        c.arc(x, 1355, 25, 12, 0, math.pi, CRIMSON, 3)
    draw_char(c, 200, GY, 1.2, "devotee", act(f, "namaste", 1, expr="smile"))
    draw_char(c, 880, GY, 1.2, "devotee", act(f, "namaste", 2, expr="smile"), flip=True)
    if f >= t_sub:
        follow_button(c, W/2, 1750, prog(f, t_sub, T.total - 10))

FN = dict(
    hook=s_hook, king=s_king, dream=s_dream, priest=s_priest, tribal=s_tribal,
    temple=s_temple, vishwakarma=s_vishwakarma, carpenter=s_carpenter,
    privacy=s_privacy, seal=s_seal, impatient=s_impatient, break_scene=s_break_scene,
    forms=s_forms, voice=s_voice, purana=s_purana
)

def render_frame(f):
    c = Canvas()
    name, a, b = shot_at(f)
    lf = f - a
    n = b - a
    FN[name](c, f, lf, n)
    c.vignette(0.38)
    if name in FLASH_SHOTS:
        c.flash(0.85 * max(0.0, 1 - lf / 6.0))
    sub(c, f)
    return c.finish()

# ---------------- sound ----------------
def _cues():
    C = [
        (0, "swell", 0.6),
        (T.start("Why do Jagannath's idols have no arms"), "chime", 0.8),
        (T.start("King Indradyumna rules ancient Odisha."), "bell", 0.7),
        (T.start("He dreams of a blue god named Nila Madhava."), "sparkle", 0.9),
        (T.start("He sends a priest to find him."), "whoosh", 0.6),
        (T.start("a tribal chief who worships the god secretly."), "pop", 0.7),
        (T.start("The king builds a grand temple in Puri."), "dhol", 0.8),
        (T.start("He calls the divine architect Vishwakarma."), "chime", 0.9),
        (T.start("An old carpenter arrives and accepts the task."), "pop", 0.7),
        (T.start("He demands twenty-one days of total privacy."), "riser", 0.7),
        (T.start("The king seals the workshop doors."), "thunk", 0.8),
        (T.start("Fifteen days pass."), "rumble", 0.6),
        (T.start("The queen grows impatient."), "heart", 0.7),
        (T.start("She begs the king to open the doors."), "click", 0.6),
        (T.start("The king breaks the seal and enters."), "slice", 0.9),
        (T.start("The workshop is empty."), "sparkle", 0.8),
        (T.start("The carpenter has vanished."), "whoosh", 0.7),
        (T.start("Three wooden forms lie on the floor."), "thunk", 0.7),
        (T.start("They have round eyes and smiling faces."), "chime", 0.7),
        (T.start("But they have no arms and no legs."), "thunk", 0.9),
        (T.start("A voice from the sky commands"), "swell", 1.0),
        (T.start("The Skanda Purana tells this origin"), "bell", 0.8),
        (T.start("Subscribe for a new story every day."), "pop", 0.8),
    ]
    return sorted(C)

CUES = _cues()
MUSIC = dict(style="bells")
