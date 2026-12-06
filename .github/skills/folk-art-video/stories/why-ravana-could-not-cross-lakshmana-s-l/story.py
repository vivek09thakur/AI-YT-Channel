"""story.py - Why Ravana Could Not Cross Lakshmana's Line."""
import math
from folk2d import *
from folk2d.timeline import Timeline

T = Timeline()
GY = 1560

SHOT_DEFS = [
    ("hook", "A single line drawn in the dust"),
    ("departure", "Lakshmana leaves Sita alone"),
    ("drawing", "Before stepping away"),
    ("mantra", "He chants a sacred mantra"),
    ("disguise", "Ravana arrives disguised as a starving"),
    ("fire_barrier", "But when his foot touches the line"),
    ("vow", "The lord of demons cannot overpower"),
    ("deceit", "So Ravana plays on Sita's compassion"),
    ("crossing", "To save a beggar from hunger"),
    ("trap", "the golden deer's trap snaps shut"),
    ("moral", "The strongest magic cannot protect us"),
]

_starts = [0] + [T.start(s) for _, s in SHOT_DEFS[1:]]
SHOTS = [(n, _starts[i], _starts[i + 1] if i + 1 < len(_starts) else T.total) for i, (n, _) in enumerate(SHOT_DEFS)]
FLASH_SHOTS = {"fire_barrier", "crossing", "trap"}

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

def rekha_line(c, x0, x1, y, f, glow_int=1.0):
    c.line([(x0, y), (x1, y)], (255, 110, 40), 10)
    c.line([(x0, y), (x1, y)], GOLD, 4)
    if glow_int > 0:
        for gx in range(int(x0), int(x1), 70):
            gy = y - 10 + 6 * math.sin(f * 0.2 + gx * 0.05)
            c.glow(gx, gy, 45 * glow_int, (255, 180, 60), 0.5 * glow_int, 1.0)

# ---------------- shots ----------------
def s_hook(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.15), y=(1160, 1120))
    sky(c, "storm")
    hills(c, 1440, 100, (60, 40, 80), 5, 0.4)
    ground(c, GY, (110, 50, 45))
    rekha_line(c, -100, W + 100, GY + 25, f, 1.0)
    t_ravana = T.start("holds back the ten-headed")
    draw_char(c, 780, GY, 1.55, "ravana", act(f, "strike" if f >= t_ravana else "hips", 1, hold="sword", expr="stern"), flip=True)
    draw_char(c, 320, GY, 1.35, "sita", act(f, "namaste", 2, expr="sad"))
    if f >= t_ravana:
        ring_wave(c, 620, GY, f, t_ravana, 480, (255, 130, 50))
        sparks(c, 620, GY, f, t_ravana, 24, 7, (255, 200, 90), 240)
        title(c, "LAKSHMAN REKHA", f, t_ravana + 4, 620, 100, GOLD, hold=50)

def s_departure(c, f, lf, n):
    cam(c, lf, n, (1.05, 1.18), x=(480, 560), y=(1140, 1110))
    sky(c, "dusk")
    sun(c, 840, 520, 100, f, True, 0.25)
    hills(c, 1440, 90, (80, 70, 120), 4, 0.4)
    tree(c, 120, GY, 1.2, 0.9)
    hut(c, 360, GY, 1.05, 0.95)
    ground(c, GY, (140, 90, 65))
    draw_char(c, 390, GY, 1.25, "sita", act(f, "stand", 1, expr="sad"))
    q = ease_io(prog(f, _starts[1], _starts[1] + 60))
    lx = lerp(580, 720, q)
    draw_char(c, lx, GY, 1.35, "lakshmana", act(f, "walk" if f < _starts[1] + 55 else "stand", 2, hold="bow", expr="stern"))
    title(c, "ALONE IN THE FOREST", f, _starts[1] + 10, 640, 85, CREAM, hold=45)

