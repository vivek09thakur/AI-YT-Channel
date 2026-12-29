import math
from folk2d import *
from folk2d.timeline import Timeline

T = Timeline()
GY = 1560

SHOT_DEFS = [
    ("hook", "Why did Yudhishthira refuse"),
    ("climb", "The aging king climbs"),
    ("fall", "All his brothers"),
    ("dog", "Only a thin stray dog follows"),
    ("gates", "They finally reach"),
    ("welcome", "Lord Indra welcomes"),
    ("ban", "Indra bans"),
    ("refuse", "Yudhishthira immediately shakes his old head"),
    ("abandon", "He refuses to abandon"),
    ("righteous", "True righteousness means never betraying"),
    ("glow", "The humble dog glows"),
    ("reveal", "Lord Dharma reveals"),
    ("test", "Yudhishthira passes the final test"),
    ("enter", "He enters heaven with"),
    ("title", "Subscribe for a new story every day."),
]

_starts = [0] + [T.start(s) for _, s in SHOT_DEFS[1:]]
SHOTS = [(n, _starts[i], _starts[i + 1] if i + 1 < len(_starts) else T.total) for i, (n, _) in enumerate(SHOT_DEFS)]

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
def sub(c, f):
    s, t = T.sub(f)
    if s: c.subtitle(s, t)

def s_hook(c, f, lf, n):
    cam(c, lf, n, (1.6, 1.6), y=(1100, 1100))
    sky(c, "dream"); mountain(c, W/2, 1700, 1080, 800, (180, 210, 240), True, 0.3); ground(c, GY, (220, 230, 240))
    draw_char(c, W/2, GY, 1.7, "yudhishthira", act(f, "stand", 1, hold="staff", expr="shock"))
    draw_animal(c, "dog", W/2 + 140, GY, 1.0, f)

def s_climb(c, f, lf, n):
    cam(c, lf, n, (1.1, 1.1), y=(1130, 1100))
    sky(c, "heaven"); mountain(c, W/2, 1600, 1100, 900, (190, 220, 250), True, 0.3); ground(c, GY, (230, 240, 250))
    draw_char(c, 480 + lf*0.5, GY, 1.4, "yudhishthira", act(f, "walk", 1, hold="staff", expr="stern"))
    draw_animal(c, "dog", 620 + lf*0.5, GY, 0.8, f)

def s_fall(c, f, lf, n):
    cam(c, lf, n, (1.2, 1.2), y=(1130, 1130))
    sky(c, "storm"); mountain(c, W/2, 1600, 1100, 900, (140, 160, 190), True, 0.3); ground(c, GY, (200, 210, 220))
    draw_char(c, 360, GY, 1.3, "draupadi", act(f, "kneel", 1, expr="sad"))
    draw_char(c, 720, GY, 1.3, "arjuna", act(f, "kneel", 2, expr="sad"), flip=True)

def s_dog(c, f, lf, n):
    cam(c, lf, n, (1.3, 1.3), y=(1100, 1100))
    sky(c, "heaven"); mountain(c, W/2, 1600, 1100, 900, (200, 220, 240), True, 0.3); ground(c, GY, (240, 245, 250))
    draw_char(c, 400, GY, 1.5, "yudhishthira", act(f, "stand", 1, hold="staff", expr="neutral"))
    draw_animal(c, "dog", 680, GY, 0.9, f)

def s_gates(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.0), y=(1050, 1080))
    sky(c, "heaven"); palace(c, W/2, 1400, 1.1, 0.8, (240, 210, 120), (255, 240, 180)); ground(c, GY, (240, 230, 200))
    draw_char(c, 420, GY, 1.4, "yudhishthira", act(f, "stand", 1, hold="staff", expr="smile"))
    draw_animal(c, "dog", 580, GY, 0.9, f)

def s_welcome(c, f, lf, n):
    cam(c, lf, n, (1.1, 1.1), y=(1100, 1100))
    sky(c, "heaven"); palace(c, W/2, 1400, 1.1, 0.8, (240, 210, 120), (255, 240, 180)); ground(c, GY, (240, 230, 200))
    draw_char(c, 360, GY, 1.4, "indra", act(f, "bless", 1, expr="smile"))
    draw_char(c, 720, GY, 1.4, "yudhishthira", act(f, "namaste", 2, expr="smile"), flip=True)

def s_ban(c, f, lf, n):
    cam(c, lf, n, (1.2, 1.2), y=(1100, 1100))
    sky(c, "heaven"); palace(c, W/2, 1400, 1.1, 0.8, (240, 210, 120), (255, 240, 180)); ground(c, GY, (240, 230, 200))
    draw_char(c, 300, GY, 1.4, "indra", act(f, "shout", 1, expr="stern"))
    draw_char(c, 700, GY, 1.4, "yudhishthira", act(f, "stand", 2, hold="staff", expr="shock"), flip=True)
    draw_animal(c, "dog", 840, GY, 0.8, f, flip=True)

