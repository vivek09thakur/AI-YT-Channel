"""story.py - "The Demon Who Shared Shiva's Body" in folk2d."""
import math
from folk2d import *
from folk2d.timeline import Timeline

T = Timeline()
GY = 1560

SHOT_DEFS = [
    ("fusion", "A powerful demon once demanded"),
    ("fuse", "to fuse his very body with Lord Shiva,"),
    ("agreed", "and the great god actually agreed."),
    ("andhaka", "Andhaka, born blind and abandoned at birth,"),
    ("rule", "grew to rule the dark worlds"),
    ("march", "When he marched upon Mount Kailash"),
    ("shiva_strike", "Shiva stepped forward with"),
    ("blood", "Every drop"),
    ("kali", "Seeing the endless army,"),
    ("redemption", "Defeated and humbled by the divine grace,"),
    ("family", "Shiva granted him passage into his own divine family,"),
    ("title", "Subscribe for a new story every day."),
]

_starts = [0] + [T.start(s) for _, s in SHOT_DEFS[1:]]
SHOTS = [(n, _starts[i], _starts[i + 1] if i + 1 < len(_starts) else T.total) for i, (n, _) in enumerate(SHOT_DEFS)]
FLASH_SHOTS = {"march", "kali", "family", "title"}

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

def s_fusion(c, f, lf, n):
    cam(c, lf, n, (1.6, 1.6), y=(1130, 1130))
    sky(c, "heaven"); sun(c, W / 2, 500, 140, f, True, 0.2)
    hills(c, 1440, 120, (50, 40, 90), 4, 0.5); ground(c, GY, (80, 50, 70))
    draw_char(c, W / 2, GY, 1.6, "shiva", act(f, "raise", 1, hold="trident", expr="stern"))
    sparks(c, W / 2, 1150, f, 0, 20, 3, (255, 220, 120), 220)

def s_fuse(c, f, lf, n):
    cam(c, lf, n, (1.5, 1.5), y=(1130, 1130))
    sky(c, "dawn"); sun(c, W / 2, 500, 140, f, True, 0.2)
    hills(c, 1440, 120, (50, 40, 90), 4, 0.5); ground(c, GY, (80, 50, 70))
    draw_char(c, W / 2, GY, 1.6, "shiva", act(f, "bless", 1, hold="trident", expr="smile"))
    ring_wave(c, W / 2, 1150, f, 0, 400)

def s_agreed(c, f, lf, n):
    cam(c, lf, n, (1.4, 1.4), y=(1130, 1130))
    sky(c, "heaven"); sun(c, W / 2, 500, 140, f, True, 0.2)
    hills(c, 1440, 120, (50, 40, 90), 4, 0.5); ground(c, GY, (80, 50, 70))
    draw_char(c, W / 2, GY, 1.6, "shiva", act(f, "namaste", 1, hold="trident", expr="smile"))

def s_andhaka(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.15), x=(W / 2, 540)); sky(c, "storm")
    hills(c, 1420, 120, (40, 30, 50), 5, 0.4); ground(c, GY, (50, 40, 50))
    draw_char(c, W / 2, GY, 1.5, "demon", act(f, "stand", 2, hold="sword", expr="stern"))

def s_rule(c, f, lf, n):
    cam(c, lf, n, (1.1, 1.2), x=(540, 540)); sky(c, "storm")
    hills(c, 1420, 120, (40, 30, 50), 5, 0.4); ground(c, GY, (50, 40, 50))
    draw_char(c, 420, GY, 1.5, "demon", act(f, "raise", 2, hold="sword", expr="stern"))
    k = pop(f, 0, 12)
    draw_char(c, 700, GY, 1.3 * k, "demon", act(f, "strike", 3, hold="mace", expr="stern"), flip=True) if k > 0.05 else None

def s_march(c, f, lf, n):
    cam(c, lf, n, (1.1, 1.2), y=(1130, 1100)); sky(c, "fire"); sun(c, 200, 400, 100, f, True, 0.2)
    hills(c, 1400, 130, (90, 40, 40), 6, 0.45); temple(c, 850, GY, 0.9, 0.7); ground(c, GY, (70, 30, 30))
    t_parv = T.start("to claim Goddess Parvati")
    draw_char(c, 300, GY, 1.4, "demon", act(f, "walk", 1, hold="sword", expr="stern"))
    if f >= t_parv:
        k = pop(f, t_parv, 12)
        draw_char(c, 780, GY, 1.3 * k, "parvati", act(f, "namaste", 2, expr="stern"), flip=True) if k > 0.05 else None

def s_shiva_strike(c, f, lf, n):
    cam(c, lf, n, (1.2, 1.3), y=(1120, 1100), kicks=[(10, 10)]); sky(c, "storm")
    hills(c, 1430, 120, (60, 40, 80), 7, 0.5); ground(c, GY, (60, 40, 50))
    draw_char(c, 340, GY, 1.5, "shiva", act(f, "aim", 1, hold="trident", expr="stern"))
    draw_char(c, 780, GY, 1.5, "demon", act(f, "strike", 2, hold="sword", expr="shock"), flip=True)
    lightning(c, 540, 50, 1000, f, 5, 2)

