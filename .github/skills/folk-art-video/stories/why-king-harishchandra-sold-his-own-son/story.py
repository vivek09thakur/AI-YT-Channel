"""story.py - "Why King Harishchandra Sold His Own Son" in folk2d."""
import math
from folk2d import *
from folk2d.timeline import Timeline

T = Timeline()
GY = 1560

SHOT_DEFS = [
    ("truth", "What is the price"),
    ("king", "King Harishchandra was"),
    ("test", "but the sage Vishwamitra"),
    ("demands", "The sage demanded"),
    ("poverty", "Reduced to poverty"),
    ("varanasi", "He took his queen"),
    ("sold", "There, he sold"),
    ("tragedy", "Years later, tragedy struck"),
    ("ghat", "The queen brought the boy's body"),
    ("duty", "Harishchandra recognized his family"),
    ("cost", "Truth is not"),
]
_starts = [0] + [T.start(s) for _, s in SHOT_DEFS[1:]]
SHOTS = [(n, _starts[i], _starts[i + 1] if i + 1 < len(_starts) else T.total) for i, (n, _) in enumerate(SHOT_DEFS)]
FLASH_SHOTS = {"test", "demands", "varanasi", "ghat", "duty"}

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

def s_truth(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.15), y=(1060, 1130)); sky(c, "night"); stars(c, f, 80); moon(c, 220, 480, 80)
    hills(c, 1480, 110, (74, 44, 130), 3, 0.5); ground(c, GY, (90, 52, 80))
    mandala(c, W / 2, 1150, 380, f, GOLD, 16, 0.9, 0.3)
    draw_char(c, W / 2, GY, 1.2, "king", act(f, "meditate", 1, expr="neutral"))
    title(c, "ABSOLUTE TRUTH", f, 30, 560, 110, GOLD, hold=40)

def s_king(c, f, lf, n):
    cam(c, lf, n, (1.05, 1.15), x=(W / 2, 600)); sky(c, "day"); sun(c, 820, 560, 110, f, True, 0.25)
    palace(c, 540, 1340, 0.9, 0.6); ground(c, GY, (170, 120, 70))
    draw_char(c, 540, GY, 1.4, "king", act(f, "stand", 1, expr="smile", hold="sword"))
    title(c, "HARISHCHANDRA", f, T.start("King Harishchandra was"), 560, 120, GOLD, hold=50)

def s_test(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.2), y=(1130, 1100)); sky(c, "dusk"); stars(c, f, 40)
    hills(c, 1440, 120, (96, 50, 120), 4, 0.5); ground(c, GY, (130, 70, 70))
    draw_char(c, 340, GY, 1.4, "king", act(f, "stand", 1, expr="neutral"))
    draw_char(c, 740, GY, 1.4, "sage", act(f, "point", 2, expr="stern", hold="staff"), flip=True)
    title(c, "THE VOW", f, T.start("to its limit"), 560, 120, (255, 180, 120), hold=40)

def s_demands(c, f, lf, n):
    cam(c, lf, n, (1.1, 1.3), y=(1100, 1080)); sky(c, "storm"); stars(c, f, 30)
    hills(c, 1430, 130, (60, 30, 60), 9, 0.45); ground(c, GY, (80, 40, 50))
    draw_char(c, 360, GY, 1.4, "king", act(f, "bow", 1, expr="sad"))
    draw_char(c, 720, GY, 1.4, "sage", act(f, "raise", 2, expr="stern", hold="staff"), flip=True)
    title(c, "SACRIFICE", f, T.start("the King's entire kingdom"), 560, 130, (255, 120, 80), hold=40)

def s_poverty(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.1), y=(1130, 1130)); sky(c, "night"); stars(c, f, 50)
    hills(c, 1430, 120, (60, 50, 90), 7, 0.45); ground(c, GY, (100, 70, 70))
    draw_char(c, 540, GY, 1.4, "king", act(f, "stand", 1, expr="sad"))
    title(c, "DESTITUTE", f, T.start("Reduced to poverty"), 560, 120, (220, 200, 220), hold=40)

def s_varanasi(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.15), x=(500, 600)); sky(c, "dusk"); river(c, 1450, 200, f, 0.5)
    hills(c, 1420, 110, (80, 120, 120), 6, 0.5); ground(c, GY, (150, 110, 70))
    draw_char(c, 300, GY, 1.3, "king", act(f, "walk", 1, expr="sad"))
    draw_char(c, 540, GY, 1.2, "queen", act(f, "walk", 2, expr="sad"))
    draw_char(c, 740, GY, 0.9, "child", act(f, "walk", 3, expr="sad"))
    title(c, "VARANASI", f, T.start("their young son to Varanasi"), 560, 120, GOLD, hold=50)