def s_drawing(c, f, lf, n):
    cam(c, lf, n, (1.1, 1.25), x=(540, 520), y=(1160, 1140))
    sky(c, "dawn")
    hills(c, 1440, 100, (110, 80, 110), 3, 0.4)
    hut(c, 260, GY, 0.9, 0.9)
    tree(c, 980, GY, 1.1, 0.95)
    ground(c, GY, (150, 95, 60))
    draw_char(c, 290, GY, 1.2, "sita", act(f, "stand", 1, expr="neutral"))
    t_drag = T.start("he drags the tip of")
    t_earth = T.start("his bow across the dry earth")
    qx = ease_io(prog(f, t_drag, t_earth + 30))
    lx = lerp(450, 680, qx)
    draw_char(c, lx, GY, 1.4, "lakshmana", act(f, "aim" if f >= t_drag else "stand", 2, holdL="bow", expr="stern"))
    drawn_x = lerp(460, 720, qx)
    rekha_line(c, 460, max(465, drawn_x), GY + 15, f, 0.7 if f >= t_drag else 0.0)
    if f >= t_drag:
        sparks(c, drawn_x, GY + 15, f, f - 2, 8, 3, (255, 210, 120), 100)
    title(c, "SACRED BOUNDARY", f, t_earth, 640, 90, GOLD, hold=40)

def s_mantra(c, f, lf, n):
    cam(c, lf, n, (1.15, 1.25), y=(1130, 1100))
    sky(c, "heaven")
    hills(c, 1440, 110, (130, 85, 120), 2, 0.35)
    hut(c, 260, GY, 0.85, 0.9)
    ground(c, GY, (140, 85, 55))
    rekha_line(c, 440, 760, GY + 15, f, 1.2)
    mandala(c, 560, GY - 100, 360, f, GOLD, 14, 0.85, 0.35)
    draw_char(c, 270, GY, 1.2, "sita", act(f, "namaste", 1, expr="smile"))
    t_evil = T.start("Nothing evil can cross")
    draw_char(c, 560, GY, 1.45, "lakshmana", act(f, "bless", 2, hold="bow", expr="stern", mouth=talk(f, _starts[3], t_evil)))
    rays_burst(c, 560, GY - 80, f, 80, None, 16, (255, 230, 140, 60), 0.9, 0.5)
    if f >= t_evil:
        title(c, "NO EVIL SHALL PASS", f, t_evil + 6, 620, 95, (255, 220, 130), hold=45)

def s_disguise(c, f, lf, n):
    cam(c, lf, n, (1.05, 1.2), x=(540, 620), y=(1140, 1120))
    sky(c, "dusk")
    sun(c, 840, 560, 110, f, True, 0.25)
    hills(c, 1440, 100, (120, 70, 90), 4, 0.4)
    hut(c, 260, GY, 0.95, 0.95)
    ground(c, GY, (145, 95, 65))
    rekha_line(c, 460, 500, GY + 20, f, 0.6)
    draw_char(c, 290, GY, 1.25, "sita", act(f, "stand", 1, expr="neutral"))
    t_alms = T.start("He demands alms")
    q_walk = ease_io(prog(f, _starts[4], _starts[4] + 45))
    rx = lerp(880, 680, q_walk)
    draw_char(c, rx, GY, 1.35, "sage", act(f, "plead" if f >= t_alms else "walk", 3, hold="bowl", expr="sad" if f >= t_alms else "neutral"), flip=True)
    c.glow(rx, 1160, 180, (255, 140, 50), 0.35 + 0.15 * math.sin(f * 0.2), 1.0)
    title(c, "THE DISGUISE", f, _starts[4] + 8, 640, 105, (255, 200, 120), hold=40)

