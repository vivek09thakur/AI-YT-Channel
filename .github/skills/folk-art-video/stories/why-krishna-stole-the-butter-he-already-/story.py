"""story.py - "Why Krishna Stole the Butter He Already Owned" in folk2d."""
import math
from folk2d import *
from folk2d.timeline import Timeline

T = Timeline()
GY = 1560

SHOT_DEFS = [
    ("creep", "A god who owns"),
    ("rafters", "Every morning,"),
    ("dragged", "The village women drag"),
    ("innocence", "Krishna stands silent,"),
    ("stick", "Yashoda raises a stick."),
    ("kamsa", "In Gokul, butter is not"),
    ("feast", "By stealing their butter,"),
    ("tears", "Yashoda drops the stick"),
]
_starts = [0] + [T.start(s) for _, s in SHOT_DEFS[1:]]
SHOTS = [(n, _starts[i], _starts[i + 1] if i + 1 < len(_starts) else T.total) for i, (n, _) in enumerate(SHOT_DEFS)]
FLASH_SHOTS = {"dragged", "kamsa", "feast", "tears"}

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

def pop(f, f0, dur=9): return back(prog(f, f0, f0 + dur))

def title(c, s, f, f0, y=680, size=110, col=GOLD, hold=None):
    if f < f0: return
    a = 1.0 if hold is None else clamp(1 - (f - f0 - hold) / 12)
    if a > 0: c.text(s, W / 2, y, size, col, INK, 8, scale=max(0.01, pop(f, f0)), alpha=a)

def talk(f, a, b): return 0.5 * abs(math.sin(f * 0.6)) if a <= f < b else 0.0

def sub(c, f):
    s, t = T.sub(f)
    if s: c.subtitle(s, t)

# Clay pot helper
def clay_pot(c, x, y, s=1.0, broken=False, par=1.0):
    if not broken:
        c.ell(x, y - 40 * s, 42 * s, 14 * s, (230, 180, 120), INK, 4, par)
        c.ell(x, y - 25 * s, 54 * s, 44 * s, (170, 75, 45), INK, 5, par)
        c.ell(x, y - 50 * s, 34 * s, 10 * s, CREAM, INK, 3, par)
        c.glow(x, y - 50 * s, 45 * s, CREAM, 0.4, par)
    else:
        c.poly([(x - 40 * s, y), (x - 20 * s, y - 30 * s), (x, y - 8 * s)], (170, 75, 45), INK, 4, par)
        c.poly([(x + 5 * s, y), (x + 35 * s, y - 25 * s), (x + 20 * s, y - 40 * s)], (150, 65, 38), INK, 4, par)
        c.ell(x, y - 5 * s, 45 * s, 12 * s, CREAM, INK, 3, par)

# ---------------- shots ----------------
def s_creep(c, f, lf, n):
    cam(c, lf, n, (1.05, 1.18), x=(480, 540), y=(1180, 1150))
    sky(c, "night")
    stars(c, f, 60, ymax=600)
    moon(c, 840, 480, 70)
    hills(c, 1460, 90, (40, 36, 75), 2, 0.45)
    ground(c, GY, (120, 80, 60))
    hut(c, 240, GY, 1.1, 0.9)
    tree(c, 980, GY, 1.1, 0.9)

    t_steal = T.start("just to steal cold butter")
    px = lerp(380, 560, prog(f, _starts[0], t_steal))
    draw_char(c, px, GY, 1.35, "krishna", act(f, "walk" if f < t_steal else "kneel", 1, hold="pot" if f >= t_steal else None, expr="smile"))
    clay_pot(c, 680, GY, 1.2, broken=False)
    if f >= t_steal:
        c.glow(680, GY - 50, 100, CREAM, 0.7, 1.0)
        sparks(c, 680, GY - 50, f, t_steal, 14, 4, CREAM, 120)
        title(c, "THE BUTTER THIEF", f, t_steal + 6, 640, 96, GOLD, hold=50)

def s_rafters(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.12), x=(540, 520), y=(1130, 1110))
    sky(c, "dawn")
    sun(c, 880, 500, 80, f, True, 0.25)
    hills(c, 1440, 100, (160, 100, 110), 4, 0.4)
    ground(c, GY, (140, 95, 70))
    pillar(c, 300, GY, 700, 1.0, 0.9)
    pillar(c, 780, GY, 700, 1.0, 0.9)
    c.line([(240, 900), (840, 900)], (100, 60, 40), 18, 0.9)
    c.line([(540, 900), (540, 1080)], (200, 170, 120), 6, 0.9)

    t_shatter = T.start("Every afternoon, she finds")
    broken = f >= t_shatter
    clay_pot(c, 540, 1150 if not broken else GY, 1.3, broken=broken)

    if not broken:
        draw_char(c, 360, GY, 1.4, "queen", act(f, "raise", 2, expr="neutral", mouth=talk(f, _starts[1], t_shatter)))
    else:
        draw_char(c, 320, GY, 1.4, "queen", act(f, "cry", 2, expr="shock"))
        draw_animal(c, "monkey", 800, GY, 0.65, f, flip=True)
        for i, fx in enumerate((480, 560, 640, 720)):
            c.ell(fx, GY - 6, 14, 7, CREAM, INK, 1)
        title(c, "SHATTERED CLAY", f, t_shatter + 6, 650, 92, (255, 200, 140), hold=45)