def s_sold(c, f, lf, n):
    cam(c, lf, n, (1.1, 1.2), y=(1130, 1110)); sky(c, "night"); stars(c, f, 60)
    hills(c, 1440, 120, (54, 44, 120), 3, 0.5); ground(c, GY, (90, 60, 80))
    draw_char(c, 400, GY, 1.3, "queen", act(f, "sad", 1, expr="sad"))
    draw_char(c, 680, GY, 1.4, "king", act(f, "weep", 2, expr="sad"))
    title(c, "SOLD", f, T.start("his queen into slavery"), 560, 140, (255, 110, 110), hold=40)

def s_tragedy(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.2), y=(1130, 1100)); sky(c, "storm"); rain(c, f, 60)
    hills(c, 1400, 120, (40, 34, 70), 8, 0.45); ground(c, GY, (60, 44, 60))
    draw_char(c, 540, GY, 1.4, "child", act(f, "kneel", 1, expr="shock"))
    title(c, "TRAGEDY", f, T.start("A snake bite"), 560, 130, (255, 90, 90), hold=40)

def s_ghat(c, f, lf, n):
    cam(c, lf, n, (1.05, 1.15), y=(1130, 1110)); sky(c, "night"); stars(c, f, 30)
    fire(c, 780, GY, 0.8, f); ground(c, GY, (50, 40, 50))
    draw_char(c, 340, GY, 1.3, "queen", act(f, "cradle", 1, expr="sad", hold="newborn"))
    draw_char(c, 780, GY, 1.4, "king", act(f, "stand", 2, expr="stern", hold="staff"))
    title(c, "THE CREMATORIUM", f, T.start("to the ghat where her husband"), 560, 110, (255, 180, 120), hold=40)

def s_duty(c, f, lf, n):
    cam(c, lf, n, (1.1, 1.25), y=(1120, 1080)); sky(c, "night"); fire(c, 780, GY, 0.9, f)
    ground(c, GY, (50, 40, 50))
    draw_char(c, 340, GY, 1.3, "queen", act(f, "plead", 1, expr="sad"))
    draw_char(c, 780, GY, 1.4, "king", act(f, "raise", 2, expr="stern", hold="staff"))
    title(c, "DUTY OVER HEART", f, T.start("Harishchandra recognized"), 560, 110, GOLD, hold=50)

def s_cost(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.15), y=(1100, 1130)); sky(c, "dusk"); sun(c, W / 2, 820, 200, f, True, 0.2)
    hills(c, 1450, 130, (90, 40, 110), 7, 0.5); ground(c, GY, (110, 60, 70))
    draw_char(c, W / 2, GY, 1.6, "king", act(f, "bless", 1, expr="smile"))
    rays_burst(c, W / 2, 1150, f, 80, None, 18, (255, 240, 170, 60), 0.9, 0.6)
    title(c, "ABSOLUTE TRUTH", f, T.start("Truth is not"), 560, 110, GOLD, hold=None)

FN = dict(truth=s_truth, king=s_king, test=s_test, demands=s_demands, poverty=s_poverty, varanasi=s_varanasi, sold=s_sold, tragedy=s_tragedy, ghat=s_ghat, duty=s_duty, cost=s_cost)

def render_frame(f):
    c = Canvas(); name, a, b = shot_at(f); lf = f - a; n = b - a
    FN[name](c, f, lf, n)
    c.vignette(0.38)
    if name in FLASH_SHOTS: c.flash(0.85 * max(0.0, 1 - lf / 6.0))
    sub(c, f)
    return c.finish()

def _cues():
    C = [(0, "swell", 0.8), (T.start("King Harishchandra was"), "bell", 0.8), (T.start("but the sage Vishwamitra"), "whoosh", 0.7),
         (T.start("The sage demanded"), "thunk", 0.9), (T.start("Reduced to poverty"), "heart", 0.8), (T.start("He took his queen"), "chime", 0.7),
         (T.start("There, he sold"), "slice", 0.8), (T.start("Years later, tragedy struck"), "rumble", 0.9), (T.start("The queen brought the boy's body"), "heart", 0.9),
         (T.start("Harishchandra recognized his family"), "dhol", 0.9), (T.start("Truth is not"), "swell", 1.0)]
    return sorted(C)
CUES = _cues()
MUSIC = dict(style="bells", sa=146.83)
