"""story.py - Why Yama Rode a Black Buffalo to Claim Souls.
Kalighat-inspired folk2d visual narrative with deep twilight palette and ominous steady buffalo motion."""
import math
from folk2d import *
from folk2d.timeline import Timeline

T = Timeline()
GY = 1560

SHOT_DEFS = [
    ("intro", "The god of death does not ride"),
    ("buffalo_reveal", "Yama rides a slow, heavy black buffalo"),
    ("creation_panic", "When creation was young"),
    ("pleading", "They prayed for time"),
    ("mount_choice", "So Yama chose the buffalo"),
    ("steady_stride", "Its heavy black hooves stomp"),
    ("comparisons", "A tiger can be outrun"),
    ("hourglass", "quiet rhythm of an ending hourglass"),
    ("inevitable", "Death gives you no mercy"),
]

_starts = [0] + [T.start(s) for _, s in SHOT_DEFS[1:]]
SHOTS = [(n, _starts[i], _starts[i + 1] if i + 1 < len(_starts) else T.total) for i, (n, _) in enumerate(SHOT_DEFS)]
FLASH_SHOTS = {"creation_panic", "mount_choice", "comparisons", "inevitable"}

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

def title(c, s, f, f0, y=680, size=110, col=GOLD, hold=None):
    if f < f0: return
    a = 1.0 if hold is None else clamp(1 - (f - f0 - hold) / 12)
    if a > 0:
        c.text(s, W / 2, y, size, col, INK, 8, scale=max(0.01, pop(f, f0)), alpha=a, par=0)

def sub(c, f):
    s, t = T.sub(f)
    if s: c.subtitle(s, t)

def draw_yama_mount(c, x, y, scale, f, glow_eyes=True, flip=False):
    # Buffalo mount with Yama seated upon it
    draw_animal(c, "bull", x, y, scale * 1.35, f, flip=flip)
    # Yama seated majestically astride the beast
    draw_char(c, x - 20 if not flip else x + 20, y - 170 * scale, scale * 1.15, "yama",
              act(f, "sit", 10, hold="torch", expr="stern"), flip=flip)
    if glow_eyes:
        ex = x + (140 * scale if not flip else -140 * scale)
        ey = y - 110 * scale
        c.glow(ex, ey, 24 * scale, (255, 60, 40), 0.85 + 0.15 * math.sin(f * 0.3), 1.0)
        c.ell(ex, ey, 6 * scale, 4 * scale, (255, 230, 180), INK, 2, par=1.0)

# ---------------- SHOTS ----------------

def s_intro(c, f, lf, n):
    t_lion = T.start("a roaring lion")
    cam(c, lf, n, (1.0, 1.12), x=(W / 2, 580), y=(1100, 1120))
    sky(c, "dusk")
    stars(c, f, 40, ymax=600)
    hills(c, 1420, 90, (50, 30, 60), 4, 0.45)
    ground(c, GY, (70, 40, 50))
    if f < t_lion:
        draw_char(c, 540, GY, 1.45, "yama", act(f, "stand", 1, hold="torch", expr="stern"))
        rays_burst(c, 540, 1050, f, 60, None, 14, (255, 90, 70, 35), 0.9, 0.25)
    else:
        draw_animal(c, "lion", 320, GY, 1.15, f)
        chariot(c, 780, GY - 40, 1.0, f, flip=True, par=1.0)
        draw_char(c, 790, GY - 40, 1.05, "warrior", act(f, "aim", 2, holdL="bow", expr="stern"), flip=True)
        title(c, "NOT SPEED", f, t_lion + 6, 620, 110, (255, 130, 100), hold=45)

def s_buffalo_reveal(c, f, lf, n):
    t_why = T.start("and there is a terrifying")
    cam(c, lf, n, (1.05, 1.22), x=(500, 560), y=(1130, 1100), kicks=[(t_why - _starts[1], 10)])
    sky(c, "night")
    moon(c, 880, 480, 85)
    stars(c, f, 60, ymax=650)
    hills(c, 1450, 100, (35, 25, 55), 5, 0.4)
    ground(c, GY, (55, 35, 50))
    bx = lerp(420, 560, lf / max(1, n))
    draw_yama_mount(c, bx, GY, 1.25, f, glow_eyes=True)
    c.glow(bx, GY - 160, 260, (220, 50, 50), 0.45, 1.0)
    title(c, "THE BUFFALO", f, _starts[1] + 6, 620, 115, GOLD, hold=50)
    if f >= t_why:
        title(c, "THE REASON", f, t_why + 4, 620, 120, (255, 90, 90), hold=40)
        ring_wave(c, bx, GY - 120, f, t_why, 450, (255, 80, 60), 1.0, 25)

