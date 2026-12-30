import math
import random
from folk2d import *
from folk2d.timeline import Timeline

T = Timeline()
GY = 1560

SHOT_DEFS = [
    ("hook", "How did a sage curse Vishnu"),
    ("pride", "Narada boasts that desire never touches him"),
    ("illusion", "Vishnu weaves an illusion and arranges"),
    ("swayamvara", "a swayamvara for a radiant princess"),
    ("request", "Narada asks Vishnu for Hari's own beautiful face"),
    ("monkey_mouth", "Vishnu grants the request"),
    ("garland", "The princess garlands a human king"),
    ("reflection", "Narada sees his reflection"),
    ("curse", "He curses Vishnu:"),
    ("monkey_help", "You will beg a monkey's help"),
    ("forest", "Ages later Rama stands alone in Dandaka forest"),
    ("army", "The monkey army gathers at his feet"),
    ("weep", "Rama weeps, calling Sita's name into the wind"),
    ("leap", "Hanuman leaps across the ocean to Lanka's golden shore"),
    ("mountain", "He carries a mountain of herbs to heal Lakshmana"),
    ("fulfill", "The ancient curse fulfills itself"),
    ("subscribe", "Subscribe for a new story every day"),
]

_starts = [0] + [T.start(s) for _, s in SHOT_DEFS[1:]]
SHOTS = [(n, _starts[i], _starts[i + 1] if i + 1 < len(_starts) else T.total) for i, (n, _) in enumerate(SHOT_DEFS)]
FLASH_SHOTS = {"illusion", "swayamvara", "reflection", "forest", "leap", "fulfill", "subscribe"}

def shot_at(f):
    for n, a, b in SHOTS:
        if a <= f < b:
            return n, a, b
    return SHOTS[-1]

def cam(c, lf, n, z=(1.0, 1.0), x=(W / 2, W / 2), y=(1130, 1130), roll=0.0, kicks=()):
    p = smooth(lf / max(1, n))
    kx = ky = 0.0
    for f0, amp in kicks:
        d = lf - f0
        if 0 <= d < 9:
            kx += amp * math.sin(d * 2.4) * (1 - d / 9)
            ky += amp * 0.6 * math.cos(d * 3.1) * (1 - d / 9)
    c.set_cam(lerp(x[0], x[1], p) + kx, lerp(y[0], y[1], p) + ky, lerp(z[0], z[1], p), roll)

def pop(f, f0, dur=9):
    return back(prog(f, f0, f0 + dur))

def talk(f, a, b):
    return 0.5 * abs(math.sin(f * 0.6)) if a <= f < b else 0.0

def sub(c, f):
    s, t = T.sub(f)
    if s:
        c.subtitle(s, t)

def draw_garland(c, x, y, s=1.0, col=GOLD):
    for i in range(6):
        ang = i * math.pi / 3
        cx = x + 40 * s * math.cos(ang)
        cy = y + 40 * s * math.sin(ang)
        c.ell(cx, cy, 18 * s, 10 * s, col, INK, 3)

def s_hook(c, f, lf, n):
    t_wife = T.word("How did a sage curse Vishnu", 5)
    cam(c, lf, n, (1.5, 1.5), y=(1100, 1100), kicks=[(0, 8), (t_wife, 10)])
    sky(c, "heaven")
    hills(c, 1480, 80, (60, 40, 90), 2, 0.4)
    ground(c, GY, (80, 60, 100))
    draw_char(c, W / 2, GY, 1.7, "narada",
              act(f, "shout" if f < t_wife else "point", 1, expr="stern" if f < t_wife else "shock"))
    if f >= t_wife:
        ring_wave(c, W / 2, 1150, f, t_wife, 500, (255, 180, 100), 1.0, 30)
        sparks(c, W / 2, 1150, f, t_wife, 20, 5, (255, 220, 120), 250)

def s_pride(c, f, lf, n):
    t_veena = T.start("Narada boasts that desire never touches him") + 20
    cam(c, lf, n, (1.2, 1.2), x=(540, 400))
    sky(c, "dawn")
    sun(c, 900, 500, 100, f, True, 0.25)
    hills(c, 1420, 100, (100, 60, 120), 3, 0.4)
    ground(c, GY, (120, 90, 80))
    draw_char(c, 540, GY, 1.5, "narada",
              act(f, "hold" if f < t_veena else "shout", 1, hold="staff", expr="smile" if f < t_veena else "stern"))
    if f >= t_veena:
        sparks(c, 540, 1200, f, t_veena, 16, 3, (255, 200, 100), 200)

