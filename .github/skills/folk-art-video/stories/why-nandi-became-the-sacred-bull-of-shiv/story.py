"""story.py - "Why Nandi Became the Sacred Bull of Shiva" in folk2d."""
import math
from folk2d import *
from folk2d.timeline import Timeline

T = Timeline()
GY = 1560

SHOT_DEFS = [
    ("hook", "Shiva made his loyal sage"),
    ("penance", "Sage Shilada performs intense penance"),
    ("child_wish", "for an immortal divine child."),
    ("shiva_appear", "Lord Shiva appears from the sacred flames"),
    ("growing", "The blessed boy grows up destined"),
    ("plead", "Heartbroken, the father begs"),
    ("transformation", "Shiva grants eternal life by fusing"),
    ("guardian", "True devotion transcends mortal limits"),
    ("subscribe", "Subscribe for a new story every day"),
]

_starts = [0] + [T.start(s) for _, s in SHOT_DEFS[1:]]
SHOTS = [(n, _starts[i], _starts[i + 1] if i + 1 < len(_starts) else T.total) for i, (n, _) in enumerate(SHOT_DEFS)]
FLASH_SHOTS = {"shiva_appear", "transformation"}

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

# --- Shots ---
def s_hook(c, f, lf, n):
    cam(c, lf, n, (1.6, 1.6), y=(1100, 1100)); sky(c, "heaven"); sun(c, W / 2, 700, 150, f, True, 0.3)
    hills(c, 1440, 120, (110, 60, 130), 4, 0.5); ground(c, GY, (130, 70, 80))
    t_w = T.word("Shiva made his loyal sage", 4)
    draw_char(c, W / 2, GY, 1.7, "shiva", act(f, "bless" if f < t_w else "shout", 1, hold="trident", expr="smile" if f < t_w else "stern"))
    title(c, "SACRED BULL", f, -4, 620, 100)

def s_penance(c, f, lf, n):
    t_word = T.word("Sage Shilada performs intense penance", 3)
    cam(c, lf, n, (1.2, 1.25), y=(1130, 1130)); sky(c, "dusk"); stars(c, f, 50)
    hills(c, 1430, 120, (60, 50, 90), 7, 0.45); tree(c, 200, GY, 1.2, 1.0); ground(c, GY, (90, 60, 70))
    draw_char(c, W / 2, GY, 1.5, "sage", act(f, "meditate" if f < t_word else "stand", 2, hold="staff", expr="closed" if f < t_word else "neutral"))
    title(c, "INTENSE PENANCE", f, T.start("Sage Shilada performs intense penance"), 580, 90)

def s_child_wish(c, f, lf, n):
    t_w = T.word("for an immortal divine child.", 3)
    cam(c, lf, n, (1.3, 1.3)); sky(c, "dawn"); sun(c, 800, 500, 100, f, True, 0.25)
    hills(c, 1420, 110, (80, 160, 120), 6, 0.5); ground(c, GY, (150, 110, 70))
    draw_char(c, 400, GY, 1.4, "sage", act(f, "give" if f < t_w else "bless", 3, expr="smile"))
    draw_char(c, 680, GY, 0.9, "child", act(f, "namaste" if f < t_w else "stand", 4, expr="smile"), flip=True)
    title(c, "DIVINE CHILD", f, T.start("for an immortal divine child."), 580, 90)

def s_shiva_appear(c, f, lf, n):
    t_a = T.start("Lord Shiva appears from the sacred flames")
    cam(c, lf, n, (1.1, 1.3), y=(1120, 1080), kicks=[(t_a, 12)]); sky(c, "fire"); fire(c, W / 2, GY, 1.2, f)
    ground(c, GY, (80, 40, 50))
    draw_char(c, W / 2, GY, 1.6, "shiva", act(f, "bless", 5, hold="trident", expr="smile"))
    sparks(c, W / 2, 1250, f, t_a, 24, 5, (255, 200, 120), 300)
    title(c, "SHIVA APPEARS", f, t_a, 560, 110)

def s_growing(c, f, lf, n):
    cam(c, lf, n, (1.2, 1.2)); sky(c, "day"); sun(c, 800, 500, 100, f, True, 0.25)
    hills(c, 1420, 110, (80, 160, 120), 6, 0.5); ground(c, GY, (150, 110, 70))
    draw_char(c, 400, GY, 1.3, "sage", act(f, "stand", 6, expr="smile"))
    draw_char(c, 680, GY, 0.9, "child", act(f, "stand", 7, expr="smile"), flip=True)
    title(c, "SHORT LIFE", f, T.start("for a very short life"), 560, 100)

