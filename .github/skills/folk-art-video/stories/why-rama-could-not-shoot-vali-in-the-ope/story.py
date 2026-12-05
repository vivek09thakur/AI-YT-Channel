"""story.py - Why Rama Could Not Shoot Vali in the Open."""
import math
from folk2d import *
from folk2d.timeline import Timeline

T = Timeline()
GY = 1560

SHOT_DEFS = [
    ("intro", "A god who never misses"),
    ("duel", "Sugriva screams a challenge"),
    ("boon", "Long ago, Indra granted"),
    ("drain", "Half the strength of anyone"),
    ("beaten", "Sugriva is beaten bloody"),
    ("shadows", "Rama watches from the shadows"),
    ("arrow", "The string snaps"),
    ("climax", "As Vali falls"),
    ("dharma", "Rama kneels beside him"),
]

_starts = [0] + [T.start(s) for _, s in SHOT_DEFS[1:]]
SHOTS = [(n, _starts[i], _starts[i + 1] if i + 1 < len(_starts) else T.total) for i, (n, _) in enumerate(SHOT_DEFS)]
FLASH_SHOTS = {"boon", "arrow", "climax"}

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

# ---------------- Shot functions ----------------

def s_intro(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.15), x=(W / 2, 480), y=(1130, 1100))
    sky(c, "dusk"); sun(c, 780, 520, 110, f, True, 0.25)
    hills(c, 1430, 100, (40, 90, 70), 5, 0.4)
    for x in (-100, 180, 850, 1120):
        tree(c, x, GY, 1.25, 0.9)
    ground(c, GY, (100, 75, 55))
    
    # Rama behind tree concealing his bow
    draw_char(c, 420, GY, 1.45, "rama", act(f, "aim", 1, holdL="bow", expr="stern"))
    tree(c, 520, GY, 1.35, 1.0, leaf=(30, 110, 60))
    title(c, "THE SHADOW", f, _starts[0] + 10, 640, 105, GOLD, hold=50)

def s_duel(c, f, lf, n):
    t_v = T.start("His brother Vali emerges")
    t_g = T.start("a golden warrior burning")
    cam(c, lf, n, (1.05, 1.22), y=(1120, 1080), kicks=[(t_v - _starts[1], 10)])
    sky(c, "day"); sun(c, 240, 480, 90, f, True, 0.2)
    hills(c, 1420, 120, (60, 130, 80), 6, 0.45)
    ground(c, GY, (140, 100, 70))
    tree(c, -80, GY, 1.2, 0.9); tree(c, 1160, GY, 1.2, 0.9)
    
    draw_char(c, 320, GY, 1.4, "sugriva", act(f, "shout" if f < t_v else "fight", 2, expr="stern"))
    if f >= t_v:
        k = pop(f, t_v, 10)
        c.glow(760, 1100, 240 * k, (255, 210, 80), 0.7, 1.0)
        draw_char(c, 760, GY, 1.5 * k, "vali", act(f, "strike" if f >= t_g else "hips", 3, expr="stern"), flip=True) if k > 0.05 else None
        title(c, "VALI", f, t_v + 5, 620, 130, GOLD, hold=40)
    if f >= t_g:
        rays_burst(c, 760, 1120, f, 80, None, 18, (255, 220, 100, 70), 0.9, 0.5)

def s_boon(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.15), y=(1100, 1080))
    sky(c, "heaven"); stars(c, f, 60, ymax=600)
    mountain(c, 240, 1480, 800, 480, (70, 60, 140), True, 0.35)
    hills(c, 1440, 100, (90, 70, 160), 4, 0.45)
    ground(c, GY, (110, 80, 130))
    
    mandala(c, 340, 1050, 360, f, GOLD, 16, 0.8, 0.3)
    draw_char(c, 340, GY, 1.45, "indra", act(f, "bless", 4, expr="smile"))
    draw_char(c, 740, GY, 1.35, "vali", act(f, "kneel", 3, expr="neutral"), flip=True)
    c.glow(740, 1200, 180, (255, 220, 100), 0.8, 1.0)
    sparks(c, 540, 1100, f, _starts[2] + 8, 22, 1, (255, 230, 150), 240)
    title(c, "INDRA'S BOON", f, _starts[2] + 10, 640, 110, GOLD, hold=50)

