"""story.py - "Why Karna Wasted His Ultimate Weapon on a Demon" in folk2d."""
import math
from folk2d import *
from folk2d.timeline import Timeline

T = Timeline()
GY = 1560

SHOT_DEFS = [
    ("hook", "Why did Karna waste"),
    ("indra", "Lord Indra gave Karna"),
    ("vow", "Karna saved this weapon"),
    ("war", "The great war raged"),
    ("ghatotkacha", "Half-demon Ghatotkacha grew to"),
    ("panic", "He crushed thousands of Kaurava soldiers"),
    ("plead", "King Duryodhana begged Karna"),
    ("refuse", "Karna initially refused to waste"),
    ("threat", "But the giant threatened"),
    ("throw", "Karna finally threw"),
    ("strike", "The weapon killed Ghatotkacha instantly,"),
    ("loss", "Yet Karna lost his only chance"),
    ("title", "Subscribe for a new story every day."),
]
_starts = [0] + [T.start(s) for _, s in SHOT_DEFS[1:]]
SHOTS = [(n, _starts[i], _starts[i + 1] if i + 1 < len(_starts) else T.total) for i, (n, _) in enumerate(SHOT_DEFS)]
FLASH_SHOTS = {"war", "ghatotkacha", "plead", "throw", "loss"}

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
def sub(c, f):
    s, t = T.sub(f)
    if s: c.subtitle(s, t)

def s_hook(c, f, lf, n):
    cam(c, lf, n, (1.6, 1.7), y=(1050, 1050)); sky(c, "fire")
    ground(c, GY, (80, 40, 40))
    draw_char(c, W / 2, GY, 1.7, "karna", act(f, "raise", 1, hold="spear", expr="shock"))
    sparks(c, W / 2, 1100, f, 0, 16, 3, (255, 220, 120), 220)

def s_indra(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.1), x=(W / 2, W / 2)); sky(c, "heaven"); sun(c, W / 2, 500, 120, f, True, 0.2)
    hills(c, 1420, 110, (190, 140, 90), 5, 0.4); ground(c, GY, (170, 120, 80))
    draw_char(c, 360, GY, 1.4, "indra", act(f, "give", 1, hold="spear", expr="smile"))
    draw_char(c, 720, GY, 1.4, "karna", act(f, "namaste", 2, expr="neutral"), flip=True)

def s_vow(c, f, lf, n):
    cam(c, lf, n, (1.1, 1.2), y=(1130, 1110)); sky(c, "dusk"); stars(c, f, 40, ymax=500)
    hills(c, 1440, 120, (90, 50, 110), 4, 0.5); ground(c, GY, (100, 60, 70))
    draw_char(c, W / 2, GY, 1.5, "karna", act(f, "meditate", 1, hold="spear", expr="closed"))
    draw_char(c, 780, GY, 1.2, "arjuna", act(f, "stand", 2, hold="bow", expr="stern"), flip=True)

def s_war(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.15), kicks=[(0, 10)]); sky(c, "night"); stars(c, f, 70, ymax=600)
    ground(c, GY, (50, 40, 50))
    crowd(c, GY, f, 15, -200, W + 200, 0.9, 4, ((120, 40, 40), (40, 40, 90)))
    draw_char(c, 330, GY, 1.3, "warrior", act(f, "fight", 1, hold="sword", expr="stern"))
    draw_char(c, 760, GY, 1.3, "demon", act(f, "strike", 2, hold="mace", expr="stern"), flip=True)

def s_ghatotkacha(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.2), y=(1100, 1050)); sky(c, "storm"); rain(c, f, 80)
    ground(c, GY, (40, 30, 40))
    draw_char(c, W / 2, GY, 1.9, "demon", act(f, "shout", 1, hold="mace", expr="stern"))

def s_panic(c, f, lf, n):
    cam(c, lf, n, (1.2, 1.3), kicks=[(0, 8)]); sky(c, "storm")
    ground(c, GY, (50, 35, 35))
    crowd(c, GY, f, 12, -100, W + 100, 0.9, 6, ((150, 50, 50), (90, 90, 90)))
    draw_char(c, 780, GY, 1.5, "demon", act(f, "strike", 1, hold="mace", expr="stern"), flip=True)

def s_plead(c, f, lf, n):
    cam(c, lf, n, (1.1, 1.1)); sky(c, "fire"); ground(c, GY, (80, 40, 40))
    draw_char(c, 330, GY, 1.4, "tyrant", act(f, "shout", 1, hold="sword", expr="stern"))
    draw_char(c, 720, GY, 1.4, "karna", act(f, "plead", 2, hold="spear", expr="shock"), flip=True)

