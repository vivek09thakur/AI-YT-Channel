"""story.py - Why Urvashi Cursed Arjuna to Become a Dancer.
Told in folk-art style, timed exactly to the recorded narration.
"""
import math
from folk2d import *
from folk2d.timeline import Timeline

T = Timeline()
GY = 1560

SHOT_DEFS = [
    ("intro", "Imagine standing before"),
    ("rejection", "and rejecting her."),
    ("heaven", "During his exile,"),
    ("chamber", "She approaches his chambers under the moonlight,"),
    ("reverence", "But Arjuna freezes."),
    ("ancestor", "He calls her mother,"),
    ("humiliation", "Urvashi's heart shatters into a million pieces"),
    ("curse", "Blinded by fury,"),
    ("brihannala", "She condemns him to live among common mortals"),
    ("disguise", "Yet, a curse often becomes a blessing"),
    ("fate", "Fate has strange ways"),
]

_starts = [0] + [T.start(s) for _, s in SHOT_DEFS[1:]]
SHOTS = [(n, _starts[i], _starts[i + 1] if i + 1 < len(_starts) else T.total) for i, (n, _) in enumerate(SHOT_DEFS)]
FLASH_SHOTS = {"rejection", "humiliation", "curse", "disguise"}

def shot_at(f):
    for n, a, b in SHOTS:
        if a <= f < b:
            return n, a, b
    return SHOTS[-1]

def cam(c, lf, n, z=(1.0, 1.0), x=(W / 2, W / 2), y=(1130, 1130), roll=0.0, kicks=()):
    p = smooth(lf / max(1, n))
    creep = lf * 0.0003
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
    if f < f0:
        return
    a = 1.0 if hold is None else clamp(1 - (f - f0 - hold) / 12)
    if a > 0:
        c.text(s, W / 2, y, size, col, INK, 8, scale=max(0.01, pop(f, f0)), alpha=a, par=0.0)

def talk(f, a, b):
    return 0.5 * abs(math.sin(f * 0.6)) if a <= f < b else 0.0

def sub(c, f):
    s, t = T.sub(f)
    if s:
        c.subtitle(s, t)

# ----------------- SHOTS -----------------

def s_intro(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.15), y=(1120, 1100))
    sky(c, "heaven")
    stars(c, f, 60, seed=12)
    for x in (180, 880):
        pillar(c, x, GY, 680, 1.0, 0.45)
    palace(c, 540, 1340, 0.75, 0.5)
    ground(c, GY, (85, 45, 95))
    mandala(c, 540, 1080, 320, f, GOLD, 14, 0.85, 0.25)
    c.glow(540, 1180, 260, (255, 230, 150), 0.5, 1.0)
    draw_char(c, 540, GY, 1.55, "queen", act(f, "wave", 1, expr="smile"))
    title(c, "URVASHI", f, T.start("the most beautiful celestial dancer"), 640, 120, GOLD, hold=50)

def s_rejection(c, f, lf, n):
    cam(c, lf, n, (1.1, 1.25), y=(1100, 1080), kicks=[(1, 8)])
    sky(c, "storm")
    hills(c, 1440, 90, (40, 30, 60), 4, 0.45)
    ground(c, GY, (60, 40, 60))
    draw_char(c, 320, GY, 1.45, "arjuna", act(f, "namaste", 2, expr="stern"))
    draw_char(c, 760, GY, 1.45, "queen", act(f, "shout", 3, expr="stern"), flip=True)
    sparks(c, 540, 1180, f, _starts[1], 18, 4, (255, 210, 130), 220)
    title(c, "REJECTED", f, _starts[1] + 4, 620, 110, CRIMSON, hold=35)

