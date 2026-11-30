"""story.py - Why Kartikeya Lost the Race to Ganesha in folk2d."""
import math
from folk2d import *
from folk2d.timeline import Timeline

T = Timeline()
GY = 1560

SHOT_DEFS = [
    ("contest", "Two divine brothers stand ready"),
    ("flight", "Kartikeya mounts his blazing peacock"),
    ("shrines", "He expects to easily win"),
    ("kailash", "Back on Mount Kailash"),
    ("pradakshina", "He steps forward"),
    ("question", "A bewildered Shiva asks"),
    ("revelation", "Ganesha calmly replies that his entire"),
    ("verdict", "Kartikeya returns exhausted from the stars"),
]

_starts = [0] + [T.start(s) for _, s in SHOT_DEFS[1:]]
SHOTS = [(n, _starts[i], _starts[i + 1] if i + 1 < len(_starts) else T.total) for i, (n, _) in enumerate(SHOT_DEFS)]
FLASH_SHOTS = {"flight", "kailash", "verdict"}

def shot_at(f):
    for n, a, b in SHOTS:
        if a <= f < b: return n, a, b
    return SHOTS[-1]

def cam(c, lf, n, z=(1.0, 1.0), x=(W / 2, W / 2), y=(1130, 1130), roll=0.0, kicks=()):
    p = smooth(lf / max(1, n)); creep = lf * 0.0003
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

def draw_mango(c, x, y, s=1.0, f=0, par=1.0):
    c.glow(x, y, 90 * s, (255, 215, 60), 0.8 + 0.2 * math.sin(f * 0.2), par)
    c.ell(x, y, 42 * s, 54 * s, (255, 185, 30), INK, 4, par)
    c.ell(x - 10 * s, y - 6 * s, 34 * s, 44 * s, (255, 215, 60), par=par)
    c.arc(x + 14 * s, y + 26 * s, 16 * s, 20 * s, -30, 80, (220, 80, 20), 5, par)
    c.poly([(x, y - 50 * s), (x + 28 * s, y - 72 * s), (x + 18 * s, y - 48 * s)], (60, 160, 60), INK, 3, par)

# ---------------- shots ----------------

def s_contest(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.1), y=(1130, 1100))
    sky(c, "heaven"); stars(c, f, 45, ymax=600)
    mountain(c, 540, 1420, 1100, 640, (190, 210, 235), True, 0.4)
    hills(c, 1450, 90, (160, 190, 220), 4, 0.5)
    ground(c, GY, (225, 235, 245))
    draw_char(c, 240, GY, 1.35, "warrior", act(f, "stand", 1, hold="spear", expr="stern"))
    draw_char(c, 840, GY, 1.3, "ganesha", act(f, "stand", 2, expr="smile"), flip=True)
    draw_char(c, 540, GY - 30, 1.1, "sage", act(f, "bless", 3, hold="staff", expr="smile"))
    t_mango = T.start("magical mango.")
    t_race = T.start("the entire universe")
    draw_mango(c, 540, 960 + 10 * math.sin(f * 0.1), 1.1, f)
    title(c, "THE RACE", f, _starts[0] + 6, 600, 110, hold=45)
    if f >= t_race:
        title(c, "THE COSMOS", f, t_race + 2, 600, 105, (255, 230, 140), hold=40)
    if f >= t_mango:
        sparks(c, 540, 960, f, t_mango, 24, 7, (255, 220, 80), 220)
        ring_wave(c, 540, 960, f, t_mango, 450, (255, 215, 60))

