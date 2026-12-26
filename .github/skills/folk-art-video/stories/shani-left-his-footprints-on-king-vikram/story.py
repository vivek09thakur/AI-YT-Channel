"""story.py - "Shani Left His Footprints on King Vikramaditya" in folk2d."""
import math
from folk2d import *
from folk2d.timeline import Timeline

T = Timeline()
GY = 1560

SHOT_DEFS = [
    ("saturn", "How did the planet Saturn leave"),
    ("court", "King Vikramaditya sits proudly in his royal court."),
    ("boast", "He claims his rule defies the nine planets."),
    ("shani", "Shani hears this bold boast from the dark heavens."),
    ("wager", "The strict lord of cosmic justice accepts the wager."),
    ("warning", "He warns that no mortal escapes his heavy gaze."),
    ("flee", "Vikramaditya immediately flees his golden palace in secret disguise."),
    ("ruin", "Severe poverty and endless ruin track him across towns."),
    ("escape", "Every clever escape plan completely fails the desperate king."),
    ("hunger", "Hunger and exhaustion break his proud royal spirit down."),
    ("desert", "He wanders alone through harsh and totally unforgiving deserts."),
    ("reveal", "At last,"),
    ("law", "He explains the inescapable and brutal laws of time."),
    ("bow", "The humbled king bows his tired and aching head."),
    ("footprint", "He presses those glowing footprints into stone to remember."),
    ("outro", "Subscribe for a new story every day.")
]

_starts = [0] + [T.start(s) for _, s in SHOT_DEFS[1:]]
SHOTS = [(n, _starts[i], _starts[i + 1] if i + 1 < len(_starts) else T.total) for i, (n, _) in enumerate(SHOT_DEFS)]
FLASH_SHOTS = {"boast", "wager", "reveal", "footprint"}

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
def talk(f, a, b): return 0.5 * abs(math.sin(f * 0.6)) if a <= f < b else 0.0
def sub(c, f):
    s, t = T.sub(f)
    if s: c.subtitle(s, t)

def s_saturn(c, f, lf, n):
    cam(c, lf, n, (1.6, 1.7), y=(1100, 1100)); sky(c, "night"); stars(c, f, 80); moon(c, 780, 480, 80)
    mandala(c, W / 2, 1100, 360, f, (90, 100, 160), 16, 0.9, 0.3)
    ground(c, GY, (40, 40, 70))
    draw_char(c, W / 2, GY, 1.7, "shiva", act(f, "stand", 1, hold="trident", expr="stern"))
    sparks(c, W / 2, 1100, f, 0, 16, 3, (120, 160, 255), 220)

def s_court(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.1), x=(W / 2, W / 2)); sky(c, "dawn"); palace(c, W / 2, 1300, 0.9, 0.6)
    ground(c, GY, (170, 120, 70))
    draw_char(c, W / 2, GY, 1.6, "king", act(f, "sit", 1, expr="smile", mouth=talk(f, T.start("King Vikramaditya sits proudly in his royal court."), T.end("King Vikramaditya sits proudly in his royal court."))))

def s_boast(c, f, lf, n):
    cam(c, lf, n, (1.1, 1.2), y=(1120, 1100)); sky(c, "day"); sun(c, 800, 500, 100, f, True, 0.25)
    hills(c, 1420, 120, (190, 90, 120), 5, 0.4); ground(c, GY, (170, 110, 80))
    draw_char(c, W / 2, GY, 1.6, "king", act(f, "shout", 1, expr="stern", mouth=talk(f, T.start("He claims his rule defies the nine planets."), T.end("He claims his rule defies the nine planets."))))

def s_shani(c, f, lf, n):
    cam(c, lf, n, (1.6, 1.7), y=(1100, 1100)); sky(c, "night"); stars(c, f, 90)
    ground(c, GY, (30, 30, 50))
    draw_char(c, W / 2, GY, 1.7, "bhairava", act(f, "stand", 1, hold="staff", expr="stern", mouth=talk(f, T.start("Shani hears this bold boast from the dark heavens."), T.end("Shani hears this bold boast from the dark heavens."))))
    sparks(c, W / 2, 1150, f, T.start("Shani hears this bold boast from the dark heavens."), 20, 4, (150, 180, 255), 250)

