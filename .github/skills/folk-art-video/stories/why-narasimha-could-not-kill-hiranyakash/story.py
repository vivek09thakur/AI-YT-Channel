"""story.py - Why Narasimha Could Not Kill Hiranyakashipu by Day."""
import math
from folk2d import *
from folk2d.timeline import Timeline

T = Timeline()
GY = 1560

SHOT_DEFS = [
    ("intro", "A demon king makes himself"),
    ("boon", "Hiranyakashipu extracts a terrifying boon"),
    ("rules", "He cannot die by day or by night"),
    ("tyrant", "Armed with immortality"),
    ("prahlad", "and tortures his own son"),
    ("pillar", "Enraged, the king strikes a stone pillar"),
    ("burst", "The stone shatters"),
    ("narasimha", "Out leaps Narasimha"),
    ("threshold", "He drags the tyrant to"),
    ("twilight", "And as the sun touches the horizon"),
    ("slay", "divine claws tear open"),
    ("destiny", "No boon can outwit destiny"),
]

_starts = [0] + [T.start(s) for _, s in SHOT_DEFS[1:]]
SHOTS = [(n, _starts[i], _starts[i + 1] if i + 1 < len(_starts) else T.total) for i, (n, _) in enumerate(SHOT_DEFS)]
FLASH_SHOTS = {"pillar", "burst", "narasimha", "slay", "destiny"}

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
            ky += amp * 0.5 * math.cos(d * 2.8) * (1 - d / 10)
    c.set_cam(lerp(x[0], x[1], p) + kx, lerp(y[0], y[1], p) + ky, lerp(z[0], z[1], p) + creep, roll)

def pop(f, f0, dur=9): return back(prog(f, f0, f0 + dur))
def title(c, s, f, f0, y=680, size=110, col=GOLD, hold=None):
    if f < f0: return
    a = 1.0 if hold is None else clamp(1 - (f - f0 - hold) / 12)
    if a > 0:
        c.text(s, W / 2, y, size, col, INK, 8, scale=max(0.01, pop(f, f0)), alpha=a)

def talk(f, a, b):
    return 0.5 * abs(math.sin(f * 0.55)) if a <= f < b else 0.0

def sub(c, f):
    s, t = T.sub(f)
    if s: c.subtitle(s, t)

# ----------------- Shot functions -----------------

def s_intro(c, f, lf, n):
    t_dare = T.start("and dares God to try")
    cam(c, lf, n, (1.05, 1.2), y=(1130, 1100), kicks=[(t_dare - _starts[0], 10)])
    sky(c, "fire"); hills(c, 1440, 120, (50, 20, 30), 4, 0.45); ground(c, GY, (70, 30, 30))
    for x in (120, 960): fire(c, x, GY, 0.8, f)
    draw_char(c, 540, GY, 1.6, "hiranyakashipu", act(f, "shout" if f >= t_dare else "hips", 1, hold="sword", expr="stern", mouth=talk(f, t_dare, T.end("and dares God to try"))))
    title(c, "THE DEMON KING", f, _starts[0] + 6, 620, 100, (255, 210, 120), hold=40)
    if f >= t_dare:
        sparks(c, 540, 1100, f, t_dare, 20, 1, GOLD, 260)
        title(c, "DARES GOD", f, t_dare + 4, 620, 120, (255, 90, 80))

def s_boon(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.15), x=(W / 2, 580), y=(1120, 1100))
    sky(c, "heaven"); stars(c, f, 60, ymax=600); hills(c, 1420, 100, (60, 45, 90), 2, 0.4); ground(c, GY, (120, 90, 60))
    mandala(c, 780, 1080, 360, f, GOLD, 16, 0.9, 0.3)
    draw_char(c, 280, GY, 1.45, "hiranyakashipu", act(f, "kneel", 2, expr="stern"))
    draw_char(c, 780, GY, 1.5, "sage", act(f, "bless", 3, expr="smile"), flip=True)
    c.glow(780, 1120, 260, (255, 240, 160), 0.5, 1.0)
    sparks(c, 530, 1180, f, _starts[1] + 15, 16, 5, GOLD, 200)
    title(c, "THE BOON", f, _starts[1] + 10, 600, 130, GOLD)

