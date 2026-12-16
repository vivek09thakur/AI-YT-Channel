"""story.py - Yashoda sees the cosmic universe in little Krishna's mouth."""
import math
from folk2d import *
from folk2d.timeline import Timeline

T = Timeline()
GY = 1560

SHOT_DEFS = [
    ("chase", "A mother runs toward her child"),
    ("wrist", "Yashoda catches young Krishna by the wrist"),
    ("balarama", "His elder brother Balarama"),
    ("innocent", "The boy blinks with wide"),
    ("open_mouth", "Yashoda demands he open his mouth"),
    ("cosmos", "Inside that small mouth"),
    ("gods", "She sees the gods"),
    ("reflection", "and inside that infinite void"),
    ("tremble", "Terrified, she trembles"),
    ("maya", "Then Krishna smiles"),
]

_starts = [0] + [T.start(s) for _, s in SHOT_DEFS[1:]]
SHOTS = [(n, _starts[i], _starts[i + 1] if i + 1 < len(_starts) else T.total) for i, (n, _) in enumerate(SHOT_DEFS)]
FLASH_SHOTS = {"wrist", "cosmos", "gods", "reflection", "maya"}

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

def title(c, s, f, f0, y=680, size=90, col=GOLD, hold=None):
    if f < f0:
        return
    a = 1.0 if hold is None else clamp(1 - (f - f0 - hold) / 12)
    if a > 0:
        c.text(s, W / 2, y, size, col, INK, 8, scale=max(0.01, pop(f, f0)), alpha=a)

def talk(f, a, b):
    return 0.5 * abs(math.sin(f * 0.6)) if a <= f < b else 0.0

def sub(c, f):
    s, t = T.sub(f)
    if s:
        c.subtitle(s, t)

# ---------------- Shot functions ----------------

def s_chase(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.08), y=(1120, 1140))
    sky(c, "dawn")
    sun(c, 840, 500, 110, f, True, 0.25)
    hills(c, 1440, 100, (140, 180, 110), 4, 0.45)
    hut(c, 240, GY, 0.9, 0.8)
    tree(c, 980, GY, 1.2, 0.9)
    ground(c, GY, (185, 140, 95))
    
    t_snitch = T.start("because someone snitched")
    # Yashoda runs in from left
    yx = lerp(120, 360, prog(f, _starts[0], _starts[0] + 60))
    # Krishna holding dirt pot / running away
    kx = lerp(680, 800, prog(f, _starts[0], _starts[0] + 60))
    
    draw_char(c, yx, GY, 1.35, "queen", act(f, "run", 1, expr="stern"), flip=False)
    draw_char(c, kx, GY, 0.9, "krishna", act(f, "run", 2, hold="bowl", expr="shock"), flip=False)
    
    if f >= t_snitch:
        title(c, "EATING DIRT?", f, t_snitch + 4, 620, 80, (255, 140, 100), hold=45)

def s_wrist(c, f, lf, n):
    t_scold = T.start("She scolds him")
    cam(c, lf, n, (1.1, 1.2), x=(520, 520), y=(1160, 1130), kicks=[(0, 8)])
    sky(c, "day")
    hills(c, 1430, 90, (130, 175, 100), 5, 0.45)
    hut(c, 880, GY, 0.8, 0.75)
    tree(c, 100, GY, 1.1, 0.85)
    ground(c, GY, (185, 135, 90))
    
    # Yashoda stands close holding/pointing at Krishna
    draw_char(c, 390, GY, 1.45, "queen", act(f, "point" if f >= t_scold else "hold", 1, expr="stern", mouth=talk(f, t_scold, T.end("She scolds him"))))
    draw_char(c, 680, GY, 0.95, "krishna", act(f, "plead", 2, expr="sad"), flip=True)
    
    if f >= t_scold:
        title(c, "MISCHIEF", f, t_scold + 4, 620, 85, CRIMSON, hold=35)

