"""story.py - Why Karna Cut Away His Own Skin for a Beggar.
Karna's supreme sacrifice: divine armor (kavacha & kundala) surrendered to Indra."""
import math
from folk2d import *
from folk2d.timeline import Timeline

T = Timeline()
GY = 1560

SHOT_DEFS = [
    ("intro", "A warrior born with armor fused"),
    ("blade", "yet he draws a blade across"),
    ("dawn_vow", "Every dawn"),
    ("disguise", "On the eve of the Kurukshetra"),
    ("demand", "He demands the radiant earrings"),
    ("reveal", "This is the king of gods"),
    ("warning", "Surya, the sun god, has already"),
    ("choice", "Karna looks at the trembling beggar"),
    ("sacrifice", "Without hesitation"),
    ("death", "handing Indra the victory"),
]

_starts = [0] + [T.start(s) for _, s in SHOT_DEFS[1:]]
SHOTS = [(n, _starts[i], _starts[i + 1] if i + 1 < len(_starts) else T.total) for i, (n, _) in enumerate(SHOT_DEFS)]
FLASH_SHOTS = {"blade", "demand", "warning", "sacrifice", "death"}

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
            kx += amp * math.sin(d * 2.4) * (1 - d / 10)
            ky += amp * 0.6 * math.cos(d * 3.1) * (1 - d / 10)
    c.set_cam(lerp(x[0], x[1], p) + kx, lerp(y[0], y[1], p) + ky, lerp(z[0], z[1], p) + creep, roll)

def pop(f, f0, dur=10): return back(prog(f, f0, f0 + dur))
def title(c, s, f, f0, y=680, size=110, col=GOLD, hold=None):
    if f < f0: return
    a = 1.0 if hold is None else clamp(1 - (f - f0 - hold) / 12)
    if a > 0: c.text(s, W / 2, y, size, col, INK, 8, scale=max(0.01, pop(f, f0)), alpha=a)

def sub(c, f):
    s, t = T.sub(f)
    if s: c.subtitle(s, t)

# ---------------- Shot functions ----------------
def s_intro(c, f, lf, n):
    cam(c, lf, n, (1.1, 1.25), y=(1100, 1080))
    sky(c, "fire"); stars(c, f, 40, ymax=600)
    sun(c, W / 2, 600, 160, f, True, 0.2)
    hills(c, 1420, 100, (80, 40, 50), 4, 0.45); ground(c, GY, (60, 30, 40))
    rays_burst(c, W / 2, 1100, f, 120, None, 18, (255, 215, 100, 70), 0.9, 0.5)
    c.glow(W / 2, 1120, 360, (255, 200, 80), 0.6, 1.0)
    mandala(c, W / 2, 1100, 420, f, GOLD, 16, 0.9, 0.3)
    t_kill = T.start("to his flesh cannot be killed")
    draw_char(c, W / 2, GY, 1.55, "karna", act(f, "stand", 1, hold="bow", expr="stern"))
    title(c, "INVINCIBLE", f, _starts[0] + 8, 620, 130, GOLD, hold=50)
    if f >= t_kill:
        ring_wave(c, W / 2, 1100, f, t_kill, 650, (255, 230, 140))
        sparks(c, W / 2, 1100, f, t_kill, 20, 1, GOLD, 260)

def s_blade(c, f, lf, n):
    t_draw = T.start("yet he draws a blade across")
    kicks = [(t_draw - _starts[1] + 20, 14)] if f >= t_draw else []
    cam(c, lf, n, (1.25, 1.45), y=(1080, 1060), kicks=kicks)
    sky(c, "dusk"); stars(c, f, 30, ymax=500)
    mountain(c, 540, 1500, 1000, 480, (50, 30, 60), True, 0.3)
    ground(c, GY, (50, 24, 34))
    if f >= t_draw:
        c.glow(540, 1050, 280, (220, 40, 50), 0.6, 1.0)
    draw_char(c, 540, GY, 1.65, "karna", act(f, "aim" if f >= t_draw else "stand", 2, hold="dagger", expr="shock" if f >= t_draw else "stern"))
    if f < t_draw:
        title(c, "HE KNOWS", f, _starts[1] + 4, 640, 120, (255, 220, 160), hold=40)
    else:
        title(c, "THE BLADE", f, t_draw + 4, 620, 130, (255, 100, 100), hold=45)
        sparks(c, 540, 1080, f, t_draw + 20, 24, 2, (255, 90, 80), 280)
        ring_wave(c, 540, 1080, f, t_draw + 20, 500, (255, 60, 60))