def s_rules(c, f, lf, n):
    t_in = T.start("Neither inside nor outside")
    t_sky = T.start("Neither on earth nor in the sky")
    t_man = T.start("Neither by man nor beast")
    cam(c, lf, n, (1.05, 1.25), y=(1130, 1080))
    if f < t_sky:
        sky(c, "dusk" if f < t_in else "night")
        sun(c, 840, 520, 100, f, True, 0.25) if f < t_in else moon(c, 840, 520, 75)
    else:
        sky(c, "storm")
        lightning(c, 860, 60, 900, f, t_sky + 4, 3)
    hills(c, 1440, 110, (50, 40, 70), 5, 0.45); ground(c, GY, (80, 60, 60))
    draw_char(c, 420, GY, 1.5, "hiranyakashipu", act(f, "stand" if f < t_man else "hips", 4, hold="sword", expr="stern"))
    if f < t_in:
        title(c, "NOT DAY NOR NIGHT", f, _starts[2] + 4, 600, 85, (255, 220, 140))
        rays_burst(c, 840, 520, f, 60, None, 14, (255, 230, 150, 45), 0.2, 0.4)
    elif f < t_sky:
        pillar(c, 820, GY, 420, 1.1, 0.9)
        title(c, "NOR INSIDE NOR OUT", f, t_in + 4, 600, 85, (255, 190, 150))
    elif f < t_man:
        title(c, "NOT EARTH NOR SKY", f, t_sky + 4, 600, 85, (255, 170, 120))
    else:
        draw_animal(c, "lion", 820, GY, 0.8, f, flip=True)
        title(c, "NOT MAN NOR BEAST", f, t_man + 4, 600, 85, (255, 120, 100))

def s_tyrant(c, f, lf, n):
    t_god = T.start("he declares himself the universe's only god")
    cam(c, lf, n, (1.05, 1.2), y=(1120, 1100), kicks=[(t_god - _starts[3], 12)])
    sky(c, "fire"); palace(c, 540, 1340, 0.9, 0.6, (90, 40, 50), (255, 160, 60)); ground(c, GY, (80, 36, 40))
    throne(c, 540, GY, 1.3, 0.95)
    draw_char(c, 540, GY, 1.6, "hiranyakashipu", act(f, "raise" if f >= t_god else "sit", 5, hold="sword", expr="stern", mouth=talk(f, t_god, T.end("he declares himself"))))
    sparks(c, 540, 1020, f, t_god, 24, 7, GOLD, 280)
    title(c, "IMMORTAL", f, _starts[3] + 6, 600, 120, (255, 220, 140), hold=40)
    if f >= t_god:
        title(c, "ONLY GOD", f, t_god + 4, 600, 140, (255, 90, 80))

def s_prahlad(c, f, lf, n):
    t_name = T.start("Prahlad, for chanting Vishnu's name")
    cam(c, lf, n, (1.1, 1.25), x=(520, 580), y=(1120, 1100))
    sky(c, "night"); stars(c, f, 60, ymax=600); palace(c, 540, 1360, 0.8, 0.5, (60, 40, 60), (140, 100, 140)); ground(c, GY, (70, 50, 60))
    draw_char(c, 280, GY, 1.5, "hiranyakashipu", act(f, "strike" if f < t_name else "shout", 6, hold="sword", expr="stern"))
    draw_char(c, 740, GY, 0.9, "prahlad", act(f, "namaste", 7, expr="smile"))
    mandala(c, 740, 1180, 220, f, GOLD, 12, 0.9, 0.4)
    c.glow(740, 1180, 180, (255, 240, 180), 0.7, 1.0)
    title(c, "PRAHLAD", f, _starts[4] + 6, 620, 120, (255, 240, 200), hold=45)
    if f >= t_name:
        title(c, "OM NAMO NARAYANAYA", f, t_name + 4, 620, 65, GOLD)