def s_balarama(c, f, lf, n):
    cam(c, lf, n, (1.05, 1.12), x=(540, 520), y=(1140, 1120))
    sky(c, "day")
    sun(c, 180, 460, 95, f, True, 0.25)
    hills(c, 1440, 100, (140, 180, 110), 6, 0.45)
    tree(c, 960, GY, 1.15, 0.85)
    ground(c, GY, (180, 135, 90))
    
    # Balarama points finger accusingly
    draw_char(c, 240, GY, 1.25, "balarama", act(f, "point", 3, expr="stern"))
    draw_char(c, 540, GY, 1.45, "queen", act(f, "stand", 1, expr="stern"))
    draw_char(c, 820, GY, 0.95, "krishna", act(f, "cradle", 2, expr="neutral"), flip=True)
    
    title(c, "BALARAMA", f, _starts[2] + 4, 620, 85, GOLD, hold=40)

def s_innocent(c, f, lf, n):
    t_nothing = T.start("he swallowed nothing")
    cam(c, lf, n, (1.2, 1.3), x=(540, 560), y=(1130, 1100))
    sky(c, "dawn")
    hills(c, 1440, 80, (160, 150, 120), 4, 0.45)
    ground(c, GY, (185, 135, 90))
    
    draw_char(c, 340, GY, 1.45, "queen", act(f, "hips", 1, expr="stern"))
    draw_char(c, 680, GY, 1.1, "krishna", act(f, "namaste" if f < t_nothing else "plead", 2, expr="smile" if f < t_nothing else "innocent", mouth=talk(f, _starts[3], T.end("he swallowed nothing"))), flip=True)
    
    if f >= t_nothing:
        title(c, "NOT GUILTY!", f, t_nothing + 2, 630, 85, (255, 230, 140), hold=35)

def s_open_mouth(c, f, lf, n):
    t_lips = T.start("Krishna parts his tiny lips")
    t_nomud = T.start("But there is no mud")
    cam(c, lf, n, (1.25, 1.45), x=(540, 540), y=(1100, 1080), kicks=[(t_lips - _starts[4], 8)] if f >= t_lips else ())
    sky(c, "dusk")
    ground(c, GY, (150, 100, 80))
    
    draw_char(c, 320, GY, 1.45, "queen", act(f, "point" if f < t_lips else "bow", 1, expr="stern" if f < t_nomud else "shock"))
    
    k_pose = "stand" if f < t_lips else "raise"
    k_expr = "neutral" if f < t_lips else "smile"
    draw_char(c, 700, GY, 1.25, "krishna", act(f, k_pose, 2, expr=k_expr), flip=True)
    
    if f >= t_lips:
        # Glow emanating from Krishna's mouth
        c.glow(660, 1080, 160 + 20 * math.sin(f * 0.4), (255, 220, 140), 0.75, 1.0)
        ring_wave(c, 660, 1080, f, t_lips, 350, (255, 220, 140), 1.0, 30)
    
    if f >= t_nomud:
        title(c, "NO MUD", f, t_nomud + 4, 630, 85, (255, 240, 200), hold=35)

def s_cosmos(c, f, lf, n):
    t_suns = T.start("suns, moons, burning stars")
    t_oceans = T.start("and oceans crashing")
    cam(c, lf, n, (1.1, 1.35), x=(W / 2, W / 2), y=(1050, 1000), kicks=[(0, 12)])
    sky(c, "night")
    stars(c, f, 140, ymax=1600)
    
    # Grand cosmic vortex
    swirl(c, W / 2, 950, f, 1.5, 0.8, (120, 80, 240))
    mandala(c, W / 2, 950, 380, f, GOLD, 16, 0.9, 0.4)
    mandala(c, W / 2, 950, 560, -f * 0.6, (140, 210, 255), 24, 0.8, 0.25)
    rays_burst(c, W / 2, 950, f, 120, None, 18, (255, 240, 160, 70), 0.9, 0.5)
    
    moon(c, 260, 580, 70)
    sun(c, 820, 580, 85, f, True, 0.3)
    
    if f >= t_oceans:
        ocean(c, 1480, f)
    ground(c, GY + 40, (30, 20, 55))
    
    # Tiny Yashoda witnessing from the corner
    draw_char(c, 240, GY + 40, 1.2, "queen", act(f, "cry", 1, expr="shock"))
    # Cosmic Krishna in divine blessing form
    draw_char(c, W / 2, GY + 40, 1.6, "krishna", act(f, "bless", 2, expr="smile", hold="flute"))
    
    title(c, "THE COSMOS", f, _starts[5] + 6, 620, 90, GOLD, hold=45)

