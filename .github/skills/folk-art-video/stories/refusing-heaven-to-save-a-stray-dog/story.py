"""story.py - "Refusing Heaven to Save a Stray Dog". Every shot is a pure function of the frame number."""
import math
from folk2d import *
from folk2d.timeline import Timeline

T = Timeline()
GY = 1560

SHOT_DEFS = [
    ("chariot", "Indra brings a glowing golden chariot"),
    ("king", "for the last Pandava king."),
    ("refusal", "Yudhishthira points down and firmly refuses to step inside."),
    ("snow", "A stray dog has followed him through"),
    ("vow", "The king vows"),
    ("warning", "Indra warns that animals hold no place"),
    ("urge", "He urges the monarch"),
    ("explain", "Yudhishthira explains that forsaking"),
    ("righteous", "No righteous soul turns away"),
    ("firm", "The king stands firm against"),
    ("choice", "He chooses eternal exile over"),
    ("transform", "Suddenly the thin stray dog sheds"),
    ("dharma", "Lord Dharma stands tall in"),
    ("justice", "The god of justice smiles"),
    ("test", "Yudhishthira passes the final test"),
    ("title", "Subscribe for a new story every day."),
]

_starts = [0] + [T.start(s) for _, s in SHOT_DEFS[1:]]
SHOTS = [(n, _starts[i], _starts[i + 1] if i + 1 < len(_starts) else T.total) for i, (n, _) in enumerate(SHOT_DEFS)]
FLASH_SHOTS = {"chariot", "king", "refusal", "transform", "title"}

def shot_at(f):
    for n, a, b in SHOTS:
        if a <= f < b: return n, a, b
    return SHOTS[-1]

def cam(c, lf, n, z=(1.0, 1.0), x=(W / 2, W / 2), y=(1130, 1130), roll=0.0, kicks=()):
    p = smooth(lf / max(1, n)); creep = lf * 0.0004; kx = ky = 0.0
    for f0, amp in kicks:
        d = lf - f0
        if 0 <= d < 9: kx += amp * math.sin(d * 2.4) * (1 - d / 9); ky += amp * 0.6 * math.cos(d * 3.1) * (1 - d / 9)
    c.set_cam(lerp(x[0], x[1], p) + kx, lerp(y[0], y[1], p) + ky, lerp(z[0], z[1], p) + creep, roll)

def pop(f, f0, dur=9): return back(prog(f, f0, f0 + dur))

def sub(c, f):
    s, t = T.sub(f)
    if s: c.subtitle(s, t)

def s_chariot(c, f, lf, n):
    t_w = T.word("Indra brings a glowing golden chariot", 3)
    cam(c, lf, n, (1.7, 1.5), kicks=[(t_w, 8)]); sky(c, "heaven")
    chariot(c, W/2, GY + 100, 1.2, f, False)
    draw_char(c, 540, GY, 1.7, "indra", act(f, "raise" if f < t_w else "point", 1, expr="smile"))

def s_king(c, f, lf, n):
    t_w = T.word("for the last Pandava king.", 4)
    cam(c, lf, n, (1.5, 1.6), kicks=[(t_w, 6)]); sky(c, "dawn")
    draw_char(c, 540, GY, 1.7, "yudhishthira", act(f, "stand" if f < t_w else "bless", 1, expr="stern" if f < t_w else "smile", hold="bow_low" if f < t_w else None))
    if f >= t_w: sparks(c, 540, 1100, f, t_w, 15, 3, (255, 220, 120), 200)

def s_refusal(c, f, lf, n):
    t_w = T.word("Yudhishthira points down and firmly refuses to step inside.", 5)
    cam(c, lf, n, (1.6, 1.4), kicks=[(t_w, 10)]); sky(c, "day")
    draw_char(c, 600, GY, 1.5, "yudhishthira", act(f, "point" if f < t_w else "shout", 1, expr="stern" if f < t_w else "shock"))
    draw_animal(c, "dog", 300, GY, 0.8, f)
    if f >= t_w: ring_wave(c, 600, 1150, f, t_w, 300)

def s_snow(c, f, lf, n):
    t_w = T.word("A stray dog has followed him through", 3)
    cam(c, lf, n, (1.2, 1.3), kicks=[(t_w, 6)]); sky(c, "dusk")
    mountain(c, 200, 1300, 800, 400, (200, 200, 220), True)
    draw_char(c, 600, GY, 1.2, "yudhishthira", act(f, "walk" if f < t_w else "stand", 1, expr="neutral"))
    draw_animal(c, "dog", 400, GY, 0.6 if f < t_w else 0.7, f)

def s_vow(c, f, lf, n):
    cam(c, lf, n, (1.5, 1.5)); sky(c, "dusk")
    draw_char(c, 540, GY, 1.5, "yudhishthira", act(f, "raise", 1, expr="stern"))
    draw_animal(c, "dog", 800, GY, 0.7, f, flip=True)