def s_flight(c, f, lf, n):
    cam(c, lf, n, (1.1, 1.25), x=(W / 2, 580), y=(1050, 1020))
    sky(c, "night"); stars(c, f, 140, ymax=1800)
    for i, sx in enumerate((200, 880)):
        mandala(c, sx, 600 + i * 200, 180, f * 0.6, (120, 180, 255), 12, 0.2, 0.5)
    rays_burst(c, 540, 950, f, 100, None, 20, (140, 200, 255, 45), 0.3, 0.8)
    q = ease_io(prog(f, _starts[1], SHOTS[1][2]))
    kx = lerp(-120, 1200, q)
    ky = 1080 - 140 * math.sin(q * math.pi * 2)
    c.glow(kx, ky, 220, (255, 180, 80), 0.55, 1.0)
    for trail in range(1, 5):
        c.glow(kx - trail * 45, ky, 160 - trail * 25, (80, 160, 255), 0.4 / trail, 1.0)
    draw_animal(c, "peacock", kx - 40, ky + 130, 1.5, f)
    draw_char(c, kx, ky, 1.3, "warrior", act(f, "fly", 1, hold="spear", expr="stern"))
    t_speed = T.start("the starry cosmos at impossible speed")
    title(c, "KARTIKEYA", f, _starts[1] + 6, 620, 120, GOLD, hold=50)
    if f >= t_speed:
        title(c, "LIGHTNING SPEED", f, t_speed + 2, 620, 95, (160, 220, 255), hold=45)

def s_shrines(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.15), x=(540, 500), y=(1130, 1100))
    sky(c, "dusk"); sun(c, 860, 520, 110, f, True, 0.2)
    hills(c, 1420, 100, (110, 60, 100), 5, 0.4)
    temple(c, 240, GY, 1.1, 0.8)
    temple(c, 840, GY, 0.85, 0.8)
    ground(c, GY, (140, 80, 80))
    q = prog(f, _starts[2], SHOTS[2][2])
    kx = lerp(150, 930, q)
    draw_char(c, kx, GY, 1.35, "warrior", act(f, "run", 1, hold="spear", expr="stern"))
    draw_animal(c, "peacock", kx - 70, GY + 10, 1.0, f)
    draw_char(c, 540, GY, 1.05, "sage", act(f, "bless", 4, hold="staff", expr="smile"), flip=True)
    t_win = T.start("He expects to easily win")
    t_narada = T.start("the divine prize left by sage Narada")
    if f >= t_win:
        title(c, "EACH SHRINE", f, t_win + 4, 620, 110, (255, 220, 150), hold=40)
    if f >= t_narada:
        draw_mango(c, 540, 1040, 0.85, f)
        sparks(c, 540, 1040, f, t_narada, 18, 5, (255, 215, 80), 160)

def s_kailash(c, f, lf, n):
    cam(c, lf, n, (1.05, 1.18), x=(W / 2, 520), y=(1120, 1100))
    sky(c, "heaven"); stars(c, f, 60, ymax=700)
    mountain(c, 540, 1440, 1200, 700, (200, 225, 245), True, 0.35)
    hills(c, 1460, 80, (170, 205, 235), 6, 0.5)
    ground(c, GY, (230, 240, 250))
    c.poly([(220, GY + 15), (860, GY + 15), (780, GY - 90), (300, GY - 90)], (200, 150, 60), INK, 4, 0.95)
    draw_char(c, 420, GY, 1.45, "shiva", act(f, "meditate", 1, hold="trident", expr="smile"))
    draw_char(c, 660, GY, 1.35, "parvati", act(f, "sit", 2, expr="smile"), flip=True)
    draw_char(c, 180, GY, 1.25, "ganesha", act(f, "stand", 3, expr="smile"))
    draw_animal(c, "mouse", 120, GY, 0.45, f)
    t_smile = T.start("Ganesha simply smiles")
    title(c, "MOUNT KAILASH", f, _starts[3] + 6, 620, 105, GOLD, hold=45)
    if f >= t_smile:
        mandala(c, 180, 1260, 220, f * 0.4, (255, 220, 140), 12, 0.9, 0.3)
        c.glow(180, 1260, 180, (255, 225, 130), 0.6, 1.0)
        title(c, "CALM WISDOM", f, t_smile + 4, 620, 110, (255, 230, 170), hold=45)

