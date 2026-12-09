"""story.py - The legend of Kannagi burning Madurai, timed to narration phrases."""
import math
from folk2d import *
from folk2d.timeline import Timeline

T = Timeline()
GY = 1560

SHOT_DEFS = [
    ("intro", "A grieving woman destroys"),
    ("market", "In ancient Madurai"),
    ("frame_up", "But the royal goldsmith"),
    ("execution", "Without a trial"),
    ("wrath_rises", "When the news reaches"),
    ("court_confront", "She marches straight into"),
    ("anklet_shatter", "Before the assembly"),
    ("king_perishes", "The King turns pale"),
    ("city_burns", "Yet Kannagi"),
    ("moral", "Power without justice"),
]

_starts = [0] + [T.start(s) for _, s in SHOT_DEFS[1:]]
SHOTS = [(n, _starts[i], _starts[i + 1] if i + 1 < len(_starts) else T.total) for i, (n, _) in enumerate(SHOT_DEFS)]
FLASH_SHOTS = {"execution", "court_confront", "anklet_shatter", "city_burns"}

def shot_at(f):
    for n, a, b in SHOTS:
        if a <= f < b: return n, a, b
    return SHOTS[-1]

def cam(c, lf, n, z=(1.0, 1.0), x=(W / 2, W / 2), y=(1130, 1130), roll=0.0, kicks=()):
    p = smooth(lf / max(1, n)); creep = lf * 0.0003
    kx = ky = 0.0
    for f0, amp in kicks:
        d = lf - f0
        if 0 <= d < 10:
            kx += amp * math.sin(d * 2.2) * (1 - d / 10)
            ky += amp * 0.6 * math.cos(d * 2.9) * (1 - d / 10)
    c.set_cam(lerp(x[0], x[1], p) + kx, lerp(y[0], y[1], p) + ky, lerp(z[0], z[1], p) + creep, roll)

def pop(f, f0, dur=9):
    return back(prog(f, f0, f0 + dur))

def title(c, s, f, f0, y=650, size=110, col=GOLD, hold=None):
    if f < f0: return
    a = 1.0 if hold is None else clamp(1 - (f - f0 - hold) / 12)
    if a > 0:
        c.text(s, W / 2, y, size, col, INK, 8, scale=max(0.01, pop(f, f0)), alpha=a)

def talk(f, a, b):
    return 0.5 * abs(math.sin(f * 0.6)) if a <= f < b else 0.0

def sub(c, f):
    s, t = T.sub(f)
    if s: c.subtitle(s, t)

# ----------------- Shot Renderers -----------------

def s_intro(c, f, lf, n):
    t_ruby = T.start("with nothing in her hands")
    cam(c, lf, n, (1.05, 1.2), y=(1100, 1080))
    sky(c, "fire" if f >= t_ruby else "storm")
    hills(c, 1440, 120, (60, 24, 34), 2, 0.45)
    temple(c, 540, 1340, 0.8, 0.5)
    ground(c, GY, (70, 30, 36))
    if f >= t_ruby:
        fire(c, 160, GY, 0.8, f)
        fire(c, 920, GY, 0.8, f)
    draw_char(c, 540, GY, 1.5, "woman", act(f, "stand" if f < t_ruby else "raise", 1, expr="stern"))
    if f >= t_ruby:
        # Glowing ruby in hand
        c.glow(580, 1140, 90, (255, 60, 60), 0.8, 1.0)
        c.dots([(580, 1140)], 14, CRIMSON)
        sparks(c, 580, 1140, f, t_ruby, 18, 4, (255, 100, 100), 160)
        title(c, "ONE RUBY", f, t_ruby + 4, 620, 120, (255, 140, 140), hold=45)

