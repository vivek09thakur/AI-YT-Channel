"""story.py - Krishna breaks his vow on Kurukshetra.
Kalamkari-inspired folk aesthetic timed to recorded narration."""
import math
from folk2d import *
from folk2d.timeline import Timeline

T = Timeline()
GY = 1560

SHOT_DEFS = [
    ("oath", "Lord Krishna swore"),
    ("vow_weapon", "he would never raise a single weapon"),
    ("dusk", "Yet on the ninth dusk"),
    ("charge_wheel", "Krishna charges across the bloody mud"),
    ("bhishma_target", "He is sprinting straight at grandfather Bhishma"),
    ("avatar_question", "Did the supreme avatar lose"),
    ("bhishma_vow", "Earlier that dawn, Bhishma made"),
    ("sunset_threat", "he would either slaughter Arjuna"),
    ("devotion_smile", "Krishna smiles beneath"),
    ("sacrifice_truegod", "A true god breaks his own vows"),
]

_starts = [0] + [T.start(s) for _, s in SHOT_DEFS[1:]]
SHOTS = [(n, _starts[i], _starts[i + 1] if i + 1 < len(_starts) else T.total) for i, (n, _) in enumerate(SHOT_DEFS)]
FLASH_SHOTS = {"charge_wheel", "avatar_question", "bhishma_vow", "devotion_smile"}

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

def draw_chariot_wheel(c, x, y, r, ang, col=(160, 95, 45), rim_w=14):
    c.ell(x, y, r, r, (220, 160, 80), col, rim_w)
    c.ell(x, y, r - rim_w, r - rim_w, (40, 20, 15), col, 4)
    c.ell(x, y, r * 0.28, r * 0.28, GOLD, INK, 4)
    for i in range(12):
        th = ang + i * (math.pi / 6)
        x1 = x + math.cos(th) * (r * 0.28)
        y1 = y + math.sin(th) * (r * 0.28)
        x2 = x + math.cos(th) * (r - rim_w)
        y2 = y + math.sin(th) * (r - rim_w)
        c.line([(x1, y1), (x2, y2)], col, 6)
    c.dots([(x, y)], r * 0.12, (180, 40, 30))

# ---------------- shots ----------------
def s_oath(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.12), x=(540, 540), y=(1160, 1120))
    sky(c, "dawn")
    sun(c, W / 2, 600, 140, f, True, 0.25)
    hills(c, 1440, 100, (140, 90, 70), 5, 0.45)
    ground(c, GY, (180, 130, 80))
    mandala(c, W / 2, 1140, 360, f, GOLD, 16, 0.9, 0.2)
    rays_burst(c, W / 2, 1140, f, 80, None, 18, (255, 230, 150, 45), 0.9, 0.4)
    draw_char(c, W / 2, GY, 1.5, "krishna", act(f, "bless", 1, expr="smile", mouth=talk(f, T.start(0), T.end(1))))
    title(c, "THE SACRED OATH", f, T.start(1), 640, 96, GOLD, hold=50)

def s_vow_weapon(c, f, lf, n):
    cam(c, lf, n, (1.05, 1.18), x=(540, 560), y=(1130, 1110))
    sky(c, "day")
    sun(c, 820, 520, 100, f, True, 0.2)
    hills(c, 1420, 120, (160, 110, 70), 6, 0.45)
    ground(c, GY, (160, 115, 75))
    chariot(c, 780, GY, 0.9, f, flip=True, par=0.95)
    draw_char(c, 420, GY, 1.45, "krishna", act(f, "stand", 1, expr="neutral", armR=(30, 15)))
    draw_char(c, 760, GY, 1.25, "arjuna", act(f, "namaste", 2, hold="bow", expr="smile"), flip=True)
    c.poly([(420, 880), (370, 780), (470, 780)], (230, 50, 40), INK, 4)
    c.line([(380, 840), (460, 800)], CREAM, 6)
    title(c, "NO WEAPON", f, T.start(2), 640, 110, (255, 120, 100), hold=55)

def s_dusk(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.15), x=(540, 520), y=(1140, 1120))
    sky(c, "dusk")
    sun(c, 300, 720, 180, f, True, 0.2)
    hills(c, 1440, 120, (110, 50, 60), 8, 0.45)
    ground(c, GY, (120, 60, 55))
    crowd(c, GY - 10, f, 12, -200, W + 200, 0.75, 4, ((100, 30, 30), (70, 40, 70), (120, 60, 40)))
    draw_char(c, 340, GY, 1.35, "warrior", act(f, "fight", 3, hold="sword", expr="shock"))
    draw_char(c, 740, GY, 1.35, "warrior", act(f, "kneel", 4, hold="spear", expr="shock"), flip=True)
    if f >= T.start(4):
        title(c, "TERROR ON THE 9TH DUSK", f, T.start(4), 620, 70, (255, 180, 120), hold=45)

