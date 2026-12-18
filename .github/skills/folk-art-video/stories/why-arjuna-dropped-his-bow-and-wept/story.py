"""story.py - Why Arjuna Dropped His Bow and Wept."""
import math
from folk2d import *
from folk2d.timeline import Timeline

T = Timeline()
GY = 1560

SHOT_DEFS = [
    ("intro", "The greatest archer"),
    ("armies", "Two massive armies"),
    ("chariot", "But Prince Arjuna orders"),
    ("vision", "He looks across"),
    ("elders", "he sees his grandfather"),
    ("drona", "He sees Drona"),
    ("tremble", "Arjuna trembles"),
    ("bow_drop", "His divine bow"),
    ("grief", "He sits down, weeping"),
    ("krishna", "Only then does Krishna smile"),
]

_starts = [0] + [T.start(s) for _, s in SHOT_DEFS[1:]]
SHOTS = [(n, _starts[i], _starts[i + 1] if i + 1 < len(_starts) else T.total) for i, (n, _) in enumerate(SHOT_DEFS)]
FLASH_SHOTS = {"armies", "chariot", "vision", "tremble", "bow_drop", "krishna"}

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

def title(c, s, f, f0, y=680, size=90, col=GOLD, hold=None):
    if f < f0: return
    a = 1.0 if hold is None else clamp(1 - (f - f0 - hold) / 12)
    if a > 0:
        c.text(s, W / 2, y, size, col, INK, 8, scale=max(0.01, pop(f, f0)), alpha=a)

def sub(c, f):
    s, t = T.sub(f)
    if s: c.subtitle(s, t)

# ---------------- Shot functions ----------------

def s_intro(c, f, lf, n):
    cam(c, lf, n, (1.1, 1.25), y=(1120, 1100))
    sky(c, "storm")
    hills(c, 1440, 100, (60, 40, 50), 3, 0.4)
    ground(c, GY, (140, 60, 50))
    c.glow(540, 1180, 260, (255, 200, 100), 0.35, 1.0)
    t_cant = T.start("on earth suddenly cannot")
    pose_name = "stand" if f < t_cant else "sad"
    draw_char(c, 540, GY, 1.5, "arjuna", act(f, pose_name, 1, hold="bow", expr="stern" if f < t_cant else "sad"))
    title(c, "THE ARCHER", f, _starts[0] + 4, 660, 88, GOLD, hold=35)
    if f >= t_cant:
        title(c, "GANDIVA FALLS", f, t_cant + 4, 660, 78, (255, 180, 160), hold=40)

def s_armies(c, f, lf, n):
    t_conch = T.start("Conch shells blow")
    t_shake = T.start("The earth shakes")
    kicks = [(t_shake - _starts[1], 14)] if f >= t_shake else []
    cam(c, lf, n, (1.0, 1.15), y=(1140, 1110), kicks=kicks)
    sky(c, "dusk")
    sun(c, W / 2, 600, 160, f, True, 0.2)
    hills(c, 1440, 120, (80, 45, 60), 5, 0.45)
    ground(c, GY, (130, 55, 45))
    flag(c, 140, GY, 1.1, f, 0.9)
    flag(c, 940, GY, 1.1, f, 0.9)
    crowd(c, GY - 10, f, 12, -200, W + 200, 0.85, 4, ((160, 50, 40), (80, 50, 90), (180, 110, 40)))
    draw_char(c, 300, GY, 1.35, "warrior", act(f, "fight" if f >= t_conch else "stand", 2, hold="spear", expr="stern"))
    draw_char(c, 780, GY, 1.35, "warrior", act(f, "fight" if f >= t_conch else "stand", 3, hold="sword", expr="stern"), flip=True)
    title(c, "KURUKSHETRA", f, _starts[1] + 4, 650, 84, GOLD, hold=45)
    if f >= t_conch:
        ring_wave(c, 300, 1200, f, t_conch, 500, (255, 230, 160))
        ring_wave(c, 780, 1200, f, t_conch, 500, (255, 230, 160))
    if f >= t_shake:
        sparks(c, 540, GY, f, t_shake, 24, 7, (255, 200, 110), 300)

def s_chariot(c, f, lf, n):
    t_halt = T.start("to halt directly between")
    cam(c, lf, n, (1.0, 1.12), x=(500, 560), y=(1130, 1120))
    sky(c, "dusk")
    hills(c, 1450, 110, (70, 40, 55), 6, 0.45)
    ground(c, GY, (140, 60, 45))
    p_chariot = 0.0 if f < t_halt else ease_out(prog(f, _starts[2], t_halt))
    cx = lerp(200, 480, p_chariot)
    chariot(c, cx, GY, 1.15, f, False, 1.0)
    draw_animal(c, "horse", cx + 260, GY, 1.0, f, False, 1.0)
    draw_animal(c, "horse", cx + 330, GY, 0.95, f + 4, False, 1.0)
    draw_char(c, cx + 80, GY - 100, 1.25, "krishna", act(f, "hold", 1, hold="conch", expr="smile"))
    draw_char(c, cx - 110, GY - 90, 1.25, "arjuna", act(f, "point" if f < t_halt else "stand", 2, hold="bow", expr="stern"))
    title(c, "BETWEEN ARMIES", f, t_halt + 4, 660, 80, GOLD, hold=35)

