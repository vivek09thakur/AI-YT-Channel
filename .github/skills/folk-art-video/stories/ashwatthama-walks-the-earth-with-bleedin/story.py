import math
from folk2d import *
from folk2d.timeline import Timeline

T = Timeline()
GY = 1560

SHOT_DEFS = [
    ("curse", "Ashwatthama is cursed to walk"),
    ("sores", "with bleeding sores for three thousand years."),
    ("immortal", "He carries no weapon"),
    ("born", "He is born with"),
    ("gem", "a radiant jewel fixed firmly"),
    ("drona", "He is the fierce son"),
    ("war", "The great war at Kurukshetra"),
    ("camp", "he sneaks into the enemy"),
    ("chase", "Krishna and Arjuna track"),
    ("weapon", "a scorching weapon"),
    ("price", "Krishna stops the fiery missile"),
    ("strip", "to rip the gem from his head"),
    ("wander", "He is cast out to suffer"),
    ("title", "Subscribe for a new story")
]
_starts = [0] + [T.start(s) for _, s in SHOT_DEFS[1:]]
SHOTS = [(n, _starts[i], _starts[i + 1] if i + 1 < len(_starts) else T.total) for i, (n, _) in enumerate(SHOT_DEFS)]
FLASH_SHOTS = {"curse", "war", "weapon", "strip"}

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

def s_curse(c, f, lf, n):
    t_w = T.start(0)
    cam(c, lf, n, (1.6, 1.6), y=(1100, 1100))
    sky(c, "night"); stars(c, f, 60); moon(c, 800, 400, 70)
    hills(c, 1440, 120, (50, 30, 60), 4, 0.5); ground(c, GY, (70, 40, 50))
    draw_char(c, W / 2, GY, 1.7, "ashwatthama", act(f, "cry", 1, expr="sad", hold="staff"))
    c.glow(W / 2, 950, 60, (255, 100, 100), 0.7, 1.0)
    sparks(c, W / 2, 980, f, t_w, 15, 2, (255, 150, 150), 120)

def s_sores(c, f, lf, n):
    cam(c, lf, n, (1.2, 1.3), y=(1130, 1100))
    sky(c, "dusk"); hills(c, 1420, 110, (80, 50, 70), 5, 0.5); ground(c, GY, (90, 50, 60))
    draw_char(c, W / 2, GY, 1.5, "ashwatthama", act(f, "walk", 2, expr="stern"))

def s_immortal(c, f, lf, n):
    cam(c, lf, n, (1.3, 1.4), y=(1130, 1100)); sky(c, "night"); stars(c, f, 50)
    hills(c, 1440, 120, (50, 30, 60), 4, 0.5); ground(c, GY, (70, 40, 50))
    draw_char(c, W / 2, GY, 1.6, "ashwatthama", act(f, "raise", 1, expr="smile", hold="staff"))

def s_born(c, f, lf, n):
    cam(c, lf, n, (1.2, 1.3), y=(1130, 1100))
    sky(c, "dusk"); hills(c, 1420, 110, (80, 50, 70), 5, 0.5); ground(c, GY, (90, 50, 60))
    draw_char(c, W / 2, GY, 1.5, "ashwatthama", act(f, "walk", 2, expr="stern"))

def s_gem(c, f, lf, n):
    cam(c, lf, n, (1.6, 1.7), y=(1050, 1050))
    sky(c, "night"); stars(c, f, 40); ground(c, GY, (60, 40, 50))
    draw_char(c, W / 2, GY, 1.7, "ashwatthama", act(f, "stand", 3, expr="neutral"))
    c.glow(W / 2, 850, 100, (255, 255, 200), 0.9, 1.0)
    rays_burst(c, W / 2, 850, f, 40, None, 12, (255, 255, 150, 80), 1.0, 0.5)

def s_drona(c, f, lf, n):
    cam(c, lf, n, (1.2, 1.2), x=(540, 540)); sky(c, "day")
    hills(c, 1420, 100, (100, 120, 80), 6, 0.5); ground(c, GY, (140, 100, 60))
    draw_char(c, 380, GY, 1.3, "drona", act(f, "bless", 1, expr="smile", hold="staff"))
    draw_char(c, 700, GY, 1.3, "ashwatthama", act(f, "namaste", 2, expr="smile", hold="bow"))

def s_war(c, f, lf, n):
    cam(c, lf, n, (1.1, 1.2), kicks=[(0, 12)]); sky(c, "fire")
    ground(c, GY, (80, 40, 40)); fire(c, 300, GY, 0.8, f); fire(c, 780, GY, 0.8, f)
    draw_char(c, 340, GY, 1.3, "ashwatthama", act(f, "fight", 1, expr="stern", hold="sword"))
    draw_char(c, 740, GY, 1.3, "duryodhana", act(f, "strike", 2, expr="stern", hold="mace"), flip=True)