def s_fire_barrier(c, f, lf, n):
    t_erupt = T.start("searing flames erupt")
    cam(c, lf, n, (1.1, 1.3), y=(1130, 1100), kicks=[(t_erupt - _starts[5], 16)])
    sky(c, "fire")
    ground(c, GY, (90, 45, 45))
    rekha_line(c, 480, 540, GY + 20, f, 2.0)
    draw_char(c, 280, GY, 1.25, "sita", act(f, "stand", 1, expr="shock"))
    draw_char(c, 740, GY, 1.5, "ravana", act(f, "shout", 2, hold="sword", expr="shock"), flip=True)
    for fx in (490, 520, 560):
        fire(c, fx, GY + 20, 1.2, f)
    ring_wave(c, 520, GY, f, t_erupt, 600, (255, 140, 40))
    sparks(c, 520, GY - 40, f, t_erupt, 28, 9, (255, 230, 110), 320)
    title(c, "FIRE ERUPTS", f, t_erupt + 6, 620, 120, (255, 110, 70), hold=40)

def s_vow(c, f, lf, n):
    cam(c, lf, n, (1.05, 1.15), y=(1140, 1120))
    sky(c, "night")
    stars(c, f, 70)
    moon(c, 820, 440, 70)
    hills(c, 1440, 110, (50, 45, 90), 3, 0.4)
    ground(c, GY, (100, 65, 80))
    rekha_line(c, 460, 560, GY + 20, f, 1.4)
    mandala(c, 510, GY - 100, 320, f, GOLD, 16, 0.9, 0.3)
    draw_char(c, 280, GY, 1.25, "sita", act(f, "namaste", 1, expr="neutral"))
    draw_char(c, 760, GY, 1.45, "ravana", act(f, "stand", 2, hold="sword", expr="stern"), flip=True)
    title(c, "UNBREAKABLE VOW", f, _starts[6] + 8, 640, 95, GOLD, hold=50)

def s_deceit(c, f, lf, n):
    t_threat = T.start("or a sage's curse")
    cam(c, lf, n, (1.1, 1.22), x=(520, 560), y=(1130, 1110))
    sky(c, "storm" if f >= t_threat else "dusk")
    hut(c, 260, GY, 0.95, 0.95)
    ground(c, GY, (125, 75, 65))
    rekha_line(c, 480, 520, GY + 20, f, 0.8)
    draw_char(c, 320, GY, 1.25, "sita", act(f, "plead" if f >= t_threat else "namaste", 1, expr="sad"))
    is_shouting = f >= t_threat
    draw_char(c, 680, GY, 1.4, "sage", act(f, "shout" if is_shouting else "point", 2, hold="bowl", expr="stern" if is_shouting else "sad", mouth=talk(f, _starts[7], _starts[8])), flip=True)
    if is_shouting:
        c.glow(680, 1100, 220, (240, 80, 50), 0.4, 1.0)
        title(c, "THE CURSE", f, t_threat + 6, 640, 115, (255, 120, 90), hold=40)

def s_crossing(c, f, lf, n):
    t_cross = T.start("Sita steps over the sacred line")
    cam(c, lf, n, (1.15, 1.3), x=(500, 520), y=(1150, 1130), kicks=[(t_cross - _starts[8], 14)])
    sky(c, "storm")
    rain(c, f, 50)
    ground(c, GY, (110, 55, 55))
    rekha_line(c, 460, 520, GY + 20, f, 0.4 if f >= t_cross else 1.0)
    q_step = ease_io(prog(f, t_cross, t_cross + 35))
    sx = lerp(360, 560, q_step)
    draw_char(c, sx, GY, 1.3, "sita", act(f, "walk" if f < t_cross + 30 else "stand", 1, hold="bowl", expr="sad"))
    draw_char(c, 740, GY, 1.55, "ravana" if f >= t_cross + 10 else "sage", act(f, "strike" if f >= t_cross + 10 else "plead", 2, hold="sword" if f >= t_cross + 10 else "bowl", expr="stern"), flip=True)
    if f >= t_cross:
        sparks(c, 490, GY + 20, f, t_cross, 20, 6, (255, 140, 60), 220)
        title(c, "LINE BREACHED", f, t_cross + 6, 630, 110, (255, 100, 80), hold=40)