def s_charge_wheel(c, f, lf, n):
    t_wheel = T.start(6)
    cam(c, lf, n, (1.15, 1.35), x=(500, 640), y=(1120, 1080), roll=0.03 * math.sin(lf * 0.4), kicks=[(t_wheel - _starts[3], 15)])
    sky(c, "fire")
    hills(c, 1430, 120, (90, 30, 40), 9, 0.4)
    ground(c, GY, (100, 40, 35))
    for fx in (180, 880):
        fire(c, fx, GY, 0.85, f)
    spk_p = prog(f, _starts[3], _starts[3] + 25)
    kx = lerp(260, 560, smooth(lf / max(1, n)))
    draw_char(c, kx, GY, 1.55, "krishna", act(f, "run", 1, expr="stern", head=12, armR=(80, 70)))
    draw_char(c, kx - 170, GY + 10, 1.05, "arjuna", act(f, "kneel", 2, expr="sad", hold=None))
    wh_ang = f * 0.35
    wh_x = kx + 40
    wh_y = GY - 480
    if f >= t_wheel:
        rays_burst(c, wh_x, wh_y, f, 60, None, 16, (255, 220, 100, 90), 1.0, 0.5)
        c.glow(wh_x, wh_y, 180, GOLD, 0.85, 1.0)
        draw_chariot_wheel(c, wh_x, wh_y, 110, wh_ang, (180, 80, 40), 16)
        title(c, "SOLAR DISC", f, t_wheel, 640, 105, GOLD, hold=35)
    else:
        draw_chariot_wheel(c, wh_x, wh_y + 40, 90, wh_ang, (140, 80, 40), 14)

def s_bhishma_target(c, f, lf, n):
    cam(c, lf, n, (1.1, 1.25), x=(560, 500), y=(1130, 1100), kicks=[(15, 12)])
    sky(c, "fire")
    hills(c, 1420, 110, (100, 35, 45), 7, 0.45)
    ground(c, GY, (110, 45, 40))
    chariot(c, 840, GY, 1.0, f, flip=True, par=1.0)
    draw_char(c, 820, GY - 100, 1.45, "bhishma", act(f, "namaste", 2, expr="smile"), flip=True)
    c.glow(820, GY - 300, 140, (255, 230, 160), 0.65, 1.0)
    kx = lerp(200, 460, smooth(lf / max(1, n)))
    draw_char(c, kx, GY, 1.45, "krishna", act(f, "run", 1, expr="stern", head=10))
    draw_chariot_wheel(c, kx + 30, GY - 460, 105, f * 0.4, (200, 90, 40), 16)
    rays_burst(c, kx + 30, GY - 460, f, 50, None, 14, (255, 210, 80, 80), 1.0, 0.5)
    title(c, "BHISHMA", f, T.start(8), 640, 120, GOLD, hold=45)

def s_avatar_question(c, f, lf, n):
    cam(c, lf, n, (1.2, 1.35), x=(540, 540), y=(1080, 1060))
    sky(c, "storm")
    hills(c, 1450, 110, (50, 40, 70), 5, 0.45)
    ground(c, GY, (80, 50, 70))
    rays_burst(c, 540, 980, f, 70, None, 16, (255, 220, 140, 50), 0.9, 0.3)
    mandala(c, 540, 980, 320, f, GOLD, 14, 0.9, 0.25)
    draw_char(c, 540, GY, 1.6, "krishna", act(f, "stand", 1, expr="neutral", mouth=talk(f, T.start(10), T.end(10))))
    if f < T.start(11):
        title(c, "DIVINE TEMPER?", f, T.start(10), 620, 88, (255, 160, 140), hold=40)
    else:
        title(c, "NO.", f, T.start(11), 600, 170, GOLD, hold=35)

def s_bhishma_vow(c, f, lf, n):
    cam(c, lf, n, (1.05, 1.2), x=(540, 520), y=(1130, 1110))
    sky(c, "dawn")
    sun(c, 780, 540, 120, f, True, 0.2)
    hills(c, 1440, 100, (140, 80, 70), 6, 0.45)
    ground(c, GY, (150, 100, 65))
    chariot(c, 540, GY, 1.05, f, flip=False, par=1.0)
    draw_char(c, 540, GY - 100, 1.45, "bhishma", act(f, "aim", 1, holdL="bow", expr="stern", mouth=talk(f, T.start(12), T.end(12))))
    title(c, "BHISHMA'S VOW", f, T.start(12), 640, 92, (255, 210, 120), hold=55)