def s_refuse(c, f, lf, n):
    cam(c, lf, n, (1.3, 1.3), y=(1100, 1100))
    sky(c, "heaven"); ground(c, GY, (240, 230, 200))
    draw_char(c, W/2, GY, 1.6, "yudhishthira", act(f, "stand", 1, hold="staff", expr="stern"))
    draw_animal(c, "dog", W/2 + 160, GY, 0.9, f)

def s_abandon(c, f, lf, n):
    cam(c, lf, n, (1.2, 1.2), y=(1100, 1100))
    sky(c, "heaven"); ground(c, GY, (240, 230, 200))
    draw_char(c, 420, GY, 1.5, "yudhishthira", act(f, "bless", 1, hold="staff", expr="smile"))
    draw_animal(c, "dog", 660, GY, 0.9, f)

def s_righteous(c, f, lf, n):
    cam(c, lf, n, (1.1, 1.1), y=(1100, 1100))
    sky(c, "heaven"); ground(c, GY, (240, 230, 200))
    draw_char(c, W/2, GY, 1.6, "yudhishthira", act(f, "meditate", 1, hold="staff", expr="smile"))

def s_glow(c, f, lf, n):
    cam(c, lf, n, (1.2, 1.2), y=(1100, 1100))
    sky(c, "heaven"); ground(c, GY, (240, 230, 200))
    sparks(c, W/2 + 100, 1200, f, T.start("The humble dog glows"), 30, 4, (255, 255, 200), 300)
    draw_char(c, 380, GY, 1.5, "yudhishthira", act(f, "shock", 1, hold="staff", expr="shock"))
    draw_animal(c, "dog", 680, GY, 1.0, f)

def s_reveal(c, f, lf, n):
    cam(c, lf, n, (1.1, 1.1), y=(1100, 1100))
    sky(c, "heaven"); ground(c, GY, (240, 230, 200))
    rays_burst(c, W/2 + 100, 1150, f, 80, None, 20, (255, 240, 180, 60), 0.9, 0.5)
    draw_char(c, 360, GY, 1.4, "yudhishthira", act(f, "namaste", 1, expr="smile"))
    draw_char(c, 720, GY, 1.4, "indra", act(f, "bless", 2, expr="smile"), flip=True)

def s_test(c, f, lf, n):
    cam(c, lf, n, (1.2, 1.2), y=(1100, 1100))
    sky(c, "heaven"); ground(c, GY, (240, 230, 200))
    mandala(c, W/2, 1150, 400, f, GOLD, 16, 0.9, 0.3)
    draw_char(c, W/2, GY, 1.6, "yudhishthira", act(f, "bless", 1, hold="staff", expr="smile"))

def s_enter(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.0), y=(1080, 1100))
    sky(c, "heaven"); palace(c, W/2, 1400, 1.1, 0.8, (240, 210, 120), (255, 240, 180)); ground(c, GY, (240, 230, 200))
    draw_char(c, 420, GY, 1.4, "yudhishthira", act(f, "walk", 1, hold="staff", expr="smile"))
    draw_animal(c, "dog", 620, GY, 0.9, f)

def s_title(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.0), y=(1100, 1100))
    sky(c, "heaven"); palace(c, W/2, 1400, 1.1, 0.8, (240, 210, 120), (255, 240, 180)); ground(c, GY, (240, 230, 200))
    draw_char(c, W/2, GY, 1.6, "yudhishthira", act(f, "bless", 1, hold="staff", expr="smile"))
    c.text("YUDHISHTHIRA", W/2, 500, 140, GOLD, INK, 10, scale=pop(f, _starts[14], 12))
    if f >= T.start("Subscribe for a new story every day.") + 20:
        follow_button(c, W/2, 1750, prog(f, T.start("Subscribe for a new story every day.") + 20, T.total - 10))

FN = dict(hook=s_hook, climb=s_climb, fall=s_fall, dog=s_dog, gates=s_gates, welcome=s_welcome, ban=s_ban, refuse=s_refuse, abandon=s_abandon, righteous=s_righteous, glow=s_glow, reveal=s_reveal, test=s_test, enter=s_enter, title=s_title)

def render_frame(f):
    c = Canvas(); name, a, b = shot_at(f); lf = f - a; n = b - a
    FN[name](c, f, lf, n)
    c.vignette(0.3)
    sub(c, f)
    return c.finish()

CUES = [
    (0, "swell", 0.8),
    (T.start("The aging king climbs"), "whoosh", 0.7),
    (T.start("All his brothers"), "thunk", 0.8),
    (T.start("Only a thin stray dog follows"), "chime", 0.7),
    (T.start("They finally reach"), "bell", 0.8),
    (T.start("Indra bans"), "rumble", 0.9),
    (T.start("Yudhishthira immediately shakes his old head"), "dhol", 0.8),
    (T.start("The humble dog glows"), "sparkle", 1.0),
    (T.start("Lord Dharma reveals"), "chime", 0.9),
    (T.start("Yudhishthira passes the final test"), "swell", 0.8),
    (T.start("Subscribe for a new story every day."), "pop", 0.8)
]
MUSIC = dict(style="bells", sa=146.83)
