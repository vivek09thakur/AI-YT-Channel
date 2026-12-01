"""story.py - "Why Krishna Lifted Govardhan Hill" in folk2d."""
import math
from folk2d import *
from folk2d.timeline import Timeline

T = Timeline()
GY = 1560

SHOT_DEFS = [
    ("intro", "Imagine holding an entire mountain on"),
    ("feast", "The villagers of Brindavan prepare"),
    ("challenge", "But young Krishna challenges them."),
    ("indra_fury", "Infuriated by the insult,"),
    ("storm", "Torrential rain, violent lightning,"),
    ("lift", "With a calm smile, Krishna steps forward."),
    ("shelter", "Beneath the rocky canopy,"),
    ("seven_days", "For seven days and nights, Krishna stands unwavering,"),
    ("revelation", "Indra's pride is finally shattered as he realizes"),
    ("title", "Even the strongest gods must bow before true devotion."),
]
_starts = [0] + [T.start(s) for _, s in SHOT_DEFS[1:]]
SHOTS = [(n, _starts[i], _starts[i + 1] if i + 1 < len(_starts) else T.total) for i, (n, _) in enumerate(SHOT_DEFS)]
FLASH_SHOTS = {"storm", "lift", "revelation"}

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
    cam(c, lf, n, (1.0, 1.15), y=(1060, 1130)); sky(c, "night"); stars(c, f, 80); moon(c, 220, 480, 80)
    mountain(c, 300, 1500, 900, 520, (54, 44, 120), True, 0.35); ground(c, GY, (90, 52, 80))
    draw_char(c, W / 2, GY, 1.5, "krishna", act(f, "stand", 1, hold="flute", expr="smile"))
    title(c, "GOVARDHAN", f, T.start("Imagine holding an entire mountain on"), 560, 120, GOLD, hold=30)

def s_feast(c, f, lf, n):
    cam(c, lf, n, (1.05, 1.15), x=(W / 2, 600)); sky(c, "day"); sun(c, 820, 560, 110, f, True, 0.25)
    hills(c, 1420, 120, (120, 160, 120), 5, 0.4); tree(c, 120, GY, 1.1, 0.9); ground(c, GY, (150, 110, 70))
    draw_char(c, 330, GY, 1.3, "king", act(f, "give", 1, expr="smile"))
    draw_char(c, 760, GY, 1.3, "villager", act(f, "give", 2, expr="smile"), flip=True)
    draw_animal(c, "cow", 540, GY, 0.8, f)
    title(c, "FEAST FOR INDRA", f, T.start("The villagers of Brindavan prepare"), 560, 100, GOLD, hold=40)

def s_challenge(c, f, lf, n):
    cam(c, lf, n, (1.1, 1.2), y=(1130, 1110)); sky(c, "day"); sun(c, 200, 420, 100, f, True, 0.25)
    hills(c, 1440, 100, (120, 160, 120), 6, 0.5); ground(c, GY, (150, 110, 70))
    draw_char(c, 330, GY, 1.4, "krishna", act(f, "point", 1, hold="flute", expr="smile"))
    draw_char(c, 740, GY, 1.3, "villager", act(f, "namaste", 2, expr="neutral"), flip=True)
    mountain(c, 850, 1450, 500, 320, (60, 120, 70), True, 0.7)
    title(c, "WORSHIP NATURE", f, T.start("He tells them to worship nature"), 560, 110, GOLD, hold=40)

def s_indra_fury(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.2), kicks=[(0, 12)]); sky(c, "storm")
    hills(c, 1400, 120, (40, 34, 70), 8, 0.45); ground(c, GY, (60, 44, 60))
    draw_char(c, 540, GY, 1.5, "indra", act(f, "shout", 1, hold="spear", expr="stern"))
    title(c, "INDRA'S WRATH", f, T.start("Infuriated by the insult,"), 560, 120, (255, 110, 110), hold=40)

def s_storm(c, f, lf, n):
    cam(c, lf, n, (1.1, 1.3), y=(1100, 1080), kicks=[(0, 14)]); sky(c, "storm"); rain(c, f, 90)
    hills(c, 1430, 130, (40, 30, 60), 9, 0.45); ground(c, GY, (60, 44, 60))
    lightning(c, 540, 60, 980, f, 0, 4); lightning(c, 820, 80, 900, f, 20, 5)
    draw_char(c, 330, GY, 1.3, "villager", act(f, "cry", 1, expr="shock"))
    draw_char(c, 760, GY, 1.3, "woman", act(f, "cry", 2, expr="shock"), flip=True)
    title(c, "TORRENTIAL RAIN", f, T.start("Torrential rain, violent lightning,"), 560, 110, (255, 120, 80), hold=40)

