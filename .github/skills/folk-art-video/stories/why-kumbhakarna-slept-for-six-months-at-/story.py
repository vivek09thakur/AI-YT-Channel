"""story.py - Why Kumbhakarna Slept for Six Months at a Time.
Folk-art explainer animation using folk2d engine."""
import math
from folk2d import *
from folk2d.timeline import Timeline

T = Timeline()
GY = 1560

SHOT_DEFS = [
    ("intro", "A giant lies asleep"),
    ("tapas", "Kumbhakarna, the colossus"),
    ("panic", "Terrified, the gods rush"),
    ("brahma_arrival", "Brahma descends with boons"),
    ("saraswati", "goddess Saraswati quietly"),
    ("boon_twist", "Kumbhakarna opens his enormous"),
    ("collapse", "The horrified demon collapses"),
    ("plea", "Only after Ravana's desperate"),
    ("outro", "One twisted syllable saved"),
]

_starts = [0] + [T.start(s) for _, s in SHOT_DEFS[1:]]
SHOTS = [(n, _starts[i], _starts[i + 1] if i + 1 < len(_starts) else T.total) for i, (n, _) in enumerate(SHOT_DEFS)]
FLASH_SHOTS = {"panic", "brahma_arrival", "boon_twist", "collapse", "outro"}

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

# ---------------- Shot Functions ----------------

def s_intro(c, f, lf, n):
    t_empire = T.start("his king's golden empire")
    cam(c, lf, n, (1.0, 1.12), x=(540, 580), y=(1140, 1120))
    sky(c, "fire" if f >= t_empire else "dusk")
    hills(c, 1440, 110, (70, 36, 50), 3, 0.45)
    palace(c, 780, 1340, 0.85, 0.6, (180, 140, 70) if f < t_empire else (100, 60, 60), (220, 170, 50))
    ground(c, GY, (70, 45, 50))
    if f >= t_empire:
        fire(c, 750, 1340, 0.9, f)
        fire(c, 920, 1380, 0.7, f)
    # Sleeping giant brother Kumbhakarna lying down / deep meditate
    draw_char(c, 340, GY, 1.5, "kumbhakarna", act(f, "sit", 1, expr="closed"))
    draw_char(c, 840, GY, 1.25, "ravana", act(f, "shout" if f >= t_empire else "hips", 2, hold="sword", expr="stern"))
    title(c, "THE GIANT SLEEPS", f, 30, 640, 85, GOLD, hold=60)
    if f >= t_empire:
        title(c, "LANKA BURNS", f, t_empire + 6, 640, 105, (255, 120, 90), hold=60)

def s_tapas(c, f, lf, n):
    t_heat = T.start("The heat of his penance")
    cam(c, lf, n, (1.05, 1.22), y=(1120, 1090), kicks=[(t_heat - _starts[1], 10)])
    sky(c, "fire" if f >= t_heat else "night")
    stars(c, f, 60, ymax=600)
    mountain(c, 540, 1480, 900, 500, (60, 40, 70), True, 0.4)
    hills(c, 1440, 100, (80, 40, 50), 5, 0.5)
    ground(c, GY, (90, 50, 50))
    # Fiery austerity
    fire(c, 300, GY, 0.9, f)
    fire(c, 780, GY, 0.9, f)
    if f >= t_heat:
        rays_burst(c, 540, 1200, f, 90, None, 18, (255, 180, 60, 60), 0.9, 0.8)
        ring_wave(c, 540, 1200, f, t_heat, 600, (255, 200, 80))
    draw_char(c, 540, GY, 1.7, "kumbhakarna", act(f, "meditate", 1, expr="closed"))
    title(c, "KUMBHAKARNA", f, _starts[1] + 10, 620, 100, GOLD, hold=50)
    if f >= t_heat:
        title(c, "HEAT OF TAPAS", f, t_heat + 4, 620, 95, (255, 150, 80), hold=50)

def s_panic(c, f, lf, n):
    t_boon = T.start("a boon of supreme power")
    t_devour = T.start("he will devour the entire cosmos")
    cam(c, lf, n, (1.0, 1.15), x=(540, 500), y=(1120, 1100))
    sky(c, "heaven")
    cloud(c, 260, 560, 1.1, 0.3)
    cloud(c, 840, 520, 0.9, 0.3)
    mandala(c, 850, 1050, 320, f, GOLD, 16, 0.85, 0.3)
    temple(c, 860, 1400, 0.9, 0.6)
    ground(c, GY, (120, 90, 140))
    # Gods pleading to Brahma
    draw_char(c, 850, GY, 1.35, "brahma", act(f, "bless", 1, expr="stern"))
    draw_char(c, 240, GY, 1.15, "indra", act(f, "plead", 2, expr="shock"))
    draw_char(c, 440, GY, 1.1, "sage", act(f, "namaste", 3, expr="shock"))
    if f >= t_devour:
        c.glow(540, 1000, 240, (255, 80, 80), 0.6, 1.0)
        title(c, "COSMIC TERROR", f, t_devour + 4, 640, 95, (255, 120, 120), hold=50)
    else:
        title(c, "THE GODS PLEAD", f, _starts[2] + 6, 640, 95, (255, 230, 180), hold=45)

