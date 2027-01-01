"""story.py - The Fire That Saved the Boy and Burned the Aunt in folk2d."""
import math
from folk2d import *
from folk2d.timeline import Timeline

T = Timeline()
GY = 1560

SHOT_DEFS = [
    ("hook", "How did a roaring fire spare"),
    ("hates", "Wicked King Hiranyakashipu hates"),
    ("worships", "Little Prahlada constantly worships"),
    ("angry", "The angry father wants him dead."),
    ("commands", "He commands his fierce sister"),
    ("boon", "Holika holds a special divine boon."),
    ("pyre", "She agrees to help the king."),
    ("flames", "Holika takes the small boy."),
    ("waiting", "They wait for the fire."),
    ("crowd", "Everyone expects the wicked aunt"),
    ("justice", "Yet cosmic justice quickly strikes"),
    ("heat", "Terrible heat rapidly intensifies"),
    ("ash", "Holika turns completely to black ash."),
    ("emerges", "Prahlada walks safely out"),
    ("subscribe", "Subscribe for a new story"),
]

_starts = [0] + [T.start(s) for _, s in SHOT_DEFS[1:]]
SHOTS = [(n, _starts[i], _starts[i + 1] if i + 1 < len(_starts) else T.total) for i, (n, _) in enumerate(SHOT_DEFS)]
FLASH_SHOTS = {"hates", "justice", "ash", "emerges"}

def shot_at(f):
    for n, a, b in SHOTS:
        if a <= f < b: return n, a, b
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

def sub(c, f):
    s, t = T.sub(f)
    if s: c.subtitle(s, t)

# ---------------- Shot Functions ----------------

def s_hook(c, f, lf, n):
    t_burn = T.start("a boy and burn his aunt?")
    cam(c, lf, n, (1.5, 1.5), y=(1100, 1100), kicks=[(t_burn, 12)])
    sky(c, "fire")
    hills(c, 1440, 120, (140, 50, 40), 4, 0.5)
    ground(c, GY, (90, 40, 40))
    for xpos in (320, 540, 760):
        fire(c, xpos, GY - 20, 1.2, f)
    if f < t_burn:
        draw_char(c, 540, GY, 1.6, "prahlad", act(f, "namaste", 1, expr="closed"))
        c.glow(540, 1120, 200, (255, 230, 150), 0.7, 1.0)
    else:
        draw_char(c, 440, GY, 1.6, "prahlad", act(f, "namaste", 1, expr="smile"))
        draw_char(c, 680, GY, 1.6, "demon", act(f, "cry", 2, expr="shock"), flip=True)
        sparks(c, 680, 1150, f, t_burn, 24, 4, (255, 180, 80), 240)

def s_hates(c, f, lf, n):
    t_hate = T.word("Wicked King Hiranyakashipu hates", 3)
    cam(c, lf, n, (1.2, 1.2), y=(1120, 1120), kicks=[(t_hate - _starts[1], 10)])
    sky(c, "storm")
    palace(c, 540, 1320, 0.85, 0.5, (100, 60, 90), (180, 140, 60))
    ground(c, GY, (100, 50, 60))
    draw_char(c, 440, GY, 1.6, "hiranyakashipu", act(f, "hips" if f < t_hate else "shout", 3, hold="sword", expr="stern"))
    draw_char(c, 740, GY, 1.1, "prahlad", act(f, "namaste", 4, expr="closed"), flip=True)
    if f >= t_hate:
        sparks(c, 440, 1100, f, t_hate, 16, 5, (255, 100, 80), 200)

def s_worships(c, f, lf, n):
    t_vish = T.word("Little Prahlada constantly worships", 4)
    cam(c, lf, n, (1.3, 1.3), y=(1110, 1110))
    sky(c, "heaven")
    temple(c, 540, GY, 0.85, 0.7)
    ground(c, GY, (150, 110, 80))
    mandala(c, 540, 900, 320, f, GOLD, 14, 0.85, 0.4)
    draw_char(c, 440, GY, 1.5, "prahlad", act(f, "namaste", 1, expr="smile"))
    if f >= t_vish:
        kp = pop(f, t_vish, 10)
        draw_char(c, 720, GY, 1.4 * kp, "vishnu", act(f, "bless", 2, hold="chakra", expr="smile"), flip=True)
        c.glow(720, 1080, 180, (255, 230, 130), 0.6, 1.0)

