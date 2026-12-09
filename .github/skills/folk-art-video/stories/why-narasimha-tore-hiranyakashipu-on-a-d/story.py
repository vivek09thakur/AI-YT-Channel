"""story.py - Why Narasimha Tore Hiranyakashipu on a Doorstep in folk2d."""
import math
from folk2d import *
from folk2d.timeline import Timeline

T = Timeline()
GY = 1560

SHOT_DEFS = [
    ("boon_ask", "A demon emperor asked for immortality"),
    ("boon_list", "Hiranyakashipu demanded a boon"),
    ("boon_conditions", "Not inside his palace"),
    ("arrogance", "He thought every doorway of fate was shut"),
    ("twilight", "Until twilight bleeds across the sky"),
    ("pillar_burst", "A pillar bursts into splinters"),
    ("narasimha_reveal", "Out steps a nightmare of divine fury"),
    ("threshold", "He drags the tyrant to the threshold"),
    ("the_kill", "No blades"),
    ("moral", "Man builds walls against truth"),
]

_starts = [0] + [T.start(s) for _, s in SHOT_DEFS[1:]]
SHOTS = [(n, _starts[i], _starts[i + 1] if i + 1 < len(_starts) else T.total) for i, (n, _) in enumerate(SHOT_DEFS)]
FLASH_SHOTS = {"pillar_burst", "the_kill", "moral"}

def shot_at(f):
    for n, a, b in SHOTS:
        if a <= f < b: return n, a, b
    return SHOTS[-1]

def cam(c, lf, n, z=(1.0, 1.0), x=(W / 2, W / 2), y=(1130, 1130), roll=0.0, kicks=()):
    p = smooth(lf / max(1, n)); creep = lf * 0.0004
    kx = ky = 0.0
    for f0, amp in kicks:
        d = lf - f0
        if 0 <= d < 9:
            kx += amp * math.sin(d * 2.4) * (1 - d / 9)
            ky += amp * 0.6 * math.cos(d * 3.1) * (1 - d / 9)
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

# ---------------- Shot Functions ----------------

def s_boon_ask(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.12), x=(540, 500), y=(1140, 1120))
    sky(c, "fire"); fire(c, 540, GY, 0.9, f)
    hills(c, 1440, 110, (110, 40, 40), 5, 0.45); ground(c, GY, (80, 35, 40))
    t_outsmart = T.start("and thought he outsmarted")
    
    draw_char(c, 780, GY, 1.35, "brahma", act(f, "bless", 2, expr="smile"), flip=True)
    draw_char(c, 300, GY, 1.35, "hiranyakashipu", act(f, "kneel" if f < t_outsmart else "raise", 1, expr="stern", mouth=talk(f, 0, t_outsmart)))
    
    if f >= t_outsmart:
        sparks(c, 300, 1200, f, t_outsmart, 18, 2, GOLD, 220)
        title(c, "IMMORTALITY?", f, t_outsmart + 4, 640, 100, (255, 120, 90), hold=45)

def s_boon_list(c, f, lf, n):
    t_man = T.start("man, or beast could kill him")
    cam(c, lf, n, (1.05, 1.18), y=(1130, 1100))
    sky(c, "storm"); stars(c, f, 30, ymax=600)
    hills(c, 1430, 120, (50, 30, 60), 6, 0.45); palace(c, 540, 1340, 0.8, 0.55); ground(c, GY, (70, 45, 60))
    
    draw_char(c, 540, GY, 1.5, "hiranyakashipu", act(f, "hips" if f < t_man else "shout", 3, hold="sword", expr="stern", mouth=talk(f, T.start("Hiranyakashipu demanded a boon"), T.end("man, or beast could kill him"))))
    
    title(c, "THE BOON", f, _starts[1] + 4, 620, 110, GOLD, hold=50)
    if f >= t_man:
        draw_animal(c, "lion", 880, GY, 0.7, f, flip=True)
        draw_char(c, 200, GY, 1.1, "warrior", act(f, "kneel", 4, expr="sad"))