def s_camp(c, f, lf, n):
    cam(c, lf, n, (1.3, 1.4), y=(1130, 1100)); sky(c, "night"); stars(c, f, 20)
    ground(c, GY, (40, 30, 40))
    draw_char(c, W / 2, GY, 1.5, "ashwatthama", act(f, "walk", 1, expr="stern", hold="sword"))

def s_chase(c, f, lf, n):
    cam(c, lf, n, (1.2, 1.3)); sky(c, "dusk"); ground(c, GY, (70, 50, 50))
    draw_char(c, 300, GY, 1.3, "krishna", act(f, "point", 1, expr="stern", hold="chakra"))
    draw_char(c, 760, GY, 1.3, "arjuna", act(f, "aim", 2, expr="stern", hold="bow"), flip=True)

def s_weapon(c, f, lf, n):
    t_w = T.start("a scorching weapon")
    cam(c, lf, n, (1.3, 1.5), kicks=[(t_w, 15)]); sky(c, "fire")
    ground(c, GY, (90, 40, 40)); lightning(c, 540, 50, 1100, f, t_w, 5)
    draw_char(c, W / 2, GY, 1.5, "ashwatthama", act(f, "shout", 1, expr="stern", hold="bow"))
    sparks(c, W / 2, 1000, f, t_w, 30, 3, (255, 200, 100), 300)

def s_price(c, f, lf, n):
    cam(c, lf, n, (1.2, 1.3)); sky(c, "storm"); ground(c, GY, (60, 50, 60))
    draw_char(c, 340, GY, 1.4, "krishna", act(f, "raise", 1, expr="stern", hold="chakra"))
    draw_char(c, 740, GY, 1.3, "ashwatthama", act(f, "plead", 2, expr="sad"), flip=True)

def s_strip(c, f, lf, n):
    t_s = T.start("to rip the gem from his head")
    cam(c, lf, n, (1.4, 1.5), kicks=[(t_s, 10)]); sky(c, "night")
    ground(c, GY, (50, 30, 40))
    draw_char(c, W / 2, GY, 1.6, "ashwatthama", act(f, "cry", 1, expr="shock", hold="dagger"))
    sparks(c, W / 2, 900, f, t_s, 20, 4, (255, 255, 200), 200)

def s_wander(c, f, lf, n):
    cam(c, lf, n, (1.5, 1.6), y=(1120, 1150)); sky(c, "night"); stars(c, f, 50)
    ground(c, GY, (50, 40, 50))
    draw_char(c, W / 2, GY, 1.6, "ashwatthama", act(f, "walk", 1, expr="sad", hold="staff"))

def s_title(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.0)); sky(c, "dusk"); ground(c, GY, (70, 50, 50))
    draw_char(c, W / 2, GY, 1.5, "ashwatthama", act(f, "stand", 1, expr="sad", hold="staff"))
    title(c, "ASHWATTHAMA", f, _starts[13], 560, 120, GOLD, hold=None)
    if f >= T.end("Subscribe for a new story every day") - 20:
        follow_button(c, W / 2, 1750, prog(f, T.end("Subscribe for a new story every day") - 20, T.total - 10))

FN = dict(curse=s_curse, sores=s_sores, immortal=s_immortal, born=s_born, gem=s_gem, drona=s_drona, war=s_war, camp=s_camp, chase=s_chase, weapon=s_weapon, price=s_price, strip=s_strip, wander=s_wander, title=s_title)

def render_frame(f):
    c = Canvas(); name, a, b = shot_at(f); lf = f - a; n = b - a
    FN[name](c, f, lf, n)
    c.vignette(0.38)
    if name in FLASH_SHOTS: c.flash(0.85 * max(0.0, 1 - lf / 6.0))
    sub(c, f)
    return c.finish()

CUES = [
    (0, "swell", 0.8),
    (T.start(1), "dhol", 0.8),
    (T.start(2), "chime", 0.7),
    (T.start(4), "sparkle", 0.9),
    (T.start(5), "riser", 0.8),
    (T.start(9), "rumble", 0.9),
    (T.start(13), "whoosh", 0.7),
    (T.start(17), "thunk", 1.0),
    (T.start(18), "slice", 0.9),
    (T.start(21), "heart", 0.8),
    (T.start(23), "dhol", 0.8),
    (T.start(24), "bell", 0.9)
]
MUSIC = dict(style="bells", sa=146.83)