def s_pillar(c, f, lf, n):
    t_roar = T.start('roaring, "Where is your protector?"')
    cam(c, lf, n, (1.15, 1.35), x=(480, 540), y=(1110, 1080), kicks=[(t_roar - _starts[5], 16)])
    sky(c, "storm"); rain(c, f, 80); ground(c, GY, (50, 36, 50))
    pillar(c, 740, GY, 520, 1.25, 0.9)
    draw_char(c, 340, GY, 1.55, "hiranyakashipu", act(f, "strike" if f >= t_roar else "point", 8, hold="mace", expr="stern", mouth=talk(f, t_roar, T.end('roaring, "Where is your protector?"'))))
    draw_char(c, 180, GY, 0.8, "prahlad", act(f, "namaste", 9, expr="smile"))
    lightning(c, 740, 60, 850, f, t_roar, 8)
    sparks(c, 740, 1150, f, t_roar, 24, 11, (255, 200, 100), 280)
    title(c, "WHERE IS HE?", f, t_roar + 4, 620, 110, (255, 100, 100))

def s_burst(c, f, lf, n):
    cam(c, lf, n, (1.2, 1.4), y=(1100, 1070), roll=1.5 * math.sin(lf * 0.1), kicks=[(0, 18)])
    sky(c, "storm"); lightning(c, 540, 20, 800, f, _starts[6] + 2, 9)
    ground(c, GY, (50, 30, 40))
    pillar(c, 540, GY, 520, 1.3, 0.9)
    ring_wave(c, 540, 1150, f, _starts[6], 700, (255, 220, 120))
    sparks(c, 540, 1150, f, _starts[6], 36, 12, (255, 240, 180), 400)
    draw_char(c, 240, GY, 1.4, "hiranyakashipu", act(f, "stand", 10, expr="shock", hold="sword"))
    draw_char(c, 860, GY, 0.8, "prahlad", act(f, "namaste", 11, expr="smile"), flip=True)
    title(c, "SHATTERS!", f, _starts[6] + 4, 600, 130, (255, 220, 100))

def s_narasimha(c, f, lf, n):
    t_half = T.start("half-man, half-lion")
    t_neither = T.start("Neither god, nor man, nor beast")
    cam(c, lf, n, (1.15, 1.35), y=(1090, 1060), kicks=[(_starts[7] - _starts[7], 15)])
    sky(c, "dusk"); stars(c, f, 50, ymax=600); sun(c, 540, 720, 180, f, True, 0.2)
    ground(c, GY, (70, 40, 50))
    rays_burst(c, 540, 1050, f, 120, None, 20, (255, 200, 120, 60), 0.9, 0.5)
    draw_char(c, 540, GY, 1.75, "narasimha", act(f, "shout" if f < t_neither else "raise", 12, hold="trident", expr="stern"))
    draw_char(c, 200, GY, 1.2, "hiranyakashipu", act(f, "stand", 13, expr="shock", hold="sword"))
    draw_char(c, 880, GY, 0.8, "prahlad", act(f, "bless", 14, expr="smile"), flip=True)
    title(c, "NARASIMHA", f, _starts[7] + 6, 600, 140, GOLD, hold=35)
    if f >= t_half and f < t_neither:
        title(c, "HALF-MAN HALF-LION", f, t_half + 4, 620, 80, (255, 220, 160))
    elif f >= t_neither:
        title(c, "AVATAR", f, t_neither + 4, 620, 120, (255, 240, 180))