def s_boon_conditions(c, f, lf, n):
    t_day = T.start("Not by day, nor by night")
    t_earth = T.start("Not on the earth, nor in the sky")
    t_weap = T.start("Not with a weapon forged")
    
    cam(c, lf, n, (1.1, 1.22), y=(1130, 1120))
    if f < t_day:
        sky(c, "day"); sun(c, 860, 480, 100, f, True, 0.25)
    elif f < t_earth:
        sky(c, "night"); moon(c, 220, 480, 80); stars(c, f, 60, ymax=700)
    else:
        sky(c, "dusk"); stars(c, f, 40, ymax=600)
        
    palace(c, 820, 1360, 0.7, 0.5); pillar(c, 240, 1500, 380, 1.0, 0.8); ground(c, GY, (90, 60, 50))
    
    draw_char(c, 540, GY, 1.45, "hiranyakashipu", act(f, "stand" if f < t_weap else "fight", 2, hold="talwar" if f >= t_weap else None, expr="stern"))
    
    if f < t_day:
        title(c, "NOT INSIDE OR OUT", f, _starts[2] + 4, 620, 86, (255, 230, 180), hold=40)
    elif f < t_earth:
        title(c, "NOT DAY OR NIGHT", f, t_day + 4, 620, 88, (200, 220, 255), hold=40)
    elif f < t_weap:
        title(c, "NEITHER EARTH NOR SKY", f, t_earth + 4, 620, 78, GOLD, hold=40)
    else:
        title(c, "NO WEAPON", f, t_weap + 4, 620, 96, (255, 120, 120), hold=40)

def s_arrogance(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.15), x=(540, 480), y=(1140, 1110))
    sky(c, "fire"); throne(c, 360, 1420, 1.1, 0.95); ground(c, GY, (80, 40, 50))
    palace(c, 850, 1340, 0.65, 0.5)
    
    draw_char(c, 360, GY, 1.4, "hiranyakashipu", act(f, "sit", 5, hold="talwar", expr="stern"))
    draw_char(c, 800, GY, 0.9, "prahlad", act(f, "namaste", 6, expr="smile"), flip=True)
    c.glow(800, 1350, 140, (255, 240, 160), 0.5, 1.0)
    
    title(c, "FATE SEALED?", f, _starts[3] + 6, 620, 110, (255, 200, 100), hold=45)

def s_twilight(c, f, lf, n):
    t_neither = T.start("neither day nor night")
    cam(c, lf, n, (1.08, 1.25), y=(1130, 1100))
    c.gradient([(0, (80, 20, 40)), (0.5, (210, 85, 45)), (1, (240, 180, 60))])
    sun(c, W / 2, 880, 180, f, True, 0.15); stars(c, f, 30, ymax=550)
    hills(c, 1440, 120, (70, 30, 50), 4, 0.45); ground(c, GY, (85, 45, 40))
    
    pillar(c, 540, 1480, 450, 1.2, 0.9)
    draw_char(c, 240, GY, 1.35, "hiranyakashipu", act(f, "point", 7, hold="talwar", expr="stern"))
    draw_char(c, 840, GY, 0.9, "prahlad", act(f, "namaste", 8, expr="smile"), flip=True)
    
    if f >= t_neither:
        c.glow(540, 1200, 180, (255, 210, 120), 0.8, 0.9)
        title(c, "TWILIGHT", f, t_neither + 2, 620, 130, GOLD, hold=35)

def s_pillar_burst(c, f, lf, n):
    cam(c, lf, n, (1.2, 1.42), y=(1120, 1080), kicks=[(0, 16)])
    sky(c, "storm"); rain(c, f, 40)
    ground(c, GY, (60, 40, 50))
    
    lightning(c, 540, 40, 950, f, _starts[5] + 2, 3)
    ring_wave(c, 540, 1200, f, _starts[5], 650, (255, 220, 140))
    sparks(c, 540, 1200, f, _starts[5], 36, 12, (255, 240, 180), 380)
    
    draw_char(c, 240, GY, 1.35, "hiranyakashipu", act(f, "shout", 9, hold="talwar", expr="shock"))
    draw_char(c, 840, GY, 0.9, "prahlad", act(f, "kneel", 10, expr="smile"), flip=True)
    c.glow(540, 1180, 260, (255, 200, 90), 0.9, 1.0)
    
    title(c, "THE PILLAR CRACKS", f, _starts[5] + 4, 620, 84, GOLD, hold=40)

