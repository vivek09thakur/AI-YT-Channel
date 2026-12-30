import math
from folk2d import *
from folk2d.timeline import Timeline

T = Timeline()
GY = 1560

SHOT_DEFS = [
    ("hook", "Why did Sage Gautama curse"),
    ("trick", "King Indra desires Ahalya"),
    ("s_return", "The real sage returns"),
    ("curse_indra", "Gautama curses Indra"),
    ("curse_ahalya", "He then turns to Ahalya"),
    ("invisible", "She must remain unseen"),
    ("redemption", "Gautama declares she will"),
    ("solitude", "A long age passes"),
    ("arrive", "Then Rama and Lakshmana"),
    ("sees_ahalya", "Rama enters the courtyard"),
    ("welcome", "Ahalya welcomes the royal guests"),
    ("restore", "Her long penance ends"),
    ("outro", "Subscribe for a new story every day."),
]

_starts = [0] + [T.start(s) for _, s in SHOT_DEFS[1:]]
SHOTS = [(n, _starts[i], _starts[i + 1] if i + 1 < len(_starts) else T.total) for i, (n, _) in enumerate(SHOT_DEFS)]
FLASH_SHOTS = {"trick", "s_return", "curse_indra", "invisible", "arrive", "restore"}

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
    sky(c, "dawn")
    hills(c, 1440, 120, (120, 60, 80), 4, 0.5)
    hut(c, 540, GY, 1.2, 0.7)
    ground(c, GY, (140, 80, 70))
    draw_char(c, W / 2, GY, 1.7, "ahalya", act(f, "meditate", 1, expr="sad"))
    sparks(c, W / 2, 1100, f, 10, 12, 3, (255, 220, 120), 180)

def s_trick(c, f, lf, n):
    t_trick = T.word("assumes the exact form", 3)
    cam(c, lf, n, (1.1, 1.1), y=(1130, 1130), kicks=[(t_trick, 10)])
    sky(c, "dusk")
    hills(c, 1440, 120, (90, 50, 80), 5, 0.5)
    hut(c, 540, GY, 1.1, 0.6)
    ground(c, GY, (110, 70, 70))
    draw_char(c, 360, GY, 1.4, "ahalya", act(f, "stand", 1, expr="neutral"))
    draw_char(c, 720, GY, 1.4, "indra", act(f, "plead" if f < t_trick else "smile", 2, expr="smile", hold="staff"), flip=True)

def s_s_return(c, f, lf, n):
    t_ret = T.start("and discovers the severe deception instantly.")
    cam(c, lf, n, (1.15, 1.15), y=(1130, 1130), kicks=[(0, 12)])
    sky(c, "storm")
    hills(c, 1440, 120, (60, 40, 70), 3, 0.5)
    ground(c, GY, (80, 50, 60))
    draw_char(c, 300, GY, 1.5, "sage", act(f, "shout" if f >= t_ret else "walk", 1, expr="stern", hold="staff"))
    draw_char(c, 780, GY, 1.4, "indra", act(f, "shock", 2, expr="shock"), flip=True)
    if f >= t_ret:
        sparks(c, 540, 1150, f, t_ret, 18, 4, (255, 120, 120), 220)

def s_curse_indra(c, f, lf, n):
    t_loss = T.start("of his royal and divine glory.")
    cam(c, lf, n, (1.2, 1.2), y=(1100, 1100), kicks=[(0, 15)])
    sky(c, "fire")
    hills(c, 1440, 120, (100, 40, 40), 2, 0.5)
    ground(c, GY, (90, 50, 50))
    draw_char(c, 330, GY, 1.5, "sage", act(f, "raise", 1, expr="stern", hold="staff"))
    draw_char(c, 750, GY, 1.4, "indra", act(f, "cry", 2, expr="shock"), flip=True)
    if f >= t_loss:
        ring_wave(c, 750, 1150, f, t_loss, 400, (255, 200, 100))

def s_curse_ahalya(c, f, lf, n):
    cam(c, lf, n, (1.2, 1.2), y=(1100, 1100))
    sky(c, "night")
    stars(c, f, 50)
    hills(c, 1440, 120, (50, 40, 80), 6, 0.5)
    ground(c, GY, (70, 60, 90))
    draw_char(c, 330, GY, 1.5, "sage", act(f, "point", 1, expr="stern", hold="staff"))
    draw_char(c, 750, GY, 1.4, "ahalya", act(f, "kneel", 2, expr="sad"), flip=True)

def s_invisible(c, f, lf, n):
    cam(c, lf, n, (1.3, 1.3), y=(1080, 1080))
    sky(c, "night")
    stars(c, f, 60)
    hut(c, 540, GY, 1.2, 0.6)
    ground(c, GY, (60, 50, 80))
    draw_char(c, 540, GY, 1.0, "ahalya", act(f, "meditate", 1, expr="closed"))
    c.glow(540, 1150, 120, (180, 180, 255), 0.2, 1.0)

def s_redemption(c, f, lf, n):
    t_purified = T.start("be purified only when Prince Rama steps into")
    cam(c, lf, n, (1.2, 1.2), y=(1100, 1100))
    sky(c, "dawn")
    hills(c, 1440, 120, (110, 70, 90), 4, 0.5)
    ground(c, GY, (100, 70, 70))
    draw_char(c, 330, GY, 1.5, "sage", act(f, "bless", 1, expr="neutral", hold="staff"))
    if f >= t_purified:
        k = pop(f, t_purified, 10)
        draw_char(c, 750, GY, 1.4 * k, "rama", act(f, "stand", 2, expr="smile", hold="bow"), flip=True)