def s_threshold(c, f, lf, n):
    t_palace = T.start("the threshold of the palace")
    t_inside = T.start("neither inside, nor outside")
    t_thighs = T.start("He places him upon his thighs")
    t_susp = T.start("suspended between earth and sky")
    cam(c, lf, n, (1.1, 1.25), y=(1110, 1090))
    sky(c, "dusk"); sun(c, 840, 620, 140, f, True, 0.2); ground(c, GY, (80, 50, 50))
    pillar(c, 240, GY, 480, 1.1, 0.9); pillar(c, 840, GY, 480, 1.1, 0.9)
    draw_char(c, 540, GY, 1.6, "narasimha", act(f, "strike" if f < t_thighs else "hips", 15, expr="stern"))
    draw_char(c, 640 if f < t_thighs else 540, GY - (180 if f >= t_thighs else 0), 1.2, "hiranyakashipu", act(f, "cry", 16, expr="shock"))
    if f < t_inside:
        title(c, "THE THRESHOLD", f, _starts[8] + 6, 600, 100, (255, 210, 140), hold=40)
    elif f < t_thighs:
        title(c, "NOT INSIDE NOR OUT", f, t_inside + 4, 600, 85, GOLD)
    else:
        title(c, "UPON HIS LAP", f, t_thighs + 4, 600, 110, (255, 180, 120))

def s_twilight(c, f, lf, n):
    t_notday = T.start("neither day, nor night")
    cam(c, lf, n, (1.15, 1.3), y=(1100, 1080))
    sky(c, "dusk"); stars(c, f, 60, ymax=600); sun(c, 540, 1120, 180, f, True, 0.2)
    ground(c, GY, (90, 45, 55))
    mandala(c, 540, 1120, 360, f, GOLD, 14, 0.9, 0.2)
    draw_char(c, 540, GY, 1.65, "narasimha", act(f, "raise", 17, expr="stern"))
    draw_char(c, 540, GY - 170, 1.1, "hiranyakashipu", act(f, "cry", 18, expr="shock"))
    title(c, "TWILIGHT", f, _starts[9] + 6, 620, 130, (255, 220, 140), hold=40)
    if f >= t_notday:
        title(c, "NEITHER DAY NOR NIGHT", f, t_notday + 4, 620, 75, (255, 120, 90))

def s_slay(c, f, lf, n):
    cam(c, lf, n, (1.2, 1.4), y=(1090, 1060), roll=1.0 * math.sin(lf * 0.08), kicks=[(0, 18)])
    sky(c, "fire"); ground(c, GY, (70, 20, 30))
    ring_wave(c, 540, 1100, f, _starts[10], 650, (255, 200, 80))
    sparks(c, 540, 1100, f, _starts[10], 36, 15, (255, 80, 60), 380)
    draw_char(c, 540, GY, 1.7, "narasimha", act(f, "strike", 19, expr="stern"))
    draw_char(c, 540, GY - 160, 1.05, "hiranyakashipu", act(f, "cry", 20, expr="shock"))
    draw_char(c, 880, GY, 0.8, "prahlad", act(f, "namaste", 21, expr="smile"), flip=True)
    title(c, "DIVINE JUSTICE", f, _starts[10] + 6, 620, 110, (255, 240, 180))

def s_destiny(c, f, lf, n):
    t_law = T.start("The law that protects you")
    t_bends = T.start("also knows where it bends")
    cam(c, lf, n, (1.05, 1.18), y=(1110, 1090))
    sky(c, "heaven"); stars(c, f, 70, ymax=600); sun(c, 540, 680, 160, f, True, 0.25)
    hills(c, 1440, 110, (70, 50, 110), 3, 0.45); ground(c, GY, (100, 70, 90))
    for i, r in enumerate((360, 500)):
        mandala(c, 540, 1120, r, f * (1 if i % 2 else -1), GOLD, 14 + i * 4, 0.9, 0.3)
    draw_char(c, 540, GY, 1.6, "narasimha", act(f, "bless", 22, expr="smile"))
    draw_char(c, 240, GY, 0.95, "prahlad", act(f, "namaste", 23, expr="smile"))
    draw_char(c, 840, GY, 1.25, "devotee", act(f, "kneel", 24, expr="smile"), flip=True)
    rays_burst(c, 540, 1120, f, 80, None, 18, (255, 240, 170, 60), 0.9, 0.5)
    title(c, "DESTINY", f, _starts[11] + 6, 600, 140, GOLD, hold=40)
    if f >= t_law and f < t_bends:
        title(c, "THE ETERNAL LAW", f, t_law + 4, 620, 90, (255, 230, 180))
    elif f >= t_bends:
        title(c, "DHARMA PREVAILS", f, t_bends + 4, 620, 95, GOLD)
    if f >= T.end("also knows where it bends") + 15:
        follow_button(c, W / 2, 1740, prog(f, T.end("also knows where it bends") + 15, T.total - 10))