def s_angry(c, f, lf, n):
    t_dead = T.word("The angry father wants him", 4)
    cam(c, lf, n, (1.4, 1.4), y=(1100, 1100), kicks=[(t_dead - _starts[3], 12)])
    sky(c, "fire")
    pillar(c, 240, GY, 600, 1.0, 0.8)
    pillar(c, 840, GY, 600, 1.0, 0.8)
    ground(c, GY, (120, 40, 40))
    draw_char(c, 540, GY, 1.7, "hiranyakashipu", act(f, "strike" if f >= t_dead else "raise", 1, hold="sword", expr="stern"))
    if f >= t_dead:
        ring_wave(c, 540, 1150, f, t_dead, 400, (255, 120, 80))
        sparks(c, 540, 1150, f, t_dead, 20, 7, (255, 220, 100), 250)

def s_commands(c, f, lf, n):
    t_cmd = T.word("He commands his fierce sister", 1)
    cam(c, lf, n, (1.1, 1.1), y=(1120, 1120))
    sky(c, "storm")
    palace(c, 540, 1340, 0.8, 0.5, (80, 50, 70), (160, 120, 60))
    ground(c, GY, (90, 50, 60))
    draw_char(c, 360, GY, 1.5, "hiranyakashipu", act(f, "point" if f >= t_cmd else "stand", 2, hold="sword", expr="stern"))
    draw_char(c, 720, GY, 1.5, "demon", act(f, "namaste" if f >= t_cmd else "stand", 5, expr="stern"), flip=True)

def s_boon(c, f, lf, n):
    t_noharm = T.start("Ordinary fire cannot harm")
    cam(c, lf, n, (1.3, 1.3), y=(1110, 1110))
    sky(c, "dusk")
    mandala(c, 540, 1050, 360, f, SAFFRON, 16, 0.8, 0.3)
    ground(c, GY, (110, 60, 70))
    draw_char(c, 540, GY, 1.6, "demon", act(f, "hips" if f < t_noharm else "raise", 6, expr="stern"))
    c.glow(540, 1080, 220, (255, 200, 100), 0.5 + 0.2 * math.sin(f * 0.2), 1.0)
    if f >= t_noharm:
        fire(c, 340, GY, 0.8, f)
        fire(c, 740, GY, 0.8, f)
        sparks(c, 540, 1100, f, t_noharm, 18, 9, (255, 240, 140), 220)

def s_pyre(c, f, lf, n):
    t_build = T.start("She builds a massive wooden")
    cam(c, lf, n, (1.1, 1.1), y=(1120, 1120))
    sky(c, "dusk")
    ground(c, GY, (120, 70, 60))
    for i in range(5):
        c.rrect(440 - i * 15, GY - 40 - i * 35, 640 + i * 15, GY - 10 - i * 35, 8, (120, 70, 40), INK, 3)
    if f < t_build:
        draw_char(c, 380, GY, 1.4, "demon", act(f, "bow", 1, expr="smile"))
        draw_char(c, 700, GY, 1.5, "hiranyakashipu", act(f, "bless", 2, expr="stern"), flip=True)
    else:
        draw_char(c, 360, GY, 1.4, "demon", act(f, "give", 1, hold="torch", expr="stern"))
        draw_char(c, 740, GY, 1.1, "prahlad", act(f, "stand", 3, expr="neutral"), flip=True)

def s_flames(c, f, lf, n):
    t_sit = T.start("She sits inside the roaring")
    cam(c, lf, n, (1.2, 1.2), y=(1110, 1110), kicks=[(t_sit - _starts[7], 8)])
    sky(c, "fire")
    ground(c, GY, (100, 40, 40))
    for i in range(4):
        c.rrect(420, GY - 30 - i * 25, 660, GY - 5 - i * 25, 6, (110, 60, 30), INK, 3)
    if f < t_sit:
        draw_char(c, 440, GY, 1.5, "demon", act(f, "walk", 1, expr="stern"))
        draw_char(c, 620, GY, 1.1, "prahlad", act(f, "walk", 2, expr="closed"))
    else:
        draw_char(c, 540, GY - 80, 1.4, "demon", act(f, "sit", 1, expr="stern"))
        draw_char(c, 540, GY - 80, 1.0, "prahlad", act(f, "kneel", 2, expr="closed"))
        fire(c, 420, GY, 1.1, f)
        fire(c, 660, GY, 1.1, f)
        sparks(c, 540, 1200, f, t_sit, 20, 3, (255, 190, 80), 220)