def s_market(c, f, lf, n):
    t_k = T.start("a poor merchant named Kovalan")
    t_ank = T.start("his wife's gold anklet")
    cam(c, lf, n, (1.0, 1.12), x=(540, 500))
    sky(c, "dawn")
    palace(c, 880, 1320, 0.7, 0.5)
    hills(c, 1440, 100, (140, 90, 110), 3, 0.45)
    ground(c, GY, (160, 110, 80))
    tree(c, 120, GY, 1.1, 0.9)
    # Kovalan
    draw_char(c, 380, GY, 1.35, "devotee", act(f, "give" if f >= t_ank else "walk", 2, hold="pot" if f < t_ank else "bowl", expr="sad"))
    # Merchant / townsperson
    draw_char(c, 740, GY, 1.3, "villager", act(f, "stand", 3, expr="neutral"), flip=True)
    if f < t_k:
        title(c, "MADURAI", f, _starts[1] + 4, 620, 130, GOLD, hold=35)
    elif f >= t_ank:
        c.glow(490, 1280, 70, (255, 215, 0), 0.8, 1.0)
        sparks(c, 490, 1280, f, t_ank, 12, 3, GOLD, 120)
        title(c, "GOLD ANKLET", f, t_ank + 4, 620, 110, GOLD, hold=40)

def s_frame_up(c, f, lf, n):
    t_stole = T.start("claiming he stole")
    cam(c, lf, n, (1.05, 1.18), x=(540, 580))
    sky(c, "dusk")
    palace(c, 300, 1300, 0.6, 0.45)
    hills(c, 1440, 110, (110, 60, 80), 4, 0.5)
    ground(c, GY, (130, 80, 70))
    # Royal goldsmith scheming
    draw_char(c, 680, GY, 1.45, "tyrant", act(f, "point" if f >= t_stole else "think", 5, expr="stern", mouth=talk(f, t_stole, T.end("claiming he stole"))), flip=True)
    # Kovalan trapped
    draw_char(c, 340, GY, 1.35, "devotee", act(f, "plead", 6, expr="shock"))
    title(c, "FRAMED", f, _starts[2] + 4, 620, 120, (255, 120, 120), hold=40)

def s_execution(c, f, lf, n):
    t_ord = T.start("the Pandyan King orders")
    cam(c, lf, n, (1.1, 1.25), y=(1130, 1100), kicks=[(t_ord - _starts[3] + 10, 14)])
    sky(c, "storm")
    rain(c, f, 60)
    hills(c, 1440, 120, (50, 30, 50), 7, 0.4)
    pillar(c, 200, 1150, 400, 1.0, 0.8)
    ground(c, GY, (70, 40, 50))
    # Guard / executioner
    draw_char(c, 660, GY, 1.45, "warrior", act(f, "strike" if f >= t_ord else "stand", 7, hold="sword", expr="stern"), flip=True)
    # Kovalan condemned
    draw_char(c, 380, GY, 1.3, "devotee", act(f, "kneel", 8, expr="sad"))
    if f >= t_ord:
        sparks(c, 520, 1250, f, t_ord + 10, 24, 8, (255, 80, 80), 220)
        ring_wave(c, 520, 1250, f, t_ord + 10, 360, (255, 70, 70))
        title(c, "EXECUTION", f, t_ord + 4, 620, 120, (255, 100, 100), hold=50)

def s_wrath_rises(c, f, lf, n):
    t_fury = T.start("Kannagi, grief turns into fury")
    cam(c, lf, n, (1.1, 1.28), y=(1120, 1080))
    sky(c, "fire" if f >= t_fury else "dusk")
    hills(c, 1430, 110, (80, 35, 50), 5, 0.45)
    hut(c, 240, GY, 1.0, 0.8)
    ground(c, GY, (100, 50, 60))
    # Messenger
    draw_char(c, 240, GY, 1.2, "villager", act(f, "shout" if f < t_fury else "namaste", 9, expr="shock"))
    # Kannagi: grief to rage
    draw_char(c, 660, GY, 1.5, "woman", act(f, "shout" if f >= t_fury else "cry", 10, expr="stern" if f >= t_fury else "sad"), flip=True)
    if f >= t_fury:
        c.glow(660, 1080, 240, (255, 60, 40), 0.7, 1.0)
        rays_burst(c, 660, 1120, f, 60, None, 16, (255, 90, 60, 50), 0.9, 0.5)
        title(c, "FURY", f, t_fury + 4, 620, 140, (255, 90, 80), hold=45)