def s_drain(c, f, lf, n):
    t_v = T.start("in open battle drains")
    t_l = T.start("to lose half your life")
    cam(c, lf, n, (1.1, 1.25), y=(1110, 1090), kicks=[(t_v - _starts[3], 12)])
    sky(c, "storm")
    hills(c, 1440, 110, (50, 40, 70), 8, 0.4)
    ground(c, GY, (70, 50, 60))
    
    # Sugriva weakening on left, Vali growing on right
    draw_char(c, 280, GY, 1.2, "sugriva", act(f, "cry" if f >= t_l else "plead", 2, expr="sad"))
    draw_char(c, 780, GY, 1.6, "vali", act(f, "raise", 3, expr="stern"), flip=True)
    
    # Energy drain visual stream
    q = (f * 0.08) % 1.0
    for i in range(5):
        qx = (q + i * 0.2) % 1.0
        ex = lerp(340, 720, qx)
        ey = lerp(1180, 1120, qx) + 30 * math.sin(f * 0.2 + i * 1.5)
        c.glow(ex, ey, 50, (255, 210, 80), 0.7, 1.0)
    
    if f >= t_v:
        ring_wave(c, 780, 1100, f, t_v, 450, (255, 200, 90))
        title(c, "DRAIN POWER", f, t_v + 4, 620, 115, (255, 100, 90), hold=45)

def s_beaten(c, f, lf, n):
    cam(c, lf, n, (1.15, 1.3), y=(1130, 1100), kicks=[(lf, 8) if lf % 15 == 0 else (0, 0)])
    sky(c, "dusk")
    hills(c, 1430, 120, (80, 50, 70), 7, 0.45)
    ground(c, GY, (100, 60, 60))
    
    draw_char(c, 420, GY, 1.2, "sugriva", act(f, "kneel", 2, expr="sad"))
    draw_char(c, 680, GY, 1.55, "vali", act(f, "strike", 3, expr="stern"), flip=True)
    sparks(c, 460, 1180, f, _starts[4] + 12, 18, 5, (255, 80, 80), 200)
    title(c, "CRUSHING BLOWS", f, _starts[4] + 8, 640, 95, (255, 130, 110), hold=40)

def s_shadows(c, f, lf, n):
    t_sun = T.start("He cannot step into the sunlight")
    t_pow = T.start("facing Vali would only double")
    cam(c, lf, n, (1.1, 1.25), x=(460, 540), y=(1120, 1090))
    sky(c, "dusk")
    hills(c, 1420, 110, (50, 80, 70), 5, 0.45)
    for x in (-80, 240, 980):
        tree(c, x, GY, 1.3, 0.9)
    ground(c, GY, (90, 70, 55))
    
    # Rama in shadow aiming
    draw_char(c, 360, GY, 1.55, "rama", act(f, "aim", 1, holdL="bow", expr="stern"))
    tree(c, 480, GY, 1.4, 1.0, leaf=(20, 70, 45))
    
    if f >= t_sun:
        c.glow(820, 1050, 200, (255, 210, 80), 0.6, 1.0)
        draw_char(c, 840, GY, 1.2, "vali", act(f, "hips", 3, expr="stern"), flip=True)
    if f >= t_pow:
        title(c, "THE DILEMMA", f, t_pow + 6, 630, 110, GOLD, hold=45)

def s_arrow(c, f, lf, n):
    t_fly = T.start("The golden arrow whispers")
    t_hit = T.start("piercing Vali through the chest")
    cam(c, lf, n, (1.2, 1.4), y=(1110, 1080), kicks=[(t_hit - _starts[6], 18)])
    sky(c, "dusk")
    hills(c, 1440, 120, (70, 45, 75), 6, 0.5)
    ground(c, GY, (95, 65, 60))
    
    draw_char(c, 240, GY, 1.45, "rama", act(f, "aim", 1, holdL="bow", expr="stern"))
    draw_char(c, 840, GY, 1.45, "vali", act(f, "shout" if f >= t_hit else "strike", 3, expr="shock" if f >= t_hit else "stern"), flip=True)
    
    if t_fly <= f < t_hit:
        q = ease_in(prog(f, t_fly, t_hit))
        arrow(c, lerp(340, 820, q), lerp(1180, 1140, q), -2, 280, 1.2, 1.0, (255, 230, 140))
    if f >= t_hit:
        sparks(c, 820, 1150, f, t_hit, 30, 9, (255, 220, 120), 320)
        ring_wave(c, 820, 1150, f, t_hit, 500, (255, 220, 120))
        title(c, "STRUCK DOWN", f, t_hit + 4, 620, 110, (255, 90, 80), hold=35)