def s_waiting(c, f, lf, n):
    t_leap = T.start("Blazing red tongues leap")
    cam(c, lf, n, (1.2, 1.2), y=(1100, 1100), kicks=[(t_leap - _starts[8], 10)])
    sky(c, "fire")
    ground(c, GY, (90, 40, 40))
    flame_sz = 1.0 if f < t_leap else 1.6
    fire(c, 360, GY, flame_sz, f)
    fire(c, 540, GY, flame_sz * 1.1, f + 10)
    fire(c, 720, GY, flame_sz, f + 20)
    draw_char(c, 500, GY - 70, 1.35, "demon", act(f, "sit", 4, expr="stern"))
    draw_char(c, 580, GY - 70, 0.95, "prahlad", act(f, "meditate", 5, expr="smile"))
    if f >= t_leap:
        sparks(c, 540, 1050, f, t_leap, 24, 7, (255, 230, 100), 280)

def s_crowd(c, f, lf, n):
    t_bright = T.start("The dark night turns very")
    cam(c, lf, n, (1.0, 1.0), y=(1120, 1120))
    sky(c, "night" if f < t_bright else "fire")
    ground(c, GY, (80, 40, 50))
    crowd(c, GY - 10, f, 8, -100, W + 100, 0.8, 5, ((130, 40, 50), (60, 50, 100), (160, 100, 40)))
    fire(c, 540, GY, 1.5, f)
    draw_char(c, 240, GY, 1.3, "hiranyakashipu", act(f, "hips" if f < t_bright else "shout", 1, expr="stern"))
    draw_char(c, 840, GY, 1.2, "villager", act(f, "point" if f >= t_bright else "stand", 2, expr="shock"), flip=True)
    if f >= t_bright:
        rays_burst(c, 540, 1150, f, 60, None, 16, (255, 210, 110, 60), 0.9, 0.5)

def s_justice(c, f, lf, n):
    t_magic = T.start("The protective magic fails")
    cam(c, lf, n, (1.3, 1.3), y=(1090, 1090), kicks=[(0, 12), (t_magic - _starts[10], 14)])
    sky(c, "storm")
    lightning(c, 540, 50, 950, f, _starts[10], 3)
    ground(c, GY, (80, 40, 50))
    fire(c, 400, GY, 1.3, f)
    fire(c, 680, GY, 1.3, f)
    draw_char(c, 440, GY - 50, 1.3, "demon", act(f, "cry", 3, expr="shock"))
    draw_char(c, 640, GY - 50, 1.1, "prahlad", act(f, "namaste", 2, expr="smile"), flip=True)
    c.glow(640, 1100, 200, (255, 230, 150), 0.8, 1.0)
    mandala(c, 640, 1100, 280, f, GOLD, 14, 0.9, 0.3)
    if f >= t_magic:
        ring_wave(c, 440, 1120, f, t_magic, 450, (255, 80, 60))
        sparks(c, 440, 1120, f, t_magic, 26, 8, (255, 120, 80), 260)

def s_heat(c, f, lf, n):
    t_useless = T.start("Her boon becomes totally")
    cam(c, lf, n, (1.35, 1.35), y=(1100, 1100), kicks=[(t_useless - _starts[11], 12)])
    sky(c, "fire")
    ground(c, GY, (70, 30, 40))
    for xpos in (340, 540, 740):
        fire(c, xpos, GY, 1.5, f)
    draw_char(c, 440, GY - 40, 1.35, "demon", act(f, "cry", 1, expr="shock"))
    draw_char(c, 640, GY - 40, 1.1, "prahlad", act(f, "bless" if f >= t_useless else "namaste", 2, expr="smile"), flip=True)
    c.glow(640, 1100, 220, (255, 240, 160), 0.85, 1.0)
    sparks(c, 440, 1120, f, _starts[11], 18, 4, (255, 140, 60), 240)
    if f >= t_useless:
        sparks(c, 440, 1120, f, t_useless, 30, 6, (255, 60, 40), 300)

def s_ash(c, f, lf, n):
    cam(c, lf, n, (1.25, 1.25), y=(1120, 1120), kicks=[(0, 10)])
    sky(c, "dusk")
    ground(c, GY, (80, 50, 60))
    # Ash mound
    c.ell(420, GY - 10, 130, 40, (30, 30, 35), INK, 3)
    sparks(c, 420, GY - 30, f, _starts[12], 20, 2, (80, 80, 90), 160)
    draw_char(c, 660, GY, 1.25, "prahlad", act(f, "stand", 1, expr="smile"), flip=True)
    c.glow(660, 1140, 200, (255, 230, 150), 0.7, 1.0)
    mandala(c, 660, 1140, 300, f, GOLD, 12, 0.9, 0.25)