def s_vision(c, f, lf, n):
    t_no = T.start("He does not see enemies")
    cam(c, lf, n, (1.15, 1.25), x=(W / 2, 580), y=(1110, 1100))
    sky(c, "dusk")
    hills(c, 1440, 100, (65, 35, 50), 7, 0.45)
    ground(c, GY, (135, 55, 45))
    draw_char(c, 340, GY, 1.45, "arjuna", act(f, "stand" if f < t_no else "plead", 1, hold="bow", expr="stern" if f < t_no else "shock"))
    draw_char(c, 780, GY, 1.3, "warrior", act(f, "stand", 2, hold="sword", expr="stern"), flip=True)
    if f >= t_no:
        c.glow(780, 1200, 180, (255, 120, 100), 0.4, 1.0)
        title(c, "NOT ENEMIES", f, t_no + 4, 660, 82, (255, 210, 180), hold=30)

def s_elders(c, f, lf, n):
    t_knee = T.start("on his knee")
    cam(c, lf, n, (1.1, 1.22), y=(1130, 1110))
    sky(c, "dream")
    rays_burst(c, 540, 1050, f, 80, None, 16, (255, 230, 160, 45), 0.9, 0.3)
    hills(c, 1460, 90, (100, 60, 90), 4, 0.45)
    ground(c, GY, (150, 85, 75))
    draw_char(c, 620, GY, 1.45, "bhishma", act(f, "bless", 1, expr="smile"), flip=True)
    draw_char(c, 380, GY, 0.95, "child", act(f, "namaste" if f < t_knee else "cradle", 2, expr="smile"))
    title(c, "GRANDFATHER", f, _starts[4] + 4, 660, 84, GOLD, hold=45)

def s_drona(c, f, lf, n):
    t_aim = T.start("his hands how to aim")
    cam(c, lf, n, (1.08, 1.2), y=(1120, 1100))
    sky(c, "dream")
    tree(c, 880, GY, 1.1, 0.8)
    ground(c, GY, (140, 80, 70))
    draw_char(c, 340, GY, 1.45, "drona", act(f, "point" if f < t_aim else "bless", 1, hold="bow", expr="smile"))
    draw_char(c, 700, GY, 1.35, "arjuna", act(f, "aim" if f < t_aim else "namaste", 2, holdL="bow", expr="neutral"), flip=True)
    title(c, "GURU DRONA", f, _starts[5] + 4, 660, 86, GOLD, hold=40)
    if f >= t_aim:
        c.glow(700, 1150, 150, (255, 220, 140), 0.45, 1.0)

def s_tremble(c, f, lf, n):
    t_burn = T.start("His skin burns")
    shake_amp = 8.0 * math.sin(lf * 0.9)
    cam(c, lf, n, (1.2, 1.35), x=(W / 2 + shake_amp, W / 2 + shake_amp), y=(1110, 1090))
    sky(c, "storm")
    hills(c, 1440, 110, (55, 30, 45), 6, 0.45)
    ground(c, GY, (120, 50, 40))
    draw_char(c, 540, GY, 1.6, "arjuna", act(f, "cry", 1, hold="bow", expr="sad"))
    title(c, "ARJUNA TREMBLES", f, _starts[6] + 4, 650, 76, (255, 190, 190), hold=30)
    if f >= t_burn:
        c.glow(540, 1150, 220, (255, 90, 50), 0.5, 1.0)
        title(c, "SKIN BURNS", f, t_burn + 4, 650, 82, (255, 120, 80), hold=30)

def s_bow_drop(c, f, lf, n):
    t_slip = T.start("slips from nerveless fingers")
    cam(c, lf, n, (1.15, 1.3), y=(1130, 1110), kicks=[(t_slip - _starts[7] + 16, 12)])
    sky(c, "storm")
    hills(c, 1450, 100, (60, 30, 45), 7, 0.45)
    ground(c, GY, (140, 55, 45))
    draw_char(c, 500, GY, 1.55, "arjuna", act(f, "cry" if f >= t_slip else "sad", 1, hold=None if f >= t_slip else "bow", expr="sad"))
    if f >= t_slip:
        p_drop = clamp(prog(f, t_slip, t_slip + 18), 0.0, 1.0)
        bow_y = lerp(1200, GY - 30, ease_in(p_drop))
        bow_rot = lerp(0.0, 1.3, p_drop)
        bx = 590 + p_drop * 40
        c.glow(bx, bow_y, 90, (255, 220, 120), 0.6, 1.0)
        c.arc(bx, bow_y, 45, 120, -1.2 + bow_rot, 1.2 + bow_rot, GOLD, 8, 1.0)
        if p_drop >= 0.95:
            sparks(c, bx, GY - 20, f, t_slip + 17, 18, 5, (255, 210, 120), 180)
    title(c, "GANDIVA DROPS", f, t_slip + 4, 650, 78, GOLD, hold=45)