def s_wager(c, f, lf, n):
    cam(c, lf, n, (1.2, 1.3), y=(1100, 1100)); sky(c, "fire"); ground(c, GY, (60, 40, 40))
    draw_char(c, W / 2, GY, 1.6, "bhairava", act(f, "raise", 1, hold="staff", expr="stern"))
    ring_wave(c, W / 2, 1150, f, T.start("The strict lord of cosmic justice accepts the wager."), 500, (200, 150, 100))

def s_warning(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.1), y=(1110, 1110)); sky(c, "storm"); rain(c, f, 60)
    ground(c, GY, (50, 50, 70))
    draw_char(c, W / 2, GY, 1.6, "bhairava", act(f, "point", 1, hold="staff", expr="stern", mouth=talk(f, T.start("He warns that no mortal escapes his heavy gaze."), T.end("He warns that no mortal escapes his heavy gaze."))))

def s_flee(c, f, lf, n):
    t_flee = T.start("Vikramaditya immediately flees his golden palace in secret disguise.")
    cam(c, lf, n, (1.0, 1.2), x=(400, 700)); sky(c, "night"); stars(c, f, 50)
    palace(c, 200, 1300, 0.7, 0.5); ground(c, GY, (80, 60, 60))
    x_pos = lerp(300, 800, prog(f, t_flee, T.end("Vikramaditya immediately flees his golden palace in secret disguise.")))
    draw_char(c, x_pos, GY, 1.5, "villager", act(f, "walk", 1, expr="shock"))

def s_ruin(c, f, lf, n):
    cam(c, lf, n, (1.3, 1.4), y=(1130, 1110)); sky(c, "dusk"); hills(c, 1440, 120, (90, 50, 50), 4, 0.5)
    ground(c, GY, (90, 60, 50)); hut(c, 600, GY, 0.9, 0.8)
    draw_char(c, 450, GY, 1.5, "villager", act(f, "sad", 1, expr="sad"))

def s_escape(c, f, lf, n):
    cam(c, lf, n, (1.1, 1.2)); sky(c, "storm"); ground(c, GY, (70, 50, 50))
    draw_char(c, W / 2, GY, 1.6, "villager", act(f, "kneel", 1, expr="shock"))
    lightning(c, W / 2, 40, 1000, f, T.start("Every clever escape plan completely fails the desperate king."), 2)

def s_hunger(c, f, lf, n):
    cam(c, lf, n, (1.5, 1.6), y=(1120, 1120)); sky(c, "dusk"); ground(c, GY, (80, 50, 40))
    draw_char(c, W / 2, GY, 1.6, "villager", act(f, "sad", 1, expr="sad", mouth=talk(f, T.start("Hunger and exhaustion break his proud royal spirit down."), T.end("Hunger and exhaustion break his proud royal spirit down."))))

def s_desert(c, f, lf, n):
    t_wand = T.start("He wanders alone through harsh and totally unforgiving deserts.")
    cam(c, lf, n, (1.0, 1.2), x=(300, 700)); sky(c, "fire"); ground(c, GY, (180, 130, 80))
    x_pos = lerp(300, 750, prog(f, t_wand, T.end("He wanders alone through harsh and totally unforgiving deserts.")))
    draw_char(c, x_pos, GY, 1.5, "villager", act(f, "walk", 1, expr="sad"))

def s_reveal(c, f, lf, n):
    cam(c, lf, n, (1.6, 1.7), y=(1100, 1100)); sky(c, "night"); stars(c, f, 100)
    ground(c, GY, (30, 30, 50))
    draw_char(c, W / 2, GY, 1.7, "bhairava", act(f, "raise", 1, hold="staff", expr="stern"))
    sparks(c, W / 2, 1150, f, T.start("Shani reveals his terrifying and vast cosmic form."), 24, 5, (100, 150, 255), 300)