def s_dragged(c, f, lf, n):
    cam(c, lf, n, (1.05, 1.18), x=(520, 560), y=(1140, 1120))
    sky(c, "day")
    sun(c, 220, 480, 90, f, True, 0.25)
    hills(c, 1440, 110, (100, 150, 110), 6, 0.5)
    tree(c, 1000, GY, 1.2, 0.9)
    ground(c, GY, (150, 110, 75))
    hut(c, 180, GY, 0.95, 0.85)

    t_justice = T.start("They demand justice.")
    draw_char(c, 240, GY, 1.45, "queen", act(f, "hips" if f >= t_justice else "stand", 1, expr="stern"))
    draw_char(c, 520, GY, 1.05, "krishna", act(f, "plead", 3, expr="sad"))
    draw_char(c, 740, GY, 1.35, "woman", act(f, "point", 4, expr="stern", mouth=talk(f, _starts[2], T.end("They demand justice."))), flip=True)
    draw_char(c, 940, GY, 1.3, "woman", act(f, "shout", 5, expr="stern"), flip=True)

    if f >= t_justice:
        title(c, "DEMAND JUSTICE", f, t_justice + 4, 650, 92, GOLD, hold=35)

def s_innocence(c, f, lf, n):
    cam(c, lf, n, (1.25, 1.42), x=(540, 540), y=(1080, 1060))
    sky(c, "dusk")
    mandala(c, 540, 1060, 420, f, GOLD, 16, 0.7, 0.2)
    rays_burst(c, 540, 1060, f, 60, None, 14, (255, 230, 140, 40), 0.7, 0.3)
    ground(c, GY, (140, 90, 70))

    t_face = T.start("his blue face smudged")
    t_eyes = T.start("his eyes wide with fake")
    pose_name = "stand" if f < t_eyes else "bless"
    draw_char(c, 540, GY, 1.7, "krishna", act(f, pose_name, 1, expr="smile" if f >= t_eyes else "neutral"))
    c.glow(540, 900, 70, CREAM, 0.85, 1.0)
    c.dots([(520, 890), (555, 895), (535, 915)], 10, CREAM, 1.0)

    if f >= t_face:
        title(c, "WHITE CURD", f, t_face + 4, 650, 100, CREAM, hold=45)
    if f >= t_eyes:
        title(c, "FAKE INNOCENCE", f, t_eyes + 4, 650, 96, GOLD, hold=40)

def s_stick(c, f, lf, n):
    cam(c, lf, n, (1.05, 1.15), x=(520, 500), y=(1130, 1110), kicks=[(T.start("Yashoda raises a stick.") - _starts[4], 8)])
    sky(c, "day")
    hills(c, 1450, 100, (140, 110, 80), 3, 0.45)
    ground(c, GY, (145, 100, 70))
    hut(c, 880, GY, 1.0, 0.85)

    t_why = T.start("She demands to know why")
    draw_char(c, 380, GY, 1.5, "queen", act(f, "strike" if f < t_why else "point", 1, hold="staff", expr="stern", mouth=talk(f, t_why, T.end("a prince steals what is already his."))))
    draw_char(c, 700, GY, 1.15, "krishna", act(f, "namaste", 2, expr="smile"))
    title(c, "WHY STEAL?", f, t_why + 4, 660, 105, GOLD, hold=45)

def s_kamsa(c, f, lf, n):
    cam(c, lf, n, (1.05, 1.2), x=(540, 520), y=(1140, 1120))
    sky(c, "fire")
    hills(c, 1420, 120, (65, 30, 45), 7, 0.45)
    palace(c, 540, 1340, 0.8, 0.55, (90, 50, 60), (200, 100, 50))
    ground(c, GY, (85, 45, 50))
    fire(c, 160, GY, 0.85, f)
    fire(c, 920, GY, 0.85, f)

    t_women = T.start("It is the hard work")
    t_kamsa = T.start("to the cruel King Kamsa.")
    if f < t_kamsa:
        draw_char(c, 360, GY, 1.3, "woman", act(f, "cry", 1, hold="pot", expr="sad"))
        draw_char(c, 580, GY, 0.8, "child", act(f, "plead", 2, expr="sad"))
        draw_char(c, 800, GY, 1.35, "warrior", act(f, "stand", 3, hold="spear", expr="stern"), flip=True)
        if f >= t_women:
            title(c, "STARVING CHILDREN", f, t_women + 4, 650, 92, (255, 170, 140), hold=45)
    else:
        draw_char(c, 540, GY, 1.65, "tyrant", act(f, "hips", 4, hold="sword", expr="stern", mouth=talk(f, t_kamsa, T.end("to the cruel King Kamsa."))))
        title(c, "KING KAMSA", f, t_kamsa + 4, 640, 110, (255, 100, 90), hold=40)

