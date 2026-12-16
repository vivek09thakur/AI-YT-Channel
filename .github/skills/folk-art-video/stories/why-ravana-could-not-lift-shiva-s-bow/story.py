"""story.py - Why Ravana Could Not Lift Shiva's Bow.
Rendered in Madhubani folk-art style with bold flat colors, continuous animation, and exact phrase sync."""
import math
from folk2d import *
from folk2d.timeline import Timeline

T = Timeline()
GY = 1560

SHOT_DEFS = [
    ("ravana_intro", "Ten heads, twenty arms"),
    ("bow_reveal", "yet Ravana cannot lift"),
    ("janaka_court", "King Janaka places the Pinaka"),
    ("pinaka_glory", "It is Lord Shiva"),
    ("suitors_fail", "Demon kings fail"),
    ("ravana_steps", "Then steps forward Ravana"),
    ("ravana_pulls", "He laughs"),
    ("earth_cracks", "The palace floor cracks"),
    ("truth_dharma", "Ravana forgets one fatal"),
    ("final_devotion", "It can never be moved"),
]

_starts = [0] + [T.start(s) for _, s in SHOT_DEFS[1:]]
SHOTS = [(n, _starts[i], _starts[i + 1] if i + 1 < len(_starts) else T.total) for i, (n, _) in enumerate(SHOT_DEFS)]
FLASH_SHOTS = {"bow_reveal", "janaka_court", "ravana_steps", "earth_cracks", "truth_dharma"}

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
        if 0 <= d < 10:
            decay = 1.0 - d / 10.0
            kx += amp * math.sin(d * 2.5) * decay
            ky += amp * 0.5 * math.cos(d * 3.2) * decay
    c.set_cam(lerp(x[0], x[1], p) + kx, lerp(y[0], y[1], p) + ky, lerp(z[0], z[1], p) + creep, roll)

def pop(f, f0, dur=9):
    return back(prog(f, f0, f0 + dur))

def title(c, s, f, f0, y=650, size=110, col=GOLD, hold=None):
    if f < f0:
        return
    a = 1.0 if hold is None else clamp(1.0 - (f - f0 - hold) / 12.0)
    if a > 0:
        c.text(s, W / 2, y, size, col, INK, 8, scale=max(0.01, pop(f, f0)), alpha=a)

def talk(f, a, b):
    return 0.5 * abs(math.sin(f * 0.6)) if a <= f < b else 0.0

def sub(c, f):
    s, t = T.sub(f)
    if s:
        c.subtitle(s, t)

def draw_pinaka_bow(c, x, y, s=1.0, f=0, par=1.0):
    """Ornate Madhubani Shiva bow Pinaka resting heavy on its jeweled stand."""
    c.rrect(x - 220 * s, y - 40 * s, x + 220 * s, y, 10 * s, (60, 40, 30), INK, 4, par)
    c.rrect(x - 170 * s, y - 70 * s, x + 170 * s, y - 40 * s, 8 * s, GOLD, INK, 4, par)
    for q in (-120, -40, 40, 120):
        c.dots([(x + q * s, y - 55 * s)], 6 * s, CRIMSON, par)
    c.arc(x, y - 60 * s, 260 * s, 180 * s, -3.1, 0.0, (25, 20, 35), 26 * s, par)
    c.arc(x, y - 60 * s, 255 * s, 175 * s, -3.1, 0.0, GOLD, 6 * s, par)
    c.line([(x - 260 * s, y - 60 * s), (x + 260 * s, y - 60 * s)], (240, 240, 255), 4 * s, par)
    c.dots([(x - 260 * s, y - 60 * s), (x + 260 * s, y - 60 * s)], 14 * s, GOLD, par)
    c.dots([(x, y - 240 * s)], 16 * s, CRIMSON, par)

# ---------------- Shot functions ----------------

def s_ravana_intro(c, f, lf, n):
    cam(c, lf, n, (1.1, 1.25), y=(1100, 1080), roll=0.8 * math.sin(lf * 0.03))
    sky(c, "fire")
    stars(c, f, 30, ymax=600)
    hills(c, 1430, 140, (70, 25, 45), 4, 0.4)
    ground(c, GY, (80, 35, 45))
    fire(c, 140, GY, 0.9, f)
    fire(c, 940, GY, 0.9, f)
    t_m = T.start("and the strength to shake")
    if f >= t_m:
        mountain(c, 240, 1500, 700, 480, (110, 40, 60), False, 0.5)
        lightning(c, 860, 50, 950, f, t_m, 3)
    draw_char(c, W / 2, GY, 1.7, "ravana", act(f, "hips" if f < t_m else "raise", 1, hold="sword", expr="stern", mouth=talk(f, 0, T.end(1))))
    title(c, "TEN HEADS", f, 24, 600, 110, GOLD, hold=35)
    if f >= t_m:
        title(c, "MIGHT OF LANKA", f, t_m + 6, 600, 90, (255, 130, 90), hold=40)
        ring_wave(c, W / 2, 1100, f, t_m, 500, (255, 140, 70))