def s_pradakshina(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.15), x=(540, 540), y=(1130, 1120))
    sky(c, "heaven"); stars(c, f, 50, ymax=600)
    mountain(c, 540, 1460, 1150, 660, (200, 225, 245), True, 0.4)
    ground(c, GY, (230, 240, 250))
    t_start_walk = T.start("and walks slowly three times")
    walk_p = prog(f, t_start_walk, SHOTS[4][2]) * 3.0
    angle = walk_p * math.pi * 2.0
    gx = 540 + math.cos(angle) * 360
    gz = math.sin(angle)
    g_scale = lerp(1.05, 1.45, (gz + 1) * 0.5)
    c.arc(540, GY - 10, 360, 110, 0, 360, (255, 215, 80), 3, 0.95)
    c.poly([(260, GY + 15), (820, GY + 15), (760, GY - 80), (320, GY - 80)], (200, 150, 60), INK, 4, 0.95)
    if gz < 0:
        draw_char(c, gx, GY + 20 * gz, g_scale, "ganesha", act(f, "walk", 1, expr="smile"), flip=(math.cos(angle) < 0))
    draw_char(c, 430, GY, 1.4, "shiva", act(f, "sit", 2, hold="trident", expr="smile"))
    draw_char(c, 650, GY, 1.35, "parvati", act(f, "sit", 3, expr="smile"), flip=True)
    if gz >= 0:
        draw_char(c, gx, GY + 20 * gz, g_scale, "ganesha", act(f, "walk", 1, expr="smile"), flip=(math.cos(angle) < 0))
    title(c, "PRADAKSHINA", f, _starts[4] + 6, 620, 110, GOLD, hold=50)
    if f >= T.start("Lord Shiva and Goddess Parvati"):
        title(c, "THREE CIRCLES", f, T.start("Lord Shiva and Goddess Parvati"), 620, 100, (255, 230, 150), hold=40)

def s_question(c, f, lf, n):
    cam(c, lf, n, (1.1, 1.25), x=(520, 480), y=(1130, 1110))
    sky(c, "heaven"); stars(c, f, 40, ymax=600)
    mountain(c, 540, 1460, 1100, 620, (190, 220, 240), True, 0.4)
    ground(c, GY, (230, 240, 250))
    t_why = T.start("his younger son why he performs")
    t_end_ask = T.end("circular walk.")
    draw_char(c, 360, GY, 1.5, "shiva", act(f, "point", 1, hold="trident", expr="shock", mouth=talk(f, _starts[5], t_end_ask)))
    draw_char(c, 620, GY, 1.35, "parvati", act(f, "sit", 2, expr="neutral"), flip=True)
    draw_char(c, 840, GY, 1.25, "ganesha", act(f, "namaste", 3, expr="smile"), flip=True)
    title(c, "THE QUESTION", f, _starts[5] + 4, 620, 110, (255, 230, 160), hold=40)
    if f >= t_why:
        c.arc(840, GY - 100, 80, 80, 0, 360, GOLD, 4)

def s_revelation(c, f, lf, n):
    cam(c, lf, n, (1.12, 1.25), x=(540, 540), y=(1110, 1090))
    sky(c, "heaven")
    stars(c, f, 70, ymax=700)
    rays_burst(c, 540, 1180, f, 90, None, 22, (255, 230, 140, 55), 0.9, 0.4)
    mandala(c, 540, 1180, 440, f * 0.4, GOLD, 16, 0.9, 0.25)
    ground(c, GY, (230, 240, 250))
    t_end_rep = T.end("his mother and father.")
    draw_char(c, 340, GY, 1.45, "shiva", act(f, "bless", 1, hold="trident", expr="smile"))
    draw_char(c, 740, GY, 1.35, "parvati", act(f, "bless", 2, expr="smile"), flip=True)
    draw_char(c, 540, GY, 1.35, "ganesha", act(f, "namaste", 3, expr="smile", mouth=talk(f, _starts[6], t_end_rep)))
    title(c, "THE COSMOS", f, _starts[6] + 4, 620, 120, GOLD, hold=45)
    t_par = T.start("begins and ends with his mother")
    if f >= t_par:
        c.glow(540, 1180, 320, (255, 230, 160), 0.55, 1.0)
        ring_wave(c, 540, 1180, f, t_par, 520, GOLD)
        title(c, "PARENTS ARE THE WORLD", f, t_par + 4, 620, 84, (255, 240, 200))