def s_solitude(c, f, lf, n):
    cam(c, lf, n, (1.1, 1.1), y=(1120, 1120))
    sky(c, "storm")
    hills(c, 1440, 120, (50, 50, 60), 7, 0.5)
    hut(c, 540, GY, 1.1, 0.6)
    ground(c, GY, (70, 70, 70))
    rain(c, f, 50)
    draw_char(c, 540, GY, 1.0, "ahalya", act(f, "meditate", 1, expr="closed"))

def s_arrive(c, f, lf, n):
    cam(c, lf, n, (1.1, 1.1), y=(1130, 1130))
    sky(c, "day")
    sun(c, 200, 450, 90, f, True, 0.2)
    hills(c, 1440, 120, (90, 150, 100), 5, 0.5)
    ground(c, GY, (140, 110, 70))
    draw_char(c, 300, GY, 1.3, "rama", act(f, "walk", 1, expr="neutral", hold="bow"))
    draw_char(c, 500, GY, 1.2, "lakshmana", act(f, "walk", 2, expr="neutral", hold="bow"))
    draw_char(c, 750, GY, 1.3, "sage", act(f, "walk", 3, expr="neutral", hold="staff"), flip=True)

def s_sees_ahalya(c, f, lf, n):
    t_shining = T.start("her shining like a fire hidden by thick smoke.")
    cam(c, lf, n, (1.2, 1.2), y=(1100, 1100))
    sky(c, "dusk")
    hut(c, 540, GY, 1.1, 0.6)
    ground(c, GY, (100, 80, 80))
    draw_char(c, 330, GY, 1.4, "rama", act(f, "point", 1, expr="shock", hold="bow"))
    draw_char(c, 750, GY, 1.4, "ahalya", act(f, "meditate", 2, expr="closed"), flip=True)
    if f >= t_shining:
        c.glow(750, 1150, 150, (255, 200, 100), 0.6, 1.0)
        sparks(c, 750, 1150, f, t_shining, 15, 5, (255, 220, 150), 160)

def s_welcome(c, f, lf, n):
    cam(c, lf, n, (1.1, 1.1), y=(1130, 1130))
    sky(c, "dawn")
    hills(c, 1440, 120, (130, 90, 100), 4, 0.5)
    ground(c, GY, (130, 90, 80))
    draw_char(c, 330, GY, 1.4, "ahalya", act(f, "namaste", 1, expr="smile"))
    draw_char(c, 750, GY, 1.4, "rama", act(f, "namaste", 2, expr="smile", hold="bow"), flip=True)

def s_restore(c, f, lf, n):
    t_regains = T.start("as she regains her visible form.")
    cam(c, lf, n, (1.3, 1.3), y=(1100, 1100), kicks=[(t_regains, 12)])
    sky(c, "heaven")
    sun(c, W / 2, 600, 120, f, True, 0.2)
    hills(c, 1440, 120, (150, 110, 120), 3, 0.5)
    ground(c, GY, (150, 110, 90))
    draw_char(c, W / 2, GY, 1.6, "ahalya", act(f, "bless" if f >= t_regains else "meditate", 1, expr="smile"))
    if f >= t_regains:
        rays_burst(c, W / 2, 1150, f, 90, None, 20, (255, 240, 180, 60), 0.9, 0.5)
        ring_wave(c, W / 2, 1150, f, t_regains, 500, (255, 230, 150))

def s_outro(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.0), y=(1100, 1100))
    sky(c, "heaven")
    sun(c, W / 2, 600, 150, f, True, 0.2)
    hills(c, 1440, 120, (160, 120, 130), 3, 0.5)
    ground(c, GY, (160, 120, 100))
    draw_char(c, W / 2, GY, 1.6, "ahalya", act(f, "bless", 1, expr="smile"))
    c.text("AHALYA REDEEMED", W / 2, 500, 120, GOLD, INK, 8, scale=pop(f, _starts[12], 12))
    if f >= T.end("Subscribe for a new story every day.") - 40:
        follow_button(c, W / 2, 1750, prog(f, T.end("Subscribe for a new story every day.") - 40, T.total - 10))

FN = dict(
    hook=s_hook, trick=s_trick, s_return=s_s_return, curse_indra=s_curse_indra,
    curse_ahalya=s_curse_ahalya, invisible=s_invisible, redemption=s_redemption,
    solitude=s_solitude, arrive=s_arrive, sees_ahalya=s_sees_ahalya,
    welcome=s_welcome, restore=s_restore, outro=s_outro
)

def render_frame(f):
    c = Canvas()
    name, a, b = shot_at(f)
    lf = f - a
    n = b - a
    FN[name](c, f, lf, n)
    c.vignette(0.35)
    if name in FLASH_SHOTS:
        c.flash(0.8 * max(0.0, 1 - lf / 6.0))
    sub(c, f)
    return c.finish()

def _cues():
    C = [
        (0, "swell", 0.8),
        (T.start("King Indra desires Ahalya"), "chime", 0.8),
        (T.start("The real sage returns"), "thunk", 0.9),
        (T.start("Gautama curses Indra"), "rumble", 0.9),
        (T.start("He then turns to Ahalya"), "whoosh", 0.7),
        (T.start("She must remain unseen"), "bell", 0.8),
        (T.start("Gautama declares she will"), "sparkle", 0.8),
        (T.start("A long age passes"), "drip", 0.7),
        (T.start("Then Rama and Lakshmana"), "whoosh", 0.8),
        (T.start("Rama enters the courtyard"), "chime", 0.8),
        (T.start("Ahalya welcomes the royal guests"), "bell", 0.8),
        (T.start("Her long penance ends"), "swell", 1.0),
        (T.start("Subscribe for a new story every day."), "pop", 0.8)
    ]
    return sorted(C)

CUES = _cues()
MUSIC = dict(style="bells", sa=146.83)
