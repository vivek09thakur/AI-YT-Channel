"""story.py - "Why Garuda Stole the Amrita from the Gods" in folk2d."""
import math
from folk2d import *
from folk2d.timeline import Timeline

T = Timeline()
GY = 1560

SHOT_DEFS = [
    ("hook", "How does a mighty bird outsmart"),
    ("chains", "Vinata sits in chains"),
    ("ransom", "To free his mother"),
    ("heaven", "He charges into the heavens"),
    ("defend", "Indra and the gods hurl their weapons"),
    ("blades", "He passes the spinning wheel"),
    ("chalice", "the twin serpents guarding"),
    ("flight", "With the Amrita secured"),
    ("vishnu", "Vishnu watches from the clouds"),
    ("eternal", "and grants"),
    ("title", "A son's devotion can conquer"),
]
_starts = [0] + [T.start(s) for _, s in SHOT_DEFS[1:]]
SHOTS = [(n, _starts[i], _starts[i + 1] if i + 1 < len(_starts) else T.total) for i, (n, _) in enumerate(SHOT_DEFS)]
FLASH_SHOTS = {"heaven", "flight", "eternal"}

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
def talk(f, a, b): return 0.5 * abs(math.sin(f * 0.6)) if a <= f < b else 0.0

def sub(c, f):
    s, t = T.sub(f)
    if s: c.subtitle(s, t)

# --- Shots ---
def s_hook(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.15), y=(1060, 1130)); sky(c, "heaven"); stars(c, f, 80); sun(c, W/2, 500, 100, f, True, 0.2)
    ground(c, GY, (80, 52, 80))
    draw_animal(c, "eagle", W/2, GY-200, 1.5, f, False)
    title(c, "GARUDA", f, T.start("How does a mighty bird"), 560, 140, GOLD, hold=30)

def s_chains(c, f, lf, n):
    cam(c, lf, n, (1.1, 1.1), x=(W/2, W/2)); sky(c, "dusk"); hills(c, 1440, 100, (80, 50, 60), 4, 0.5); ground(c, GY, (70, 40, 40))
    draw_char(c, W/2, GY, 1.4, "woman", act(f, "kneel", 1, expr="sad"))
    title(c, "ENSLAVED", f, T.start("Vinata sits in chains"), 560, 110, (255, 120, 120), hold=40)

def s_ransom(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.2), y=(1130, 1100)); sky(c, "night"); stars(c, f, 50); ground(c, GY, (60, 40, 60))
    draw_char(c, 400, GY, 1.3, "woman", act(f, "sit", 1, expr="sad"))
    draw_animal(c, "eagle", 700, GY-150, 1.2, f, False)
    title(c, "THE RANSOM", f, T.start("To free his mother"), 560, 110, GOLD, hold=40)

def s_heaven(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.3), y=(1130, 1050), kicks=[(0, 10)]); sky(c, "fire"); ground(c, GY, (90, 40, 40))
    rays_burst(c, W/2, 1150, f, 100, None, 20, (255, 200, 100, 50), 0.9, 0.4)
    draw_animal(c, "eagle", W/2, GY-300, 1.6, f, False)
    title(c, "ASCENT", f, T.start("He charges into the heavens"), 560, 130, (255, 220, 120), hold=40)

def s_defend(c, f, lf, n):
    cam(c, lf, n, (1.1, 1.2), x=(400, 680)); sky(c, "heaven"); sun(c, 800, 450, 120, f, True, 0.2); ground(c, GY, (50, 80, 120))
    draw_char(c, 250, GY, 1.3, "indra", act(f, "shout", 1, hold="spear", expr="stern"))
    draw_char(c, 820, GY, 1.3, "warrior", act(f, "aim", 2, hold="bow", expr="stern"), flip=True)
    draw_animal(c, "eagle", 540, GY-250, 1.3, f, False)
    title(c, "THE GODS", f, T.start("Indra and the gods hurl"), 560, 110, (120, 200, 255), hold=30)

def s_blades(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.15)); sky(c, "storm"); ground(c, GY, (60, 40, 50))
    mandala(c, W/2, 1000, 350, f, (255, 100, 100), 16, 0.9, 0.5)
    draw_animal(c, "eagle", W/2, GY-150, 1.4, f, False)
    title(c, "WIND & FIRE", f, T.start("He passes the spinning wheel"), 560, 110, GOLD, hold=30)

