"""story.py - "Why Shurpanakha's nose was cut off" in folk2d."""
import math
from folk2d import *
from folk2d.timeline import Timeline

T = Timeline()
GY = 1560

SHOT_DEFS = [
    ("intro", "What drives a demoness"),
    ("forest", "In the deep forests of Dandaka"),
    ("transform", "She transforms into a breathtaking maiden"),
    ("reject", "Rama simply smiles"),
    ("pingpong", "Lakshmana laughs"),
    ("mockery", "The mockery cuts deeper"),
    ("lunge", "Enraged by the humiliation"),
    ("slash", "Lightning-fast, Lakshmana draws"),
    ("war", "This single drop of blood"),
]
_starts = [0] + [T.start(s) for _, s in SHOT_DEFS[1:]]
SHOTS = [(n, _starts[i], _starts[i + 1] if i + 1 < len(_starts) else T.total) for i, (n, _) in enumerate(SHOT_DEFS)]
FLASH_SHOTS = {"mockery", "slash", "war"}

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
    cam(c, lf, n, (1.0, 1.15), y=(1060, 1130)); sky(c, "storm"); stars(c, f, 40)
    hills(c, 1480, 110, (54, 44, 120), 3, 0.5); ground(c, GY, (70, 50, 80))
    draw_char(c, W / 2, GY, 1.5, "demon", act(f, "shout", 1, expr="stern", mouth=talk(f, T.start("What drives"), T.end("deadliest enemies?"))))
    title(c, "SHURPANAKHA", f, T.start("What drives"), 560, 130, (255, 110, 110))

def s_forest(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.1), x=(W / 2, 580)); sky(c, "day"); sun(c, 880, 500, 100, f, True, 0.25)
    hills(c, 1420, 120, (80, 160, 120), 5, 0.4); hut(c, 780, GY, 0.9, 0.8)
    for x in (-100, 200, 980): tree(c, x, GY, 1.2, 1.0)
    ground(c, GY, (150, 110, 80))
    draw_char(c, 320, GY, 1.4, "rama", act(f, "stand", 1, hold="bow", expr="smile"))
    draw_char(c, 540, GY, 1.3, "sita", act(f, "stand", 2, expr="smile"))
    t_spot = T.start("the giantess Shurpanakha")
    draw_char(c, 900, GY, 1.4, "demon", act(f, "walk", 3, expr="stern", mouth=talk(f, t_spot, T.end("exiled prince of Ayodhya."))), flip=True)
    title(c, "DANDAKA FOREST", f, T.start("In the deep forests"), 560, 110, GOLD)

def s_transform(c, f, lf, n):
    t_trans = T.start("She transforms")
    cam(c, lf, n, (1.1, 1.25), y=(1130, 1100)); sky(c, "dusk"); sun(c, W / 2, 700, 150, f, True, 0.2)
    hills(c, 1430, 120, (90, 50, 120), 4, 0.5); ground(c, GY, (130, 70, 70))
    draw_char(c, 320, GY, 1.4, "rama", act(f, "stand", 1, hold="bow", expr="smile"))
    if f < t_trans:
        draw_char(c, 760, GY, 1.4, "demon", act(f, "shout", 2, expr="stern"), flip=True)
    else:
        k = pop(f, t_trans, 12); c.glow(760, 1200, 200 * k, (255, 180, 150), 0.7, 1.0)
        draw_char(c, 760, GY, 1.4 * k, "woman", act(f, "stand", 3, expr="smile"), flip=True) if k > 0.05 else None
        sparks(c, 760, 1200, f, t_trans, 20, 5, (255, 230, 150), 200)
    title(c, "DISGUISE", f, t_trans, 560, 120, (255, 190, 210))

def s_reject(c, f, lf, n):
    t_point = T.start("gently pointing")
    cam(c, lf, n, (1.0, 1.1), x=(540, 600)); sky(c, "day"); sun(c, 200, 500, 100, f, True, 0.25)
    hills(c, 1420, 120, (80, 160, 120), 5, 0.4); ground(c, GY, (150, 110, 80))
    draw_char(c, 300, GY, 1.4, "rama", act(f, "point" if f >= t_point else "stand", 1, hold="bow", expr="smile", mouth=talk(f, T.start("Rama simply smiles"), T.end("his younger brother, Lakshmana."))))
    draw_char(c, 740, GY, 1.3, "woman", act(f, "plead", 2, expr="smile"), flip=True)
    if f >= t_point:
        k = pop(f, t_point, 10); draw_char(c, 920, GY, 1.3 * k, "lakshmana", act(f, "stand", 3, hold="bow", expr="neutral"), flip=True) if k > 0.05 else None

