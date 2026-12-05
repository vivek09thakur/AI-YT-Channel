"""story.py - Why Krishna Tied Draupadi's Bleeding Finger.
Kalamkari-inspired mythological narrative with vibrant folk aesthetics."""
import math
from folk2d import *
from folk2d.timeline import Timeline

T = Timeline()
GY = 1560

SHOT_DEFS = [
    ("intro", "A single strand of cotton once saved"),
    ("ceremony", "During a royal ceremony"),
    ("chakra", "Krishna hurls his razor-sharp Sudarshana Chakra"),
    ("cut", "But as the cosmic blade returns"),
    ("panic", "Queens and courtiers freeze in shock"),
    ("draupadi", "Only Draupadi does not hesitate"),
    ("wrap", "She runs forward and tightly wraps"),
    ("promise", "Krishna looks down at"),
    ("court", "Years later"),
    ("miracle", "And from that single selfless scrap"),
]

_starts = [0] + [T.start(s) for _, s in SHOT_DEFS[1:]]
SHOTS = [(n, _starts[i], _starts[i + 1] if i + 1 < len(_starts) else T.total) for i, (n, _) in enumerate(SHOT_DEFS)]
FLASH_SHOTS = {"chakra", "cut", "draupadi", "court", "miracle"}

def shot_at(f):
    for n, a, b in SHOTS:
        if a <= f < b: return n, a, b
    return SHOTS[-1]

def cam(c, lf, n, z=(1.0, 1.0), x=(W / 2, W / 2), y=(1130, 1130), roll=0.0, kicks=()):
    p = smooth(lf / max(1, n)); creep = lf * 0.0003
    kx = ky = 0.0
    for f0, amp in kicks:
        d = lf - f0
        if 0 <= d < 9:
            kx += amp * math.sin(d * 2.4) * (1 - d / 9)
            ky += amp * 0.6 * math.cos(d * 3.1) * (1 - d / 9)
    c.set_cam(lerp(x[0], x[1], p) + kx, lerp(y[0], y[1], p) + ky, lerp(z[0], z[1], p) + creep, roll)

def pop(f, f0, dur=9):
    return back(prog(f, f0, f0 + dur))

def title(c, s, f, f0, y=680, size=110, col=GOLD, hold=None):
    if f < f0: return
    a = 1.0 if hold is None else clamp(1 - (f - f0 - hold) / 12)
    if a > 0:
        c.text(s, W / 2, y, size, col, INK, 8, scale=max(0.01, pop(f, f0)), alpha=a)

def talk(f, a, b):
    return 0.5 * abs(math.sin(f * 0.6)) if a <= f < b else 0.0

def sub(c, f):
    s, t = T.sub(f)
    if s: c.subtitle(s, t)

# ---------------- Shot renderers ----------------

def s_intro(c, f, lf, n):
    cam(c, lf, n, (1.05, 1.15), y=(1150, 1100))
    sky(c, "night"); stars(c, f, 60); moon(c, 880, 520, 70)
    hills(c, 1450, 100, (60, 40, 80), 4, 0.45); ground(c, GY, (70, 45, 60))
    mandala(c, W / 2, 1120, 460, f, GOLD, 16, 0.85, 0.25)
    rays_burst(c, W / 2, 1120, f, 90, None, 16, (255, 230, 160, 45), 0.9, 0.4)
    draw_char(c, 360, GY, 1.45, "krishna", act(f, "bless", 1, expr="smile"))
    draw_char(c, 720, GY, 1.35, "draupadi", act(f, "namaste", 2, expr="smile"), flip=True)
    t_q = T.start("a queen from supreme humiliation")
    if f >= t_q:
        c.glow(540, 1200, 240, (255, 215, 120), 0.7, 1.0)
        sparks(c, 540, 1200, f, t_q, 20, 8, GOLD, 260)
    title(c, "SACRED THREAD", f, _starts[0] + 6, 620, 115, GOLD, hold=50)