def s_brahma_arrival(c, f, lf, n):
    t_speak = T.start("But before Kumbhakarna can speak")
    cam(c, lf, n, (1.08, 1.25), y=(1120, 1090))
    sky(c, "dawn")
    sun(c, 540, 580, 140, f, True, 0.2)
    hills(c, 1440, 120, (110, 70, 110), 4, 0.45)
    ground(c, GY, (110, 60, 70))
    rays_burst(c, 780, 1000, f, 80, None, 16, (255, 230, 140, 50), 0.9, 0.5)
    # Brahma descends on his vehicle / blessing the giant
    draw_animal(c, "swan", 780, GY - 180, 0.9, f, flip=True)
    draw_char(c, 780, GY - 260, 1.25, "brahma", act(f, "bless", 1, expr="smile"), flip=True)
    draw_char(c, 340, GY, 1.65, "kumbhakarna", act(f, "kneel" if f < t_speak else "shout", 2, expr="stern" if f >= t_speak else "closed"))
    title(c, "BRAHMA DESCENDS", f, _starts[3] + 6, 630, 90, GOLD, hold=50)

def s_saraswati(c, f, lf, n):
    cam(c, lf, n, (1.2, 1.35), x=(500, 540), y=(1080, 1060))
    sky(c, "night")
    stars(c, f, 80)
    moon(c, 240, 480, 80)
    ground(c, GY, (70, 50, 70))
    # Kumbhakarna towering, Saraswati quietly appearing by his mouth/head
    draw_char(c, 420, GY, 1.7, "kumbhakarna", act(f, "raise", 1, expr="neutral"))
    q = ease_io(prog(f, _starts[4], _starts[4] + 35))
    sx = lerp(900, 560, q); sy = lerp(GY - 400, GY - 460, q)
    c.glow(sx, sy - 140, 150, (230, 240, 255), 0.8, 1.0)
    sparks(c, sx, sy - 140, f, _starts[4] + 15, 14, 5, (230, 240, 255), 160)
    draw_char(c, sx, sy, 0.9, "saraswati", act(f, "bless", 2, expr="smile", hold="lotus"), flip=True)
    title(c, "SARASWATI ON HIS TONGUE", f, _starts[4] + 10, 620, 72, (220, 240, 255))

def s_boon_twist(c, f, lf, n):
    t_indra = T.start("Indrasana.")
    t_twist = T.start("Instead, the goddess twists")
    t_nidra = T.start("Nidrasana.")
    t_sobeit = T.start("So be it.")
    cam(c, lf, n, (1.15, 1.3), y=(1100, 1080), kicks=[(t_nidra - _starts[5], 12)])
    sky(c, "dream" if f >= t_twist else "dawn")
    mandala(c, 540, 1100, 360, f, (255, 230, 140), 16, 0.85, 0.4)
    ground(c, GY, (90, 60, 80))
    # Kumbhakarna speaks, Brahma listening
    draw_char(c, 360, GY, 1.6, "kumbhakarna", act(f, "shout" if f < t_twist else "stand", 1, expr="shock" if f >= t_twist else "stern", mouth=talk(f, _starts[5], t_nidra)))
    draw_char(c, 840, GY, 1.3, "brahma", act(f, "bless", 2, expr="smile" if f < t_twist else "stern"), flip=True)
    if f < t_twist:
        if f >= t_indra:
            title(c, "INDRASANA", f, t_indra, 620, 120, GOLD, hold=25)
    else:
        # Saraswati glow over tongue
        c.glow(450, 1120, 120, (220, 240, 255), 0.7, 1.0)
        if f >= t_nidra:
            title(c, "NIDRASANA", f, t_nidra, 620, 120, (255, 110, 110), hold=30)
            sparks(c, 450, 1120, f, t_nidra, 24, 7, (255, 160, 160), 240)
    if f >= t_sobeit:
        c.text("SO BE IT", 840, 680, 80, GOLD, INK, 7, scale=pop(f, t_sobeit, 8))

def s_collapse(c, f, lf, n):
    cam(c, lf, n, (1.1, 1.25), y=(1130, 1100), roll=0.8 * math.sin(lf * 0.05), kicks=[(10, 16)])
    sky(c, "night")
    stars(c, f, 70)
    ground(c, GY, (60, 40, 60))
    ring_wave(c, 540, 1300, f, _starts[6], 600, (180, 160, 220))
    sparks(c, 540, 1300, f, _starts[6] + 5, 20, 8, (180, 160, 220), 280)
    # Falling into slumber
    q = ease_io(prog(f, _starts[6], _starts[6] + 45))
    slump_y = lerp(GY, GY + 100, q)
    draw_char(c, 540, slump_y, 1.6, "kumbhakarna", act(f, "sit" if q > 0.5 else "shout", 1, expr="closed" if q > 0.5 else "shock"))
    title(c, "ETERNAL SLUMBER", f, _starts[6] + 12, 640, 95, (200, 190, 240))