def s_gods(c, f, lf, n):
    cam(c, lf, n, (1.15, 1.28), x=(W / 2, W / 2), y=(1100, 1080))
    sky(c, "heaven")
    stars(c, f, 90, ymax=1200)
    mandala(c, W / 2, 880, 420, f * 0.5, (255, 225, 140), 20, 0.85, 0.35)
    rays_burst(c, W / 2, 880, f, 100, None, 22, (255, 250, 200, 60), 0.85, 0.4)
    hills(c, 1450, 100, (60, 30, 90), 7, 0.45)
    ground(c, GY, (45, 30, 65))
    
    # Gods revealed in the vision: Brahma, Shiva, Vishnu/Krishna
    draw_char(c, 260, GY, 1.3, "shiva", act(f, "bless", 4, hold="trident", expr="smile"))
    draw_char(c, W / 2, GY, 1.55, "krishna", act(f, "bless", 1, hold="flute", expr="smile"))
    draw_char(c, 820, GY, 1.3, "brahma", act(f, "bless", 5, expr="smile"), flip=True)
    
    title(c, "ALL CREATION", f, _starts[6] + 6, 620, 85, (255, 240, 170), hold=45)

def s_reflection(c, f, lf, n):
    t_horror = T.start("staring in horror")
    cam(c, lf, n, (1.1, 1.25), x=(540, 520), y=(1120, 1100), kicks=[(t_horror - _starts[7], 10)] if f >= t_horror else ())
    sky(c, "night")
    stars(c, f, 80, ymax=1000)
    swirl(c, 700, 1000, f, 1.2, 0.7, (180, 90, 220))
    c.glow(700, 1000, 260, (210, 140, 255), 0.5, 0.9)
    ground(c, GY, (35, 25, 50))
    
    # Yashoda sees herself reflected in the cosmic mirror
    draw_char(c, 300, GY, 1.45, "queen", act(f, "cry", 1, expr="shock"))
    # Floating spectral reflection of Yashoda inside the void
    draw_char(c, 700, GY - 80, 1.15, "queen", act(f, "kneel", 2, expr="shock"), flip=True)
    
    if f >= t_horror:
        title(c, "INFINITE VOID", f, t_horror + 4, 620, 85, (255, 120, 120), hold=40)

def s_tremble(c, f, lf, n):
    cam(c, lf, n, (1.2, 1.38), x=(W / 2, 520), y=(1130, 1100), roll=0.8 * math.sin(lf * 0.1))
    sky(c, "night")
    stars(c, f, 100)
    rays_burst(c, 720, 980, f, 100, None, 20, (255, 220, 130, 70), 0.9, 0.4)
    mandala(c, 720, 980, 360, f * 0.4, GOLD, 16, 0.9, 0.3)
    ground(c, GY, (40, 30, 60))
    
    # Yashoda prostrating / trembling before the divine child
    draw_char(c, 280, GY, 1.35, "queen", act(f, "kneel", 1, expr="shock"))
    draw_char(c, 720, GY, 1.6, "krishna", act(f, "bless", 2, hold="flute", expr="smile"), flip=True)
    
    title(c, "SUPREME LORD", f, _starts[8] + 6, 620, 85, GOLD, hold=50)