def s_illusion(c, f, lf, n):
    t_arr = T.start("Vishnu weaves an illusion and arranges") + 30
    cam(c, lf, n, (1.1, 1.1))
    sky(c, "dream")
    stars(c, f, 60, ymax=800)
    hills(c, 1440, 120, (80, 40, 110), 4, 0.4)
    ground(c, GY, (90, 50, 90))
    draw_char(c, 400, GY, 1.5, "vishnu",
              act(f, "raise" if f < t_arr else "bless", 1, hold="chakra", expr="smile"))
    if f >= t_arr:
        mandala(c, 700, 1150, 350, f, GOLD, 14, 0.9, 0.4)
        sparks(c, 700, 1150, f, t_arr, 18, 4, (255, 230, 150), 220)

def s_swayamvara(c, f, lf, n):
    t_garland = T.start("a swayamvara for a radiant princess") + 25
    cam(c, lf, n, (1.0, 1.0), y=(1120, 1100))
    sky(c, "day")
    sun(c, 200, 400, 90, f, True, 0.2)
    palace(c, 540, 1300, 0.9, 0.6)
    ground(c, GY, (150, 120, 80))
    flag(c, 100, GY, 1.0, f, 0.9)
    flag(c, 980, GY, 1.0, f, 0.9)
    draw_char(c, 350, GY, 1.4, "queen",
              act(f, "stand" if f < t_garland else "give", 2, expr="smile", hold=None if f < t_garland else "lotus"))
    draw_char(c, 750, GY, 1.3, "king",
              act(f, "stand" if f < t_garland else "bow", 1, expr="smile"), flip=True)
    if f >= t_garland:
        draw_garland(c, 750, 1250, 1.2)
        sparks(c, 550, 1200, f, t_garland, 20, 5, (255, 200, 200), 180)

def s_request(c, f, lf, n):
    t_face = T.start("Narada asks Vishnu for Hari's own beautiful face") + 20
    cam(c, lf, n, (1.15, 1.15), x=(540, 600))
    sky(c, "dusk")
    hills(c, 1440, 120, (90, 50, 120), 3, 0.5)
    ground(c, GY, (100, 60, 80))
    draw_char(c, 350, GY, 1.5, "vishnu",
              act(f, "bless", 1, hold="conch", expr="smile"))
    draw_char(c, 750, GY, 1.4, "narada",
              act(f, "plead" if f < t_face else "point", 2, expr="smile" if f < t_face else "stern"), flip=True)
    if f >= t_face:
        rays_burst(c, 350, 1150, f, 80, None, 16, (255, 240, 180, 60), 0.9, 0.5)

def s_monkey_mouth(c, f, lf, n):
    t_mouth = T.start("Vishnu grants the request") + 25
    cam(c, lf, n, (1.2, 1.2), y=(1100, 1080), kicks=[(t_mouth, 12)])
    sky(c, "storm")
    rain(c, f, 60)
    ground(c, GY, (70, 50, 70))
    draw_char(c, 400, GY, 1.5, "vishnu",
              act(f, "raise" if f < t_mouth else "bless", 1, hold="chakra", expr="smile"))
    draw_char(c, 700, GY, 1.5, "narada",
              act(f, "stand" if f < t_mouth else "shock", 2, expr="smile" if f < t_mouth else "shock"), flip=True)
    if f >= t_mouth:
        sparks(c, 700, 1200, f, t_mouth, 24, 6, (255, 180, 100), 260)
        c.ell(700, 1200, 40, 20, (120, 80, 40), INK, 4)

def s_garland(c, f, lf, n):
    t_ignore = T.start("The princess garlands a human king") + 30
    cam(c, lf, n, (1.0, 1.0), x=(540, 400))
    sky(c, "day")
    palace(c, 540, 1300, 0.9, 0.6)
    ground(c, GY, (150, 120, 80))
    draw_char(c, 300, GY, 1.4, "queen",
              act(f, "give" if f < t_ignore else "stand", 1, expr="smile" if f < t_ignore else "sad", hold="lotus"))
    draw_char(c, 600, GY, 1.3, "king",
              act(f, "bow" if f < t_ignore else "bless", 2, expr="smile"), flip=True)
    draw_char(c, 900, GY, 1.2, "narada",
              act(f, "stand", 3, expr="stern"), flip=True)
    if f >= t_ignore:
        draw_garland(c, 600, 1250, 1.2)
        sparks(c, 900, 1200, f, t_ignore, 16, 4, (200, 100, 100), 200)

