"""story.py - "The Mantra Kunti Tested Just to See If It Worked" in folk2d."""
import math
from folk2d import *
from folk2d.timeline import Timeline

T = Timeline()
GY = 1560

SHOT_DEFS = [
    ("hook", "How did young Kunti summon"),
    ("gift", "Sage Durvasa gifts the young princess"),
    ("doubt", "Doubt fills her youthful mind."),
    ("chant", "She stands alone by the river at dawn"),
    ("split", "The sky suddenly splits open"),
    ("surya", "Surya steps forward from his golden chariot"),
    ("terror", "Kunti freezes in absolute terror."),
    ("beg", "She admits it was only a careless test"),
    ("son", "The solar god cannot leave without granting a son."),
    ("infant", "a radiant infant wearing natural golden armor"),
    ("title", "Subscribe for a new story every day."),
]

_starts = [0] + [T.start(s) for _, s in SHOT_DEFS[1:]]
SHOTS = [(n, _starts[i], _starts[i + 1] if i + 1 < len(_starts) else T.total) for i, (n, _) in enumerate(SHOT_DEFS)]
FLASH_SHOTS = {"split", "surya", "infant"}

def shot_at(f):
    for n, a, b in SHOTS:
        if a <= f < b: return n, a, b
    return SHOTS[-1]

def cam(c, lf, n, z=(1.0, 1.0), x=(W / 2, W / 2), y=(1130, 1130), roll=0.0, kicks=()):
    p = smooth(lf / max(1, n))
    kx = ky = 0.0
    for f0, amp in kicks:
        d = lf - f0
        if 0 <= d < 9: kx += amp * math.sin(d * 2.4) * (1 - d / 9); ky += amp * 0.6 * math.cos(d * 3.1) * (1 - d / 9)
    c.set_cam(lerp(x[0], x[1], p) + kx, lerp(y[0], y[1], p) + ky, lerp(z[0], z[1], p), roll)

def pop(f, f0, dur=9): return back(prog(f, f0, f0 + dur))
def title(c, s, f, f0, y=700, size=118, col=GOLD, hold=None):
    if f < f0: return
    a = 1.0 if hold is None else clamp(1 - (f - f0 - hold) / 12)
    if a > 0: c.text(s, W / 2, y, size, col, INK, 9, scale=max(0.01, pop(f, f0)), alpha=a)
def talk(f, a, b): return 0.5 * abs(math.sin(f * 0.6)) if a <= f < b else 0.0
def sub(c, f):
    s, t = T.sub(f)
    if s: c.subtitle(s, t)

# ---------------- shots ----------------
def s_hook(c, f, lf, n):
    cam(c, lf, n, (1.6, 1.6), y=(1100, 1100)); sky(c, "dawn"); sun(c, W / 2, 700, 140, f, True, 0.2)
    hills(c, 1440, 120, (190, 90, 120), 4, 0.5); ground(c, GY, (170, 110, 80))
    draw_char(c, W / 2, GY, 1.7, "kunti", act(f, "shout", 1, hold="scroll", expr="shock", mouth=talk(f, 0, 46)))
    sparks(c, W / 2, 1100, f, 0, 16, 3, (255, 220, 120), 220)

def s_gift(c, f, lf, n):
    t_m = T.start("It allows her to summon any celestial god")
    cam(c, lf, n, (1.1, 1.1), y=(1130, 1110)); sky(c, "day"); sun(c, 880, 480, 90, f, True, 0.25)
    hills(c, 1420, 110, (80, 160, 120), 6, 0.5); palace(c, 540, 1340, 0.8, 0.5); ground(c, GY, (170, 120, 70))
    draw_char(c, 360, GY, 1.35, "sage", act(f, "give", 1, hold="scroll", expr="smile"))
    draw_char(c, 720, GY, 1.3, "kunti", act(f, "namaste" if f < t_m else "raise", 2, expr="smile"), flip=True)
    if f >= t_m:
        k = pop(f, t_m, 12); rays_burst(c, 540, 1150, f, 60, None, 14, (255, 240, 180, 50), 0.9, 0.6)

def s_doubt(c, f, lf, n):
    t_k = T.start("She simply wants to know if")
    cam(c, lf, n, (1.2, 1.2), y=(1120, 1120)); sky(c, "dusk"); stars(c, f, 40, ymax=600)
    hills(c, 1440, 120, (96, 50, 120), 4, 0.5); ground(c, GY, (130, 70, 70))
    draw_char(c, W / 2, GY, 1.5, "kunti", act(f, "think" if f < t_k else "hold", 1, hold="scroll", expr="closed"))

def s_chant(c, f, lf, n):
    t_m = T.start("and chants the secret mantra softly into")
    cam(c, lf, n, (1.1, 1.1), y=(1130, 1130)); sky(c, "dawn"); sun(c, 200, 500, 100, f, True, 0.2)
    river(c, 1500, 120, f, 0.5); ground(c, GY, (160, 110, 70))
    draw_char(c, 540, GY, 1.5, "kunti", act(f, "namaste" if f < t_m else "plead", 1, expr="closed", mouth=talk(f, t_m, T.end("the morning air."))))
    mandala(c, 540, 1150, 240, f, GOLD, 12, 0.9, 0.3)