def s_heaven(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.1), x=(480, 560), y=(1130, 1100))
    sky(c, "dawn")
    sun(c, 840, 500, 120, f, True, 0.25)
    mountain(c, 240, 1480, 750, 460, (140, 70, 110), True, 0.35)
    palace(c, 540, 1360, 0.85, 0.55)
    ground(c, GY, (160, 100, 75))
    t_love = T.start("There, Urvashi the apsara falls deeply")
    t_archer = T.start("in love with the mortal archer.")
    draw_char(c, 220, GY, 1.35, "indra", act(f, "bless", 4, expr="smile"))
    draw_char(c, 520, GY, 1.35, "arjuna", act(f, "stand", 5, hold="bow", expr="neutral"))
    draw_char(c, 840, GY, 1.3, "queen", act(f, "namaste" if f < t_love else "wave", 6, expr="smile"), flip=True)
    if f >= t_love:
        c.glow(840, 1150, 200, (255, 210, 180), 0.6, 1.0)
    if f >= t_archer:
        title(c, "INDRA'S COURT", f, t_archer, 640, 100, GOLD, hold=45)

def s_chamber(c, f, lf, n):
    cam(c, lf, n, (1.05, 1.18), x=(500, 540), y=(1130, 1110))
    sky(c, "night")
    stars(c, f, 80, seed=22)
    moon(c, 860, 480, 90)
    pillar(c, 160, GY, 700, 1.0, 0.5)
    pillar(c, 920, GY, 700, 1.0, 0.5)
    ground(c, GY, (75, 45, 80))
    p_walk = prog(f, _starts[3], T.end("offering her heart and heavenly grace."))
    ux = lerp(860, 700, ease_out(p_walk))
    draw_char(c, 340, GY, 1.45, "arjuna", act(f, "meditate", 7, expr="closed"))
    draw_char(c, ux, GY, 1.4, "queen", act(f, "walk" if p_walk < 0.9 else "give", 8, expr="smile"), flip=True)
    title(c, "MIDNIGHT VISIT", f, _starts[3] + 8, 640, 95, (230, 220, 255), hold=40)

def s_reverence(c, f, lf, n):
    cam(c, lf, n, (1.15, 1.28), x=(500, 520), y=(1110, 1080))
    sky(c, "night")
    stars(c, f, 50, seed=35)
    moon(c, 240, 480, 80)
    ground(c, GY, (65, 45, 75))
    t_rev = T.start("but with absolute reverence.")
    draw_char(c, 380, GY, 1.5, "arjuna", act(f, "namaste", 9, expr="closed" if f < t_rev else "smile"))
    draw_char(c, 740, GY, 1.4, "queen", act(f, "stand" if f < t_rev else "shout", 10, expr="stern" if f >= t_rev else "smile"), flip=True)
    if f >= t_rev:
        rays_burst(c, 380, 1120, f, 60, None, 14, (255, 235, 170, 50), 0.9, 0.5)
        title(c, "REVERENCE", f, t_rev, 630, 115, GOLD, hold=45)

def s_ancestor(c, f, lf, n):
    cam(c, lf, n, (1.05, 1.15), y=(1120, 1100))
    sky(c, "dusk")
    mandala(c, 540, 1120, 360, f, (255, 220, 140), 16, 0.8, 0.2)
    ground(c, GY, (90, 55, 70))
    t_anc = T.start("by his royal ancestors.")
    draw_char(c, 340, GY, 1.45, "arjuna", act(f, "point" if f < t_anc else "bow", 11, expr="neutral", mouth=talk(f, _starts[5], T.end("He calls her mother,"))))
    draw_char(c, 740, GY, 1.4, "queen", act(f, "stand", 12, expr="stern"), flip=True)
    title(c, "LIKE A MOTHER", f, _starts[5] + 4, 630, 95, CREAM, hold=45)
    if f >= t_anc:
        draw_char(c, 540, GY - 60, 0.9, "king", act(f, "bless", 13, expr="neutral"), par=0.6)

