"""story.py - "Why Bheema Could Not Step Over Hanuman's Tail" in folk2d."""
import math
from folk2d import *
from folk2d.timeline import Timeline

T = Timeline()
GY = 1560

SHOT_DEFS = [
    ("intro", "What happens when"),
    ("exile", "During the Pandavas' exile"),
    ("jungle", "Bheema strides into"),
    ("path", "Blocking his narrow"),
    ("demand", "Bheema shouts arrogantly"),
    ("lift", "The monkey barely"),
    ("pull", "Bheema scoffs"),
    ("strain", "He uses both hands"),
    ("kneel", "Humiliated and sweating"),
    ("reveal", "The old monkey smiles"),
    ("title", "teaching the proud warrior"),
]

_starts = [0] + [T.start(s) for _, s in SHOT_DEFS[1:]]
SHOTS = [(n, _starts[i], _starts[i + 1] if i + 1 < len(_starts) else T.total) for i, (n, _) in enumerate(SHOT_DEFS)]
FLASH_SHOTS = {"jungle", "pull", "reveal"}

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

def s_intro(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.15), y=(1060, 1130))
    sky(c, "heaven"); stars(c, f, 60); moon(c, 220, 480, 80)
    mountain(c, 300, 1500, 900, 520, (54, 44, 120), True, 0.35); ground(c, GY, (90, 52, 80))
    draw_char(c, 540, GY, 1.5, "bhima", act(f, "stand", 1, hold="mace", expr="stern"))
    title(c, "BHEEMA & HANUMAN", f, _starts[0], 560, 100, GOLD, hold=50)

def s_exile(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.1), x=(W / 2, 600))
    sky(c, "day"); sun(c, 820, 560, 110, f, True, 0.25)
    hills(c, 1420, 120, (90, 140, 100), 5, 0.4); tree(c, 120, GY, 1.1, 0.9); ground(c, GY, (120, 160, 90))
    draw_char(c, 380, GY, 1.4, "bhima", act(f, "walk", 1, hold="mace", expr="neutral"))
    draw_char(c, 700, GY, 1.3, "draupadi", act(f, "stand", 2, expr="smile"), flip=True)
    title(c, "EXILE", f, T.start("During the Pandavas' exile"), 560, 120, GOLD, hold=40)

def s_jungle(c, f, lf, n):
    cam(c, lf, n, (1.1, 1.25), y=(1130, 1110))
    sky(c, "dusk"); sun(c, 540, 600, 140, f, True, 0.2)
    hills(c, 1400, 130, (60, 100, 70), 3, 0.45)
    for x in (100, 400, 800, 980): tree(c, x, GY, 1.3, 1.0, (40, 90, 60))
    ground(c, GY, (100, 130, 80))
    draw_char(c, 480 + lf * 0.8, GY, 1.4, "bhima", act(f, "walk", 1, hold="mace", expr="stern", mouth=talk(f, T.start("Bheema strides into"), T.end("in his divine wind-born strength."))))
    title(c, "PRIDE", f, T.start("his heart filled with unmatched pride"), 540, 110, (255, 180, 100), hold=40)

def s_path(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.05), x=(W / 2, 500))
    sky(c, "day"); hills(c, 1420, 110, (80, 130, 90), 4, 0.5); ground(c, GY, (110, 140, 90))
    tree(c, 800, GY, 1.2, 1.0)
    draw_animal(c, "monkey", 500, GY, 0.9, f)
    draw_char(c, 240, GY, 1.4, "bhima", act(f, "stand", 1, hold="mace", expr="stern"))
    c.line([(550, GY - 40), (950, GY - 20)], (200, 180, 120), 12, 1.0)

def s_demand(c, f, lf, n):
    cam(c, lf, n, (1.1, 1.15), x=(300, 300))
    sky(c, "day"); ground(c, GY, (110, 140, 90))
    draw_char(c, 300, GY, 1.4, "bhima", act(f, "shout", 1, hold="mace", expr="stern", mouth=talk(f, _starts[4], T.end("Move your tail out of my way, old beast!"))))
    draw_animal(c, "monkey", 750, GY, 0.9, f)
    title(c, "MOVE!", f, T.start("Bheema shouts arrogantly"), 520, 110, (255, 120, 80), hold=30)

def s_lift(c, f, lf, n):
    cam(c, lf, n, (1.05, 1.05), x=(700, 700))
    sky(c, "day"); ground(c, GY, (110, 140, 90))
    draw_char(c, 240, GY, 1.4, "bhima", act(f, "stand", 1, hold="mace", expr="shock"))
    draw_animal(c, "monkey", 700, GY, 0.9, f, flip=True)