def s_grief(c, f, lf, n):
    t_refuse = T.start("refusing to win an empire")
    t_blood = T.start("on the blood of fathers")
    cam(c, lf, n, (1.1, 1.25), y=(1130, 1120))
    sky(c, "dusk")
    hills(c, 1450, 100, (70, 35, 50), 5, 0.45)
    ground(c, GY, (135, 50, 40))
    chariot(c, 360, GY, 1.1, f, False, 1.0)
    draw_char(c, 620, GY, 1.45, "arjuna", act(f, "sit", 1, expr="sad"))
    c.arc(740, GY - 25, 40, 110, 0.2, 2.6, GOLD, 7, 1.0)
    title(c, "WEEPING", f, _starts[8] + 4, 660, 84, (255, 200, 200), hold=40)
    if f >= t_refuse:
        title(c, "NO EMPIRE", f, t_refuse + 4, 660, 82, (255, 180, 150), hold=35)
    if f >= t_blood:
        c.glow(620, 1300, 200, (180, 40, 40), 0.4, 1.0)

def s_krishna(c, f, lf, n):
    t_speak = T.start("preparing to speak")
    t_truth = T.start("the truth that will reset")
    cam(c, lf, n, (1.12, 1.28), x=(W / 2, 500), y=(1120, 1100))
    sky(c, "heaven")
    rays_burst(c, 380, 1080, f, 90, None, 18, (255, 235, 170, 55), 0.9, 0.4)
    hills(c, 1460, 90, (80, 50, 100), 4, 0.45)
    ground(c, GY, (140, 70, 60))
    draw_char(c, 740, GY, 1.4, "arjuna", act(f, "sit", 2, expr="sad"), flip=True)
    draw_char(c, 380, GY, 1.5, "krishna", act(f, "bless" if f >= t_truth else "give", 1, expr="smile"))
    mandala(c, 380, 1080, 360, f, GOLD, 16, 0.9, 0.3)
    title(c, "KRISHNA SMILES", f, _starts[9] + 4, 650, 78, GOLD, hold=35)
    if f >= t_truth:
        title(c, "THE ETERNAL TRUTH", f, t_truth + 4, 650, 74, (255, 240, 190), hold=None)
        ring_wave(c, 380, 1080, f, t_truth, 650, (255, 230, 150))
    if f >= T.end("the truth that will reset") + 15:
        follow_button(c, W / 2, 1720, prog(f, T.end("the truth that will reset") + 15, T.total - 8))

FN = dict(
    intro=s_intro,
    armies=s_armies,
    chariot=s_chariot,
    vision=s_vision,
    elders=s_elders,
    drona=s_drona,
    tremble=s_tremble,
    bow_drop=s_bow_drop,
    grief=s_grief,
    krishna=s_krishna,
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
        (T.start("on earth suddenly cannot"), "heart", 0.8),
        (T.start("Two massive armies"), "dhol", 0.9),
        (T.start("Conch shells blow"), "whoosh", 0.9),
        (T.start("The earth shakes"), "rumble", 1.0),
        (T.start("But Prince Arjuna orders"), "thunk", 0.8),
        (T.start("to halt directly between"), "bell", 0.7),
        (T.start("He looks across"), "riser", 0.7),
        (T.start("He does not see enemies"), "heart", 0.9),
        (T.start("he sees his grandfather"), "sparkle", 0.8),
        (T.start("He sees Drona"), "chime", 0.8),
        (T.start("Arjuna trembles"), "rumble", 0.8),
        (T.start("His skin burns"), "heart", 0.9),
        (T.start("His divine bow"), "whoosh", 0.8),
        (T.start("slips from nerveless fingers") + 16, "thunk", 1.0),
        (T.start("He sits down, weeping"), "heart", 0.9),
        (T.start("refusing to win an empire"), "swell", 0.8),
        (T.start("Only then does Krishna smile"), "chime", 1.0),
        (T.start("the truth that will reset"), "sparkle", 0.9),
    ]
    return sorted(C)

CUES = _cues()
MUSIC = dict(style="bells", sa=146.83)