def s_creation_panic(c, f, lf, n):
    t_panic = T.start("mortals ran in panic")
    cam(c, lf, n, (1.0, 1.16), x=(520, 580), y=(1120, 1140))
    sky(c, "dawn" if f < t_panic else "storm")
    hills(c, 1430, 110, (90, 60, 70), 7, 0.5)
    ground(c, GY, (120, 80, 60) if f < t_panic else (80, 45, 55))
    tree(c, 140, GY, 1.1, 0.95)
    if f < t_panic:
        draw_char(c, 360, GY, 1.2, "villager", act(f, "walk", 3, expr="neutral"))
        draw_char(c, 680, GY, 1.15, "woman", act(f, "stand", 4, expr="smile"))
        draw_char(c, 860, GY, 0.8, "child", act(f, "run", 5, expr="smile"))
    else:
        rain(c, f, 60)
        draw_char(c, 240, GY, 1.2, "villager", act(f, "run", 3, expr="shock"), flip=True)
        draw_char(c, 520, GY, 1.15, "woman", act(f, "run", 4, expr="shock"), flip=True)
        draw_char(c, 780, GY, 0.85, "child", act(f, "run", 5, expr="shock"), flip=True)
        draw_char(c, 960, GY, 1.35, "yama", act(f, "raise", 6, hold="torch", expr="stern"), flip=True)
        title(c, "PANIC", f, t_panic + 6, 620, 140, (255, 100, 100), hold=40)

def s_pleading(c, f, lf, n):
    t_breath = T.start("for just one last breath")
    cam(c, lf, n, (1.1, 1.25), x=(W / 2, 520), y=(1140, 1120))
    sky(c, "storm")
    rain(c, f, 75)
    hills(c, 1440, 95, (40, 25, 45), 6, 0.45)
    ground(c, GY, (60, 35, 45))
    draw_char(c, 340, GY, 1.3, "villager", act(f, "plead", 7, expr="sad"))
    draw_char(c, 560, GY, 1.2, "woman", act(f, "kneel", 8, expr="sad"))
    draw_char(c, 820, GY, 1.45, "yama", act(f, "stand", 9, hold="torch", expr="stern"), flip=True)
    c.glow(820, 1080, 220, (255, 70, 50), 0.5, 1.0)
    title(c, "PRAYED FOR TIME", f, _starts[3] + 4, 620, 95, (230, 210, 180), hold=40)
    if f >= t_breath:
        title(c, "ONE LAST BREATH", f, t_breath + 4, 620, 90, (255, 150, 120), hold=35)
        sparks(c, 560, 1160, f, t_breath, 16, 4, (255, 210, 160), 160)

def s_mount_choice(c, f, lf, n):
    t_never = T.start("It never runs")
    cam(c, lf, n, (1.0, 1.15), x=(540, 580), y=(1120, 1100))
    sky(c, "night")
    moon(c, 240, 440, 90)
    stars(c, f, 70, ymax=600)
    hills(c, 1440, 110, (40, 30, 60), 8, 0.45)
    ground(c, GY, (50, 30, 45))
    mandala(c, 540, 1080, 380, f, (210, 90, 60), 16, 0.9, 0.2)
    draw_yama_mount(c, 540, GY, 1.3, f, glow_eyes=True)
    title(c, "YAMA CHOSE", f, _starts[4] + 4, 620, 115, GOLD, hold=45)
    if f >= t_never:
        title(c, "IT NEVER RUNS", f, t_never + 4, 620, 105, (255, 120, 100), hold=40)

def s_steady_stride(c, f, lf, n):
    t_pace = T.start("unbreakable pace")
    cam(c, lf, n, (1.1, 1.25), x=(500, 620), y=(1120, 1110), kicks=[(_starts[5] + 10, 8), (t_pace, 10)])
    sky(c, "night")
    stars(c, f, 80, ymax=650)
    hills(c, 1420, 120, (30, 20, 45), 6, 0.4)
    ground(c, GY, (45, 25, 40))
    bx = lerp(320, 680, lf / max(1, n))
    ring_wave(c, bx + 40, GY - 20, f, _starts[5] + 12, 280, (220, 60, 40), 1.0, 20)
    draw_yama_mount(c, bx, GY, 1.35, f, glow_eyes=True)
    draw_char(c, 920, GY, 1.05, "devotee", act(f, "kneel", 11, expr="shock"), flip=True)
    title(c, "HEAVY HOOVES", f, _starts[5] + 6, 620, 110, (255, 160, 110), hold=45)
    if f >= t_pace:
        title(c, "UNBREAKABLE", f, t_pace + 4, 620, 115, (255, 80, 80), hold=35)
        sparks(c, bx, GY - 80, f, t_pace, 20, 7, (255, 180, 100), 220)