def s_reflection(c, f, lf, n):
    t_water = T.start("Narada sees his reflection") + 20
    t_rage = T.start("in water and flies into a rage") + 10
    cam(c, lf, n, (1.1, 1.1), y=(1150, 1130), kicks=[(t_rage, 14)])
    sky(c, "dusk")
    river(c, 1550, 200, f, 0.5)
    ground(c, GY, (80, 70, 90))
    draw_char(c, 540, GY, 1.5, "narada",
              act(f, "think" if f < t_water else ("shout" if f >= t_rage else "shock"), 1, expr="neutral" if f < t_water else ("shock" if f < t_rage else "stern")))
    if f >= t_water:
        c.ell(540, 1550, 200, 40, (60, 60, 140, 180), INK, 2)
        c.ell(540, 1550, 80, 30, (120, 80, 40), INK, 3)
    if f >= t_rage:
        ring_wave(c, 540, 1150, f, t_rage, 400, (255, 100, 100), 1.0, 20)
        sparks(c, 540, 1150, f, t_rage, 30, 8, (255, 150, 100), 300)

def s_curse(c, f, lf, n):
    t_wife = T.word("He curses Vishnu:", 3)
    t_sep = T.start("you will suffer separation from your wife")
    cam(c, lf, n, (1.3, 1.3), y=(1080, 1060), kicks=[(t_wife, 10), (t_sep - _starts[8], 12)])
    sky(c, "fire")
    stars(c, f, 30, ymax=600)
    ground(c, GY, (100, 30, 40))
    draw_char(c, 540, GY, 1.7, "narada",
              act(f, "shout", 1, hold="staff", expr="stern", mouth=talk(f, _starts[8], t_sep)))
    draw_char(c, 540, 900, 1.0, "vishnu",
              act(f, "stand", 2, expr="smile"), par=0.5)
    if f >= t_sep:
        rays_burst(c, 540, 1150, f, 100, None, 20, (255, 100, 100, 80), 0.9, 0.6)
        sparks(c, 540, 1150, f, t_sep, 28, 9, (255, 180, 100), 320)

def s_monkey_help(c, f, lf, n):
    t_find = T.start("You will beg a monkey's help") + 20
    cam(c, lf, n, (1.2, 1.2))
    sky(c, "night")
    stars(c, f, 80)
    moon(c, 860, 420, 70)
    ground(c, GY, (60, 40, 80))
    draw_char(c, 540, GY, 1.5, "narada",
              act(f, "point", 1, hold="staff", expr="stern"))
    if f >= t_find:
        k = pop(f, t_find, 12)
        draw_char(c, 800, GY, 1.3 * k, "hanuman",
                  act(f, "namaste", 2, expr="smile"), flip=True) if k > 0.05 else None
        rays_burst(c, 800, 1150, f, 60, None, 14, (255, 220, 180, 60), 0.9, 0.5)

def s_forest(c, f, lf, n):
    t_vanished = T.start("Sita vanished")
    cam(c, lf, n, (1.0, 1.0), x=(540, 400))
    sky(c, "dusk")
    hills(c, 1420, 120, (80, 100, 80), 5, 0.4)
    for x in (-200, 100, 900, 1200):
        tree(c, x, GY, 1.2, 1.0, (40, 120, 60), (80, 50, 30))
    ground(c, GY, (100, 90, 60))
    draw_char(c, 540, GY, 1.5, "rama",
              act(f, "stand" if f < t_vanished else "cry", 1, hold="bow", expr="neutral" if f < t_vanished else "sad"))
    # Show Sita vanishing
    if f >= t_vanished - 10 and f < t_vanished + 30:
        draw_char(c, 700, GY, 1.3, "sita",
                  act(f, "stand" if f < t_vanished else "cry", 2, expr="sad"))
    if f >= t_vanished:
        sparks(c, 540, 1200, f, t_vanished, 16, 4, (200, 180, 255), 180)