def s_narasimha_reveal(c, f, lf, n):
    t_half = T.start("Half-man, half-lion")
    cam(c, lf, n, (1.18, 1.38), y=(1130, 1090), kicks=[(6, 12)])
    sky(c, "fire"); ground(c, GY, (70, 30, 40))
    mandala(c, 540, 1120, 480, f, GOLD, 16, 0.9, 0.4)
    rays_burst(c, 540, 1120, f, 90, None, 20, (255, 220, 110, 60), 0.9, 0.6)
    
    draw_char(c, 540, GY, 1.68, "narasimha", act(f, "shout" if f < t_half else "raise", 11, expr="stern"))
    draw_char(c, 160, GY, 1.25, "hiranyakashipu", act(f, "cry", 12, hold="talwar", expr="shock"))
    draw_char(c, 900, GY, 0.9, "prahlad", act(f, "namaste", 13, expr="smile"), flip=True)
    
    title(c, "NARASIMHA", f, _starts[6] + 8, 620, 140, GOLD, hold=50)

def s_threshold(c, f, lf, n):
    t_lap = T.start("He heaves him onto his lap")
    cam(c, lf, n, (1.12, 1.26), y=(1130, 1110))
    c.gradient([(0, (90, 30, 50)), (0.6, (200, 90, 50)), (1, (240, 180, 80))])
    
    pillar(c, 240, 1500, 440, 1.1, 0.95); pillar(c, 840, 1500, 440, 1.1, 0.95)
    c.rrect(180, GY - 40, 900, GY, 16, (140, 100, 70), INK, 5)
    ground(c, GY, (80, 50, 40))
    
    if f < t_lap:
        draw_char(c, 480, GY, 1.5, "narasimha", act(f, "fight", 14, expr="stern"))
        draw_char(c, 620, GY, 1.3, "hiranyakashipu", act(f, "plead", 15, expr="shock"), flip=True)
        title(c, "THE THRESHOLD", f, _starts[7] + 6, 620, 96, (255, 230, 160), hold=45)
    else:
        draw_char(c, 540, GY, 1.55, "narasimha", act(f, "strike", 16, expr="stern"))
        draw_char(c, 540, GY - 160, 1.15, "hiranyakashipu", act(f, "cry", 17, expr="shock"))
        title(c, "ON THE LAP", f, t_lap + 4, 620, 110, GOLD, hold=40)

def s_the_kill(c, f, lf, n):
    t_bows = T.start("No bows")
    t_claws = T.start("Just razor-sharp claws")
    cam(c, lf, n, (1.25, 1.45), y=(1100, 1080), roll=1.2 * math.sin(lf * 0.08), kicks=[(t_claws - _starts[8], 15)])
    sky(c, "fire"); rain(c, f, 50)
    ground(c, GY, (70, 25, 30))
    
    for x in (160, 920): fire(c, x, GY, 0.8, f)
    
    draw_char(c, 540, GY, 1.62, "narasimha", act(f, "strike", 18, expr="stern"))
    draw_char(c, 540, GY - 170, 1.15, "hiranyakashipu", act(f, "cry", 19, expr="shock"))
    
    if f >= t_claws:
        sparks(c, 540, 1140, f, t_claws, 32, 14, (255, 80, 60), 320)
        ring_wave(c, 540, 1140, f, t_claws, 600, (255, 160, 90))
        title(c, "JUST CLAWS", f, t_claws + 4, 620, 120, (255, 90, 80), hold=50)
    elif f >= t_bows:
        title(c, "NO BOWS", f, t_bows + 2, 620, 110, GOLD, hold=25)
    else:
        title(c, "NO BLADES", f, _starts[8] + 2, 620, 110, GOLD, hold=25)