def s_ceremony(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.08), x=(W / 2, 520), y=(1130, 1120))
    sky(c, "dawn"); sun(c, 850, 580, 110, f, True, 0.3)
    palace(c, 540, 1340, 0.95, 0.5, (170, 120, 140), GOLD); ground(c, GY, (160, 110, 80))
    flag(c, 160, GY, 1.0, f, 0.9); flag(c, 920, GY, 1.0, f, 0.9)
    draw_char(c, 240, GY, 1.3, "king", act(f, "sit", 5, expr="neutral"))
    draw_char(c, 540, GY, 1.45, "krishna", act(f, "stand", 1, expr="stern", hold="lotus"))
    draw_char(c, 840, GY, 1.35, "tyrant", act(f, "shout", 6, expr="stern"), flip=True)
    title(c, "RAJASUYA", f, _starts[1] + 4, 600, 120, (255, 225, 140), hold=40)

def s_chakra(c, f, lf, n):
    t_sh = T.start("decapitating the tyrant Shishupala")
    cam(c, lf, n, (1.1, 1.25), y=(1120, 1080), kicks=[(t_sh - _starts[2], 14)])
    sky(c, "fire"); fire(c, 180, GY, 0.6, f); fire(c, 900, GY, 0.6, f)
    ground(c, GY, (90, 40, 50))
    draw_char(c, 280, GY, 1.45, "krishna", act(f, "strike", 1, hold="chakra", expr="stern"))
    draw_char(c, 850, GY, 1.3, "tyrant", act(f, "shout" if f < t_sh else "cry", 3, hold="sword", expr="shock"), flip=True)
    q = ease_out(prog(f, _starts[2] + 10, t_sh))
    cx = lerp(380, 820, q); cy = lerp(1180, 1120, q) - 80 * math.sin(q * math.pi)
    c.glow(cx, cy, 140, (255, 240, 140), 0.9, 1.0)
    mandala(c, cx, cy, 90, f * 3, GOLD, 12, 1.0, 1.2)
    if f >= t_sh:
        sparks(c, 820, 1120, f, t_sh, 26, 12, (255, 190, 80), 300)
        ring_wave(c, 820, 1120, f, t_sh, 550, (255, 210, 120))
        title(c, "SUDARSHANA", f, _starts[2] + 4, 610, 120, GOLD, hold=45)

def s_cut(c, f, lf, n):
    t_clip = T.start("it clips Krishna's own index finger")
    t_bld = T.start("Divine blood begins to spill")
    cam(c, lf, n, (1.3, 1.45), x=(540, 500), y=(1100, 1080), kicks=[(t_clip - _starts[3], 12)])
    sky(c, "dusk"); stars(c, f, 30, ymax=600); ground(c, GY, (100, 60, 70))
    draw_char(c, 480, GY, 1.6, "krishna", act(f, "stand" if f < t_clip else "hold", 1, expr="shock" if f < t_bld else "neutral"))
    if f >= t_clip:
        c.glow(570, 1150, 120, (255, 90, 90), 0.8, 1.0)
        sparks(c, 570, 1150, f, t_clip, 16, 4, CRIMSON, 180)
    if f >= t_bld:
        for i in range(4):
            by = 1170 + ((f * 5 + i * 28) % 110)
            c.ell(570 + (i % 2) * 6, by, 7, 12, CRIMSON, INK, 2)
        title(c, "DIVINE BLOOD", f, t_bld + 2, 620, 100, (255, 120, 120), hold=40)

def s_panic(c, f, lf, n):
    t_aid = T.start("rare ointments, and silk bandages")
    cam(c, lf, n, (1.05, 1.15), x=(W / 2, 580), y=(1130, 1120))
    sky(c, "day"); hills(c, 1420, 90, (140, 90, 110), 5, 0.45); ground(c, GY, (150, 110, 80))
    palace(c, 540, 1320, 0.8, 0.5)
    draw_char(c, 240, GY, 1.35, "queen", act(f, "shout", 4, expr="shock"))
    draw_char(c, 500, GY, 1.45, "krishna", act(f, "stand", 1, expr="neutral"))
    draw_char(c, 780, GY, 1.25, "woman", act(f, "run", 7, hold="bowl", expr="shock"), flip=True)
    draw_char(c, 960, GY, 1.15, "girl", act(f, "run", 8, hold="scroll", expr="shock"), flip=True)
    if f >= t_aid:
        title(c, "CONFUSION", f, _starts[4] + 4, 600, 115, (255, 210, 150), hold=45)