def s_feast(c, f, lf, n):
    cam(c, lf, n, (1.02, 1.15), x=(520, 540), y=(1140, 1120))
    sky(c, "dusk")
    sun(c, 840, 540, 110, f, True, 0.25)
    hills(c, 1440, 110, (110, 80, 120), 5, 0.45)
    ground(c, GY, (140, 95, 75))
    tree(c, 140, GY, 1.15, 0.9)
    tree(c, 960, GY, 1.05, 0.9)

    t_feed = T.start("and feeds the poorest children")
    draw_char(c, 460, GY, 1.25, "krishna", act(f, "give", 1, hold="bowl", expr="smile"))
    draw_char(c, 260, GY, 0.9, "child", act(f, "kneel", 2, expr="smile"))
    draw_char(c, 700, GY, 0.9, "child", act(f, "raise", 3, expr="smile"), flip=True)
    draw_char(c, 850, GY, 0.85, "child", act(f, "namaste", 4, expr="smile"), flip=True)

    clay_pot(c, 530, GY, 1.0, broken=False)
    sparks(c, 530, GY - 40, f, _starts[6] + 15, 18, 7, CREAM, 140)

    if f >= t_feed:
        title(c, "FEEDING GOKUL", f, t_feed + 4, 650, 96, GOLD, hold=50)

def s_tears(c, f, lf, n):
    cam(c, lf, n, (1.08, 1.25), x=(500, 520), y=(1120, 1100))
    sky(c, "heaven")
    mandala(c, 540, 1080, 480, f, GOLD, 18, 0.7, 0.25)
    rays_burst(c, 540, 1080, f, 70, None, 16, (255, 235, 170, 50), 0.7, 0.4)
    hills(c, 1460, 90, (120, 80, 130), 3, 0.45)
    ground(c, GY, (135, 90, 80))

    t_love = T.start("Love does not obey the law...")
    t_rewrite = T.start("it rewrites it.")

    draw_char(c, 360, GY, 1.45, "queen", act(f, "namaste" if f >= t_love else "cry", 1, expr="smile" if f >= t_love else "sad"))
    draw_char(c, 680, GY, 1.25, "krishna", act(f, "bless", 2, expr="smile"))

    # Dropped stick on floor
    c.line([(390, GY - 8), (470, GY - 2)], (110, 70, 40), 10, 1.0)

    if f >= t_love:
        title(c, "LOVE OVER LAW", f, t_love + 4, 640, 100, GOLD, hold=35)
    if f >= t_rewrite:
        title(c, "IT REWRITES IT", f, t_rewrite + 2, 640, 104, (255, 235, 170))
        ring_wave(c, 680, 1150, f, t_rewrite, 700, GOLD, 1.0, 40)

FN = dict(
    creep=s_creep,
    rafters=s_rafters,
    dragged=s_dragged,
    innocence=s_innocence,
    stick=s_stick,
    kamsa=s_kamsa,
    feast=s_feast,
    tears=s_tears,
)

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

# ---------------- sound ----------------
def _cues():
    C = [
        (0, "bell", 0.8),
        (T.start("just to steal cold butter"), "sparkle", 0.9),
        (T.start("Every morning,"), "chime", 0.7),
        (T.start("Every afternoon, she finds"), "thunk", 0.9),
        (T.start("The village women drag"), "whoosh", 0.7),
        (T.start("They demand justice."), "dhol", 0.8),
        (T.start("Krishna stands silent,"), "chime", 0.8),
        (T.start("his blue face smudged"), "sparkle", 0.9),
        (T.start("Yashoda raises a stick."), "slice", 0.8),
        (T.start("She demands to know why"), "thunk", 0.8),
        (T.start("In Gokul, butter is not"), "rumble", 0.8),
        (T.start("to the cruel King Kamsa."), "thunk", 1.0),
        (T.start("By stealing their butter,"), "whoosh", 0.8),
        (T.start("and feeds the poorest children"), "sparkle", 0.9),
        (T.start("Yashoda drops the stick"), "heart", 0.9),
        (T.start("Love does not obey the law..."), "swell", 0.9),
        (T.start("it rewrites it."), "bell", 1.0),
    ]
    return sorted(C)

CUES = _cues()
MUSIC = dict(style="bells", sa=146.83)