def s_sunset_threat(c, f, lf, n):
    t_force = T.start(14)
    cam(c, lf, n, (1.0, 1.15), x=(540, 540), y=(1130, 1120))
    sky(c, "dusk")
    sun(c, 540, 660, 140, f, True, 0.2)
    hills(c, 1440, 110, (110, 45, 55), 7, 0.45)
    ground(c, GY, (120, 55, 50))
    draw_char(c, 280, GY, 1.35, "bhishma", act(f, "aim", 1, holdL="bow", expr="stern"))
    draw_char(c, 620, GY, 1.3, "arjuna", act(f, "fight", 2, hold="bow", expr="sad"), flip=True)
    draw_char(c, 840, GY, 1.35, "krishna", act(f, "stand", 3, expr="stern"), flip=True)
    if f < t_force:
        title(c, "SLAUGHTER ARJUNA", f, T.start(13), 640, 80, (255, 120, 100), hold=40)
    else:
        title(c, "BREAK SACRED WORD", f, t_force, 640, 76, GOLD, hold=45)

def s_devotion_smile(c, f, lf, n):
    cam(c, lf, n, (1.1, 1.25), x=(500, 560), y=(1140, 1110))
    sky(c, "heaven")
    mandala(c, 440, 1040, 420, f, GOLD, 18, 0.9, 0.25)
    rays_burst(c, 440, 1040, f, 80, None, 20, (255, 235, 160, 60), 0.9, 0.4)
    ground(c, GY, (130, 80, 85))
    draw_char(c, 440, GY, 1.5, "krishna", act(f, "bless", 1, expr="smile"))
    draw_char(c, 760, GY, 1.25, "arjuna", act(f, "kneel", 2, expr="sad"), flip=True)
    c.glow(440, 1040, 220, (255, 230, 150), 0.7, 1.0)
    title(c, "FOR HIS DEVOTEE", f, T.start(16), 640, 86, GOLD, hold=50)

def s_sacrifice_truegod(c, f, lf, n):
    t_keep = T.start(19)
    cam(c, lf, n, (1.05, 1.15), x=(540, 540), y=(1120, 1100))
    sky(c, "dusk")
    sun(c, W / 2, 680, 190, f, True, 0.2)
    hills(c, 1440, 110, (120, 60, 80), 5, 0.45)
    ground(c, GY, (140, 85, 75))
    mandala(c, W / 2, 1120, 460, f, GOLD, 20, 0.9, 0.2)
    rays_burst(c, W / 2, 1120, f, 90, None, 22, (255, 230, 150, 50), 0.9, 0.5)
    draw_char(c, 540, GY, 1.55, "krishna", act(f, "bless", 1, expr="smile"))
    draw_char(c, 240, GY, 1.2, "arjuna", act(f, "namaste", 2, hold="bow", expr="smile"))
    draw_char(c, 840, GY, 1.25, "bhishma", act(f, "namaste", 3, expr="smile"), flip=True)
    if f < t_keep:
        title(c, "HE BREAKS HIS VOW", f, T.start(18), 640, 82, (255, 220, 160), hold=40)
    else:
        title(c, "TO KEEP YOURS", f, t_keep, 640, 94, GOLD, hold=45)
    if f >= T.end(19) + 20:
        follow_button(c, W / 2, 1720, prog(f, T.end(19) + 20, T.total - 8))

FN = dict(
    oath=s_oath,
    vow_weapon=s_vow_weapon,
    dusk=s_dusk,
    charge_wheel=s_charge_wheel,
    bhishma_target=s_bhishma_target,
    avatar_question=s_avatar_question,
    bhishma_vow=s_bhishma_vow,
    sunset_threat=s_sunset_threat,
    devotion_smile=s_devotion_smile,
    sacrifice_truegod=s_sacrifice_truegod,
)

def render_frame(f):
    c = Canvas()
    name, a, b = shot_at(f)
    lf = f - a
    n = b - a
    FN[name](c, f, lf, n)
    c.vignette(0.35)
    if name in FLASH_SHOTS:
        c.flash(0.8 * max(0.0, 1 - lf / 7.0))
    sub(c, f)
    return c.finish()

# ---------------- sound ----------------
def _cues():
    C = [
        (0, "bell", 0.9),
        (T.start(0), "chime", 0.8),
        (T.start(1), "sparkle", 0.8),
        (T.start(2), "thunk", 0.8),
        (T.start(3), "rumble", 0.9),
        (T.start(4), "dhol", 0.85),
        (T.start(5), "whoosh", 1.0),
        (T.start(5) + 8, "dhol", 0.9),
        (T.start(6), "rumble", 0.9),
        (T.start(7), "sparkle", 0.95),
        (T.start(8), "slice", 0.9),
        (T.start(9), "thunk", 1.0),
        (T.start(10), "heart", 0.85),
        (T.start(11), "thunk", 0.9),
        (T.start(12), "bell", 0.85),
        (T.start(13), "rumble", 0.8),
        (T.start(14), "slice", 0.85),
        (T.start(15), "sparkle", 0.9),
        (T.start(16), "chime", 0.85),
        (T.start(17), "swell", 0.85),
        (T.start(18), "chime", 0.95),
        (T.start(19), "bell", 1.0),
    ]
    return sorted(C)

CUES = _cues()
MUSIC = dict(style="bells", sa=146.83)