def s_humiliation(c, f, lf, n):
    cam(c, lf, n, (1.2, 1.35), x=(540, 580), y=(1100, 1070), kicks=[(4, 12)])
    sky(c, "storm")
    rain(c, f, 60)
    ground(c, GY, (50, 30, 50))
    draw_char(c, 300, GY, 1.4, "arjuna", act(f, "kneel", 14, expr="sad"))
    draw_char(c, 720, GY, 1.55, "queen", act(f, "cry", 15, expr="sad"), flip=True)
    sparks(c, 720, 1150, f, _starts[6], 26, 7, (255, 140, 140), 280)
    ring_wave(c, 720, 1150, f, _starts[6], 520, (255, 100, 100))
    title(c, "HUMILIATION", f, _starts[6] + 6, 620, 105, (255, 120, 120), hold=40)

def s_curse(c, f, lf, n):
    cam(c, lf, n, (1.2, 1.4), y=(1090, 1060), roll=1.2 * math.sin(lf * 0.05), kicks=[(1, 14)])
    sky(c, "fire")
    ground(c, GY, (80, 30, 40))
    fire(c, 160, GY, 0.9, f)
    fire(c, 920, GY, 0.9, f)
    lightning(c, 540, 40, 980, f, _starts[7], 12)
    t_curse = T.start("a harsh curse upon the hero.")
    draw_char(c, 720, GY, 1.6, "queen", act(f, "shout", 16, expr="stern", mouth=talk(f, _starts[7], T.end("the celestial beauty lays"))), flip=True)
    draw_char(c, 320, GY, 1.4, "arjuna", act(f, "plead", 17, expr="sad"))
    if f >= t_curse:
        ring_wave(c, 720, 1100, f, t_curse, 640, (255, 200, 80))
        sparks(c, 320, 1120, f, t_curse, 24, 15, GOLD, 260)
        title(c, "THE CURSE", f, t_curse + 4, 620, 120, CRIMSON, hold=35)

def s_brihannala(c, f, lf, n):
    cam(c, lf, n, (1.05, 1.18), y=(1120, 1090))
    sky(c, "dusk")
    hills(c, 1440, 110, (110, 60, 90), 5, 0.4)
    palace(c, 540, 1340, 0.8, 0.5)
    ground(c, GY, (140, 90, 80))
    t_dancer = T.start("as a eunuch dancer,")
    t_pride = T.start("stripped of his heroic pride.")
    draw_char(c, 540, GY, 1.5, "woman", act(f, "wave" if f >= t_dancer else "walk", 18, expr="sad" if f < t_pride else "neutral"))
    draw_char(c, 200, GY, 1.1, "villager", act(f, "point", 19, expr="stern"))
    draw_char(c, 880, GY, 1.1, "woman", act(f, "namaste", 20, expr="smile"), flip=True)
    if f >= t_dancer:
        title(c, "BRIHANNALA", f, t_dancer, 630, 110, GOLD, hold=50)

def s_disguise(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.12), x=(500, 560), y=(1130, 1110))
    sky(c, "day")
    sun(c, 860, 480, 100, f, True, 0.25)
    hills(c, 1430, 100, (80, 140, 110), 6, 0.45)
    palace(c, 540, 1320, 0.9, 0.55)
    ground(c, GY, (150, 110, 75))
    t_save = T.start("this exact curse saves Arjuna")
    t_bro = T.start("and his brothers from being discovered.")
    draw_char(c, 360, GY, 1.4, "woman", act(f, "bless", 21, expr="smile"))
    draw_char(c, 680, GY, 1.35, "king", act(f, "stand", 22, expr="smile"), flip=True)
    draw_char(c, 880, GY, 1.25, "girl", act(f, "namaste", 23, expr="smile"), flip=True)
    if f >= t_save:
        rays_burst(c, 360, 1120, f, 70, None, 16, (255, 235, 170, 55), 0.9, 0.4)
        title(c, "PERFECT DISGUISE", f, t_save, 630, 85, GOLD, hold=45)
    if f >= t_bro:
        draw_char(c, 160, GY, 1.25, "warrior", act(f, "stand", 24, expr="smile"))