def s_warning(c, f, lf, n):
    cam(c, lf, n, (1.4, 1.4)); sky(c, "heaven")
    draw_char(c, 300, GY, 1.3, "indra", act(f, "shout", 1, expr="stern"), flip=True)
    draw_char(c, 700, GY, 1.3, "yudhishthira", act(f, "stand", 2, expr="neutral"))

def s_urge(c, f, lf, n):
    cam(c, lf, n, (1.6, 1.6)); sky(c, "day")
    draw_char(c, 300, GY, 1.3, "indra", act(f, "point", 1, expr="stern"), flip=True)
    draw_animal(c, "dog", 700, GY, 0.6, f)

def s_explain(c, f, lf, n):
    cam(c, lf, n, (1.5, 1.5)); sky(c, "day")
    draw_char(c, 600, GY, 1.4, "yudhishthira", act(f, "bless", 1, expr="neutral"))

def s_righteous(c, f, lf, n):
    cam(c, lf, n, (1.3, 1.3)); sky(c, "dusk")
    draw_char(c, 400, GY, 1.3, "yudhishthira", act(f, "stand", 1, expr="smile"))
    draw_animal(c, "dog", 700, GY, 0.7, f, flip=True)

def s_firm(c, f, lf, n):
    cam(c, lf, n, (1.5, 1.5)); sky(c, "day")
    draw_char(c, 400, GY, 1.4, "yudhishthira", act(f, "stand", 1, expr="stern"))
    draw_char(c, 800, GY, 1.3, "indra", act(f, "shout", 2, expr="stern"), flip=True)

def s_choice(c, f, lf, n):
    cam(c, lf, n, (1.3, 1.3)); sky(c, "dawn")
    draw_char(c, 540, GY, 1.5, "yudhishthira", act(f, "stand", 1, expr="stern"))

def s_transform(c, f, lf, n):
    cam(c, lf, n, (1.4, 1.4)); sky(c, "heaven")
    sparks(c, 540, 1300, f, _starts[11], 20, 5, (255, 230, 150), 300)
    draw_animal(c, "dog", 540, GY, 0.8, f)

def s_dharma(c, f, lf, n):
    cam(c, lf, n, (1.4, 1.4)); sky(c, "heaven")
    draw_char(c, 540, GY, 1.6, "brahma", act(f, "stand", 1, expr="smile"))
    rays_burst(c, 540, 1100, f, 100, None, 16, (255, 240, 170, 60), 0.9, 0.3)

def s_justice(c, f, lf, n):
    cam(c, lf, n, (1.4, 1.4)); sky(c, "heaven")
    draw_char(c, 300, GY, 1.5, "brahma", act(f, "bless", 1, expr="smile"), flip=True)
    draw_char(c, 700, GY, 1.3, "yudhishthira", act(f, "namaste", 2, expr="smile"))

def s_test(c, f, lf, n):
    cam(c, lf, n, (1.3, 1.3)); sky(c, "day")
    draw_char(c, 540, GY, 1.5, "yudhishthira", act(f, "stand", 1, expr="smile"))

def s_title(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.0)); sky(c, "day")
    draw_char(c, 540, GY, 1.4, "yudhishthira", act(f, "stand", 1, expr="smile"))
    if f >= T.start("Subscribe for a new story every day."): follow_button(c, W/2, 1750, prog(f, T.start("Subscribe for a new story every day."), T.total))

FN = dict(chariot=s_chariot, king=s_king, refusal=s_refusal, snow=s_snow, vow=s_vow, warning=s_warning, urge=s_urge, explain=s_explain, 
          righteous=s_righteous, firm=s_firm, choice=s_choice, transform=s_transform, dharma=s_dharma, justice=s_justice, 
          test=s_test, title=s_title)

def render_frame(f):
    c = Canvas(); name, a, b = shot_at(f); lf = f - a; n = b - a
    FN[name](c, f, lf, n)
    c.vignette(0.4)
    if name in FLASH_SHOTS: c.flash(0.7 * max(0.0, 1 - lf / 6.0))
    sub(c, f)
    return c.finish()

CUES = [
    (0, "chime", 0.9), (T.start("Indra brings"), "whoosh", 0.8), (T.start("Yudhishthira points"), "thunk", 0.8),
    (T.start("A stray dog"), "chime", 0.7), (T.start("The king vows"), "dhol", 0.9), (T.start("Indra warns"), "whoosh", 0.8),
    (T.start("Yudhishthira explains"), "chime", 0.8), (T.start("The king stands firm"), "dhol", 0.9),
    (T.start("Suddenly the thin"), "magic", 1.0), (T.start("Lord Dharma stands"), "sparkle", 0.9), (T.start("The god of justice"), "chime", 0.8),
]
MUSIC = dict(style="bells", sa=146.83)