def s_law(c, f, lf, n):
    cam(c, lf, n, (1.2, 1.3), y=(1100, 1100)); sky(c, "night"); ground(c, GY, (40, 40, 60))
    draw_char(c, W / 2, GY, 1.6, "bhairava", act(f, "point", 1, hold="staff", expr="stern", mouth=talk(f, T.start("He explains the inescapable and brutal laws of time."), T.end("He explains the inescapable and brutal laws of time."))))

def s_bow(c, f, lf, n):
    cam(c, lf, n, (1.3, 1.4), y=(1120, 1120)); sky(c, "night"); ground(c, GY, (50, 50, 70))
    draw_char(c, W / 2, GY, 1.6, "villager", act(f, "bow", 1, expr="sad"))

def s_footprint(c, f, lf, n):
    t_press = T.start("He presses those glowing footprints into stone to remember.")
    cam(c, lf, n, (1.4, 1.5), y=(1120, 1120)); sky(c, "night"); ground(c, GY, (60, 60, 80))
    draw_char(c, W / 2, GY, 1.6, "villager", act(f, "kneel", 1, expr="smile"))
    if f >= t_press:
        c.glow(W / 2, GY - 20, 100, (120, 180, 255), 0.8, 1.0)
        sparks(c, W / 2, GY - 20, f, t_press, 15, 2, (150, 200, 255), 180)

def s_outro(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.05), y=(1100, 1100)); sky(c, "dawn"); ground(c, GY, (120, 90, 70))
    draw_char(c, W / 2, GY, 1.6, "king", act(f, "bless", 1, expr="smile"))
    follow_button(c, W / 2, 1750, prog(f, T.start("Subscribe for a new story every day."), T.total - 10))

FN = dict(
    saturn=s_saturn, court=s_court, boast=s_boast, shani=s_shani, wager=s_wager,
    warning=s_warning, flee=s_flee, ruin=s_ruin, escape=s_escape, hunger=s_hunger,
    desert=s_desert, reveal=s_reveal, law=s_law, bow=s_bow, footprint=s_footprint, outro=s_outro
)

def render_frame(f):
    c = Canvas(); name, a, b = shot_at(f); lf = f - a; n = b - a
    FN[name](c, f, lf, n)
    c.vignette(0.38)
    if name in FLASH_SHOTS: c.flash(0.85 * max(0.0, 1 - lf / 6.0))
    sub(c, f)
    return c.finish()

def _cues():
    C = [
        (0, "swell", 0.8), (T.start("How did the planet Saturn leave"), "chime", 0.7),
        (T.start("King Vikramaditya sits proudly in his royal court."), "bell", 0.8),
        (T.start("He claims his rule defies the nine planets."), "dhol", 0.8),
        (T.start("Shani hears this bold boast from the dark heavens."), "riser", 0.8),
        (T.start("The strict lord of cosmic justice accepts the wager."), "thunk", 0.9),
        (T.start("He warns that no mortal escapes his heavy gaze."), "whoosh", 0.7),
        (T.start("Vikramaditya immediately flees his golden palace in secret disguise."), "whoosh", 0.8),
        (T.start("Severe poverty and endless ruin track him across towns."), "heart", 0.8),
        (T.start("Every clever escape plan completely fails the desperate king."), "thunk", 0.8),
        (T.start("Hunger and exhaustion break his proud royal spirit down."), "heart", 0.7),
        (T.start("He wanders alone through harsh and totally unforgiving deserts."), "whoosh", 0.7),
        (T.start("At last,"), "sparkle", 0.9),
        (T.start("Shani reveals his terrifying and vast cosmic form."), "rumble", 1.0),
        (T.start("He explains the inescapable and brutal laws of time."), "thunk", 0.8),
        (T.start("The humbled king bows his tired and aching head."), "heart", 0.8),
        (T.start("He presses those glowing footprints into stone to remember."), "sparkle", 0.9),
        (T.start("Subscribe for a new story every day."), "chime", 1.0)
    ]
    return sorted(C)

CUES = _cues()
MUSIC = dict(stop=T.start("At last,"), back=T.start("Shani reveals his terrifying and vast cosmic form."), sa=146.83, mood="dark", tempo=72)