def s_pingpong(c, f, lf, n):
    t_back = T.start("sending her right back")
    cam(c, lf, n, (1.1, 1.0), x=(600, 400)); sky(c, "day"); ground(c, GY, (150, 110, 80))
    draw_char(c, 260, GY, 1.4, "rama", act(f, "stand", 1, hold="bow", expr="smile"))
    draw_char(c, 540, GY, 1.3, "woman", act(f, "walk" if f < t_back else "plead", 2, expr="shock" if f >= t_back else "smile"), flip=True)
    draw_char(c, 820, GY, 1.3, "lakshmana", act(f, "shout" if f < t_back else "point", 3, expr="smile", mouth=talk(f, T.start("Lakshmana laughs"), T.end("emotional ping-pong."))), flip=True)
    title(c, "REJECTED", f, T.start("In a cruel game"), 560, 110, (255, 170, 90))

def s_mockery(c, f, lf, n):
    cam(c, lf, n, (1.2, 1.3), y=(1100, 1080), kicks=[(0, 12)]); sky(c, "storm"); stars(c, f, 30, ymax=500)
    hills(c, 1430, 120, (60, 30, 60), 7, 0.45); ground(c, GY, (80, 40, 50))
    draw_char(c, 540, GY, 1.5, "woman", act(f, "cry", 1, expr="sad"))
    ring_wave(c, 540, 1150, f, 0, 500, (255, 120, 120))
    title(c, "HUMILIATION", f, 0, 520, 130, (255, 90, 90))

def s_lunge(c, f, lf, n):
    cam(c, lf, n, (1.1, 1.3), x=(W / 2, 600), kicks=[(0, 15)]); sky(c, "storm")
    hills(c, 1430, 120, (60, 30, 60), 7, 0.45); ground(c, GY, (80, 40, 50))
    draw_char(c, 300, GY, 1.3, "sita", act(f, "cradle", 1, expr="shock"))
    q = ease_in(prog(f, 0, n - 1))
    draw_char(c, lerp(850, 450, q), GY, 1.5, "demon", act(f, "strike", 2, hold="sword", expr="stern"), flip=True)
    title(c, "VENGEANCE", f, 0, 520, 120, (255, 110, 110))

def s_slash(c, f, lf, n):
    t_slash = T.start("and slashes off")
    cam(c, lf, n, (1.3, 1.4), x=(600, 540), kicks=[(t_slash - _starts[7], 18)]); sky(c, "fire")
    hills(c, 1430, 120, (60, 30, 60), 7, 0.45); ground(c, GY, (80, 40, 50))
    draw_char(c, 320, GY, 1.4, "lakshmana", act(f, "strike", 1, hold="sword", expr="stern"))
    draw_char(c, 760, GY, 1.5, "demon", act(f, "shout", 2, expr="shock"), flip=True)
    if f >= t_slash:
        sparks(c, 620, 1150, f, t_slash, 24, 8, (255, 100, 100), 280)
        ring_wave(c, 620, 1150, f, t_slash, 600, (255, 80, 80))
    title(c, "THE SLASH", f, _starts[7], 520, 140, (255, 60, 60))

def s_war(c, f, lf, n):
    t_war = T.start("a war that burns")
    cam(c, lf, n, (1.0, 1.2), y=(1100, 1070), kicks=[(t_war - _starts[8], 20)]); sky(c, "fire"); stars(c, f, 50, ymax=600)
    hills(c, 1430, 120, (60, 30, 60), 9, 0.45); ground(c, GY, (80, 40, 50))
    for x in (200, 540, 880): fire(c, x, GY, 1.0, f)
    draw_char(c, 300, GY, 1.4, "demon", act(f, "shout", 1, expr="stern"), flip=True)
    draw_char(c, 780, GY, 1.4, "ravana", act(f, "raise", 2, hold="sword", expr="stern"), flip=True)
    title(c, "WAR BEGINS", f, t_war, 520, 130, (255, 120, 80))

FN = dict(intro=s_intro, forest=s_forest, transform=s_transform, reject=s_reject, pingpong=s_pingpong,
          mockery=s_mockery, lunge=s_lunge, slash=s_slash, war=s_war)

def render_frame(f):
    c = Canvas(); name, a, b = shot_at(f); lf = f - a; n = b - a
    FN[name](c, f, lf, n)
    c.vignette(0.38)
    if name in FLASH_SHOTS: c.flash(0.85 * max(0.0, 1 - lf / 6.0))
    sub(c, f)
    return c.finish()

def _cues():
    C = [(0, "swell", 0.8), (T.start("In the deep forests of Dandaka"), "whoosh", 0.7),
         (T.start("She transforms into a breathtaking maiden"), "sparkle", 0.9),
         (T.start("Rama simply smiles"), "chime", 0.7), (T.start("Lakshmana laughs"), "pop", 0.7),
         (T.start("The mockery cuts deeper than any blade."), "heart", 0.9),
         (T.start("Enraged by the humiliation, Shurpanakha drops her disguise,"), "rumble", 0.9),
         (T.start("Lightning-fast, Lakshmana draws his sword"), "slice", 1.0),
         (T.start("and slashes off her nose and ears,"), "thunk", 1.0),
         (T.start("a war that burns down an entire empire."), "dhol", 1.0)]
    return sorted(C)
CUES = _cues()
MUSIC = dict(style="bells", sa=146.83)