def s_blood(c, f, lf, n):
    t_spawn = T.start("the earth and immediately spawned")
    cam(c, lf, n, (1.1, 1.2), y=(1130, 1120)); sky(c, "dusk")
    hills(c, 1420, 110, (80, 50, 60), 8, 0.5); ground(c, GY, (80, 40, 40))
    draw_char(c, 540, GY, 1.5, "demon", act(f, "strike", 1, hold="sword", expr="stern"))
    for i in range(5):
        drop_f = 20 + i * 8
        if f >= drop_f:
            c.ell(300 + i * 120, lerp(1000, GY - 20, prog(f, drop_f, drop_f + 15)), 12, 18, (200, 30, 30))
    if f >= t_spawn:
        draw_char(c, 250, GY, 1.2, "demon", act(f, "shout", 2, hold="mace", expr="stern"))
        draw_char(c, 830, GY, 1.2, "demon", act(f, "shout", 3, hold="mace", expr="stern"), flip=True)

def s_kali(c, f, lf, n):
    t_drink = T.start("to drink every single drop")
    cam(c, lf, n, (1.2, 1.3), y=(1110, 1100), kicks=[(5, 12)]); sky(c, "fire")
    hills(c, 1400, 120, (100, 30, 30), 9, 0.45); ground(c, GY, (60, 20, 20))
    draw_char(c, 400, GY, 1.5, "shiva", act(f, "stand", 1, hold="trident", expr="stern"))
    draw_char(c, 720, GY, 1.6, "kali", act(f, "shout" if f >= t_drink else "raise", 2, hold="sword", expr="stern"), flip=True)
    sparks(c, 720, 1200, f, t_drink, 20, 4, (255, 100, 100), 250)

def s_redemption(c, f, lf, n):
    t_saw = T.start("Andhaka suddenly saw the truth")
    cam(c, lf, n, (1.1, 1.2), y=(1130, 1110)); sky(c, "heaven")
    hills(c, 1440, 120, (70, 60, 110), 3, 0.5); ground(c, GY, (90, 80, 100))
    draw_char(c, 340, GY, 1.4, "shiva", act(f, "bless", 1, hold="trident", expr="smile"))
    draw_char(c, 760, GY, 1.4, "demon", act(f, "kneel" if f >= t_saw else "plead", 2, expr="closed" if f >= t_saw else "sad"), flip=True)
    rays_burst(c, 540, 1150, f, 80, None, 18, (255, 240, 170, 50), 0.9, 0.6)

def s_family(c, f, lf, n):
    t_perm = T.start("making the repentant demon a permanent part")
    cam(c, lf, n, (1.2, 1.3), y=(1120, 1100)); sky(c, "dawn")
    hills(c, 1440, 120, (90, 70, 130), 4, 0.5); ground(c, GY, (100, 80, 110))
    draw_char(c, W / 2, GY, 1.6, "shiva", act(f, "bless", 1, hold="trident", expr="smile"))
    if f >= t_perm:
        c.glow(W / 2, 1150, 150, (255, 220, 150), 0.6, 1.0)
        sparks(c, W / 2, 1150, f, t_perm, 25, 5, (255, 230, 170), 280)

def s_title(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.08), y=(1100, 1130)); sky(c, "heaven")
    hills(c, 1450, 130, (90, 40, 110), 7, 0.5); ground(c, GY, (110, 60, 70))
    mandala(c, W / 2, 1180, 500, f, GOLD, 18, 0.9, 0.3)
    k = pop(f, _starts[11], 14)
    draw_char(c, W / 2, GY, 1.6, "shiva", act(f, "bless", 1, hold="trident", expr="smile"))
    c.text("SHIVA & ANDHAKA", W / 2, 520, 140, GOLD, INK, 10, scale=max(0.01, k))
    if f >= T.end("Subscribe for a new story every day.") - 30:
        follow_button(c, W / 2, 1750, prog(f, T.end("Subscribe for a new story every day.") - 30, T.total - 10))

FN = dict(
    fusion=s_fusion, fuse=s_fuse, agreed=s_agreed, andhaka=s_andhaka, rule=s_rule,
    march=s_march, shiva_strike=s_shiva_strike, blood=s_blood, kali=s_kali,
    redemption=s_redemption, family=s_family, title=s_title
)

def render_frame(f):
    c = Canvas(); name, a, b = shot_at(f); lf = f - a; n = b - a
    FN[name](c, f, lf, n)
    c.vignette(0.38)
    if name in FLASH_SHOTS: c.flash(0.85 * max(0.0, 1 - lf / 6.0))
    sub(c, f)
    return c.finish()

def _cues():
    C = [
        (0, "swell", 0.8), (T.start("to fuse his very body with Lord Shiva,"), "chime", 0.7),
        (T.start("and the great god actually agreed."), "pop", 0.7),
        (T.start("Andhaka, born blind and abandoned at birth,"), "dhol", 0.8),
        (T.start("grew to rule the dark worlds"), "whoosh", 0.7),
        (T.start("When he marched upon Mount Kailash"), "whoosh", 0.8),
        (T.start("Shiva stepped forward with"), "thunk", 0.9),
        (T.start("Every drop"), "drip", 0.6), (T.start("the earth and immediately spawned"), "pop", 0.7),
        (T.start("Seeing the endless army,"), "rumble", 0.8), (T.start("to drink every single drop"), "slice", 0.8),
        (T.start("Defeated and humbled by the divine grace,"), "heart", 0.8),
        (T.start("Shiva granted him passage into his own divine family,"), "bell", 0.9),
        (T.start("Subscribe for a new story every day."), "chime", 1.0)
    ]
    return sorted(C)

CUES = _cues()
MUSIC = dict(style="bells", sa=146.83)
