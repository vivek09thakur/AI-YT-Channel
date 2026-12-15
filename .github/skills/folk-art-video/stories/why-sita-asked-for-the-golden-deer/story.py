"""story.py - Why Sita Asked for the Golden Deer in folk2d."""
import math
from folk2d import *
from folk2d.timeline import Timeline

T = Timeline()
GY = 1560

SHOT_DEFS = [
    ("forest_warning", "Sita knows the forest hides demons"),
    ("golden_deer", "an impossible deer made of pure gold"),
    ("lakshmana_warns", "Lakshmana warns her"),
    ("sita_insists", "But Sita insists"),
    ("destiny_plan", "She is not blinded by greed"),
    ("ravana_shadow", "leaving the path open for Ravana to strike"),
    ("hunt_deceit", "Rama shoots the beast"),
    ("fate_empire", "Sometimes, wisdom must pretend to be foolish"),
]

_starts = [0] + [T.start(s) for _, s in SHOT_DEFS[1:]]
SHOTS = [(n, _starts[i], _starts[i + 1] if i + 1 < len(_starts) else T.total) for i, (n, _) in enumerate(SHOT_DEFS)]
FLASH_SHOTS = {"golden_deer", "destiny_plan", "ravana_shadow", "hunt_deceit", "fate_empire"}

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

def title(c, s, f, f0, y=680, size=90, col=GOLD, hold=None):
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

def s_forest_warning(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.1), y=(1140, 1120))
    sky(c, "dusk")
    hills(c, 1420, 100, (40, 60, 50), 3, 0.4)
    tree(c, 80, GY, 1.2, 0.9, (30, 80, 50), (60, 45, 30))
    tree(c, 1000, GY, 1.1, 0.9, (30, 80, 50), (60, 45, 30))
    hut(c, 520, GY, 0.9, 0.9)
    ground(c, GY, (60, 85, 55))
    
    t_beg = T.start("yet she begs Rama to chase")
    draw_char(c, 340, GY, 1.4, "sita", act(f, "point" if f >= t_beg else "stand", 1, expr="neutral", mouth=talk(f, t_beg, T.end("yet she begs Rama to chase"))))
    draw_char(c, 680, GY, 1.4, "rama", act(f, "stand", 2, hold="bow", expr="smile" if f < t_beg else "neutral"))
    
    if f >= t_beg:
        title(c, "THE PLEA", f, t_beg + 4, 660, 100, GOLD, hold=40)

def s_golden_deer(c, f, lf, n):
    cam(c, lf, n, (1.1, 1.25), x=(540, 600), y=(1120, 1100))
    sky(c, "dawn")
    sun(c, 880, 480, 110, f, True, 0.25)
    hills(c, 1440, 80, (80, 120, 80), 5, 0.4)
    ground(c, GY, (75, 110, 65))
    
    t_why = T.start("Why does a wise princess demand")
    t_hide = T.start("a beast whose hide glimmers")
    
    # Ethereal deer glowing
    pulse = 0.8 + 0.2 * math.sin(f * 0.15)
    c.glow(720, GY - 140, 240 * pulse, GOLD, 0.7, 1.0)
    rays_burst(c, 720, GY - 140, f, 80, 260, 16, (255, 230, 100, 70), 1.0, 0.4)
    draw_animal(c, "golden deer", 720, GY, 0.8, f, flip=True)
    
    draw_char(c, 280, GY, 1.35, "sita", act(f, "point", 1, expr="smile"))
    
    if f >= t_why:
        title(c, "GOLDEN ILLUSION", f, t_why + 4, 620, 85, (255, 240, 160), hold=45)
    if f >= t_hide:
        sparks(c, 720, GY - 150, f, t_hide, 18, 4, (255, 235, 140), 220)

def s_lakshmana_warns(c, f, lf, n):
    cam(c, lf, n, (1.1, 1.22), y=(1130, 1110))
    sky(c, "day")
    hills(c, 1440, 100, (70, 110, 75), 4, 0.45)
    ground(c, GY, (90, 120, 70))
    tree(c, 120, GY, 1.1, 0.85)
    
    t_no = T.start("No beast is born of gold")
    t_mar = T.start("it is Maricha in disguise")
    
    draw_char(c, 280, GY, 1.35, "lakshmana", act(f, "point" if f >= t_no else "stand", 1, hold="bow", expr="stern", mouth=talk(f, _starts[2], t_mar)))
    draw_char(c, 560, GY, 1.3, "rama", act(f, "think" if f >= t_mar else "stand", 2, hold="bow", expr="neutral"))
    draw_char(c, 840, GY, 1.25, "sita", act(f, "stand", 3, expr="neutral"), flip=True)
    
    title(c, "A WARNING", f, _starts[2] + 4, 650, 95, (255, 200, 100), hold=35)
    
    if f >= t_mar:
        # Shadow of demon Maricha behind the illusion
        c.glow(560, 1100, 220, (180, 50, 60), 0.5, 1.0)
        title(c, "MARICHA", f, t_mar + 4, 640, 105, (255, 100, 100), hold=40)