def s_verdict(c, f, lf, n):
    cam(c, lf, n, (1.05, 1.2), x=(540, 520), y=(1120, 1100), kicks=[(T.start("only to find the golden fruit") - _starts[7], 10)])
    sky(c, "heaven"); stars(c, f, 60, ymax=700)
    mountain(c, 540, 1460, 1150, 660, (200, 225, 245), True, 0.4)
    ground(c, GY, (230, 240, 250))
    t_prize = T.start("only to find the golden fruit")
    t_wis = T.start("to wisdom over speed.")
    draw_char(c, 180, GY, 1.3, "warrior", act(f, "bow" if f >= t_prize else "stand", 1, hold="spear", expr="sad" if f >= t_prize else "shock"))
    draw_animal(c, "peacock", 100, GY + 10, 0.9, f)
    draw_char(c, 420, GY, 1.45, "shiva", act(f, "bless", 2, hold="trident", expr="smile"))
    draw_char(c, 620, GY, 1.35, "parvati", act(f, "bless", 3, expr="smile"), flip=True)
    draw_char(c, 840, GY, 1.35, "ganesha", act(f, "give" if f >= t_prize else "stand", 4, hold="bowl" if f >= t_prize else None, expr="smile"), flip=True)
    if f < t_prize:
        draw_mango(c, 520, 1020, 1.0, f)
    else:
        c.glow(840, 1260, 200, (255, 215, 60), 0.7, 1.0)
    title(c, "EXHAUSTED", f, _starts[7] + 4, 620, 110, (255, 190, 140), hold=40)
    if f >= t_wis:
        sparks(c, 840, 1260, f, t_wis, 26, 8, (255, 220, 90), 240)
        ring_wave(c, 840, 1260, f, t_wis, 500, GOLD)
        title(c, "WISDOM OVER SPEED", f, t_wis + 2, 620, 90, GOLD)
    if f >= T.end("to wisdom over speed.") + 15:
        follow_button(c, W / 2, 1740, prog(f, T.end("to wisdom over speed.") + 15, T.total - 10))

FN = dict(
    contest=s_contest, flight=s_flight, shrines=s_shrines, kailash=s_kailash,
    pradakshina=s_pradakshina, question=s_question, revelation=s_revelation, verdict=s_verdict,
)

def render_frame(f):
    c = Canvas()
    name, a, b = shot_at(f)
    lf = f - a; n = b - a
    FN[name](c, f, lf, n)
    c.vignette(0.35)
    if name in FLASH_SHOTS:
        c.flash(0.75 * max(0.0, 1 - lf / 6.0))
    sub(c, f)
    return c.finish()

def _cues():
    C = [
        (0, "swell", 0.8),
        (T.start("magical mango."), "sparkle", 0.9),
        (T.start("Kartikeya mounts his blazing peacock"), "whoosh", 0.9),
        (T.start("the starry cosmos at impossible speed"), "riser", 0.8),
        (T.start("He expects to easily win"), "thunk", 0.7),
        (T.start("Back on Mount Kailash"), "chime", 0.9),
        (T.start("Ganesha simply smiles"), "sparkle", 0.85),
        (T.start("He steps forward"), "bell", 0.8),
        (T.start("and walks slowly three times"), "dhol", 0.7),
        (T.start("Lord Shiva and Goddess Parvati"), "chime", 0.8),
        (T.start("A bewildered Shiva asks"), "pop", 0.7),
        (T.start("Ganesha calmly replies that his entire"), "chime", 0.9),
        (T.start("begins and ends with his mother"), "swell", 0.95),
        (T.start("Kartikeya returns exhausted from the stars"), "rumble", 0.8),
        (T.start("only to find the golden fruit"), "thunk", 0.9),
        (T.start("to wisdom over speed."), "bell", 1.0),
        (T.start("to wisdom over speed.") + 8, "sparkle", 0.9),
    ]
    return sorted(C)

CUES = _cues()
MUSIC = dict(style="bells", sa=146.83)