def s_court_confront(c, f, lf, n):
    t_tears = T.start("tears streaking her face")
    cam(c, lf, n, (1.05, 1.2), x=(540, 500))
    sky(c, "night")
    # Madurai Royal Court
    pillar(c, 160, 1120, 420, 1.0, 0.7)
    pillar(c, 920, 1120, 420, 1.0, 0.7)
    throne(c, 780, GY, 1.3, 0.9)
    ground(c, GY, (90, 60, 80))
    # Pandyan King on throne
    draw_char(c, 780, GY, 1.45, "king", act(f, "sit", 11, expr="stern", mouth=talk(f, _starts[5], t_tears)), flip=True)
    # Queen beside him
    draw_char(c, 960, GY, 1.25, "queen", act(f, "stand", 12, expr="neutral"), flip=True)
    # Kannagi marches in demanding justice
    draw_char(c, 320, GY, 1.5, "woman", act(f, "point" if f >= t_tears else "walk", 13, expr="stern"))
    title(c, "JUSTICE", f, t_tears + 4, 620, 130, GOLD, hold=50)

def s_anklet_shatter(c, f, lf, n):
    t_rubies = T.start("Out spill fiery red rubies")
    cam(c, lf, n, (1.15, 1.35), y=(1130, 1090), kicks=[(_starts[6] + 12, 16)])
    sky(c, "fire" if f >= t_rubies else "storm")
    pillar(c, 180, 1120, 420, 1.0, 0.8)
    ground(c, GY, (80, 40, 60))
    # Kannagi shattering the anklet
    draw_char(c, 360, GY, 1.5, "woman", act(f, "strike" if f < t_rubies else "raise", 14, expr="stern"))
    # King watching in shock
    draw_char(c, 760, GY, 1.35, "king", act(f, "shout" if f >= t_rubies else "stand", 15, expr="shock"), flip=True)
    # Shattering anklet effect
    sparks(c, 540, 1380, f, _starts[6] + 10, 26, 12, GOLD, 260)
    if f >= t_rubies:
        ring_wave(c, 540, 1380, f, t_rubies, 500, (255, 60, 60))
        # Fiery red rubies bouncing across floor
        for i, rx in enumerate((460, 500, 540, 580, 620, 660)):
            c.glow(rx, 1420 + (i % 3) * 15, 60, (255, 40, 40), 0.8, 1.0)
            c.dots([(rx, 1420 + (i % 3) * 15)], 10, CRIMSON)
        title(c, "RUBIES, NOT PEARLS", f, t_rubies + 4, 620, 90, (255, 100, 100), hold=55)

def s_king_perishes(c, f, lf, n):
    t_fall = T.start("the King collapses from")
    t_queen = T.start("The Queen perishes by his side")
    cam(c, lf, n, (1.1, 1.25), kicks=[(t_fall - _starts[7] + 6, 15)])
    sky(c, "storm")
    throne(c, 680, GY, 1.2, 0.85)
    ground(c, GY, (70, 36, 50))
    # King collapsing and dying
    if f < t_fall:
        draw_char(c, 680, GY, 1.45, "king", act(f, "cry", 16, expr="shock"), flip=True)
    else:
        draw_char(c, 620, GY, 1.3, "king", act(f, "bow", 16, expr="closed"), flip=True)
    # Queen perishing
    draw_char(c, 860, GY, 1.25, "queen", act(f, "bow" if f >= t_queen else "cry", 17, expr="shock" if f < t_queen else "closed"), flip=True)
    # Kannagi standing tall
    draw_char(c, 280, GY, 1.5, "woman", act(f, "stand", 18, expr="stern"))
    if f >= t_fall:
        title(c, "THE KING FALLS", f, t_fall + 4, 620, 100, (255, 120, 120), hold=45)

def s_city_burns(c, f, lf, n):
    t_hurls = T.start("hurls it at the city")
    t_curse = T.start("and curses Madurai to burn")
    cam(c, lf, n, (1.08, 1.3), y=(1130, 1090), kicks=[(t_curse - _starts[8], 18)])
    sky(c, "fire")
    hills(c, 1430, 130, (70, 20, 25), 8, 0.45)
    palace(c, 760, 1320, 0.85, 0.5, (90, 40, 40), (255, 140, 40))
    ground(c, GY, (80, 28, 30))
    for fx in (120, 520, 880, 1040):
        fire(c, fx, GY, 1.1 if f >= t_curse else 0.6, f)
    # Kannagi invoking Agni's wrath
    draw_char(c, 340, GY, 1.6, "woman", act(f, "shout" if f >= t_curse else "raise", 19, expr="stern"))
    if f >= t_hurls:
        c.glow(340, 1100, 320, (255, 80, 40), 0.75, 1.0)
        rays_burst(c, 340, 1120, f, 80, None, 18, (255, 120, 50, 60), 0.9, 0.6)
    if f >= t_curse:
        ring_wave(c, 540, 1280, f, t_curse, 700, (255, 140, 50))
        title(c, "MADURAI IN ASHES", f, t_curse + 4, 620, 95, (255, 160, 80), hold=40)