def s_plea(c, f, lf, n):
    t_curse = T.start("does Brahma soften the curse")
    t_wake = T.start("the giant may wake for just one day")
    t_months = T.start("every six months.")
    cam(c, lf, n, (1.05, 1.2), y=(1120, 1100))
    sky(c, "dusk")
    mandala(c, 840, 1050, 280, f, GOLD, 14, 0.85, 0.3)
    ground(c, GY, (80, 50, 70))
    # Ravana begs Brahma
    draw_char(c, 340, GY, 1.35, "ravana", act(f, "plead" if f < t_curse else "bow", 1, expr="shock" if f < t_curse else "sad"))
    draw_char(c, 840, GY, 1.35, "brahma", act(f, "bless", 2, expr="stern" if f < t_curse else "smile"), flip=True)
    draw_char(c, 120, GY, 1.1, "kumbhakarna", act(f, "sit", 3, expr="closed"))
    title(c, "RAVANA'S PLEA", f, _starts[7] + 6, 630, 90, (255, 200, 140), hold=40)
    if f >= t_wake:
        title(c, "ONE DAY WAKE", f, t_wake + 4, 630, 95, GOLD, hold=35)
    if f >= t_months:
        title(c, "SIX MONTHS SLEEP", f, t_months + 4, 630, 95, (255, 140, 120), hold=45)

def s_outro(c, f, lf, n):
    t_lanka = T.start("and doomed Lanka when war arrived")
    cam(c, lf, n, (1.0, 1.15), y=(1130, 1100))
    sky(c, "fire" if f >= t_lanka else "heaven")
    hills(c, 1440, 120, (60, 30, 50), 6, 0.5)
    ground(c, GY, (80, 45, 55))
    if f < t_lanka:
        rays_burst(c, W / 2, 1050, f, 90, None, 18, (255, 230, 150, 60), 0.9, 0.5)
        mandala(c, W / 2, 1050, 400, f, GOLD, 18, 0.9, 0.3)
        draw_char(c, 300, GY, 1.3, "saraswati", act(f, "bless", 1, expr="smile", hold="lotus"))
        draw_char(c, 780, GY, 1.3, "brahma", act(f, "bless", 2, expr="smile"), flip=True)
        title(c, "ONE TWISTED SYLLABLE", f, _starts[8] + 6, 620, 80, GOLD, hold=50)
    else:
        fire(c, 240, GY, 0.8, f)
        fire(c, 840, GY, 0.8, f)
        draw_char(c, 320, GY, 1.45, "kumbhakarna", act(f, "fight", 3, hold="mace", expr="stern"))
        draw_char(c, 760, GY, 1.4, "rama", act(f, "aim", 4, holdL="bow", expr="stern"), flip=True)
        title(c, "DOOM OF LANKA", f, t_lanka + 6, 620, 90, (255, 100, 100), hold=50)
    if f >= T.total - 60:
        follow_button(c, W / 2, 1720, prog(f, T.total - 60, T.total - 10))

FN = dict(
    intro=s_intro, tapas=s_tapas, panic=s_panic, brahma_arrival=s_brahma_arrival,
    saraswati=s_saraswati, boon_twist=s_boon_twist, collapse=s_collapse, plea=s_plea, outro=s_outro
)

def render_frame(f):
    c = Canvas()
    name, a, b = shot_at(f)
    lf = f - a
    n = b - a
    FN[name](c, f, lf, n)
    c.vignette(0.38)
    if name in FLASH_SHOTS:
        c.flash(0.85 * max(0.0, 1 - lf / 6.0))
    sub(c, f)
    return c.finish()

# ---------------- Sound ----------------

def _cues():
    C = [
        (0, "swell", 0.8),
        (T.start("his king's golden empire"), "rumble", 0.9),
        (T.start("Kumbhakarna, the colossus"), "dhol", 1.0),
        (T.start("The heat of his penance"), "thunk", 0.9),
        (T.start("The heat of his penance") + 10, "riser", 0.7),
        (T.start("Terrified, the gods rush"), "whoosh", 0.8),
        (T.start("he will devour the entire cosmos"), "heart", 0.9),
        (T.start("Brahma descends with boons"), "bell", 0.9),
        (T.start("goddess Saraswati quietly"), "sparkle", 1.0),
        (T.start("Kumbhakarna opens his enormous"), "whoosh", 0.8),
        (T.start("Indrasana."), "pop", 0.8),
        (T.start("Instead, the goddess twists"), "chime", 0.9),
        (T.start("Nidrasana."), "slice", 1.0),
        (T.start("So be it."), "bell", 1.0),
        (T.start("The horrified demon collapses"), "thunk", 1.0),
        (T.start("The horrified demon collapses") + 4, "rumble", 1.0),
        (T.start("Only after Ravana's desperate"), "heart", 0.9),
        (T.start("does Brahma soften the curse"), "chime", 0.8),
        (T.start("every six months."), "bell", 0.9),
        (T.start("One twisted syllable saved"), "sparkle", 0.9),
        (T.start("and doomed Lanka when war arrived"), "dhol", 1.0),
        (T.total - 50, "pop", 0.8),
    ]
    return sorted(C)

CUES = _cues()
MUSIC = dict(style="bells", sa=146.83)