def s_fate(c, f, lf, n):
    cam(c, lf, n, (1.05, 1.15), y=(1110, 1100))
    sky(c, "heaven")
    mandala(c, 540, 1120, 420, f, GOLD, 18, 0.85, 0.3)
    ground(c, GY, (110, 70, 95))
    rays_burst(c, 540, 1100, f, 90, None, 20, (255, 240, 180, 60), 0.9, 0.5)
    draw_char(c, 540, GY, 1.55, "arjuna", act(f, "bless", 25, hold="bow", expr="smile"))
    title(c, "FATE'S DESIGN", f, _starts[10] + 6, 620, 95, GOLD, hold=None)
    if f >= T.end("Fate has strange ways of protecting its chosen ones."):
        follow_button(c, W / 2, 1750, prog(f, T.end("Fate has strange ways of protecting its chosen ones."), T.total - 10))

FN = dict(
    intro=s_intro,
    rejection=s_rejection,
    heaven=s_heaven,
    chamber=s_chamber,
    reverence=s_reverence,
    ancestor=s_ancestor,
    humiliation=s_humiliation,
    curse=s_curse,
    brihannala=s_brihannala,
    disguise=s_disguise,
    fate=s_fate,
)

def render_frame(f):
    c = Canvas()
    name, a, b = shot_at(f)
    lf = f - a
    n = b - a
    FN[name](c, f, lf, n)
    c.vignette(0.36)
    if name in FLASH_SHOTS:
        c.flash(0.85 * max(0.0, 1 - lf / 6.0))
    sub(c, f)
    return c.finish()

# ----------------- SOUND -----------------

def _cues():
    C = [
        (0, "chime", 0.8),
        (T.start("the most beautiful celestial dancer"), "sparkle", 0.9),
        (T.start("and rejecting her."), "thunk", 0.9),
        (T.start("During his exile,"), "whoosh", 0.7),
        (T.start("Arjuna visits his divine father"), "bell", 0.8),
        (T.start("There, Urvashi the apsara falls deeply"), "sparkle", 0.8),
        (T.start("in love with the mortal archer."), "chime", 0.8),
        (T.start("She approaches his chambers under the moonlight,"), "whoosh", 0.7),
        (T.start("offering her heart and heavenly grace."), "swell", 0.8),
        (T.start("But Arjuna freezes."), "heart", 0.9),
        (T.start("He looks at her not with desire,"), "chime", 0.7),
        (T.start("but with absolute reverence."), "bell", 0.9),
        (T.start("He calls her mother,"), "sparkle", 0.8),
        (T.start("explaining that she was once revered"), "pop", 0.7),
        (T.start("Urvashi's heart shatters into a million pieces"), "thunk", 1.0),
        (T.start("Urvashi's heart shatters into a million pieces") + 4, "slice", 0.8),
        (T.start("Blinded by fury,"), "rumble", 0.9),
        (T.start("the celestial beauty lays"), "riser", 0.8),
        (T.start("a harsh curse upon the hero."), "dhol", 1.0),
        (T.start("She condemns him to live among common mortals"), "heart", 0.8),
        (T.start("as a eunuch dancer,"), "pop", 0.8),
        (T.start("stripped of his heroic pride."), "thunk", 0.8),
        (T.start("Yet, a curse often becomes a blessing in disguise."), "chime", 0.9),
        (T.start("Years later, during their final year of secret exile,"), "swell", 0.8),
        (T.start("this exact curse saves Arjuna"), "sparkle", 0.9),
        (T.start("and his brothers from being discovered."), "bell", 0.9),
        (T.start("Fate has strange ways of protecting its chosen ones."), "chime", 1.0),
        (T.end("Fate has strange ways of protecting its chosen ones.") + 20, "pop", 0.8),
    ]
    return sorted(C, key=lambda x: x[0])

CUES = _cues()
MUSIC = dict(style="bells", sa=146.83)