def s_moral(c, f, lf, n):
    t_fire = T.start("turns even the innocent")
    cam(c, lf, n, (1.0, 1.15), y=(1110, 1130))
    sky(c, "fire" if f < t_fire else "dusk")
    mandala(c, W / 2, 1120, 460, f, (255, 180, 80), 16, 0.9, 0.3)
    hills(c, 1440, 110, (70, 30, 40), 4, 0.5)
    ground(c, GY, (80, 40, 50))
    draw_char(c, W / 2, GY, 1.55, "woman", act(f, "bless" if f >= t_fire else "stand", 20, expr="stern"))
    title(c, "JUSTICE", f, _starts[9] + 4, 620, 140, GOLD, hold=None)
    if f >= t_fire:
        rays_burst(c, W / 2, 1100, f, 90, None, 20, (255, 200, 120, 50), 0.9, 0.5)

FN = dict(
    intro=s_intro,
    market=s_market,
    frame_up=s_frame_up,
    execution=s_execution,
    wrath_rises=s_wrath_rises,
    court_confront=s_court_confront,
    anklet_shatter=s_anklet_shatter,
    king_perishes=s_king_perishes,
    city_burns=s_city_burns,
    moral=s_moral,
)

def render_frame(f):
    c = Canvas()
    name, a, b = shot_at(f)
    lf = f - a
    n = b - a
    FN[name](c, f, lf, n)
    c.vignette(0.4)
    if name in FLASH_SHOTS:
        c.flash(0.8 * max(0.0, 1.0 - lf / 7.0))
    sub(c, f)
    return c.finish()

# ----------------- Audio Cues -----------------

def _cues():
    C = [
        (0, "swell", 0.8),
        (T.start("with nothing in her hands"), "sparkle", 0.9),
        (T.start("In ancient Madurai"), "bell", 0.8),
        (T.start("a poor merchant named Kovalan"), "chime", 0.7),
        (T.start("his wife's gold anklet"), "pop", 0.8),
        (T.start("But the royal goldsmith"), "thunk", 0.8),
        (T.start("claiming he stole"), "whoosh", 0.7),
        (T.start("Without a trial"), "rumble", 0.9),
        (T.start("the Pandyan King orders"), "slice", 1.0),
        (T.start("When the news reaches"), "heart", 0.9),
        (T.start("Kannagi, grief turns into fury"), "riser", 0.9),
        (T.start("She marches straight into"), "dhol", 0.9),
        (T.start("tears streaking her face"), "whoosh", 0.8),
        (T.start("Before the assembly"), "rumble", 0.9),
        (T.start("Out spill fiery red rubies"), "thunk", 1.0),
        (T.start("Out spill fiery red rubies") + 4, "sparkle", 0.9),
        (T.start("The King turns pale"), "heart", 0.9),
        (T.start("the Queenâs stolen anklet"), "chime", 0.8),
        (T.start("Realizing he murdered"), "rumble", 0.8),
        (T.start("the King collapses from"), "thunk", 1.0),
        (T.start("The Queen perishes by his side"), "bell", 0.9),
        (T.start("Yet Kannagiâs wrath is unquenched"), "riser", 0.9),
        (T.start("She twists off her left breast"), "dhol", 1.0),
        (T.start("hurls it at the city"), "whoosh", 1.0),
        (T.start("and curses Madurai to burn"), "rumble", 1.0),
        (T.start("Power without justice"), "swell", 0.9),
        (T.start("turns even the innocent"), "bell", 0.9),
    ]
    return sorted(C)

CUES = _cues()
MUSIC = dict(style="bells", sa=146.83)