def s_refuse(c, f, lf, n):
    cam(c, lf, n, (1.2, 1.2), y=(1130, 1130)); sky(c, "night"); stars(c, f, 50, ymax=500)
    ground(c, GY, (60, 40, 50))
    draw_char(c, W / 2, GY, 1.5, "karna", act(f, "stand", 1, hold="spear", expr="stern"))

def s_threat(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.15), kicks=[(0, 10)]); sky(c, "fire")
    ground(c, GY, (90, 40, 40))
    draw_char(c, W / 2, GY, 1.8, "demon", act(f, "shout", 1, hold="mace", expr="stern"))

def s_throw(c, f, lf, n):
    t_throw = T.start("Karna finally threw")
    cam(c, lf, n, (1.1, 1.3), y=(1130, 1050), kicks=[(t_throw, 14)]); sky(c, "night"); stars(c, f, 60)
    ground(c, GY, (50, 40, 50))
    draw_char(c, 300, GY, 1.5, "karna", act(f, "raise", 1, hold="spear", expr="stern"))
    q = ease_in(prog(f, t_throw, T.end("his shining golden spear high into the dark sky.")))
    hx = lerp(350, 850, q); hy = lerp(1200, 700, q)
    arrow(c, hx, hy, -1, 280, 1.5, 1.0, (255, 230, 150))
    if q >= 0.99: sparks(c, 850, 700, f, t_throw, 25, 4, (255, 230, 150), 300)

def s_strike(c, f, lf, n):
    t_strike = T.start("The weapon killed Ghatotkacha instantly,")
    cam(c, lf, n, (1.2, 1.1), kicks=[(t_strike, 12)]); sky(c, "fire")
    ground(c, GY, (80, 40, 40))
    draw_char(c, 760, GY, 1.7, "demon", act(f, "cry", 1, expr="shock"), flip=True)
    ring_wave(c, 760, 1100, f, t_strike, 500, (255, 220, 120))
    sparks(c, 760, 1100, f, t_strike, 20, 2, (255, 220, 120), 250)

def s_loss(c, f, lf, n):
    cam(c, lf, n, (1.3, 1.3)); sky(c, "dusk"); stars(c, f, 40, ymax=500)
    ground(c, GY, (90, 50, 60))
    draw_char(c, W / 2, GY, 1.5, "karna", act(f, "stand", 1, expr="sad"))

def s_title(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.05)); sky(c, "night"); stars(c, f, 60); sun(c, W / 2, 750, 180, f, True, 0.2)
    ground(c, GY, (70, 50, 60))
    draw_char(c, W / 2, GY, 1.6, "karna", act(f, "stand", 1, expr="neutral"))
    c.text("KARNA'S CHOICE", W / 2, 480, 140, GOLD, INK, 10, scale=pop(f, _starts[12], 12))
    follow_button(c, W / 2, 1750, prog(f, _starts[12] + 20, T.total - 10))

FN = dict(hook=s_hook, indra=s_indra, vow=s_vow, war=s_war, ghatotkacha=s_ghatotkacha, panic=s_panic,
          plead=s_plead, refuse=s_refuse, threat=s_threat, throw=s_throw, strike=s_strike, loss=s_loss, title=s_title)

def render_frame(f):
    c = Canvas(); name, a, b = shot_at(f); lf = f - a; n = b - a
    FN[name](c, f, lf, n)
    c.vignette(0.38)
    if name in FLASH_SHOTS: c.flash(0.85 * max(0.0, 1 - lf / 6.0))
    sub(c, f)
    return c.finish()

def _cues():
    C = [(0, "swell", 0.8), (T.start("Lord Indra gave Karna"), "chime", 0.8), (T.start("Karna saved this weapon"), "bell", 0.7),
         (T.start("The great war raged"), "dhol", 0.9), (T.start("Half-demon Ghatotkacha grew to"), "rumble", 0.9),
         (T.start("He crushed thousands of Kaurava soldiers"), "thunk", 0.9), (T.start("Complete panic spread very fast through"), "whoosh", 0.7),
         (T.start("King Duryodhana begged Karna"), "dhol", 0.8), (T.start("Karna initially refused to waste"), "heart", 0.8),
         (T.start("But the giant threatened"), "riser", 0.8), (T.start("Karna finally threw"), "whoosh", 0.9),
         (T.start("The weapon killed Ghatotkacha instantly,"), "slice", 1.0), (T.start("Yet Karna lost his only chance"), "heart", 0.9),
         (T.start("Subscribe for a new story every day."), "chime", 1.0)]
    return sorted(C)
CUES = _cues()
MUSIC = dict(style="bells", sa=146.83)