def s_dawn_vow(c, f, lf, n):
    cam(c, lf, n, (1.05, 1.18), x=(W / 2, 580), y=(1160, 1130))
    sky(c, "dawn"); sun(c, 820, 500, 140, f, True, 0.25)
    hills(c, 1420, 90, (180, 100, 120), 5, 0.4)
    river(c, 1420, 220, f, 0.95); ground(c, GY + 140, (140, 100, 70))
    temple(c, 920, 1420, 0.7, 0.6)
    t_gold = T.start("offering gold to anyone who asks")
    t_peak = T.start("to say no before the sun")
    draw_char(c, 440, GY + 40, 1.45, "karna", act(f, "give" if f >= t_gold else "namaste", 3, hold="bowl" if f >= t_gold else None, expr="smile"))
    c.glow(440, 1100, 240, (255, 220, 110), 0.45, 1.0)
    if f < t_peak:
        draw_char(c, 840, GY + 140, 1.1, "villager", act(f, "kneel", 4, expr="smile"), flip=True)
    else:
        draw_char(c, 840, GY + 140, 1.1, "devotee", act(f, "namaste", 5, expr="smile"), flip=True)
    title(c, "DANAVEERA", f, _starts[2] + 10, 640, 120, GOLD, hold=50)
    if f >= t_gold:
        sparks(c, 500, 1220, f, t_gold, 18, 6, GOLD, 200)

def s_disguise(c, f, lf, n):
    t_brah = T.start("Indra disguises himself as a frail")
    cam(c, lf, n, (1.0, 1.15), x=(W / 2, 500), kicks=[(t_brah - _starts[3], 10)] if f >= t_brah else [])
    sky(c, "dusk"); stars(c, f, 40, ymax=600); moon(c, 240, 440, 70)
    hills(c, 1430, 110, (70, 40, 80), 6, 0.45)
    river(c, 1440, 200, f, 0.95); ground(c, GY + 120, (110, 80, 80))
    draw_char(c, 360, GY + 40, 1.4, "karna", act(f, "stand", 6, expr="neutral"))
    if f < t_brah:
        draw_char(c, 820, GY + 120, 1.3, "indra", act(f, "stand", 7, hold="staff", expr="stern"), flip=True)
        title(c, "KURUKSHETRA", f, _starts[3] + 6, 620, 100, (255, 190, 140), hold=40)
    else:
        k = pop(f, t_brah, 12)
        draw_char(c, 800, GY + 120, 1.25 * k, "brahmin", act(f, "bow", 8, hold="staff", expr="sad", lean=12.0), flip=True) if k > 0.05 else None
        sparks(c, 800, 1250, f, t_brah, 16, 7, (200, 200, 255), 200)
        title(c, "THE DISGUISE", f, t_brah + 6, 640, 110, (230, 230, 255), hold=45)

def s_demand(c, f, lf, n):
    t_ear = T.start("He demands the radiant earrings")
    t_arm = T.start("and golden armor Karna was born")
    cam(c, lf, n, (1.15, 1.3), y=(1120, 1090), kicks=[(t_ear - _starts[4], 12)])
    sky(c, "storm"); rain(c, f, 60)
    hills(c, 1440, 110, (50, 40, 70), 5, 0.4); ground(c, GY, (70, 50, 60))
    lightning(c, 780, 80, 950, f, t_ear, 8)
    draw_char(c, 320, GY, 1.45, "karna", act(f, "shout" if f >= t_ear else "stand", 9, expr="shock"))
    draw_char(c, 780, GY, 1.25, "brahmin", act(f, "point", 10, hold="staff", expr="stern", lean=10.0), flip=True)
    c.glow(320, 1150, 240, GOLD, 0.5, 1.0)
    if f >= t_ear:
        title(c, "KUNDALA", f, t_ear + 4, 620, 120, GOLD, hold=35)
        sparks(c, 320, 1040, f, t_ear, 20, 9, GOLD, 180)
    if f >= t_arm:
        title(c, "KAVACHA", f, t_arm + 4, 620, 120, (255, 230, 160), hold=40)
        ring_wave(c, 320, 1160, f, t_arm, 480, GOLD)

def s_reveal(c, f, lf, n):
    t_arjuna = T.start("shielding his own son Arjuna")
    t_strip = T.start("by stripping Karna of his immortality")
    cam(c, lf, n, (1.05, 1.2), x=(540, 580))
    sky(c, "dusk"); stars(c, f, 50, ymax=600)
    hills(c, 1420, 120, (80, 50, 90), 4, 0.45); ground(c, GY, (90, 60, 70))
    mandala(c, 840, 1050, 360, f, (140, 180, 255), 14, 0.8, -0.2)
    draw_char(c, 280, GY, 1.4, "karna", act(f, "stand", 11, expr="stern"))
    draw_char(c, 840, GY, 1.45, "indra", act(f, "bless", 12, hold="spear", expr="stern"), flip=True)
    if f < t_arjuna:
        title(c, "KING OF GODS", f, _starts[5] + 4, 620, 110, (180, 210, 255), hold=40)
    elif f < t_strip:
        draw_char(c, 560, GY, 1.15, "arjuna", act(f, "stand", 13, hold="bow", expr="neutral"))
        title(c, "FOR ARJUNA", f, t_arjuna + 4, 620, 110, (255, 210, 140), hold=35)
    else:
        title(c, "IMMORTALITY", f, t_strip + 4, 620, 115, (255, 120, 120), hold=45)
        sparks(c, 280, 1150, f, t_strip, 20, 11, (255, 120, 120), 220)