def s_emerges(c, f, lf, n):
    t_smiles = T.start("He smiles at the crowd.")
    cam(c, lf, n, (1.1, 1.1), y=(1130, 1130))
    sky(c, "dawn")
    sun(c, 540, 550, 120, f, True, 0.25)
    hills(c, 1440, 110, (180, 90, 120), 4, 0.4)
    ground(c, GY, (160, 110, 80))
    p = prog(f, _starts[13], T.end("Prahlada walks safely out of embers."))
    px = lerp(320, 540, ease_out(p))
    draw_char(c, px, GY, 1.35, "prahlad", act(f, "walk" if f < t_smiles else "bless", 1, expr="smile"))
    c.glow(px, 1120, 180, (255, 230, 140), 0.6, 1.0)
    draw_char(c, 840, GY, 1.15, "villager", act(f, "namaste", 2, expr="smile"), flip=True)
    draw_char(c, 960, GY, 0.8, "child", act(f, "namaste", 3, expr="smile"), flip=True)

def s_subscribe(c, f, lf, n):
    cam(c, lf, n, (1.1, 1.1), y=(1110, 1110))
    sky(c, "heaven")
    sun(c, 540, 600, 160, f, True, 0.2)
    temple(c, 540, GY, 0.95, 0.7)
    ground(c, GY, (150, 110, 80))
    mandala(c, 540, 1050, 420, f, GOLD, 16, 0.9, 0.3)
    rays_burst(c, 540, 1050, f, 80, None, 18, (255, 240, 160, 50), 0.9, 0.5)
    draw_char(c, 380, GY, 1.3, "prahlad", act(f, "namaste", 1, expr="smile"))
    draw_char(c, 700, GY, 1.4, "vishnu", act(f, "bless", 2, hold="chakra", expr="smile"), flip=True)
    btn_start = _starts[14] + 15
    if f >= btn_start:
        follow_button(c, W / 2, 1720, prog(f, btn_start, btn_start + 18))

FN = dict(
    hook=s_hook,
    hates=s_hates,
    worships=s_worships,
    angry=s_angry,
    commands=s_commands,
    boon=s_boon,
    pyre=s_pyre,
    flames=s_flames,
    waiting=s_waiting,
    crowd=s_crowd,
    justice=s_justice,
    heat=s_heat,
    ash=s_ash,
    emerges=s_emerges,
    subscribe=s_subscribe,
)

def render_frame(f):
    c = Canvas()
    name, a, b = shot_at(f)
    lf = f - a
    n = b - a
    FN[name](c, f, lf, n)
    c.vignette(0.35)
    if name in FLASH_SHOTS:
        c.flash(0.75 * max(0.0, 1 - lf / 6.0))
    sub(c, f)
    return c.finish()

# ---------------- Sound ----------------

def _cues():
    C = [
        (0, "swell", 0.8),
        (T.start("a boy and burn his aunt?"), "thunk", 0.9),
        (T.start("Wicked King Hiranyakashipu hates"), "rumble", 0.9),
        (T.word("Wicked King Hiranyakashipu hates", 3), "thunk", 0.9),
        (T.start("Little Prahlada constantly worships"), "chime", 0.8),
        (T.word("Little Prahlada constantly worships", 4), "sparkle", 0.9),
        (T.start("The angry father wants him dead."), "slice", 0.9),
        (T.start("He commands his fierce sister"), "dhol", 0.8),
        (T.start("Holika holds a special divine boon."), "bell", 0.8),
        (T.start("Ordinary fire cannot harm"), "swell", 0.8),
        (T.start("She agrees to help the king."), "click", 0.7),
        (T.start("She builds a massive wooden pyre."), "thunk", 0.8),
        (T.start("Holika takes the small boy."), "heart", 0.8),
        (T.start("She sits inside the roaring flames."), "rumble", 0.9),
        (T.start("They wait for the fire."), "dhol", 0.8),
        (T.start("Blazing red tongues leap very high."), "riser", 0.9),
        (T.start("Everyone expects the wicked aunt to live."), "heart", 0.8),
        (T.start("The dark night turns very bright."), "swell", 0.8),
        (T.start("Yet cosmic justice quickly strikes her."), "thunk", 1.0),
        (T.start("The protective magic fails completely now."), "whoosh", 0.9),
        (T.start("Terrible heat rapidly intensifies around them."), "rumble", 1.0),
        (T.start("Her boon becomes totally useless."), "slice", 0.9),
        (T.start("Holika turns completely to black ash."), "thunk", 1.0),
        (T.start("Prahlada walks safely out of embers."), "chime", 0.9),
        (T.start("He smiles at the crowd."), "sparkle", 0.8),
        (T.start("Subscribe for a new story every day."), "bell", 0.9),
    ]
    return sorted(C)

CUES = _cues()
MUSIC = dict(style="bells", sa=146.83)
