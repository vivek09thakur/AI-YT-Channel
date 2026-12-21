"""story.py - "Why Bhishma Refused to Die on the Battlefield" in folk2d."""
import math
from folk2d import *
from folk2d.timeline import Timeline

T = Timeline()
GY = 1560

SHOT_DEFS = [
    ("hook", "Why does invincible Bhishma refuse"),
    ("arrows", "Countless arrows pierce his ancient"),
    ("bed", "The grand patriarch of Kuru collapses"),
    ("boon", "A rare childhood boon granted"),
    ("wait", "He waits patiently for"),
    ("destiny", "Even death must wait"),
    ("title", "Subscribe for a new story"),
]
_starts = [0] + [T.start(s) for _, s in SHOT_DEFS[1:]]
SHOTS = [(n, _starts[i], _starts[i + 1] if i + 1 < len(_starts) else T.total) for i, (n, _) in enumerate(SHOT_DEFS)]
FLASH_SHOTS = {"bed", "boon", "destiny"}

def shot_at(f):
    for n, a, b in SHOTS:
        if a <= f < b: return n, a, b
    return SHOTS[-1]

def cam(c, lf, n, z=(1.0, 1.0), x=(W / 2, W / 2), y=(1130, 1130), roll=0.0, kicks=()):
    p = smooth(lf / max(1, n)); creep = lf * 0.0004
    kx = ky = 0.0
    for f0, amp in kicks:
        d = lf - f0
        if 0 <= d < 9: kx += amp * math.sin(d * 2.4) * (1 - d / 9); ky += amp * 0.6 * math.cos(d * 3.1) * (1 - d / 9)
    c.set_cam(lerp(x[0], x[1], p) + kx, lerp(y[0], y[1], p) + ky, lerp(z[0], z[1], p) + creep, roll)

def pop(f, f0, dur=9): return back(prog(f, f0, f0 + dur))
def title(c, s, f, f0, y=700, size=118, col=GOLD, hold=None):
    if f < f0: return
    a = 1.0 if hold is None else clamp(1 - (f - f0 - hold) / 12)
    if a > 0: c.text(s, W / 2, y, size, col, INK, 9, scale=max(0.01, pop(f, f0)), alpha=a)

def sub(c, f):
    s, t = T.sub(f)
    if s: c.subtitle(s, t)

def s_hook(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.15), y=(1100, 1130)); sky(c, "storm"); sun(c, W / 2, 700, 120, f, True, 0.2)
    hills(c, 1440, 120, (60, 40, 60), 4, 0.5); ground(c, GY, (80, 50, 50))
    draw_char(c, W / 2, GY, 1.6, "bhishma", act(f, "stand", 1, hold="talwar", expr="stern"))
    title(c, "BHISHMA", f, 4, 560, 150, GOLD, hold=45)
    sparks(c, W / 2, 1150, f, 4, 15, 3, (255, 220, 120), 200)

def s_arrows(c, f, lf, n):
    cam(c, lf, n, (1.05, 1.2), y=(1120, 1100)); sky(c, "fire"); ground(c, GY, (70, 40, 40))
    draw_char(c, W / 2, GY, 1.5, "bhishma", act(f, "shout", 1, hold="talwar", expr="stern"))
    for i in range(8):
        ang = -0.5 + i * 0.15
        arrow(c, 300 + i * 70, 1200, ang, 250, 1.0, 1.0, (255, 200, 120))
    title(c, "BED OF ARROWS", f, T.start("Countless arrows pierce"), 560, 110, (255, 150, 100))

def s_bed(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.1), y=(1150, 1130)); sky(c, "dusk"); sun(c, 800, 500, 100, f, True, 0.25)
    hills(c, 1420, 110, (90, 50, 70), 5, 0.45); ground(c, GY, (100, 60, 60))
    draw_char(c, W / 2, GY - 100, 1.5, "bhishma", act(f, "meditate", 1, expr="smile"))
    for i in range(12):
        arrow(c, 150 + i * 70, 1500, 0.0, 300, 1.0, 1.0, (255, 230, 150))
    title(c, "CHOSEN DEATH", f, T.start("The grand patriarch"), 540, 120, GOLD)