def s_maya(c, f, lf, n):
    t_maya = T.start("casts his divine illusion")
    t_boy = T.start("and instantly becomes just her helpless")
    
    cam(c, lf, n, (1.1, 1.0), x=(W / 2, W / 2), y=(1120, 1130))
    # Smooth shift back to sweet Gokul daylight
    if f < t_maya:
        sky(c, "night")
        mandala(c, 680, 1100, 300, f, GOLD, 14, 0.9, 0.5)
    else:
        sky(c, "day")
        sun(c, 840, 480, 100, f, True, 0.25)
        hills(c, 1440, 90, (140, 180, 110), 4, 0.45)
    
    ground(c, GY, (185, 140, 95))
    tree(c, 140, GY, 1.15, 0.85)
    
    if f < t_boy:
        draw_char(c, 360, GY, 1.45, "queen", act(f, "kneel", 1, expr="shock" if f < t_maya else "smile"))
        draw_char(c, 700, GY, 1.25, "krishna", act(f, "bless" if f < t_maya else "stand", 2, expr="smile"), flip=True)
    else:
        # Mother lovingly embracing / cradling her little boy
        draw_char(c, 440, GY, 1.45, "queen", act(f, "cradle", 1, expr="smile"))
        draw_char(c, 680, GY, 0.95, "krishna", act(f, "namaste", 2, expr="smile"), flip=True)
    
    if t_maya <= f < t_boy:
        ring_wave(c, 700, 1100, f, t_maya, 600, (255, 230, 150), 1.0, 35)
        sparks(c, 700, 1100, f, t_maya, 24, 7, (255, 240, 160), 280)
        title(c, "MAYA", f, t_maya + 4, 620, 90, (255, 215, 120), hold=30)
    
    if f >= t_boy:
        title(c, "LITTLE KRISHNA", f, t_boy + 4, 620, 85, GOLD)

FN = {
    "chase": s_chase,
    "wrist": s_wrist,
    "balarama": s_balarama,
    "innocent": s_innocent,
    "open_mouth": s_open_mouth,
    "cosmos": s_cosmos,
    "gods": s_gods,
    "reflection": s_reflection,
    "tremble": s_tremble,
    "maya": s_maya,
}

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

# ---------------- Sound cues ----------------

def _cues():
    C = [
        (0, "whoosh", 0.7),
        (T.start("because someone snitched"), "pop", 0.7),
        (T.start("Yashoda catches young Krishna"), "thunk", 0.9),
        (T.start("She scolds him"), "dhol", 0.7),
        (T.start("His elder brother Balarama"), "pop", 0.7),
        (T.start("The boy blinks with wide"), "sparkle", 0.8),
        (T.start("he swallowed nothing"), "chime", 0.7),
        (T.start("Yashoda demands he open his mouth"), "riser", 0.8),
        (T.start("Krishna parts his tiny lips"), "sparkle", 0.9),
        (T.start("But there is no mud"), "bell", 0.8),
        (T.start("Inside that small mouth"), "rumble", 1.0),
        (T.start("Inside that small mouth") + 10, "swell", 1.0),
        (T.start("suns, moons, burning stars"), "sparkle", 0.9),
        (T.start("and oceans crashing"), "rumble", 0.9),
        (T.start("She sees the gods"), "chime", 0.9),
        (T.start("and inside that infinite void"), "heart", 0.9),
        (T.start("staring in horror"), "thunk", 0.8),
        (T.start("Terrified, she trembles"), "heart", 1.0),
        (T.start("Then Krishna smiles"), "sparkle", 0.8),
        (T.start("casts his divine illusion"), "whoosh", 0.9),
        (T.start("casts his divine illusion") + 8, "bell", 0.9),
        (T.start("and instantly becomes just her helpless"), "chime", 0.9),
    ]
    return sorted(C)

CUES = _cues()
MUSIC = dict(style="bells", sa=146.83)