def s_lift(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.2), y=(1130, 1080)); sky(c, "storm"); rain(c, f, 50)
    hills(c, 1430, 120, (60, 30, 60), 9, 0.45); ground(c, GY, (80, 40, 50))
    draw_char(c, 540, GY, 1.5, "krishna", act(f, "raise", 1, hold="flute", expr="smile"))
    mountain(c, 540, 950, 700, 450, (60, 140, 70), True, 1.0)
    title(c, "GOVARDHAN HILL", f, T.start("Effortlessly, he scoops up the massive Govardhan Hill"), 560, 110, GOLD, hold=50)

def s_shelter(c, f, lf, n):
    cam(c, lf, n, (1.1, 1.0)); sky(c, "storm"); rain(c, f, 20)
    mountain(c, 540, 920, 800, 480, (60, 140, 70), True, 1.0); ground(c, GY, (80, 40, 50))
    draw_char(c, 540, GY, 1.4, "krishna", act(f, "stand", 1, hold="flute", expr="smile"))
    draw_char(c, 300, GY, 1.2, "villager", act(f, "sit", 2, expr="smile"))
    draw_char(c, 780, GY, 1.2, "woman", act(f, "sit", 3, expr="smile"), flip=True)
    draw_animal(c, "cow", 420, GY, 0.7, f); draw_animal(c, "cow", 660, GY, 0.7, f, True)
    title(c, "SAFE UNDERNEATH", f, T.start("Beneath the rocky canopy,"), 560, 110, GOLD, hold=40)

def s_seven_days(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.15), y=(1130, 1110)); sky(c, "storm")
    mountain(c, 540, 920, 800, 480, (60, 140, 70), True, 1.0); ground(c, GY, (80, 40, 50))
    draw_char(c, 540, GY, 1.4, "krishna", act(f, "stand", 1, hold="flute", expr="smile"))
    draw_char(c, 350, GY, 1.2, "child", act(f, "sit", 2, expr="smile"))
    draw_animal(c, "cow", 680, GY, 0.7, f, True)
    title(c, "SEVEN DAYS", f, T.start("For seven days and nights, Krishna stands unwavering,"), 560, 120, GOLD, hold=50)

def s_relev(c, f, lf, n):
    cam(c, lf, n, (1.1, 1.25), y=(1130, 1090)); sky(c, "dawn"); sun(c, 540, 560, 160, f, True, 0.3)
    hills(c, 1440, 120, (190, 120, 110), 7, 0.5); ground(c, GY, (150, 110, 80))
    draw_char(c, 360, GY, 1.4, "indra", act(f, "bow", 1, expr="shock"), flip=True)
    draw_char(c, 720, GY, 1.5, "krishna", act(f, "bless", 2, hold="flute", expr="smile"))
    title(c, "VISHNU INCARNATE", f, T.start("the cowherd boy is none other than Vishnu incarnate."), 560, 110, GOLD, hold=50)

def s_title(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.08), y=(1100, 1130)); sky(c, "dawn"); sun(c, W / 2, 820, 240, f, True, 0.2); stars(c, f, 30, ymax=600)
    hills(c, 1450, 130, (190, 120, 110), 7, 0.5); ground(c, GY, (150, 110, 80))
    draw_char(c, W / 2, GY, 1.6, "krishna", act(f, "bless", 1, hold="flute", expr="smile"))
    title(c, "DEVOTION", f, T.start("Even the strongest gods must bow before true devotion."), 700, 150, GOLD, hold=None)

FN = dict(intro=s_intro, feast=s_feast, challenge=s_challenge, indra_fury=s_indra_fury, storm=s_storm, lift=s_lift, shelter=s_shelter, seven_days=s_seven_days, revelation=s_relev, title=s_title)

def render_frame(f):
    c = Canvas(); name, a, b = shot_at(f); lf = f - a; n = b - a
    FN[name](c, f, lf, n)
    c.vignette(0.38)
    if name in FLASH_SHOTS: c.flash(0.85 * max(0.0, 1 - lf / 6.0))
    sub(c, f)
    return c.finish()

CUES = [(0, "swell", 0.8), (T.start("The villagers of Brindavan prepare"), "dhol", 0.9), (T.start("Infuriated by the insult,"), "rumble", 0.9), (T.start("Torrential rain, violent lightning,"), "thunk", 0.9), (T.start("With a calm smile, Krishna steps forward."), "chime", 1.0), (T.start("For seven days and nights, Krishna stands unwavering,"), "swell", 0.9), (T.start("Indra's pride is finally shattered as he realizes"), "bell", 0.9)]
MUSIC = dict(style="bells", sa=146.83)
