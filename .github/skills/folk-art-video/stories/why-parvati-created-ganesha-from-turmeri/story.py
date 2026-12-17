"""story.py - Why Parvati Created Ganesha from Turmeric Paste."""
import math
from folk2d import *
from folk2d.timeline import Timeline

T = Timeline()
GY = 1560

SHOT_DEFS = [
    ("alone", "On Mount Kailash"),
    ("guards", "Shiva's fierce guards answer"),
    ("privacy", "her privacy vanishes"),
    ("turmeric", "She takes golden turmeric"),
    ("sculpt", "She molds a child"),
    ("duty", "She asks him for one duty"),
    ("return_shiva", "When Shiva returns"),
    ("confront", "He refuses to step aside"),
    ("reveal", "Parvati did not create a protector"),
]

_starts = [0] + [T.start(s) for _, s in SHOT_DEFS[1:]]
SHOTS = [(n, _starts[i], _starts[i + 1] if i + 1 < len(_starts) else T.total) for i, (n, _) in enumerate(SHOT_DEFS)]
FLASH_SHOTS = {"guards", "turmeric", "return_shiva", "reveal"}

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

# ---------------- SHOT FUNCTIONS ----------------

def s_alone(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.12), x=(540, 500), y=(1150, 1120))
    sky(c, "night")
    stars(c, f, 80, ymax=700)
    mountain(c, 260, 1460, 950, 560, (50, 50, 110), True, 0.3)
    mountain(c, 840, 1480, 850, 480, (65, 55, 125), True, 0.4)
    hills(c, 1480, 90, (75, 60, 130), 2, 0.5)
    ground(c, GY, (85, 70, 110))
    temple(c, 780, GY, 0.85, 0.8)

    t_gods = T.start("even among the gods")
    c.glow(400, 1120, 260, (255, 210, 130), 0.4, 1.0)
    draw_char(c, 400, GY, 1.45, "parvati", act(f, "think" if f < t_gods else "sad", 1, expr="sad"))
    title(c, "KAILASH", f, _starts[0] + 6, 620, 130, GOLD, hold=50)

def s_guards(c, f, lf, n):
    cam(c, lf, n, (1.05, 1.15), x=(500, 540), y=(1130, 1120))
    sky(c, "dusk")
    mountain(c, 500, 1500, 1000, 520, (70, 50, 95), True, 0.3)
    hills(c, 1470, 80, (90, 60, 105), 4, 0.5)
    palace(c, 540, 1320, 0.9, 0.6)
    ground(c, GY, (120, 75, 80))

    t_bow = T.start("They bow to her")
    # Shiva meditating in background, ganas answering him
    draw_char(c, 820, GY, 1.25, "shiva", act(f, "meditate", 2, hold="trident", expr="closed"))
    draw_char(c, 460, GY, 1.25, "warrior", act(f, "bow" if f >= t_bow else "stand", 3, hold="spear", expr="stern"), flip=True)
    draw_char(c, 200, GY, 1.35, "parvati", act(f, "stand", 1, expr="stern"))
    title(c, "SHIVA'S GUARDS", f, _starts[1] + 4, 630, 90, (255, 210, 140), hold=45)

def s_privacy(c, f, lf, n):
    cam(c, lf, n, (1.1, 1.22), x=(520, 500), y=(1120, 1100))
    sky(c, "storm")
    hills(c, 1460, 100, (60, 40, 75), 5, 0.45)
    pillar(c, 180, GY, 600, 1.0, 0.9)
    pillar(c, 900, GY, 600, 1.0, 0.9)
    ground(c, GY, (75, 45, 60))

    # Guard walking straight past her privacy
    draw_char(c, 360, GY, 1.45, "parvati", act(f, "shout", 1, expr="sad"))
    draw_char(c, 720, GY, 1.35, "warrior", act(f, "walk", 4, hold="staff", expr="stern"), flip=True)
    title(c, "NO PRIVACY", f, _starts[2] + 4, 630, 110, (255, 120, 100), hold=40)