def s_trap(c, f, lf, n):
    cam(c, lf, n, (1.1, 1.25), y=(1120, 1100))
    sky(c, "fire")
    hills(c, 1440, 120, (70, 30, 50), 6, 0.45)
    ground(c, GY, (90, 45, 50))
    for fx in (180, 880):
        fire(c, fx, GY, 0.8, f)
    draw_char(c, 360, GY, 1.3, "sita", act(f, "cry", 1, expr="sad"))
    draw_char(c, 720, GY, 1.6, "ravana", act(f, "raise", 2, hold="sword", expr="stern"), flip=True)
    draw_animal(c, "deer", 180, GY, 0.65, f, flip=False)
    title(c, "THE TRAP SNAPS", f, _starts[9] + 6, 640, 100, (255, 160, 90), hold=45)

def s_moral(c, f, lf, n):
    t_blind = T.start("when pity blinds us to deceit")
    cam(c, lf, n, (1.05, 1.15), y=(1130, 1110))
    sky(c, "dusk")
    sun(c, W / 2, 680, 150, f, True, 0.2)
    hills(c, 1440, 110, (90, 60, 100), 4, 0.4)
    ground(c, GY, (120, 75, 70))
    mandala(c, W / 2, 1100, 380, f, GOLD, 16, 0.9, 0.3)
    draw_char(c, 340, GY, 1.4, "lakshmana", act(f, "stand", 1, hold="bow", expr="sad"))
    draw_char(c, 740, GY, 1.35, "sita", act(f, "namaste", 2, expr="sad"), flip=True)
    title(c, "LAKSHMAN REKHA", f, _starts[10] + 6, 620, 105, GOLD, hold=50)
    if f >= t_blind:
        title(c, "HONOR & BOUNDARIES", f, t_blind + 6, 730, 80, CREAM, hold=None)
    if f >= T.total - 60:
        follow_button(c, W / 2, 1720, prog(f, T.total - 60, T.total - 10))

FN = dict(hook=s_hook, departure=s_departure, drawing=s_drawing, mantra=s_mantra, disguise=s_disguise,
          fire_barrier=s_fire_barrier, vow=s_vow, deceit=s_deceit, crossing=s_crossing, trap=s_trap, moral=s_moral)

def render_frame(f):
    c = Canvas()
    name, a, b = shot_at(f)
    lf = f - a
    n = b - a
    FN[name](c, f, lf, n)
    c.vignette(0.38)
    if name in FLASH_SHOTS:
        c.flash(0.85 * max(0.0, 1.0 - lf / 6.0))
    sub(c, f)
    return c.finish()

# ---------------- sound ----------------
def _cues():
    C = [
        (0, "swell", 0.8),
        (T.start("holds back the ten-headed"), "thunk", 0.9),
        (T.start("Lakshmana leaves Sita alone"), "heart", 0.8),
        (T.start("he drags the tip of"), "slice", 0.7),
        (T.start("his bow across the dry earth"), "sparkle", 0.8),
        (T.start("He chants a sacred mantra"), "bell", 0.9),
        (T.start("Nothing evil can cross this boundary"), "chime", 0.8),
        (T.start("Ravana arrives disguised"), "rumble", 0.8),
        (T.start("He demands alms"), "pop", 0.7),
        (T.start("But when his foot touches the line"), "riser", 0.8),
        (T.start("searing flames erupt"), "thunk", 1.0),
        (T.start("searing flames erupt") + 4, "dhol", 0.9),
        (T.start("The lord of demons cannot overpower"), "bell", 0.8),
        (T.start("Force will never break"), "chime", 0.8),
        (T.start("So Ravana plays on Sita's compassion"), "heart", 0.8),
        (T.start("or a sage's curse"), "rumble", 0.9),
        (T.start("Sita steps over the sacred line"), "slice", 1.0),
        (T.start("the golden deer's trap snaps shut"), "thunk", 1.0),
        (T.start("the golden deer's trap snaps shut") + 6, "dhol", 0.9),
        (T.start("The strongest magic cannot protect us"), "bell", 0.9),
        (T.start("when pity blinds us to deceit"), "swell", 0.8),
    ]
    return sorted(C)

CUES = _cues()
MUSIC = dict(style="bells", sa=146.83)