def s_pull(c, f, lf, n):
    cam(c, lf, n, (1.1, 1.25), y=(1130, 1100), kicks=[(T.start("grabs the tail with one hand, and pulls.") - _starts[6], 10)])
    sky(c, "dusk"); ground(c, GY, (100, 130, 80))
    draw_char(c, 400, GY, 1.4, "bhima", act(f, "fight", 1, expr="stern", mouth=talk(f, _starts[6], T.end("It does not budge."))))
    draw_animal(c, "monkey", 750, GY, 0.9, f)
    c.line([(620, GY - 40), (750, GY - 40)], (200, 180, 120), 12, 1.0)
    title(c, "UNMOVING", f, T.start("It does not budge."), 520, 110, (255, 180, 100), hold=35)

def s_strain(c, f, lf, n):
    cam(c, lf, n, (1.2, 1.35), y=(1100, 1080), kicks=[(T.start("straining every muscle in his colossal frame.") - _starts[7], 15)])
    sky(c, "storm"); ground(c, GY, (80, 110, 70))
    draw_char(c, 400, GY, 1.5, "bhima", act(f, "strike", 1, expr="stern"))
    draw_animal(c, "monkey", 780, GY, 0.9, f)
    ring_wave(c, 590, GY - 50, f, T.start("straining every muscle in his colossal frame."), 300, (255, 200, 120))
    title(c, "STRENGTH", f, T.start("straining every muscle in his colossal frame."), 520, 120, GOLD, hold=40)

def s_kneel(c, f, lf, n):
    cam(c, lf, n, (1.1, 1.0), y=(1130, 1130))
    sky(c, "dusk"); ground(c, GY, (100, 130, 80))
    draw_char(c, 400, GY, 1.3, "bhima", act(f, "kneel", 1, expr="sad", mouth=talk(f, T.start("Humiliated and sweating, Bheema drops to his knees."), T.end("He begs to know his true identity."))))
    draw_animal(c, "monkey", 750, GY, 0.9, f)
    title(c, "HUMBLED", f, T.start("Humiliated and sweating, Bheema drops to his knees."), 520, 110, (220, 180, 220), hold=45)

def s_reveal(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.2), y=(1130, 1050), kicks=[(T.start("blazing celestial form, and reveals himself as Hanuman...") - _starts[9], 20)])
    sky(c, "heaven"); stars(c, f, 80)
    rays_burst(c, 600, 1100, f, 120, None, 20, (255, 220, 120, 60), 0.9, 0.5)
    ground(c, GY, (110, 80, 60))
    draw_char(c, 300, GY, 1.3, "bhima", act(f, "namaste", 1, expr="shock"))
    draw_char(c, 680, GY, 1.8, "hanuman", act(f, "bless", 2, hold="mace", expr="smile", mouth=talk(f, T.start("The old monkey smiles, transforms into his towering,"), T.end("teaching the proud warrior that strength has no limits."))))
    title(c, "HANUMAN", f, T.start("blazing celestial form, and reveals himself as Hanuman..."), 520, 150, GOLD, hold=70)

def s_title(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.05), y=(1100, 1130))
    sky(c, "heaven"); sun(c, W / 2, 820, 200, f, True, 0.2); stars(c, f, 40)
    ground(c, GY, (110, 80, 60))
    draw_char(c, W / 2, GY, 1.6, "hanuman", act(f, "bless", 1, hold="mace", expr="smile"))
    c.text("STRENGTH HAS NO LIMITS", W / 2, 540, 110, GOLD, INK, 10, scale=max(0.01, pop(f, _starts[10])))
    if f >= T.end("teaching the proud warrior that strength has no limits.") + 10:
        follow_button(c, W / 2, 1750, prog(f, T.end("teaching the proud warrior that strength has no limits.") + 10, T.total - 10))

FN = dict(intro=s_intro, exile=s_exile, jungle=s_jungle, path=s_path, demand=s_demand, lift=s_lift, pull=s_pull, strain=s_strain, kneel=s_kneel, reveal=s_reveal, title=s_title)

def render_frame(f):
    c = Canvas(); name, a, b = shot_at(f); lf = f - a; n = b - a
    FN[name](c, f, lf, n)
    c.vignette(0.38)
    if name in FLASH_SHOTS: c.flash(0.85 * max(0.0, 1 - lf / 6.0))
    sub(c, f)
    return c.finish()

def _cues():
    C = [(0, "swell", 0.8), (T.start("During the Pandavas' exile"), "chime", 0.7),
         (T.start("Bheema strides into"), "whoosh", 0.7), (T.start("Blocking his narrow"), "bell", 0.7),
         (T.start("Bheema shouts arrogantly"), "dhol", 0.8), (T.start("grabs the tail with one hand, and pulls."), "thunk", 0.9),
         (T.start("straining every muscle in his colossal frame."), "riser", 0.9), (T.start("Humiliated and sweating, Bheema drops to his knees."), "heart", 0.8),
         (T.start("The old monkey smiles, transforms into his towering,"), "sparkle", 1.0), (T.start("teaching the proud warrior that strength has no limits."), "chime", 0.9)]
    return sorted(C)
CUES = _cues()
MUSIC = dict(style="bells", sa=146.83)