def s_draupadi(c, f, lf, n):
    t_tear = T.start("she tears a piece of fine fabric straight from")
    t_hem = T.start("the hem of her own beloved royal saree")
    cam(c, lf, n, (1.15, 1.3), x=(W / 2, 540), y=(1120, 1100))
    sky(c, "dawn"); sun(c, 840, 560, 120, f, True, 0.25)
    hills(c, 1440, 100, (160, 80, 110), 4, 0.45); ground(c, GY, (140, 90, 80))
    draw_char(c, 360, GY, 1.5, "draupadi", act(f, "stand" if f < t_tear else "give", 2, expr="stern"))
    draw_char(c, 760, GY, 1.45, "krishna", act(f, "stand", 1, expr="smile"), flip=True)
    if f >= t_tear:
        sparks(c, 430, 1260, f, t_tear, 22, 6, SAFFRON, 220)
        c.glow(430, 1260, 140, SAFFRON, 0.7, 1.0)
        c.line([(390, 1330), (450, 1260), (480, 1280)], SAFFRON, 8)
        title(c, "PURE DEVOTION", f, t_tear + 4, 610, 100, GOLD, hold=50)

def s_wrap(c, f, lf, n):
    t_frayed = T.start("the frayed cloth around his bleeding hand")
    cam(c, lf, n, (1.25, 1.4), x=(540, 510), y=(1110, 1090))
    sky(c, "dream"); ground(c, GY, (120, 70, 90))
    mandala(c, 540, 1140, 360, f, GOLD, 14, 0.8, 0.2)
    draw_char(c, 400, GY, 1.5, "draupadi", act(f, "kneel", 2, expr="sad"))
    draw_char(c, 660, GY, 1.55, "krishna", act(f, "bless", 1, expr="smile"), flip=True)
    c.glow(530, 1230, 150, (255, 230, 160), 0.75, 1.0)
    swirl(c, 530, 1230, f, 1.1, 1.0, SAFFRON)
    if f >= t_frayed:
        sparks(c, 530, 1230, f, t_frayed, 18, 9, GOLD, 200)
        title(c, "THE KNOT", f, _starts[6] + 4, 620, 120, (255, 240, 190), hold=45)

def s_promise(c, f, lf, n):
    t_sister = T.start('"You have paid a debt of cloth, sister.')
    t_thread = T.start('"thread by thread."')
    cam(c, lf, n, (1.1, 1.22), x=(500, 540), y=(1120, 1100))
    sky(c, "heaven"); stars(c, f, 70, ymax=600)
    mandala(c, 420, 1080, 480, f, GOLD, 16, 0.9, 0.3)
    rays_burst(c, 420, 1080, f, 90, None, 18, (255, 235, 160, 50), 0.9, 0.5)
    hills(c, 1450, 100, (80, 60, 120), 4, 0.4); ground(c, GY, (100, 70, 100))
    draw_char(c, 420, GY, 1.6, "krishna", act(f, "bless", 1, expr="smile", mouth=talk(f, t_sister, T.end('"thread by thread."'))))
    draw_char(c, 780, GY, 1.35, "draupadi", act(f, "namaste", 2, expr="smile"), flip=True)
    if f >= t_thread:
        ring_wave(c, 420, 1120, f, t_thread, 650, GOLD)
        sparks(c, 420, 1120, f, t_thread, 24, 10, (255, 220, 140), 280)
        title(c, "THREAD BY THREAD", f, t_thread + 2, 600, 95, GOLD, hold=None)

def s_court(c, f, lf, n):
    t_strip = T.start("to be stripped bare before silent elders")
    t_scream = T.start("she screams Krishna's name")
    cam(c, lf, n, (1.05, 1.2), y=(1130, 1100), kicks=[(t_scream - _starts[8], 15)])
    sky(c, "storm"); rain(c, f, 70)
    pillar(c, 120, GY, 700, 1.1, 0.8); pillar(c, 960, GY, 700, 1.1, 0.8)
    ground(c, GY, (50, 35, 55))
    draw_char(c, 240, GY, 1.35, "bhishma", act(f, "stand", 7, expr="sad"))
    draw_char(c, 520, GY, 1.45, "draupadi", act(f, "plead" if f < t_scream else "raise", 2, expr="shock"))
    draw_char(c, 820, GY, 1.45, "duryodhana", act(f, "strike" if f < t_scream else "shout", 8, expr="stern"), flip=True)
    if f >= t_scream:
        lightning(c, 520, 80, 1050, f, t_scream, 4)
        c.glow(520, 1100, 260, (255, 180, 80), 0.85, 1.0)
        title(c, "KRISHNA!", f, t_scream + 2, 600, 130, (255, 120, 100), hold=35)