def s_turmeric(c, f, lf, n):
    cam(c, lf, n, (1.15, 1.28), x=(540, 540), y=(1110, 1100))
    sky(c, "dawn")
    palace(c, 540, 1340, 0.85, 0.55)
    hills(c, 1460, 90, (140, 80, 110), 3, 0.5)
    ground(c, GY, (150, 100, 70))

    # Glowing saffron turmeric aura
    c.glow(540, 1200, 300, GOLD, 0.6 + 0.1 * math.sin(f * 0.2), 1.0)
    mandala(c, 540, 1180, 380, f, GOLD, 14, 0.9, 0.25)
    draw_char(c, 540, GY, 1.5, "parvati", act(f, "cradle", 1, hold="bowl", expr="smile"))
    title(c, "TURMERIC PASTE", f, _starts[3] + 4, 630, 90, GOLD, hold=55)

def s_sculpt(c, f, lf, n):
    t_breath = T.start("and breathes pure life")
    cam(c, lf, n, (1.1, 1.25), x=(520, 540), y=(1120, 1100), kicks=[(t_breath - _starts[4], 8)])
    sky(c, "heaven")
    stars(c, f, 60, ymax=600)
    ground(c, GY, (140, 95, 75))

    alive = f >= t_breath
    c.glow(660, 1260, 220 if alive else 150, GOLD, 0.8, 1.0)
    if alive:
        ring_wave(c, 660, 1240, f, t_breath, 450, GOLD)
        sparks(c, 660, 1240, f, t_breath, 24, 8, (255, 235, 160), 220)
        rays_burst(c, 660, 1240, f, 60, None, 14, (255, 230, 140, 50), 0.9, 0.4)

    draw_char(c, 360, GY, 1.45, "parvati", act(f, "give" if not alive else "bless", 1, expr="smile", mouth=talk(f, t_breath, T.end("and breathes pure life"))))
    # Ganesha formed as child
    draw_char(c, 680, GY, 1.15, "ganesha", act(f, "stand" if alive else "meditate", 5, expr="smile"), flip=True)
    if alive:
        title(c, "BREATH OF LIFE", f, t_breath + 4, 630, 90, (255, 240, 180), hold=40)

def s_duty(c, f, lf, n):
    t_door = T.start("guard her inner chamber")
    cam(c, lf, n, (1.05, 1.18), x=(540, 520), y=(1130, 1120))
    sky(c, "dawn")
    pillar(c, 240, GY, 700, 1.1, 0.95)
    pillar(c, 840, GY, 700, 1.1, 0.95)
    ground(c, GY, (130, 85, 75))

    draw_char(c, 340, GY, 1.4, "parvati", act(f, "point" if f < t_door else "bless", 1, expr="smile", mouth=talk(f, _starts[5], T.end("guard her inner chamber"))))
    # Ganesha stands steadfast as defender
    draw_char(c, 720, GY, 1.25, "ganesha", act(f, "namaste" if f < t_door else "stand", 5, hold="staff", expr="stern"), flip=True)
    title(c, "LET NO SOUL ENTER", f, t_door + 6, 630, 80, GOLD, hold=50)

def s_return_shiva(c, f, lf, n):
    t_block = T.start("an unknown boy blocks")
    t_dest = T.start("the path of the Destroyer")
    cam(c, lf, n, (1.08, 1.22), x=(540, 540), y=(1130, 1100), kicks=[(t_block - _starts[6], 10)])
    sky(c, "storm" if f >= t_dest else "dusk")
    mountain(c, 540, 1480, 1100, 560, (55, 45, 95), True, 0.35)
    hills(c, 1460, 90, (80, 50, 85), 6, 0.5)
    pillar(c, 520, GY, 700, 1.0, 0.9)
    ground(c, GY, (95, 60, 75))

    if f >= t_dest:
        lightning(c, 300, 40, 900, f, t_dest, 3)

    draw_char(c, 280, GY, 1.5, "shiva", act(f, "walk" if f < t_block else "shout", 2, hold="trident", expr="stern", mouth=talk(f, t_dest, T.end("the path of the Destroyer of Worlds."))))
    draw_char(c, 740, GY, 1.25, "ganesha", act(f, "raise", 5, hold="staff", expr="stern"), flip=True)
    title(c, "THE PATH BLOCKED", f, t_block + 4, 630, 85, (255, 140, 120), hold=45)