def s_bow_reveal(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.12), y=(1120, 1100))
    sky(c, "night")
    stars(c, f, 60)
    moon(c, 880, 450, 70)
    temple(c, 540, 1340, 0.9, 0.6)
    ground(c, GY, (60, 45, 75))
    draw_char(c, 260, GY, 1.35, "ravana", act(f, "point", 2, expr="stern"))
    draw_pinaka_bow(c, 680, GY, 1.1, f)
    rays_burst(c, 680, GY - 160, f, 50, None, 14, (180, 220, 255, 40), 0.9, 0.3)
    title(c, "A SINGLE BOW", f, _starts[1] + 8, 620, 100, (230, 220, 255), hold=50)

def s_janaka_court(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.15), x=(520, 560), y=(1130, 1110))
    sky(c, "dusk")
    palace(c, 540, 1320, 0.95, 0.6)
    ground(c, GY, (160, 110, 70))
    pillar(c, 100, GY, 480, 1.0, 0.9)
    pillar(c, 980, GY, 480, 1.0, 0.9)
    flag(c, 80, 1080, 0.9, f, 0.9)
    flag(c, 1000, 1080, 0.9, f, 0.9)
    throne(c, 260, GY, 1.1, 0.95)
    draw_char(c, 260, GY, 1.25, "king", act(f, "sit", 3, expr="neutral", mouth=talk(f, _starts[2], T.end("the suitors of Sita."))))
    draw_pinaka_bow(c, 570, GY, 1.0, f)
    draw_char(c, 840, GY, 1.3, "sita", act(f, "stand", 4, expr="smile"), flip=True)
    title(c, "KING JANAKA", f, _starts[2] + 6, 600, 100, GOLD, hold=45)
    t_sita = T.start("the suitors of Sita.")
    if f >= t_sita:
        title(c, "SWAYAMVARA", f, t_sita + 4, 600, 95, (255, 200, 220), hold=30)

def s_pinaka_glory(c, f, lf, n):
    cam(c, lf, n, (1.1, 1.22), y=(1120, 1080))
    sky(c, "heaven")
    stars(c, f, 70, ymax=600)
    hills(c, 1440, 100, (60, 80, 130), 2, 0.4)
    ground(c, GY, (70, 75, 110))
    mandala(c, 540, 1120, 420, f, GOLD, 16, 0.9, 0.25)
    rays_burst(c, 540, 1120, f, 80, None, 18, (255, 240, 180, 50), 0.9, 0.5)
    draw_char(c, 240, GY, 1.45, "shiva", act(f, "bless", 5, hold="trident", expr="smile"))
    draw_pinaka_bow(c, 580, GY, 1.25, f)
    draw_char(c, 900, GY, 1.2, "devotee", act(f, "kneel", 6, expr="smile"), flip=True)
    title(c, "PINAKA", f, _starts[3] + 6, 580, 130, GOLD, hold=50)
    t_cold = T.start("cold and black as midnight.")
    if f >= t_cold:
        title(c, "SHIVA'S BOW", f, t_cold + 4, 600, 95, (200, 220, 255), hold=40)

def s_suitors_fail(c, f, lf, n):
    cam(c, lf, n, (1.05, 1.15), x=(540, 500))
    sky(c, "day")
    palace(c, 540, 1340, 0.9, 0.55)
    ground(c, GY, (140, 100, 70))
    t_princes = T.start("Mighty princes retreat")
    draw_pinaka_bow(c, 540, GY, 1.05, f)
    if f < t_princes:
        draw_char(c, 340, GY, 1.25, "demon", act(f, "plead", 7, expr="shock"))
        draw_char(c, 740, GY, 1.25, "tyrant", act(f, "cry", 8, expr="sad"), flip=True)
        title(c, "DEMON KINGS FAIL", f, _starts[4] + 4, 600, 85, (255, 110, 110), hold=40)
    else:
        draw_char(c, 280, GY, 1.25, "warrior", act(f, "bow", 9, expr="sad"))
        draw_char(c, 800, GY, 1.25, "king", act(f, "walk", 10, expr="sad"), flip=True)
        title(c, "PRIDE FALLS", f, t_princes + 4, 600, 95, (255, 170, 120), hold=45)