def s_boon(c, f, lf, n):
    cam(c, lf, n, (1.1, 1.2), y=(1100, 1080)); sky(c, "dawn"); sun(c, W / 2, 600, 140, f, True, 0.3)
    hills(c, 1430, 120, (120, 80, 100), 6, 0.5); ground(c, GY, (130, 90, 80))
    mandala(c, W / 2, 1150, 380, f, GOLD, 16, 0.9, 0.3)
    draw_char(c, W / 2, GY, 1.5, "king", act(f, "bless", 1, expr="smile"))
    title(c, "DIVINE BOON", f, T.start("A rare childhood boon"), 560, 120, (255, 230, 170))

def s_wait(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.05), y=(1130, 1130)); sky(c, "day"); sun(c, 200, 400, 90, f, True, 0.2)
    hills(c, 1440, 100, (80, 140, 120), 7, 0.5); ground(c, GY, (150, 110, 80))
    draw_char(c, W / 2, GY, 1.5, "bhishma", act(f, "meditate", 1, expr="smile"))
    title(c, "NORTHWARD SUN", f, T.start("He waits patiently"), 560, 110, GOLD)

def s_destiny(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.15), y=(1120, 1100)); sky(c, "heaven"); stars(c, f, 60); moon(c, 800, 420, 80)
    hills(c, 1420, 110, (50, 40, 90), 3, 0.4); ground(c, GY, (70, 50, 80))
    draw_char(c, W / 2, GY, 1.5, "bhishma", act(f, "meditate", 1, expr="smile"))
    rays_burst(c, W / 2, 1150, f, 90, None, 18, (255, 240, 180, 50), 0.9, 0.5)
    title(c, "ETERNAL VOW", f, T.start("Even death must wait"), 540, 120, (255, 200, 120))

def s_title(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.0)); sky(c, "dusk"); sun(c, W / 2, 750, 180, f, True, 0.2); ground(c, GY, (100, 60, 60))
    k = pop(f, _starts[6], 14)
    draw_char(c, W / 2, GY, 1.5, "bhishma", act(f, "bless", 1, expr="smile"))
    c.text("BHISHMA", W / 2, 480, 200, GOLD, INK, 12, scale=max(0.01, k))
    if f >= T.end("Subscribe for a new story every day.") - 10:
        follow_button(c, W / 2, 1750, prog(f, T.end("Subscribe for a new story every day.") - 10, T.total - 10))

FN = dict(hook=s_hook, arrows=s_arrows, bed=s_bed, boon=s_boon, wait=s_wait, destiny=s_destiny, title=s_title)

def render_frame(f):
    c = Canvas(); name, a, b = shot_at(f); lf = f - a; n = b - a
    FN[name](c, f, lf, n)
    c.vignette(0.35)
    if name in FLASH_SHOTS: c.flash(0.8 * max(0.0, 1 - lf / 6.0))
    sub(c, f)
    return c.finish()

def _cues():
    C = [(0, "swell", 0.8), (T.start("Why does invincible Bhishma refuse"), "dhol", 0.9),
         (T.start("Countless arrows pierce his ancient"), "slice", 0.8), (T.start("yet breath refuses to leave."), "heart", 0.7),
         (T.start("The grand patriarch of Kuru collapses"), "thunk", 0.9), (T.start("a deadly bed of sharp shafts"), "slice", 0.8),
         (T.start("A rare childhood boon granted"), "chime", 0.8), (T.start("He waits patiently for"), "bell", 0.7),
         (T.start("Even death must wait"), "riser", 0.8), (T.start("Subscribe for a new story every day."), "pop", 0.9)]
    return sorted(C)
CUES = _cues()
MUSIC = dict(style="bells", sa=146.83)