def s_split(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.0), y=(1100, 1100), kicks=[(0, 15)]); sky(c, "fire"); stars(c, f, 60)
    rays_burst(c, 540, 600, f, 120, None, 24, (255, 240, 180, 70), 0.9, 0.5)
    hills(c, 1430, 130, (60, 30, 60), 9, 0.45); ground(c, GY, (80, 40, 50))
    draw_char(c, 540, GY, 1.5, "kunti", act(f, "shout", 1, expr="shock"))
    sparks(c, 540, 1100, f, 0, 30, 5, (255, 230, 150), 300)

def s_surya(c, f, lf, n):
    t_a = T.start("asking who summoned him.")
    cam(c, lf, n, (1.0, 1.0), y=(1130, 1110)); sky(c, "heaven"); sun(c, 540, 400, 180, f, True, 0.3)
    chariot(c, 540, 1300, 1.0, f, 0.5); ground(c, GY, (190, 150, 80))
    draw_char(c, 540, GY, 1.6, "surya", act(f, "bless" if f >= t_a else "stand", 1, hold="lamp", expr="stern", mouth=talk(f, t_a, T.end("asking who summoned him."))))
    draw_char(c, 200, GY, 1.2, "kunti", act(f, "kneel", 2, expr="shock"), flip=True)

def s_terror(c, f, lf, n):
    cam(c, lf, n, (1.4, 1.4), y=(1100, 1100)); sky(c, "heaven"); sun(c, 540, 400, 140, f, True, 0.3)
    ground(c, GY, (190, 150, 80))
    draw_char(c, W / 2, GY, 1.6, "kunti", act(f, "kneel", 1, expr="shock"))

def s_beg(c, f, lf, n):
    t_r = T.start("and begs him to return to the heavens.")
    cam(c, lf, n, (1.1, 1.1), y=(1130, 1130)); sky(c, "day"); sun(c, 800, 500, 100, f, True, 0.25)
    ground(c, GY, (170, 120, 70))
    draw_char(c, 360, GY, 1.4, "kunti", act(f, "plead", 1, expr="sad", mouth=talk(f, t_r, T.end("and begs him to return to the heavens."))))
    draw_char(c, 720, GY, 1.4, "surya", act(f, "bless", 2, hold="lamp", expr="smile"), flip=True)

def s_son(c, f, lf, n):
    cam(c, lf, n, (1.2, 1.2), y=(1120, 1120)); sky(c, "dawn"); sun(c, W / 2, 500, 120, f, True, 0.2)
    ground(c, GY, (170, 120, 70))
    draw_char(c, W / 2, GY, 1.5, "surya", act(f, "raise", 1, hold="lamp", expr="smile"))
    rays_burst(c, W / 2, 1100, f, 60, None, 16, (255, 230, 150, 50), 0.9, 0.5)

def s_infant(c, f, lf, n):
    t_h = T.start("whom she hides in a floating basket.")
    cam(c, lf, n, (1.1, 1.1), y=(1130, 1130)); sky(c, "day"); river(c, 1500, 120, f, 0.5); ground(c, GY, (170, 120, 70))
    draw_char(c, 400, GY, 1.4, "kunti", act(f, "cradle" if f >= t_h else "give", 1, hold="newborn" if f < t_h else None, expr="sad"))
    if f >= t_h:
        boat(c, 720, GY + 100, 0.9, f, 0.5); c.glow(720, GY + 50, 80, (255, 230, 150), 0.7, 1.0)
    else:
        c.glow(400, 1150, 70, (255, 230, 150), 0.7, 1.0)

def s_title(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.0), y=(1100, 1100)); sky(c, "dusk"); sun(c, W / 2, 820, 200, f, True, 0.2); stars(c, f, 40)
    ground(c, GY, (110, 60, 70))
    mandala(c, W / 2, 1180, 500, f, GOLD, 16, 0.9, 0.3)
    draw_char(c, W / 2, GY, 1.5, "kunti", act(f, "namaste", 1, expr="smile"))
    title(c, "KUNTI & SURYA", f, _starts[10], 520, 120, GOLD, hold=None)
    if f >= _starts[10] + 30: follow_button(c, W / 2, 1750, prog(f, _starts[10] + 30, T.total - 10))

FN = dict(hook=s_hook, gift=s_gift, doubt=s_doubt, chant=s_chant, split=s_split, surya=s_surya,
          terror=s_terror, beg=s_beg, son=s_son, infant=s_infant, title=s_title)

def render_frame(f):
    c = Canvas(); name, a, b = shot_at(f); lf = f - a; n = b - a
    FN[name](c, f, lf, n)
    c.vignette(0.38)
    if name in FLASH_SHOTS: c.flash(0.85 * max(0.0, 1 - lf / 6.0))
    sub(c, f)
    return c.finish()

# ---------------- sound ----------------
def _cues():
    C = [(0, "swell", 0.8), (T.start("Sage Durvasa gifts the young princess"), "chime", 0.7),
         (T.start("Doubt fills her youthful mind."), "heart", 0.7), (T.start("She stands alone by the river at dawn"), "bell", 0.8),
         (T.start("The sky suddenly splits open"), "whoosh", 0.9), (T.start("Surya steps forward from his golden chariot"), "dhol", 0.9),
         (T.start("Kunti freezes in absolute terror."), "thunk", 0.8), (T.start("She admits it was only a careless test"), "click", 0.7),
         (T.start("The solar god cannot leave without granting a son."), "riser", 0.8),
         (T.start("a radiant infant wearing natural golden armor"), "sparkle", 0.9),
         (T.start("Subscribe for a new story every day."), "chime", 1.0)]
    return sorted(C)
CUES = _cues()
MUSIC = dict(style="bells", sa=146.83)