def s_plead(c, f, lf, n):
    t_b = T.start("Heartbroken, the father begs")
    cam(c, lf, n, (1.2, 1.3), y=(1130, 1100)); sky(c, "storm"); rain(c, f, 60)
    hills(c, 1400, 120, (50, 40, 70), 8, 0.45); ground(c, GY, (60, 50, 60))
    draw_char(c, 400, GY, 1.4, "sage", act(f, "kneel", 8, expr="sad"))
    draw_char(c, 720, GY, 1.6, "shiva", act(f, "bless", 9, hold="trident", expr="neutral"), flip=True)
    title(c, "HEARTBROKEN", f, t_b, 560, 110)

def s_transformation(c, f, lf, n):
    t_f = T.start("Shiva grants eternal life by fusing")
    cam(c, lf, n, (1.1, 1.3), kicks=[(t_f, 15)]); sky(c, "heaven"); sun(c, W / 2, 600, 160, f, True, 0.3)
    hills(c, 1440, 120, (110, 60, 130), 4, 0.5); ground(c, GY, (130, 70, 80))
    draw_char(c, 360, GY, 1.5, "shiva", act(f, "bless", 10, hold="trident", expr="smile"))
    draw_animal(c, "bull", 740, GY, 1.4, f, flip=True)
    sparks(c, 550, 1200, f, t_f, 30, 9, (255, 230, 150), 350)
    ring_wave(c, 550, 1200, f, t_f, 600)
    title(c, "ETERNAL NANDI", f, t_f, 560, 110)

def s_guardian(c, f, lf, n):
    cam(c, lf, n, (1.1, 1.15)); sky(c, "heaven"); stars(c, f, 60)
    mandala(c, W / 2, 1150, 450, f, GOLD, 16, 0.9, 0.3)
    hills(c, 1440, 120, (110, 60, 130), 4, 0.5); ground(c, GY, (130, 70, 80))
    draw_char(c, 360, GY, 1.5, "shiva", act(f, "bless", 11, hold="trident", expr="smile"))
    draw_animal(c, "bull", 720, GY, 1.4, f, flip=True)
    title(c, "DIVINE GUARDIAN", f, T.start("to create an eternal divine guardian"), 560, 110)

def s_subscribe(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.05)); sky(c, "dawn"); sun(c, W / 2, 750, 200, f, True, 0.25)
    hills(c, 1450, 130, (90, 40, 110), 7, 0.5); ground(c, GY, (110, 60, 70))
    draw_char(c, W / 2, GY, 1.6, "shiva", act(f, "bless", 12, hold="trident", expr="smile"))
    draw_animal(c, "bull", W / 2 + 250, GY, 1.2, f, flip=True)
    c.text("NANDI", W / 2, 500, 160, GOLD, INK, 10, scale=pop(f, _starts[6], 12))
    if f >= _starts[6] + 30: follow_button(c, W / 2, 1750, prog(f, _starts[6] + 30, T.total - 10))

FN = dict(hook=s_hook, penance=s_penance, child_wish=s_child_wish, shiva_appear=s_shiva_appear, growing=s_growing,
          plead=s_plead, transformation=s_transformation, guardian=s_guardian, subscribe=s_subscribe)

def render_frame(f):
    c = Canvas(); name, a, b = shot_at(f); lf = f - a; n = b - a
    FN[name](c, f, lf, n)
    c.vignette(0.38)
    if name in FLASH_SHOTS: c.flash(0.85 * max(0.0, 1 - lf / 6.0))
    sub(c, f)
    return c.finish()

CUES = [
    (0, "swell", 0.8),
    (T.start("Sage Shilada performs intense penance"), "chime", 0.7),
    (T.start("for an immortal divine child."), "pop", 0.7),
    (T.start("Lord Shiva appears from the sacred flames"), "rumble", 0.9),
    (T.start("granting his deep wish"), "sparkle", 0.8),
    (T.start("The blessed boy grows up destined"), "pop", 0.7),
    (T.start("Heartbroken, the father begs"), "heart", 0.9),
    (T.start("Shiva grants eternal life by fusing"), "whoosh", 0.8),
    (T.start("True devotion transcends mortal limits"), "bell", 0.8),
    (T.start("Subscribe for a new story every day"), "chime", 1.0),
]
MUSIC = dict(style="bells", sa=146.83)