def s_climax(c, f, lf, n):
    t_dharma = T.start("he gasps at the righteous prince")
    cam(c, lf, n, (1.1, 1.22), y=(1120, 1090))
    sky(c, "dusk"); stars(c, f, 40, ymax=500)
    hills(c, 1430, 110, (60, 40, 70), 5, 0.45)
    ground(c, GY, (85, 55, 60))
    
    draw_char(c, 680, GY, 1.35, "vali", act(f, "kneel", 3, expr="sad", mouth=talk(f, t_dharma, T.end("is this dharma?"))), flip=True)
    draw_char(c, 340, GY, 1.45, "rama", act(f, "stand", 1, hold="bow", expr="neutral"))
    if f >= t_dharma:
        title(c, "IS THIS DHARMA?", f, t_dharma + 6, 620, 95, GOLD, hold=50)

def s_dharma(c, f, lf, n):
    t_wife = T.start("Vali stole his younger brother's wife")
    t_beast = T.start("and a beast who breaks family honor")
    cam(c, lf, n, (1.05, 1.2), y=(1130, 1100))
    sky(c, "night"); moon(c, 840, 460, 75); stars(c, f, 70)
    hills(c, 1440, 120, (50, 40, 80), 4, 0.45)
    ground(c, GY, (75, 50, 65))
    
    # Rama kneeling beside fallen Vali
    draw_char(c, 440, GY, 1.4, "rama", act(f, "kneel", 1, expr="stern", mouth=talk(f, t_wife, T.total)))
    draw_char(c, 720, GY, 1.25, "vali", act(f, "kneel", 3, expr="closed"), flip=True)
    
    rays_burst(c, 440, 1200, f, 60, None, 16, (255, 230, 160, 45), 0.9, 0.3)
    if f >= t_beast:
        title(c, "JUSTICE SERVED", f, t_beast + 6, 630, 100, GOLD)

FN = dict(
    intro=s_intro,
    duel=s_duel,
    boon=s_boon,
    drain=s_drain,
    beaten=s_beaten,
    shadows=s_shadows,
    arrow=s_arrow,
    climax=s_climax,
    dharma=s_dharma,
)

def render_frame(f):
    c = Canvas()
    name, a, b = shot_at(f)
    lf = f - a; n = b - a
    FN[name](c, f, lf, n)
    c.vignette(0.38)
    if name in FLASH_SHOTS:
        c.flash(0.75 * max(0.0, 1 - lf / 7.0))
    sub(c, f)
    return c.finish()

# ---------------- Sound ----------------

def _cues():
    C = [
        (0, "swell", 0.7),
        (T.start("a tree to kill a king"), "whoosh", 0.8),
        (T.start("Sugriva screams a challenge"), "dhol", 0.9),
        (T.start("His brother Vali emerges"), "rumble", 0.9),
        (T.start("a golden warrior burning"), "sparkle", 0.8),
        (T.start("Long ago, Indra granted"), "chime", 0.9),
        (T.start("Half the strength of anyone"), "whoosh", 0.8),
        (T.start("in open battle drains"), "rumble", 0.9),
        (T.start("before you strike a blow"), "thunk", 0.8),
        (T.start("Sugriva is beaten bloody"), "dhol", 1.0),
        (T.start("Rama watches from the shadows"), "heart", 0.8),
        (T.start("facing Vali would only double"), "riser", 0.8),
        (T.start("The string snaps"), "slice", 1.0),
        (T.start("piercing Vali through the chest"), "thunk", 1.0),
        (T.start("As Vali falls"), "heart", 0.9),
        (T.start("he gasps at the righteous prince"), "chime", 0.8),
        (T.start("Rama kneels beside him"), "swell", 0.8),
        (T.start("and a beast who breaks family honor"), "bell", 0.9),
    ]
    return sorted(C)

CUES = _cues()
MUSIC = dict(style="bells")
