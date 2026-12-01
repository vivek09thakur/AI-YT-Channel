"""story.py - "Why Shiva Drank Poison to Save the Cosmos" in folk2d."""
import math
from folk2d import *
from folk2d.timeline import Timeline

T = Timeline()
GY = 1560

SHOT_DEFS = [
    ("churn", "The gods and demons churn"),
    ("venom", "A black venom called Halahala"),
    ("crisis", "Demons drop their ropes"),
    ("kailash", "They turn to Mahadeva"),
    ("drink", "Shiva opens his eyes"),
    ("save", "Parvati rushes forward"),
    ("neelkanth", "The poison turns his neck sapphire blue"),
]

_starts = [0] + [T.start(s) for _, s in SHOT_DEFS[1:]]
SHOTS = [(n, _starts[i], _starts[i + 1] if i + 1 < len(_starts) else T.total) for i, (n, _) in enumerate(SHOT_DEFS)]
FLASH_SHOTS = {"venom", "drink", "save", "neelkanth"}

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

def s_churn(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.1), y=(1130, 1100)); sky(c, "night"); ocean(c, 1500, f); ground(c, GY, (60, 40, 70))
    mountain(c, 540, 1520, 600, 400, (80, 70, 100), True, 0.4)
    draw_char(c, 240, GY, 1.3, "devotee", act(f, "fight", 1, expr="stern"))
    draw_char(c, 840, GY, 1.3, "demon", act(f, "fight", 2, expr="stern"), flip=True)
    title(c, "SAMUDRA MANTHAN", f, _starts[0], 560, 100, GOLD, hold=50)

def s_venom(c, f, lf, n):
    cam(c, lf, n, (1.1, 1.25), y=(1100, 1050), kicks=[(0, 12)]); sky(c, "storm"); ocean(c, 1500, f); ground(c, GY, (40, 30, 40))
    c.glow(540, 1400, 350, (30, 20, 30), 0.8, 1.0)
    fire(c, 540, 1420, 1.2, f, 1.0)
    draw_char(c, 540, GY, 1.0, "villager", act(f, "shout", 1, expr="shock"))
    title(c, "HALAHALA", f, T.start("A black venom called Halahala"), 560, 130, (140, 90, 200), hold=60)

def s_crisis(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.15), y=(1130, 1100)); sky(c, "storm"); ocean(c, 1500, f); ground(c, GY, (50, 35, 50))
    draw_char(c, 300, GY, 1.2, "demon", act(f, "kneel", 1, expr="shock"), flip=True)
    draw_char(c, 540, GY, 1.2, "villager", act(f, "kneel", 2, expr="shock"))
    draw_char(c, 780, GY, 1.2, "vishnu", act(f, "stand", 3, expr="stern", hold="chakra"))
    title(c, "FEAR", f, T.start("Demons drop their ropes"), 560, 120, CRIMSON, hold=40)

def s_kailash(c, f, lf, n):
    cam(c, lf, n, (1.05, 1.15), y=(1130, 1100)); sky(c, "heaven"); sun(c, 850, 450, 90, f, True, 0.25)
    mountain(c, 540, 1550, 900, 600, (200, 210, 230), True, 0.3)
    ground(c, GY, (180, 190, 210))
    draw_char(c, 540, GY, 1.5, "shiva", act(f, "meditate", 1, expr="closed", hold="trident"))
    title(c, "KAILASH", f, T.start("They turn to Mahadeva"), 560, 120, GOLD, hold=50)

def s_drink(c, f, lf, n):
    cam(c, lf, n, (1.2, 1.4), y=(1100, 1050), kicks=[(T.start("and swallows it whole."), 15)])
    sky(c, "night"); mountain(c, 540, 1550, 900, 600, (80, 90, 110), True, 0.3); ground(c, GY, (60, 70, 90))
    t_scoop = T.start("He simply scoops")
    draw_char(c, 540, GY, 1.6, "shiva", act(f, "give" if f >= t_scoop else "stand", 1, expr="stern", hold="bowl"))
    if f >= t_scoop:
        c.glow(540, 1250, 180, (90, 50, 180), 0.7, 1.0)
        fire(c, 540, 1280, 0.7, f, 1.0)
    title(c, "THE VENOM", f, T.start("Shiva opens his eyes"), 560, 120, (140, 90, 200), hold=40)

def s_save(c, f, lf, n):
    cam(c, lf, n, (1.1, 1.2), y=(1100, 1080)); sky(c, "night"); mountain(c, 540, 1550, 900, 600, (80, 90, 110), True, 0.3); ground(c, GY, (60, 70, 90))
    draw_char(c, 440, GY, 1.5, "shiva", act(f, "stand", 1, expr="stern"))
    draw_char(c, 660, GY, 1.4, "parvati", act(f, "cradle", 2, expr="shock"), flip=True)
    c.glow(540, 1180, 150, (70, 40, 160), 0.8, 1.0)
    title(c, "PARVATI", f, T.start("Parvati rushes forward"), 560, 120, CRIMSON, hold=50)

def s_neelkanth(c, f, lf, n):
    cam(c, lf, n, (1.15, 1.3), y=(1080, 1050), kicks=[(T.start("The poison turns his neck sapphire blue"), 10)])
    sky(c, "heaven"); sun(c, 200, 400, 100, f, True, 0.2); ground(c, GY, (70, 80, 100))
    draw_char(c, 540, GY, 1.7, "shiva", act(f, "bless", 1, expr="smile", hold="trident"))
    c.glow(540, 1160, 120, (30, 140, 255), 0.9, 1.0)
    ring_wave(c, 540, 1160, f, T.start("The poison turns his neck sapphire blue"), 400, (50, 160, 255))
    title(c, "NEELKANTH", f, T.start("The poison turns his neck sapphire blue"), 560, 140, GOLD, hold=None)
    if f >= T.start("forever branding the destroyer as the world's only protector.") + 30:
        follow_button(c, W / 2, 1750, prog(f, T.start("forever branding the destroyer as the world's only protector.") + 30, T.total - 10))

FN = dict(churn=s_churn, venom=s_venom, crisis=s_crisis, kailash=s_kailash, drink=s_drink, save=s_save, neelkanth=s_neelkanth)

def render_frame(f):
    c = Canvas(); name, a, b = shot_at(f); lf = f - a; n = b - a
    FN[name](c, f, lf, n)
    c.vignette(0.38)
    if name in FLASH_SHOTS: c.flash(0.7 * max(0.0, 1 - lf / 8.0))
    sub(c, f)
    return c.finish()

def _cues():
    C = [(0, "swell", 0.8), (T.start("The gods and demons churn"), "dhol", 0.9), (T.start("A black venom called Halahala"), "rumble", 1.0),
         (T.start("Its fumes blind the sun"), "whoosh", 0.7), (T.start("Demons drop their ropes"), "thunk", 0.8),
         (T.start("They turn to Mahadeva"), "bell", 0.8), (T.start("Shiva opens his eyes"), "chime", 0.9),
         (T.start("and swallows it whole."), "riser", 0.8), (T.start("Parvati rushes forward"), "whoosh", 0.8),
         (T.start("She grips his throat with both hands,"), "heart", 0.9), (T.start("The poison turns his neck sapphire blue"), "sparkle", 1.0),
         (T.start("forever branding the destroyer as the world's only protector."), "swell", 0.9)]
    return sorted(C)
CUES = _cues()
MUSIC = dict(style="bells", sa=146.83)