def s_confront(c, f, lf, n):
    t_god = T.start("even for God himself")
    cam(c, lf, n, (1.18, 1.3), x=(540, 560), y=(1120, 1090), kicks=[(t_god - _starts[7], 12)])
    sky(c, "fire" if f >= t_god else "storm")
    hills(c, 1440, 110, (70, 30, 55), 7, 0.45)
    ground(c, GY, (85, 40, 50))
    fire(c, 140, GY, 0.8, f)
    fire(c, 940, GY, 0.8, f)

    if f >= t_god:
        sparks(c, 540, 1200, f, t_god, 26, 9, (255, 210, 120), 280)
        ring_wave(c, 540, 1200, f, t_god, 550, (255, 160, 100))

    draw_char(c, 290, GY, 1.55, "shiva", act(f, "strike" if f >= t_god else "shout", 2, hold="trident", expr="stern"))
    draw_char(c, 740, GY, 1.3, "ganesha", act(f, "fight", 5, hold="staff", expr="stern"), flip=True)
    title(c, "UNSHAKEN", f, _starts[7] + 4, 630, 120, (255, 100, 80), hold=40)

def s_reveal(c, f, lf, n):
    t_son = T.start("a son so she would finally")
    t_loyal = T.start("on Kailash loyal only to her")
    cam(c, lf, n, (1.05, 1.15), x=(540, 540), y=(1130, 1110))
    sky(c, "heaven")
    sun(c, W / 2, 680, 190, f, True, 0.2)
    mountain(c, 250, 1480, 850, 480, (70, 60, 130), True, 0.3)
    mountain(c, 830, 1480, 850, 480, (70, 60, 130), True, 0.3)
    hills(c, 1470, 80, (110, 80, 140), 2, 0.5)
    ground(c, GY, (140, 100, 90))

    c.glow(540, 1180, 320, (255, 230, 150), 0.6, 1.0)
    mandala(c, 540, 1160, 440, f, GOLD, 16, 0.9, 0.3)
    rays_burst(c, 540, 1160, f, 80, None, 18, (255, 240, 170, 60), 0.9, 0.5)

    draw_char(c, 370, GY, 1.45, "parvati", act(f, "bless" if f < t_loyal else "cradle", 1, expr="smile", mouth=talk(f, t_son, T.end("on Kailash loyal only to her."))))
    draw_char(c, 690, GY, 1.25, "ganesha", act(f, "namaste" if f < t_loyal else "bless", 5, expr="smile"), flip=True)

    title(c, "LOYAL TO HER", f, t_loyal + 4, 630, 100, GOLD, hold=None)
    if f >= T.total - 30:
        follow_button(c, W / 2, 1740, prog(f, T.total - 30, T.total - 5))

FN = dict(
    alone=s_alone,
    guards=s_guards,
    privacy=s_privacy,
    turmeric=s_turmeric,
    sculpt=s_sculpt,
    duty=s_duty,
    return_shiva=s_return_shiva,
    confront=s_confront,
    reveal=s_reveal,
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

# ---------------- SOUND CUES ----------------
def _cues():
    return sorted([
        (0, "swell", 0.8),
        (T.start("even among the gods"), "chime", 0.7),
        (T.start("Shiva's fierce guards answer"), "dhol", 0.8),
        (T.start("her privacy vanishes"), "rumble", 0.8),
        (T.start("She takes golden turmeric"), "sparkle", 0.9),
        (T.start("She molds a child"), "bell", 0.8),
        (T.start("and breathes pure life"), "swell", 1.0),
        (T.start("and breathes pure life") + 6, "sparkle", 0.9),
        (T.start("She asks him for one duty"), "chime", 0.8),
        (T.start("When Shiva returns"), "thunk", 0.9),
        (T.start("an unknown boy blocks"), "whoosh", 0.8),
        (T.start("the path of the Destroyer"), "rumble", 1.0),
        (T.start("He refuses to step aside"), "dhol", 0.9),
        (T.start("even for God himself"), "slice", 1.0),
        (T.start("Parvati did not create a protector"), "swell", 0.8),
        (T.start("a son so she would finally"), "bell", 0.9),
        (T.start("on Kailash loyal only to her"), "chime", 1.0),
    ])

CUES = _cues()
MUSIC = dict(style="bells", sa=146.83)