def s_chalice(c, f, lf, n):
    cam(c, lf, n, (1.1, 1.2), x=(500, 580)); sky(c, "heaven"); ground(c, GY, (50, 70, 100))
    draw_animal(c, "snake", 350, GY, 1.2, f, False)
    draw_animal(c, "snake", 730, GY, 1.2, f, True)
    c.glow(540, GY-100, 80, (255, 230, 150), 0.8, 1.0)
    draw_animal(c, "eagle", 540, GY-220, 1.3, f, False)
    title(c, "THE AMRITA", f, T.start("the twin serpents guarding"), 560, 110, GOLD, hold=30)

def s_flight(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.3), y=(1100, 1000), kicks=[(0, 12)]); sky(c, "heaven"); sun(c, 200, 400, 100, f, True, 0.2); ground(c, GY, (60, 90, 140))
    draw_animal(c, "eagle", 540, GY-300, 1.5, f, False, par=1.0)
    title(c, "SPEED", f, T.start("With the Amrita secured"), 560, 110, GOLD, hold=30)

def s_vishnu(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.1), x=(W/2, W/2)); sky(c, "heaven"); cloud(c, 540, 1300, 1.2, 0.5); ground(c, GY, (60, 90, 140))
    draw_char(c, W/2, GY, 1.4, "vishnu", act(f, "bless", 1, hold="chakra", expr="smile"))
    title(c, "VISHNU", f, T.start("Vishnu watches from the clouds"), 560, 110, (150, 220, 255), hold=30)

def s_eternal(c, f, lf, n):
    cam(c, lf, n, (1.1, 1.2)); sky(c, "heaven"); sun(c, W/2, 600, 160, f, True, 0.2); ground(c, GY, (70, 100, 150))
    rays_burst(c, W/2, 1150, f, 90, None, 18, (255, 240, 170, 60), 0.9, 0.6)
    draw_animal(c, "eagle", 400, GY-200, 1.3, f, False)
    draw_char(c, 700, GY, 1.3, "vishnu", act(f, "bless", 1, hold="conch", expr="smile"), flip=True)
    title(c, "ETERNAL LIFE", f, T.start("and grants"), 560, 110, GOLD, hold=40)

def s_title(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.08)); sky(c, "heaven"); sun(c, W/2, 820, 200, f, True, 0.2); stars(c, f, 40)
    ground(c, GY, (70, 100, 150))
    draw_animal(c, W/2, GY-200, 1.5, f, False) if False else None
    draw_animal(c, "eagle", W/2, GY-200, 1.5, f, False)
    title(c, "DEVOTION", f, T.start("A son's devotion can conquer"), 560, 130, GOLD, hold=None)
    if f >= T.end("A son's devotion can conquer") + 20: follow_button(c, W/2, 1750, prog(f, T.end("A son's devotion can conquer") + 20, T.total - 10))

FN = dict(hook=s_hook, chains=s_chains, ransom=s_ransom, heaven=s_heaven, defend=s_defend, blades=s_blades, chalice=s_chalice, flight=s_flight, vishnu=s_vishnu, eternal=s_eternal, title=s_title)

def render_frame(f):
    c = Canvas(); name, a, b = shot_at(f); lf = f - a; n = b - a
    FN[name](c, f, lf, n)
    c.vignette(0.38)
    if name in FLASH_SHOTS: c.flash(0.85 * max(0.0, 1 - lf / 6.0))
    sub(c, f)
    return c.finish()

def _cues():
    C = [(0, "swell", 0.8), (T.start("Vinata sits in chains"), "heart", 0.8), (T.start("To free his mother"), "chime", 0.8),
         (T.start("He charges into the heavens"), "whoosh", 0.9), (T.start("Indra and the gods hurl their weapons"), "thunk", 0.9),
         (T.start("He passes the spinning wheel"), "whoosh", 0.8), (T.start("the twin serpents guarding"), "sparkle", 0.8),
         (T.start("With the Amrita secured"), "riser", 0.9), (T.start("Vishnu watches from the clouds"), "bell", 0.8),
         (T.start("and grants"), "chime", 0.9), (T.start("A son's devotion can conquer"), "swell", 1.0)]
    return sorted(C)
CUES = _cues()
MUSIC = dict(style="bells", sa=146.83)