def s_army(c, f, lf, n):
    t_ready = T.start("ready to serve")
    cam(c, lf, n, (1.0, 1.0), y=(1130, 1110))
    sky(c, "dawn")
    sun(c, 900, 500, 100, f, True, 0.2)
    hills(c, 1420, 110, (90, 130, 90), 4, 0.4)
    ground(c, GY, (130, 110, 70))
    draw_char(c, 400, GY, 1.4, "rama",
              act(f, "stand", 1, hold="bow", expr="sad"))
    for i, x in enumerate((550, 650, 750, 850, 950)):
        k = pop(f, _starts[11] + i * 8, 12)
        draw_animal(c, "monkey", x, GY, 0.6 * k, f + i * 5) if k > 0.05 else None
    if f >= t_ready:
        rays_burst(c, 400, 1150, f, 80, None, 16, (255, 240, 200, 50), 0.9, 0.4)

def s_weep(c, f, lf, n):
    cam(c, lf, n, (1.15, 1.15), y=(1100, 1080))
    sky(c, "night")
    stars(c, f, 100)
    moon(c, 200, 400, 80)
    hills(c, 1440, 120, (50, 40, 90), 3, 0.5)
    ground(c, GY, (70, 60, 80))
    draw_char(c, 540, GY, 1.5, "rama",
              act(f, "cry", 1, hold="bow", expr="sad", mouth=talk(f, _starts[12], T.end("Rama weeps, calling Sita's name into the wind"))))
    sparks(c, 540, 1200, f, _starts[12], 12, 3, (180, 200, 255), 160)

def s_leap(c, f, lf, n):
    t_lanka = T.start("Hanuman leaps across the ocean to Lanka's golden shore")
    cam(c, lf, n, (1.0, 1.0), x=(W / 2, W / 2 + 100))
    if f < t_lanka + 60:
        sky(c, "dusk")
        ocean(c, 1500, f)
        ground(c, GY + 160, (180, 150, 100))
        draw_char(c, 300, GY + 160, 1.3, "hanuman",
                  act(f, "run", 1, hold="mace", expr="stern"))
    else:
        sky(c, "day")
        palace(c, 540, 1300, 1.0, 0.7, (200, 180, 80), (255, 220, 100))
        ground(c, GY, (180, 160, 100))
        q = ease_io(prog(f, t_lanka + 60, T.end("Hanuman leaps across the ocean to Lanka's golden shore")))
        hx = lerp(300, 800, q)
        hy = lerp(GY + 160, GY, q)
        draw_char(c, hx, hy, 1.4, "hanuman",
                  act(f, "fly" if q < 0.8 else "stand", 1, hold="mace", expr="stern"))
        if q >= 0.8:
            sparks(c, hx, hy, f, t_lanka + 60, 20, 5, (255, 220, 150), 200)

def s_mountain(c, f, lf, n):
    t_heal = T.start("He carries a mountain of herbs to heal Lakshmana")
    cam(c, lf, n, (1.05, 1.05))
    sky(c, "dawn")
    sun(c, 800, 500, 120, f, True, 0.2)
    hills(c, 1420, 120, (80, 120, 80), 4, 0.4)
    ground(c, GY, (130, 110, 70))
    mountain(c, 800, GY, 400, 300, (60, 140, 60), False, 0.6)
    draw_char(c, 500, GY, 1.4, "hanuman",
              act(f, "cradle" if f < t_heal else "give", 1, hold="newborn", expr="stern" if f < t_heal else "smile"))
    draw_char(c, 800, GY, 1.2, "lakshmana",
              act(f, "sit", 2, expr="sad"))
    if f >= t_heal:
        rays_burst(c, 800, 1150, f, 80, None, 16, (180, 255, 180, 60), 0.9, 0.5)
        sparks(c, 800, 1150, f, t_heal, 18, 4, (180, 255, 180), 200)