def s_miracle(c, f, lf, n):
    t_endless = T.start("an endless")
    t_river = T.start("unbreakable river of fabric flows to protect her honour")
    cam(c, lf, n, (1.0, 1.15), y=(1120, 1110))
    sky(c, "dusk"); stars(c, f, 40, ymax=600); ground(c, GY, (80, 50, 70))
    for i, r in enumerate((400, 560, 720)):
        mandala(c, W / 2, 1120, r, f * (1 if i % 2 else -1), GOLD, 14 + i * 4, 0.8, 0.3)
    rays_burst(c, W / 2, 1120, f, 90, None, 20, (255, 230, 160, 55), 0.9, 0.6)

    # Endless fabric waves flowing through the sabha
    for i in range(7):
        y_silk = 1380 + math.sin(f * 0.12 + i * 0.9) * 45 + (i * 24)
        c.line([( -100, y_silk ), ( 300, y_silk - 40 ), ( 700, y_silk + 30 ), ( 1180, y_silk - 20 )],
               SAFFRON if i % 2 == 0 else CRIMSON, 18 - i * 2, 0.95)

    draw_char(c, 320, GY, 1.5, "krishna", act(f, "bless", 1, expr="smile"))
    draw_char(c, 740, GY, 1.4, "draupadi", act(f, "namaste", 2, expr="smile"), flip=True)

    if f >= t_endless:
        ring_wave(c, 740, 1200, f, t_endless, 700, GOLD)
        sparks(c, 740, 1200, f, t_endless, 28, 12, (255, 220, 140), 320)
        title(c, "AKSHAYA PATRA", f, t_endless + 4, 600, 95, GOLD, hold=None)

FN = {
    "intro": s_intro,
    "ceremony": s_ceremony,
    "chakra": s_chakra,
    "cut": s_cut,
    "panic": s_panic,
    "draupadi": s_draupadi,
    "wrap": s_wrap,
    "promise": s_promise,
    "court": s_court,
    "miracle": s_miracle,
}

def render_frame(f):
    c = Canvas()
    name, a, b = shot_at(f)
    lf = f - a; n = b - a
    FN[name](c, f, lf, n)
    c.vignette(0.35)
    if name in FLASH_SHOTS:
        c.flash(0.8 * max(0.0, 1.0 - lf / 6.0))
    sub(c, f)
    return c.finish()

# ---------------- Sound cues ----------------
def _cues():
    C = [
        (0, "swell", 0.8),
        (T.start("During a royal ceremony"), "chime", 0.7),
        (T.start("Krishna hurls his razor-sharp Sudarshana Chakra"), "whoosh", 0.9),
        (T.start("decapitating the tyrant Shishupala"), "slice", 1.0),
        (T.start("decapitating the tyrant Shishupala") + 4, "thunk", 0.9),
        (T.start("it clips Krishna's own index finger"), "thunk", 0.8),
        (T.start("Divine blood begins to spill"), "heart", 0.9),
        (T.start("Queens and courtiers freeze in shock"), "rumble", 0.7),
        (T.start("Maidens rush to fetch golden bowls"), "pop", 0.7),
        (T.start("Only Draupadi does not hesitate"), "bell", 0.9),
        (T.start("she tears a piece of fine fabric straight from"), "slice", 0.8),
        (T.start("the frayed cloth around his bleeding hand"), "sparkle", 0.9),
        (T.start("Krishna looks down at"), "chime", 0.8),
        (T.start('"You have paid a debt of cloth, sister.'), "swell", 0.85),
        (T.start('"thread by thread."'), "bell", 1.0),
        (T.start("Years later"), "rumble", 0.8),
        (T.start("when Draupadi is dragged into the Kuru court"), "dhol", 0.9),
        (T.start("she screams Krishna's name"), "thunk", 1.0),
        (T.start("And from that single selfless scrap of torn cotton"), "riser", 0.9),
        (T.start("an endless"), "sparkle", 1.0),
        (T.start("unbreakable river of fabric flows to protect her honour"), "bell", 1.0),
    ]
    return sorted(C)

CUES = _cues()
MUSIC = dict(style="bells")