def s_comparisons(c, f, lf, n):
    t_chariot = T.start("A chariot can break")
    cam(c, lf, n, (1.0, 1.15), x=(W / 2, W / 2), y=(1120, 1120))
    sky(c, "fire" if f >= t_chariot else "dusk")
    hills(c, 1430, 100, (65, 35, 50), 5, 0.45)
    ground(c, GY, (75, 40, 45))
    if f < t_chariot:
        draw_animal(c, "tiger", 400, GY, 1.1, f)
        draw_char(c, 760, GY, 1.25, "warrior", act(f, "run", 12, expr="stern"))
        title(c, "TIGER OUTRUN", f, _starts[6] + 4, 620, 110, (255, 190, 120), hold=40)
    else:
        chariot(c, 480, GY - 40, 1.05, f, flip=False, par=1.0)
        sparks(c, 480, GY - 20, f, t_chariot + 8, 24, 8, (255, 140, 60), 240)
        draw_char(c, 820, GY, 1.35, "yama", act(f, "stand", 13, hold="torch", expr="stern"), flip=True)
        title(c, "WHEELS BREAK", f, t_chariot + 6, 620, 110, (255, 100, 80), hold=40)

def s_hourglass(c, f, lf, n):
    cam(c, lf, n, (1.1, 1.22), x=(540, 520), y=(1110, 1090))
    sky(c, "night")
    moon(c, 540, 400, 100)
    stars(c, f, 90, ymax=700)
    hills(c, 1440, 105, (30, 20, 45), 7, 0.45)
    ground(c, GY, (45, 25, 40))
    mandala(c, 540, 1100, 420, f, GOLD, 18, 0.9, 0.25)
    rays_burst(c, 540, 1100, f, 90, None, 16, (255, 180, 90, 45), 0.9, 0.3)
    draw_yama_mount(c, 540, GY, 1.35, f, glow_eyes=True)
    title(c, "THE HOURGLASS", f, _starts[7] + 6, 620, 110, (255, 220, 160), hold=55)

def s_inevitable(c, f, lf, n):
    t_never = T.start("because it never needed to hurry")
    cam(c, lf, n, (1.15, 1.32), x=(540, 540), y=(1100, 1070), kicks=[(_starts[8] + 4, 12)])
    sky(c, "dusk")
    stars(c, f, 60, ymax=550)
    hills(c, 1430, 120, (50, 25, 45), 6, 0.45)
    ground(c, GY, (55, 30, 45))
    mandala(c, 540, 1050, 460, f, CRIMSON, 20, 0.9, 0.35)
    draw_yama_mount(c, 540, GY, 1.45, f, glow_eyes=True)
    draw_char(c, 180, GY, 1.05, "devotee", act(f, "kneel", 14, expr="sad"))
    title(c, "NO MERCY", f, _starts[8] + 4, 620, 130, (255, 90, 90), hold=45)
    if f >= t_never:
        title(c, "DEATH AWAITS", f, t_never + 4, 620, 115, GOLD, hold=None)
        ring_wave(c, 540, GY - 160, f, t_never, 600, (255, 140, 80), 1.0, 35)

FN = dict(
    intro=s_intro,
    buffalo_reveal=s_buffalo_reveal,
    creation_panic=s_creation_panic,
    pleading=s_pleading,
    mount_choice=s_mount_choice,
    steady_stride=s_steady_stride,
    comparisons=s_comparisons,
    hourglass=s_hourglass,
    inevitable=s_inevitable,
)

def render_frame(f):
    c = Canvas()
    name, a, b = shot_at(f)
    lf = f - a
    n = b - a
    FN[name](c, f, lf, n)
    c.vignette(0.42)
    if name in FLASH_SHOTS:
        c.flash(0.85 * max(0.0, 1 - lf / 7.0))
    sub(c, f)
    return c.finish()

# ---------------- SOUND ----------------

def _cues():
    C = [
        (0, "rumble", 0.8),
        (T.start("a roaring lion"), "dhol", 0.9),
        (T.start("Yama rides a slow, heavy black buffalo"), "thunk", 1.0),
        (T.start("and there is a terrifying reason why"), "swell", 0.85),
        (T.start("When creation was young"), "chime", 0.75),
        (T.start("mortals ran in panic when death approached"), "whoosh", 0.9),
        (T.start("They prayed for time"), "heart", 0.85),
        (T.start("for just one last breath"), "drip", 0.8),
        (T.start("So Yama chose the buffalo"), "thunk", 0.95),
        (T.start("It never runs"), "dhol", 0.8),
        (T.start("It never rushes"), "dhol", 0.8),
        (T.start("Its heavy black hooves stomp toward you"), "thunk", 1.0),
        (T.start("at an unhurried"), "bell", 0.75),
        (T.start("unbreakable pace"), "rumble", 0.9),
        (T.start("A tiger can be outrun"), "whoosh", 0.8),
        (T.start("A chariot can break a wheel"), "slice", 0.9),
        (T.start("But the buffalo moves with the steady"), "thunk", 0.85),
        (T.start("quiet rhythm of an ending hourglass"), "bell", 0.9),
        (T.start("Death gives you no mercy"), "heart", 1.0),
        (T.start("because it never needed to hurry to catch you"), "swell", 1.0),
    ]
    return sorted(C)

CUES = _cues()
MUSIC = dict(style="bells", sa=146.83)