def s_sita_insists(c, f, lf, n):
    cam(c, lf, n, (1.2, 1.35), x=(540, 500), y=(1130, 1100))
    sky(c, "dawn")
    hills(c, 1430, 110, (110, 80, 100), 2, 0.4)
    ground(c, GY, (100, 90, 75))
    hut(c, 880, GY, 0.85, 0.8)
    
    t_pet = T.start("She wants it alive as a pet")
    t_skin = T.start("or dead for its skin")
    
    draw_char(c, 420, GY, 1.5, "sita", act(f, "plead" if f < t_skin else "stand", 1, expr="stern" if f >= t_skin else "smile", mouth=talk(f, _starts[3], T.end("or dead for its skin"))))
    draw_char(c, 780, GY, 1.4, "rama", act(f, "walk", 2, hold="bow", expr="neutral"), flip=True)
    
    title(c, "THE DEMAND", f, _starts[3] + 4, 640, 95, GOLD, hold=45)

def s_destiny_plan(c, f, lf, n):
    cam(c, lf, n, (1.05, 1.18), y=(1120, 1100))
    sky(c, "night")
    stars(c, f, 70, ymax=700)
    moon(c, 840, 420, 80)
    hills(c, 1430, 100, (45, 40, 85), 6, 0.4)
    ground(c, GY, (60, 55, 80))
    
    t_dest = T.start("Destiny needs Rama to leave the hermitage")
    
    mandala(c, 460, 1120, 360, f, GOLD, 16, 0.9, 0.25)
    rays_burst(c, 460, 1120, f, 60, 300, 16, (255, 230, 140, 45), 0.9, 0.4)
    
    draw_char(c, 460, GY, 1.5, "sita", act(f, "meditate" if f < t_dest else "stand", 1, expr="closed" if f < t_dest else "smile"))
    
    title(c, "DIVINE WILL", f, _starts[4] + 4, 620, 95, (255, 220, 150), hold=50)
    if f >= t_dest:
        title(c, "DESTINY CALLS", f, t_dest + 4, 620, 90, GOLD, hold=50)

def s_ravana_shadow(c, f, lf, n):
    cam(c, lf, n, (1.1, 1.25), y=(1130, 1100), kicks=[(10, 8)])
    sky(c, "storm")
    rain(c, f, 40)
    hills(c, 1420, 110, (40, 30, 50), 7, 0.4)
    tree(c, 160, GY, 1.2, 0.9, (25, 40, 35), (45, 30, 25))
    tree(c, 920, GY, 1.15, 0.9, (25, 40, 35), (45, 30, 25))
    ground(c, GY, (55, 40, 50))
    
    # Ravana looming ominously in the background shadows
    c.glow(760, 1080, 260, (180, 30, 40), 0.55, 1.0)
    draw_char(c, 760, GY, 1.6, "ravana", act(f, "strike", 4, hold="sword", expr="stern"), flip=True)
    draw_char(c, 340, GY, 1.35, "sita", act(f, "stand", 1, expr="sad"))
    
    lightning(c, 760, 80, 950, f, _starts[5] + 8, 3)
    title(c, "THE TRAP OPENS", f, _starts[5] + 4, 640, 90, (255, 110, 110), hold=55)