def s_ravana_steps(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.22), y=(1130, 1090), x=(W / 2, 580))
    sky(c, "storm")
    hills(c, 1420, 120, (50, 35, 60), 6, 0.4)
    palace(c, 540, 1330, 0.85, 0.5)
    ground(c, GY, (90, 50, 60))
    throne(c, 160, GY, 1.0, 0.9)
    draw_char(c, 160, GY, 1.15, "king", act(f, "sit", 11, expr="stern"))
    draw_pinaka_bow(c, 520, GY, 1.1, f)
    walk_p = prog(f, _starts[5], _starts[5] + 50)
    rx = lerp(980, 720, ease_out(walk_p))
    draw_char(c, rx, GY, 1.6, "ravana", act(f, "walk" if walk_p < 0.95 else "hips", 12, expr="stern", mouth=talk(f, _starts[5], T.end(9))), flip=True)
    title(c, "RAVANA STEPS UP", f, _starts[5] + 8, 590, 85, (255, 110, 110), hold=50)

def s_ravana_pulls(c, f, lf, n):
    t_pulls = T.start("He pulls.")
    kicks = [(t_pulls - _starts[6], 12)] if f >= t_pulls else []
    cam(c, lf, n, (1.2, 1.35), x=(540, 540), y=(1100, 1080), kicks=kicks)
    sky(c, "fire")
    ground(c, GY, (80, 40, 50))
    for x in (120, 960):
        fire(c, x, GY, 0.8, f)
    strain = math.sin(f * 1.2) * 4.0 if f >= t_pulls else 0.0
    draw_pinaka_bow(c, 540, GY, 1.2, f)
    pose_name = "strike" if f >= t_pulls else "shout"
    draw_char(c, 540 + strain, GY, 1.7, "ravana", act(f, pose_name, 13, expr="shock", mouth=talk(f, _starts[6], T.end(11))))
    title(c, "HE LAUGHS", f, _starts[6] + 2, 590, 110, (255, 210, 120), hold=25)
    t_hands = T.start("locking twenty muscled hands")
    if t_hands <= f < t_pulls:
        title(c, "TWENTY HANDS", f, t_hands + 4, 590, 90, GOLD, hold=35)
    if f >= t_pulls:
        title(c, "PULL!", f, t_pulls + 2, 590, 150, (255, 90, 90), hold=25)
        sparks(c, 540, GY - 180, f, t_pulls, 24, 7, (255, 220, 120), 220)

def s_earth_cracks(c, f, lf, n):
    t_not = T.start("but the bow does not stir")
    cam(c, lf, n, (1.25, 1.38), y=(1100, 1070), roll=1.2 * math.sin(lf * 0.08), kicks=[(4, 15)])
    sky(c, "storm")
    lightning(c, 340, 40, 950, f, _starts[7], 5)
    ground(c, GY, (60, 38, 55))
    # Cracking palace floor lines
    c.line([(320, GY), (480, GY + 80), (540, GY + 120)], (20, 10, 15), 8)
    c.line([(760, GY), (620, GY + 70), (540, GY + 120)], (20, 10, 15), 8)
    c.line([(540, GY + 120), (540, GY + 250)], (20, 10, 15), 10)
    strain = math.sin(f * 1.5) * 6.0
    draw_pinaka_bow(c, 540, GY, 1.25, f)
    draw_char(c, 540 + strain, GY, 1.7, "ravana", act(f, "shout", 14, expr="shock", mouth=talk(f, _starts[7], T.end(14))))
    title(c, "FLOOR CRACKS!", f, _starts[7] + 3, 590, 90, (255, 110, 110), hold=30)
    if f >= t_not:
        title(c, "UNMOVED", f, t_not + 4, 590, 120, GOLD, hold=45)
        sparks(c, 540, GY - 160, f, t_not, 18, 4, (255, 230, 150), 180)