def s_warning(c, f, lf, n):
    t_refuse = T.start("Refuse, or you will die")
    cam(c, lf, n, (1.1, 1.25), y=(1110, 1080), kicks=[(t_refuse - _starts[6], 12)])
    sky(c, "fire"); sun(c, 780, 540, 170, f, True, 0.2)
    hills(c, 1430, 100, (100, 40, 50), 6, 0.45); ground(c, GY, (80, 40, 50))
    rays_burst(c, 780, 1050, f, 100, None, 18, (255, 230, 120, 60), 0.9, 0.4)
    mandala(c, 780, 1050, 400, f, GOLD, 18, 0.9, 0.3)
    draw_char(c, 320, GY, 1.45, "karna", act(f, "kneel" if f < t_refuse else "stand", 14, expr="sad" if f < t_refuse else "stern"))
    draw_char(c, 780, GY, 1.55, "surya", act(f, "raise" if f >= t_refuse else "bless", 15, expr="stern"), flip=True)
    if f < t_refuse:
        title(c, "SURYA'S WARNING", f, _starts[6] + 6, 620, 100, GOLD, hold=50)
    else:
        title(c, "YOU WILL DIE", f, t_refuse + 4, 620, 125, (255, 100, 90), hold=45)
        ring_wave(c, 780, 1050, f, t_refuse, 520, (255, 100, 80))

def s_choice(c, f, lf, n):
    t_smile = T.start("and smiles")
    t_glory = T.start("A warrior's glory lies in his generosity")
    cam(c, lf, n, (1.15, 1.3), x=(500, 480), y=(1130, 1100))
    sky(c, "dawn"); sun(c, 240, 520, 110, f, True, 0.25)
    hills(c, 1430, 100, (130, 80, 110), 5, 0.45); ground(c, GY, (120, 90, 80))
    draw_char(c, 420, GY, 1.5, "karna", act(f, "bless" if f >= t_smile else "stand", 16, expr="smile" if f >= t_smile else "neutral", hold="bow" if f < t_glory else None))
    draw_char(c, 820, GY, 1.25, "brahmin", act(f, "plead", 17, hold="staff", expr="sad", lean=12.0), flip=True)
    c.glow(420, 1100, 260, (255, 230, 140), 0.5, 1.0)
    if f < t_glory:
        if f >= t_smile:
            title(c, "UNSHAKEN", f, t_smile + 4, 620, 110, GOLD, hold=35)
            sparks(c, 420, 1050, f, t_smile, 16, 12, GOLD, 180)
    else:
        title(c, "GLORY", f, t_glory + 6, 620, 140, GOLD, hold=55)
        mandala(c, 420, 1100, 380, f, GOLD, 16, 0.9, 0.3)

def s_sacrifice(c, f, lf, n):
    t_slice = T.start("he takes a curved knife and slices")
    t_bleed = T.start("the divine armor from his bleeding flesh")
    kicks = [(t_slice - _starts[8] + 10, 16), (t_bleed - _starts[8], 14)] if f >= t_slice else []
    cam(c, lf, n, (1.25, 1.45), y=(1090, 1060), roll=1.2 * math.sin(lf * 0.05), kicks=kicks)
    sky(c, "fire"); stars(c, f, 30, ymax=500)
    hills(c, 1440, 120, (90, 30, 40), 7, 0.45); ground(c, GY, (80, 26, 36))
    fire(c, 140, GY, 0.8, f); fire(c, 940, GY, 0.8, f)
    c.glow(440, 1100, 320, (255, 50, 60), 0.7, 1.0)
    c.glow(440, 1100, 200, GOLD, 0.5, 1.0)
    draw_char(c, 440, GY, 1.6, "karna", act(f, "strike" if f >= t_slice else "aim", 18, hold="dagger", expr="shock" if f >= t_bleed else "stern"))
    draw_char(c, 840, GY, 1.25, "brahmin", act(f, "plead", 19, hold="staff", expr="shock", lean=8.0), flip=True)
    if f >= t_slice:
        sparks(c, 440, 1120, f, t_slice + 8, 28, 14, (255, 50, 50), 320)
        ring_wave(c, 440, 1120, f, t_slice + 8, 550, (255, 80, 80))
        title(c, "SACRIFICE", f, t_slice + 4, 620, 130, (255, 80, 80), hold=45)
    if f >= t_bleed:
        sparks(c, 440, 1140, f, t_bleed + 6, 26, 15, GOLD, 260)
        sparks(c, 440, 1160, f, t_bleed + 12, 30, 16, (220, 30, 40), 340)