def s_hunt_deceit(c, f, lf, n):
    t_scream = T.start("and Maricha screams in Rama's own voice")
    t_draw = T.start("drawing Lakshmana away too")
    
    cam(c, lf, n, (1.15, 1.3), x=(520, 560), y=(1120, 1100), kicks=[(t_scream - _starts[6], 12)])
    sky(c, "dusk" if f < t_scream else "fire")
    hills(c, 1430, 120, (70, 40, 60), 4, 0.45)
    ground(c, GY, (80, 60, 60))
    
    if f < t_scream:
        draw_char(c, 300, GY, 1.45, "rama", act(f, "aim", 1, holdL="bow", expr="stern"))
        draw_animal(c, "golden deer", 820, GY, 0.7, f, flip=True)
        arrow_prog = ease_in(prog(f, _starts[6] + 8, t_scream - 6))
        arrow(c, lerp(420, 780, arrow_prog), lerp(1200, 1380, arrow_prog), 18, 220, 1.1, 1.0, GOLD)
        title(c, "THE SHOT", f, _starts[6] + 4, 650, 100, GOLD, hold=35)
    else:
        # Maricha revealed and calling out deceitfully
        draw_char(c, 780, GY, 1.4, "demon", act(f, "shout", 2, expr="stern", mouth=talk(f, t_scream, t_draw)), flip=True)
        ring_wave(c, 780, 1250, f, t_scream, 500, (255, 150, 80))
        sparks(c, 780, 1250, f, t_scream, 22, 7, (255, 200, 100), 280)
        
        if f >= t_draw:
            draw_char(c, 240, GY, 1.35, "lakshmana", act(f, "run", 3, hold="bow", expr="shock"))
            title(c, "THE ECHO", f, t_draw + 2, 640, 95, (255, 120, 100), hold=40)
        else:
            title(c, "FALSE VOICE", f, t_scream + 4, 640, 90, (255, 160, 120), hold=40)

def s_fate_empire(c, f, lf, n):
    cam(c, lf, n, (1.05, 1.15), y=(1110, 1130))
    sky(c, "heaven")
    sun(c, W / 2, 680, 200, f, True, 0.2)
    hills(c, 1440, 110, (110, 70, 110), 5, 0.45)
    ground(c, GY, (120, 80, 90))
    
    t_empire = T.start("so fate can destroy an empire")
    
    mandala(c, W / 2, 1140, 420, f, GOLD, 18, 0.9, 0.3)
    rays_burst(c, W / 2, 1140, f, 70, None, 18, (255, 230, 150, 60), 0.9, 0.5)
    
    draw_char(c, 360, GY, 1.5, "sita", act(f, "namaste" if f >= t_empire else "stand", 1, expr="smile"))
    draw_char(c, 720, GY, 1.5, "rama", act(f, "bless" if f >= t_empire else "stand", 2, hold="bow", expr="smile"), flip=True)
    
    title(c, "SACRED DESTINY", f, _starts[7] + 4, 620, 85, GOLD, hold=50)
    if f >= t_empire:
        title(c, "THE FALL OF LANKA", f, t_empire + 4, 620, 80, (255, 235, 180), hold=55)

FN = dict(
    forest_warning=s_forest_warning,
    golden_deer=s_golden_deer,
    lakshmana_warns=s_lakshmana_warns,
    sita_insists=s_sita_insists,
    destiny_plan=s_destiny_plan,
    ravana_shadow=s_ravana_shadow,
    hunt_deceit=s_hunt_deceit,
    fate_empire=s_fate_empire,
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

# ---------------- Sound Cues ----------------

def _cues():
    C = [
        (0, "wind", 0.7),
        (T.start("yet she begs Rama to chase"), "chime", 0.8),
        (T.start("an impossible deer made of pure gold"), "sparkle", 1.0),
        (T.start("Why does a wise princess demand"), "swell", 0.7),
        (T.start("Lakshmana warns her"), "thunk", 0.8),
        (T.start("it is Maricha in disguise"), "rumble", 0.8),
        (T.start("But Sita insists"), "bell", 0.7),
        (T.start("She is not blinded by greed"), "sparkle", 0.9),
        (T.start("Destiny needs Rama to leave the hermitage"), "chime", 0.9),
        (T.start("leaving the path open for Ravana to strike"), "thunder", 1.0),
        (T.start("leaving the path open for Ravana to strike") + 8, "dhol", 0.9),
        (T.start("Rama shoots the beast"), "whoosh", 0.9),
        (T.start("Rama shoots the beast") + 14, "slice", 0.9),
        (T.start("and Maricha screams in Rama's own voice"), "boom", 1.0),
        (T.start("drawing Lakshmana away too"), "riser", 0.8),
        (T.start("Sometimes, wisdom must pretend to be foolish"), "bell", 0.9),
        (T.start("so fate can destroy an empire"), "chime", 1.0),
        (T.start("so fate can destroy an empire") + 15, "dhol", 0.9),
    ]
    return sorted(C)

CUES = _cues()
MUSIC = dict(style="bells", sa=146.83)