def s_truth_dharma(c, f, lf, n):
    cam(c, lf, n, (1.1, 1.22), y=(1120, 1100))
    sky(c, "night")
    stars(c, f, 80)
    moon(c, 860, 420, 75)
    hills(c, 1440, 100, (45, 40, 85), 3, 0.45)
    ground(c, GY, (55, 45, 75))
    draw_char(c, 300, GY, 1.45, "ravana", act(f, "kneel", 15, expr="shock"))
    draw_pinaka_bow(c, 680, GY, 1.2, f)
    t_dharma = T.start("but the weight of dharma.")
    mandala(c, 680, GY - 160, 360, f, GOLD, 16, 0.9, 0.3)
    rays_burst(c, 680, GY - 160, f, 60, None, 16, (255, 235, 160, 60), 0.9, 0.4)
    if f < t_dharma:
        title(c, "WEIGHT OF IRON?", f, _starts[8] + 6, 600, 85, (220, 200, 240), hold=45)
    else:
        title(c, "WEIGHT OF DHARMA", f, t_dharma + 4, 600, 85, GOLD, hold=50)

def s_final_devotion(c, f, lf, n):
    t_dev = T.start("only surrendered to devotion.")
    cam(c, lf, n, (1.05, 1.15), y=(1110, 1100))
    sky(c, "dawn")
    sun(c, 540, 620, 160, f, True, 0.25)
    hills(c, 1430, 110, (140, 80, 110), 5, 0.45)
    ground(c, GY, (140, 100, 75))
    for r in (420, 560):
        mandala(c, 540, 1120, r, f * 0.5, GOLD, 14, 0.9, 0.2)
    rays_burst(c, 540, 1120, f, 90, None, 18, (255, 240, 180, 60), 0.9, 0.5)
    draw_pinaka_bow(c, 540, GY, 1.15, f)
    draw_char(c, 240, GY, 1.4, "rama", act(f, "bless" if f >= t_dev else "stand", 16, hold="bow", expr="smile"))
    draw_char(c, 840, GY, 1.35, "ravana", act(f, "bow", 17, expr="sad"), flip=True)
    if f < t_dev:
        title(c, "NEVER BY PRIDE", f, _starts[9] + 4, 600, 95, (255, 120, 90), hold=45)
    else:
        title(c, "ONLY DEVOTION", f, t_dev + 4, 600, 100, GOLD, hold=55)

FN = {
    "ravana_intro": s_ravana_intro,
    "bow_reveal": s_bow_reveal,
    "janaka_court": s_janaka_court,
    "pinaka_glory": s_pinaka_glory,
    "suitors_fail": s_suitors_fail,
    "ravana_steps": s_ravana_steps,
    "ravana_pulls": s_ravana_pulls,
    "earth_cracks": s_earth_cracks,
    "truth_dharma": s_truth_dharma,
    "final_devotion": s_final_devotion,
}

def render_frame(f):
    c = Canvas()
    name, a, b = shot_at(f)
    lf = f - a
    n = b - a
    FN[name](c, f, lf, n)
    c.vignette(0.35)
    if name in FLASH_SHOTS:
        c.flash(0.85 * max(0.0, 1.0 - lf / 7.0))
    sub(c, f)
    return c.finish()

# ---------------- Sound cues ----------------

def _cues():
    C = [
        (0, "rumble", 0.8),
        (T.start("Ten heads, twenty arms"), "dhol", 0.9),
        (T.start("and the strength to shake"), "thunk", 1.0),
        (T.start("yet Ravana cannot lift"), "whoosh", 0.8),
        (T.start("King Janaka places the Pinaka"), "bell", 0.8),
        (T.start("the suitors of Sita."), "chime", 0.8),
        (T.start("It is Lord Shiva"), "sparkle", 1.0),
        (T.start("cold and black as midnight."), "rumble", 0.7),
        (T.start("Demon kings fail."), "thunk", 0.8),
        (T.start("Mighty princes retreat"), "heart", 0.8),
        (T.start("Then steps forward Ravana"), "dhol", 1.0),
        (T.start("He laughs"), "whoosh", 0.8),
        (T.start("locking twenty muscled hands"), "thunk", 0.9),
        (T.start("He pulls."), "slice", 1.0),
        (T.start("The palace floor cracks"), "rumble", 1.0),
        (T.start("The palace floor cracks") + 4, "thunk", 0.9),
        (T.start("but the bow does not stir"), "bell", 0.9),
        (T.start("Ravana forgets one fatal"), "heart", 0.9),
        (T.start("Pinaka carries not the weight"), "whoosh", 0.7),
        (T.start("but the weight of dharma."), "chime", 1.0),
        (T.start("It can never be moved"), "swell", 0.8),
        (T.start("only surrendered to devotion."), "bell", 1.0),
        (T.start("only surrendered to devotion.") + 20, "sparkle", 0.8),
    ]
    return sorted(C)

CUES = _cues()
MUSIC = dict(style="bells", sa=146.83)