def s_death(c, f, lf, n):
    t_own = T.start("and his own death")
    cam(c, lf, n, (1.05, 1.18), y=(1120, 1100))
    sky(c, "dusk"); stars(c, f, 60, ymax=650); moon(c, 860, 440, 80)
    hills(c, 1430, 110, (70, 40, 80), 6, 0.45); ground(c, GY, (70, 40, 50))
    rays_burst(c, 420, 1100, f, 90, None, 18, (255, 210, 120, 50), 0.9, 0.4)
    mandala(c, 420, 1100, 420, f, GOLD, 18, 0.9, 0.25)
    draw_char(c, 420, GY, 1.5, "karna", act(f, "give" if f < t_own else "bow", 20, expr="smile" if f < t_own else "closed"))
    draw_char(c, 820, GY, 1.35, "indra", act(f, "bless", 21, hold="spear", expr="shock"), flip=True)
    if f < t_own:
        title(c, "THE GREATEST GIVER", f, _starts[9] + 6, 620, 95, GOLD, hold=45)
        sparks(c, 620, 1180, f, _starts[9] + 10, 20, 18, GOLD, 220)
    else:
        title(c, "IMMORTAL GLORY", f, t_own + 4, 620, 105, (255, 230, 180), hold=None)
        ring_wave(c, 420, 1100, f, t_own, 700, GOLD)
        follow_button(c, W / 2, 1720, prog(f, t_own + 10, T.total - 10))

FN = dict(
    intro=s_intro, blade=s_blade, dawn_vow=s_dawn_vow, disguise=s_disguise,
    demand=s_demand, reveal=s_reveal, warning=s_warning, choice=s_choice,
    sacrifice=s_sacrifice, death=s_death
)

def render_frame(f):
    c = Canvas()
    name, a, b = shot_at(f)
    lf = f - a; n = b - a
    FN[name](c, f, lf, n)
    c.vignette(0.38)
    if name in FLASH_SHOTS:
        c.flash(0.85 * max(0.0, 1 - lf / 6.0))
    sub(c, f)
    return c.finish()

# ---------------- Sound cues ----------------
def _cues():
    C = [
        (0, "swell", 0.8),
        (T.start("A warrior born with armor fused"), "bell", 0.9),
        (T.start("to his flesh cannot be killed"), "sparkle", 0.85),
        (T.start("Karna knows this..."), "heart", 0.8),
        (T.start("yet he draws a blade across"), "slice", 1.0),
        (T.start("yet he draws a blade across") + 20, "thunk", 0.9),
        (T.start("Every dawn"), "chime", 0.9),
        (T.start("the prince of Anga stands in the river"), "drip", 0.7),
        (T.start("offering gold to anyone who asks"), "sparkle", 0.8),
        (T.start("He has sworn never"), "bell", 0.8),
        (T.start("On the eve of the Kurukshetra"), "rumble", 0.9),
        (T.start("Indra disguises himself as a frail"), "whoosh", 0.85),
        (T.start("He demands the radiant earrings"), "thunk", 1.0),
        (T.start("and golden armor Karna was born"), "dhol", 0.9),
        (T.start("Karna sees through the disguise"), "riser", 0.8),
        (T.start("This is the king of gods"), "swell", 0.85),
        (T.start("shielding his own son Arjuna"), "pop", 0.7),
        (T.start("by stripping Karna of his immortality"), "heart", 0.9),
        (T.start("Surya, the sun god, has already"), "chime", 0.9),
        (T.start("Refuse, or you will die in battle"), "thunk", 1.0),
        (T.start("Karna looks at the trembling beggar"), "heart", 0.8),
        (T.start("and smiles"), "sparkle", 0.9),
        (T.start("A warrior's glory lies in his generosity"), "bell", 0.95),
        (T.start("Without hesitation"), "riser", 0.9),
        (T.start("he takes a curved knife and slices"), "slice", 1.0),
        (T.start("the divine armor from his bleeding flesh"), "thunk", 1.0),
        (T.start("the divine armor from his bleeding flesh") + 15, "rumble", 0.85),
        (T.start("handing Indra the victory"), "dhol", 0.9),
        (T.start("and his own death"), "swell", 1.0),
        (T.start("and his own death") + 15, "bell", 0.9),
    ]
    return sorted(C)

CUES = _cues()
MUSIC = dict(style="bells", sa=146.83)