def s_fulfill(c, f, lf, n):
    t_spoken = T.start("spoken long before this moment")
    cam(c, lf, n, (1.1, 1.1), y=(1130, 1100))
    sky(c, "heaven")
    stars(c, f, 80)
    mandala(c, 540, 1150, 400, f, GOLD, 16, 0.9, 0.2)
    ground(c, GY, (90, 60, 100))
    draw_char(c, 350, GY, 1.3, "rama",
              act(f, "bless", 1, hold="bow", expr="smile"))
    draw_char(c, 730, GY, 1.3, "hanuman",
              act(f, "kneel", 2, expr="smile"), flip=True)
    if f >= t_spoken:
        ring_wave(c, 540, 1150, f, t_spoken, 600, (255, 230, 180), 1.0, 40)

def s_subscribe(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.0), y=(1100, 1130))
    sky(c, "dusk")
    sun(c, W / 2, 800, 200, f, True, 0.2)
    hills(c, 1450, 120, (90, 50, 110), 4, 0.5)
    ground(c, GY, (100, 70, 80))
    k = pop(f, _starts[16], 14)
    draw_char(c, 540, GY, 1.5 * k, "rama",
              act(f, "bless", 1, hold="bow", expr="smile")) if k > 0.05 else None
    if f >= T.end("Subscribe for a new story every day") + 20:
        follow_button(c, W / 2, 1750, prog(f, T.end("Subscribe for a new story every day") + 20, T.total - 10))

FN = {
    "hook": s_hook,
    "pride": s_pride,
    "illusion": s_illusion,
    "swayamvara": s_swayamvara,
    "request": s_request,
    "monkey_mouth": s_monkey_mouth,
    "garland": s_garland,
    "reflection": s_reflection,
    "curse": s_curse,
    "monkey_help": s_monkey_help,
    "forest": s_forest,
    "army": s_army,
    "weep": s_weep,
    "leap": s_leap,
    "mountain": s_mountain,
    "fulfill": s_fulfill,
    "subscribe": s_subscribe,
}

def render_frame(f):
    c = Canvas()
    name, a, b = shot_at(f)
    lf = f - a
    n = b - a
    FN[name](c, f, lf, n)
    c.vignette(0.35)
    if name in FLASH_SHOTS:
        c.flash(0.85 * max(0.0, 1 - lf / 6.0))
    sub(c, f)
    return c.finish()

# ---------------- sound ----------------
def _cues():
    C = [
        (0, "swell", 0.8),
        (T.start("How did a sage curse Vishnu"), "chime", 0.9),
        (T.start("Narada boasts that desire never touches him"), "pop", 0.7),
        (T.start("Vishnu weaves an illusion and arranges"), "whoosh", 0.8),
        (T.start("a swayamvara for a radiant princess"), "bell", 0.8),
        (T.start("Narada asks Vishnu for Hari's own beautiful face"), "sparkle", 0.8),
        (T.start("Vishnu grants the request"), "thunk", 0.9),
        (T.start("but gives him a monkey's mouth instead"), "slice", 0.9),
        (T.start("The princess garlands a human king"), "chime", 0.7),
        (T.start("Narada sees his reflection"), "rumble", 0.8),
        (T.start("in water and flies into a rage"), "thunk", 1.0),
        (T.start("He curses Vishnu:"), "dhol", 0.9),
        (T.start("you will suffer separation from your wife"), "heart", 0.9),
        (T.start("You will beg a monkey's help"), "bell", 0.8),
        (T.start("to find her again"), "sparkle", 0.8),
        (T.start("Ages later Rama stands alone in Dandaka forest"), "whoosh", 0.8),
        (T.start("Sita vanished"), "heart", 1.0),
        (T.start("The monkey army gathers at his feet"), "riser", 0.7),
        (T.start("ready to serve"), "pop", 0.7),
        (T.start("Rama weeps, calling Sita's name into the wind"), "heart", 0.9),
        (T.start("Hanuman leaps across the ocean to Lanka's golden shore"), "whoosh", 0.9),
        (T.start("He carries a mountain of herbs to heal Lakshmana"), "riser", 0.8),
        (T.start("The ancient curse fulfills itself"), "swell", 0.8),
        (T.start("spoken long before this moment"), "chime", 0.9),
        (T.start("Subscribe for a new story every day"), "bell", 0.9),
        (T.end("Subscribe for a new story every day") + 60, "pop", 0.8),
    ]
    return sorted(C)

CUES = _cues()
MUSIC = dict(stop=T.start("Narada sees his reflection"), back=T.start("Ages later Rama stands alone in Dandaka forest"), sa=146.83, mood="bright", tempo=72)