def s_moral(c, f, lf, n):
    t_crack = T.start("but the divine always finds")
    cam(c, lf, n, (1.05, 1.16), y=(1120, 1130))
    sky(c, "heaven"); sun(c, W / 2, 740, 200, f, True, 0.2); stars(c, f, 60, ymax=600)
    hills(c, 1440, 120, (90, 45, 110), 6, 0.5); ground(c, GY, (100, 65, 75))
    
    mandala(c, W / 2, 1140, 460, f, GOLD, 18, 0.9, 0.25)
    rays_burst(c, W / 2, 1140, f, 80, None, 18, (255, 240, 160, 50), 0.9, 0.5)
    
    draw_char(c, 460, GY, 1.5, "narasimha", act(f, "bless", 20, expr="smile"))
    draw_char(c, 780, GY, 1.0, "prahlad", act(f, "namaste", 21, expr="smile"), flip=True)
    c.glow(780, 1340, 160, (255, 230, 140), 0.6, 1.0)
    
    title(c, "DHARMA PREVAILS", f, t_crack + 4, 620, 92, GOLD, hold=None)
    if f >= T.end("but the divine always finds the crack") + 15:
        follow_button(c, W / 2, 1740, prog(f, T.end("but the divine always finds the crack") + 15, T.total - 8))

FN = {
    "boon_ask": s_boon_ask,
    "boon_list": s_boon_list,
    "boon_conditions": s_boon_conditions,
    "arrogance": s_arrogance,
    "twilight": s_twilight,
    "pillar_burst": s_pillar_burst,
    "narasimha_reveal": s_narasimha_reveal,
    "threshold": s_threshold,
    "the_kill": s_the_kill,
    "moral": s_moral,
}

def render_frame(f):
    c = Canvas()
    name, a, b = shot_at(f)
    lf = f - a
    n = b - a
    FN[name](c, f, lf, n)
    c.vignette(0.36)
    if name in FLASH_SHOTS:
        c.flash(0.8 * max(0.0, 1 - lf / 7.0))
    sub(c, f)
    return c.finish()

# ---------------- Sound ----------------

def _cues():
    C = [
        (0, "swell", 0.8),
        (T.start("A demon emperor asked for immortality"), "bell", 0.8),
        (T.start("and thought he outsmarted death itself"), "pop", 0.7),
        (T.start("Hiranyakashipu demanded a boon"), "thunk", 0.8),
        (T.start("man, or beast could kill him"), "dhol", 0.8),
        (T.start("Not inside his palace"), "whoosh", 0.7),
        (T.start("Not by day, nor by night"), "chime", 0.7),
        (T.start("Not on the earth, nor in the sky"), "riser", 0.7),
        (T.start("Not with a weapon forged by hands"), "slice", 0.8),
        (T.start("He thought every doorway of fate was shut"), "thunk", 0.9),
        (T.start("Until twilight bleeds across the sky"), "swell", 0.9),
        (T.start("neither day nor night"), "heart", 0.8),
        (T.start("A pillar bursts into splinters"), "rumble", 1.0),
        (T.start("A pillar bursts into splinters") + 4, "slice", 0.9),
        (T.start("Out steps a nightmare of divine fury"), "thunk", 1.0),
        (T.start("Out steps a nightmare of divine fury") + 10, "dhol", 1.0),
        (T.start("Half-man, half-lion"), "bell", 0.8),
        (T.start("beast nor human"), "pop", 0.7),
        (T.start("He drags the tyrant to the threshold"), "whoosh", 0.9),
        (T.start("neither inside the hall nor outside in the yard"), "thunk", 0.8),
        (T.start("He heaves him onto his lap"), "dhol", 0.9),
        (T.start("neither earth nor sky"), "heart", 0.8),
        (T.start("No blades"), "slice", 0.8),
        (T.start("No bows"), "slice", 0.8),
        (T.start("Just razor-sharp claws"), "thunk", 1.0),
        (T.start("Just razor-sharp claws") + 6, "rumble", 0.9),
        (T.start("Man builds walls against truth"), "swell", 0.8),
        (T.start("but the divine always finds the crack"), "chime", 1.0),
        (T.start("but the divine always finds the crack") + 25, "sparkle", 0.9),
    ]
    return sorted(C)

CUES = _cues()
MUSIC = dict(style="bells", sa=146.83)