FN = dict(
    intro=s_intro, boon=s_boon, rules=s_rules, tyrant=s_tyrant, prahlad=s_prahlad,
    pillar=s_pillar, burst=s_burst, narasimha=s_narasimha, threshold=s_threshold,
    twilight=s_twilight, slay=s_slay, destiny=s_destiny
)

def render_frame(f):
    c = Canvas()
    name, a, b = shot_at(f)
    lf = f - a; n = b - a
    FN[name](c, f, lf, n)
    c.vignette(0.36)
    if name in FLASH_SHOTS:
        c.flash(0.85 * max(0.0, 1 - lf / 7.0))
    sub(c, f)
    return c.finish()

# ----------------- Audio cues -----------------

def _cues():
    C = [
        (0, "swell", 0.8),
        (T.start("and dares God to try"), "rumble", 0.9),
        (T.start("Hiranyakashipu extracts a terrifying boon"), "chime", 0.9),
        (T.start("He cannot die by day or by night"), "bell", 0.8),
        (T.start("Neither inside nor outside"), "whoosh", 0.7),
        (T.start("Neither on earth nor in the sky"), "thunder", 0.8),
        (T.start("Neither by man nor beast"), "dhol", 0.9),
        (T.start("Armed with immortality"), "swell", 0.85),
        (T.start("he declares himself the universe's only god"), "rumble", 0.95),
        (T.start("and tortures his own son"), "heart", 0.9),
        (T.start("Prahlad, for chanting Vishnu's name"), "sparkle", 0.9),
        (T.start("Enraged, the king strikes a stone pillar"), "thunk", 1.0),
        (T.start('roaring, "Where is your protector?"'), "rumble", 0.9),
        (T.start("The stone shatters"), "impact", 1.0),
        (T.start("The stone shatters") + 4, "slice", 0.8),
        (T.start("Out leaps Narasimha"), "roar", 1.0),
        (T.start("half-man, half-lion"), "dhol", 0.9),
        (T.start("Neither god, nor man, nor beast"), "bell", 0.9),
        (T.start("He drags the tyrant to"), "whoosh", 0.8),
        (T.start("the threshold of the palace"), "thunk", 0.8),
        (T.start("neither inside, nor outside"), "pop", 0.7),
        (T.start("He places him upon his thighs"), "dhol", 0.8),
        (T.start("suspended between earth and sky"), "riser", 0.8),
        (T.start("And as the sun touches the horizon"), "swell", 0.9),
        (T.start("neither day, nor night"), "bell", 0.8),
        (T.start("divine claws tear open"), "slice", 1.0),
        (T.start("divine claws tear open") + 5, "impact", 1.0),
        (T.start("No boon can outwit destiny"), "chime", 1.0),
        (T.start("The law that protects you"), "bell", 0.85),
        (T.start("also knows where it bends"), "sparkle", 0.9),
    ]
    return sorted(C)

CUES = _cues()
MUSIC = dict(style="score", stop=T.start("Enraged, the king strikes a stone pillar"), back=T.start("No boon can outwit destiny"), mood="dark", tempo=74)
