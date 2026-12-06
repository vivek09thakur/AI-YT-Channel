"""story.py - Why Mahishasura Could Only Be Killed by a Woman."""
import math
from folk2d import *
from folk2d.timeline import Timeline

T = Timeline()
GY = 1560

SHOT_DEFS = [
    ("intro", "A demon conquers"),
    ("penance", "Mahishasura spends centuries"),
    ("boon", "When Brahma appears"),
    ("pride", "Mahishasura laughs"),
    ("fatal_flaw", "To a warrior of his pride"),
    ("conquest", "And Mahishasura unleashes"),
    ("durga_rise", "In despair,"),
    ("goddess", "Out steps Durga"),
    ("clash", "Mahishasura sneers"),
    ("defeat", "His mighty buffalo hide"),
    ("outro", "undone by the very thing"),
]

_starts = [0] + [T.start(s) for _, s in SHOT_DEFS[1:]]
SHOTS = [(n, _starts[i], _starts[i + 1] if i + 1 < len(_starts) else T.total) for i, (n, _) in enumerate(SHOT_DEFS)]
FLASH_SHOTS = {"intro", "boon", "conquest", "durga_rise", "goddess", "defeat", "outro"}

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

def s_intro(c, f, lf, n):
    cam(c, lf, n, (1.05, 1.2), y=(1120, 1080))
    sky(c, "fire")
    hills(c, 1430, 120, (60, 20, 30), 4, 0.45)
    fire(c, 160, GY, 0.9, f)
    fire(c, 920, GY, 0.9, f)
    ground(c, GY, (70, 30, 40))
    t_calc = T.start("because he made one fatal calculation")
    draw_char(c, W / 2, GY, 1.55, "mahishasura", act(f, "raise" if f < t_calc else "hips", 1, hold="sword", expr="stern"))
    title(c, "MAHISHASURA", f, _starts[0] + 6, 620, 108, GOLD, hold=50)
    if f >= t_calc:
        ring_wave(c, W / 2, 1150, f, t_calc, 520, (255, 140, 80))
        title(c, "FATAL ERROR", f, t_calc + 4, 620, 110, (255, 100, 80), hold=40)

def s_penance(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.12), y=(1130, 1100))
    sky(c, "night")
    stars(c, f, 80, ymax=600)
    mountain(c, 300, 1500, 900, 520, (40, 30, 70), True, 0.35)
    mountain(c, 850, 1520, 800, 440, (50, 35, 80), True, 0.4)
    hills(c, 1480, 110, (60, 40, 90), 3, 0.5)
    ground(c, GY, (80, 50, 70))
    fire(c, 340, GY, 1.0, f)
    fire(c, 740, GY, 1.0, f)
    draw_char(c, W / 2, GY, 1.45, "mahishasura", act(f, "meditate", 2, expr="closed"))
    swirl(c, W / 2, 1280, f, 1.2, 0.95, (255, 170, 60))
    title(c, "BLISTERING PENANCE", f, _starts[1] + 6, 620, 78, GOLD, hold=60)

def s_boon(c, f, lf, n):
    t_ask = T.start("the buffalo king asks")
    t_ref = T.start("Brahma refuses")
    t_die = T.start("All that is born must die")
    cam(c, lf, n, (1.0, 1.15), x=(520, 560), y=(1130, 1100))
    sky(c, "heaven")
    hills(c, 1440, 100, (180, 120, 80), 5, 0.4)
    ground(c, GY, (180, 130, 90))
    mandala(c, 760, 1120, 320, f, GOLD, 14, 0.85, 0.4)
    rays_burst(c, 760, 1120, f, 70, None, 14, (255, 230, 140, 50), 0.85, 0.5)
    lotus(c, 760, GY - 10, 160, (255, 180, 190))
    draw_char(c, 760, GY, 1.4, "brahma", act(f, "bless", 3, hold="staff", expr="stern" if f >= t_ref else "smile", mouth=talk(f, t_die, T.end("All that is born must die"))), flip=True)
    draw_char(c, 300, GY, 1.4, "mahishasura", act(f, "plead" if f < t_ref else "kneel", 4, expr="neutral" if f < t_ref else "shock", mouth=talk(f, t_ask, t_ref)))
    if f >= t_ask and f < t_ref:
        title(c, "IMMORTALITY", f, t_ask + 4, 620, 110, (255, 230, 150), hold=40)
    if f >= t_ref:
        title(c, "REFUSED", f, t_ref + 2, 620, 130, (255, 90, 90), hold=45)

def s_pride(c, f, lf, n):
    t_inv = T.start("He considers himself invincible")
    t_ask2 = T.start("So he asks: no man, no god")
    cam(c, lf, n, (1.1, 1.22), y=(1120, 1080), kicks=[(_starts[3] + 4, 8)])
    sky(c, "dusk")
    hills(c, 1420, 120, (100, 50, 70), 6, 0.45)
    ground(c, GY, (120, 60, 60))
    draw_char(c, 340, GY, 1.5, "mahishasura", act(f, "shout" if f < t_inv else "hips", 5, hold="sword", expr="smile", mouth=talk(f, _starts[3], t_inv)))
    draw_char(c, 800, GY, 1.25, "brahma", act(f, "stand", 6, hold="staff", expr="neutral"), flip=True)
    if f < t_inv:
        title(c, "HA HA HA!", f, _starts[3] + 2, 600, 130, GOLD, hold=35)
    elif f < t_ask2:
        title(c, "INVINCIBLE", f, t_inv + 4, 600, 120, (255, 200, 100), hold=50)
    else:
        title(c, "NO MAN. NO GOD.", f, t_ask2 + 4, 600, 90, (255, 220, 140), hold=60)

def s_fatal_flaw(c, f, lf, n):
    t_wom = T.start("women are frail, soft")
    t_grt = T.start("Brahma grants it")
    cam(c, lf, n, (1.05, 1.15), x=(520, 550), y=(1130, 1110))
    sky(c, "dawn" if f >= t_grt else "night")
    hills(c, 1440, 110, (80, 50, 90), 4, 0.45)
    ground(c, GY, (110, 70, 80))
    if f < t_grt:
        draw_char(c, 360, GY, 1.5, "mahishasura", act(f, "raise", 7, hold="sword", expr="smile", mouth=talk(f, t_wom, t_grt)))
        draw_char(c, 780, GY, 1.2, "woman", act(f, "namaste", 8, expr="sad"), flip=True)
        title(c, "PRIDE", f, _starts[4] + 4, 620, 130, (255, 120, 100), hold=40)
        if f >= t_wom:
            title(c, "HARMLESS?", f, t_wom + 4, 620, 110, (255, 200, 180), hold=50)
    else:
        draw_char(c, 360, GY, 1.45, "mahishasura", act(f, "bow", 9, expr="smile"))
        draw_char(c, 780, GY, 1.35, "brahma", act(f, "bless", 10, hold="staff", expr="stern"), flip=True)
        mandala(c, 780, 1120, 360, f, GOLD, 16, 0.9, 0.3)
        sparks(c, 780, 1120, f, t_grt, 24, 7, GOLD, 260)
        title(c, "BOON GRANTED", f, t_grt + 2, 620, 100, GOLD, hold=35)

def s_conquest(c, f, lf, n):
    t_ind = T.start("He dethrones Indra")
    t_sca = T.start("He scatters the gods")
    t_fal = T.start("The heavens fall")
    cam(c, lf, n, (1.0, 1.25), y=(1120, 1080), kicks=[(t_ind - _starts[5], 12), (t_fal - _starts[5], 14)])
    sky(c, "storm")
    rain(c, f, 60)
    hills(c, 1420, 120, (50, 30, 60), 6, 0.45)
    palace(c, 540, 1320, 0.85, 0.55, (90, 60, 90), (220, 140, 60))
    ground(c, GY, (60, 30, 40))
    lightning(c, 300, 60, 950, f, t_ind, 4)
    lightning(c, 820, 80, 920, f, t_fal, 5)
    draw_char(c, 400, GY, 1.6, "mahishasura", act(f, "strike" if f >= t_ind else "raise", 11, hold="sword", expr="stern"))
    if f < t_sca:
        draw_char(c, 820, GY, 1.25, "indra", act(f, "cry" if f >= t_ind else "fight", 12, expr="shock"), flip=True)
    else:
        draw_char(c, 820, GY, 1.2, "indra", act(f, "run", 12, expr="shock"), flip=True)
        draw_char(c, 980, GY, 1.15, "surya", act(f, "run", 13, expr="shock"), flip=True)
    if f >= t_ind and f < t_sca:
        sparks(c, 620, 1200, f, t_ind, 20, 3, (255, 180, 80), 240)
        title(c, "HEAVENS FALL", f, t_ind + 4, 620, 106, (255, 90, 90), hold=40)
    elif f >= t_fal:
        ring_wave(c, 540, 1200, f, t_fal, 600, (255, 100, 70))
        title(c, "TERROR", f, t_fal + 2, 620, 140, (255, 80, 80), hold=30)

def s_durga_rise(c, f, lf, n):
    t_gat = T.start("the gods gather")
    t_ene = T.start("their blazing energies")
    cam(c, lf, n, (1.05, 1.25), y=(1130, 1090))
    sky(c, "heaven")
    hills(c, 1440, 110, (80, 60, 120), 4, 0.45)
    ground(c, GY, (90, 70, 110))
    draw_char(c, 240, GY, 1.2, "shiva", act(f, "namaste" if f < t_ene else "raise", 14, hold="trident", expr="stern"))
    draw_char(c, 440, GY, 1.2, "vishnu", act(f, "namaste" if f < t_ene else "raise", 15, hold="chakra", expr="stern"))
    draw_char(c, 840, GY, 1.2, "brahma", act(f, "namaste" if f < t_ene else "raise", 16, hold="staff", expr="stern"), flip=True)
    p = prog(f, t_ene, T.end("into a single blinding light"))
    c.glow(540, 1050, 100 + 350 * p, (255, 240, 160), 0.9 * p, 1.0)
    rays_burst(c, 540, 1050, f, 60, None, 20, (255, 230, 150, int(180 * p)), 1.0, 0.8)
    sparks(c, 540, 1050, f, t_ene + 10, 28, 9, (255, 240, 180), 300)
    title(c, "DIVINE LIGHT", f, t_ene + 6, 620, 110, GOLD, hold=50)

def s_goddess(c, f, lf, n):
    t_lion = T.start("riding a golden lion")
    cam(c, lf, n, (1.0, 1.2), y=(1120, 1080))
    sky(c, "heaven")
    stars(c, f, 50, ymax=600)
    hills(c, 1440, 120, (120, 60, 110), 5, 0.45)
    ground(c, GY, (140, 80, 90))
    mandala(c, 540, 1080, 440, f, GOLD, 18, 0.9, 0.3)
    rays_burst(c, 540, 1080, f, 90, None, 22, (255, 230, 140, 70), 0.9, 0.5)
    draw_animal(c, "lion", 460, GY + 10, 1.25, f, flip=False)
    draw_char(c, 540, GY, 1.6, "durga", act(f, "bless" if f < t_lion else "raise", 17, hold="trident", expr="stern"))
    title(c, "MAA DURGA", f, _starts[7] + 4, 620, 130, GOLD, hold=45)
    if f >= t_lion:
        title(c, "TEN WEAPONS", f, t_lion + 6, 620, 100, (255, 230, 180), hold=50)

def s_clash(c, f, lf, n):
    t_mar = T.start("offering her his hand")
    t_bat = T.start("Durga offers him battle")
    cam(c, lf, n, (1.1, 1.25), x=(540, 520), y=(1120, 1090), kicks=[(t_bat - _starts[8], 10)])
    sky(c, "fire" if f >= t_bat else "dusk")
    hills(c, 1430, 120, (80, 40, 60), 7, 0.45)
    ground(c, GY, (100, 50, 60))
    draw_char(c, 300, GY, 1.5, "durga", act(f, "stand" if f < t_bat else "strike", 18, hold="trident", expr="stern"))
    draw_char(c, 780, GY, 1.55, "mahishasura", act(f, "give" if f < t_bat else "strike", 19, hold="sword", expr="smile" if f < t_bat else "stern", mouth=talk(f, _starts[8], t_bat)), flip=True)
    if f < t_bat:
        title(c, "ARROGANCE", f, _starts[8] + 4, 620, 115, (255, 180, 140), hold=45)
    else:
        sparks(c, 540, 1200, f, t_bat, 26, 4, (255, 220, 120), 280)
        ring_wave(c, 540, 1200, f, t_bat, 500, (255, 160, 90))
        title(c, "WAR!", f, t_bat + 2, 620, 150, (255, 90, 80), hold=35)

def s_defeat(c, f, lf, n):
    t_fall = T.start("The king of demons falls")
    cam(c, lf, n, (1.15, 1.35), x=(540, 510), y=(1110, 1080), kicks=[(_starts[9] + 12, 16), (t_fall - _starts[9], 14)])
    sky(c, "fire")
    hills(c, 1430, 130, (70, 30, 50), 8, 0.45)
    ground(c, GY, (90, 40, 50))
    draw_char(c, 340, GY, 1.6, "durga", act(f, "strike", 20, hold="trident", expr="stern"))
    if f < t_fall:
        draw_char(c, 760, GY, 1.5, "mahishasura", act(f, "shout", 21, hold="sword", expr="shock"), flip=True)
        sparks(c, 680, 1180, f, _starts[9] + 10, 30, 11, (255, 230, 130), 320)
        ring_wave(c, 680, 1180, f, _starts[9] + 10, 550)
        title(c, "TRIDENT STRIKES", f, _starts[9] + 6, 620, 95, GOLD, hold=45)
    else:
        draw_char(c, 760, GY, 1.45, "mahishasura", act(f, "kneel", 21, hold="sword", expr="sad"), flip=True)
        sparks(c, 740, 1350, f, t_fall, 25, 8, (255, 120, 90), 260)
        title(c, "DEMON FALLS", f, t_fall + 4, 620, 110, (255, 100, 80), hold=40)

def s_outro(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.12), y=(1120, 1100))
    sky(c, "dawn")
    sun(c, W / 2, 780, 200, f, True, 0.2)
    hills(c, 1440, 120, (160, 90, 110), 6, 0.45)
    ground(c, GY, (150, 100, 80))
    mandala(c, W / 2, 1120, 480, f, GOLD, 20, 0.9, 0.25)
    rays_burst(c, W / 2, 1120, f, 90, None, 20, (255, 230, 150, 60), 0.9, 0.4)
    draw_animal(c, "lion", 440, GY + 10, 1.25, f, flip=False)
    draw_char(c, W / 2, GY, 1.6, "durga", act(f, "bless", 22, hold="trident", expr="smile"))
    t_end_phrase = T.end("his pride dismissed as nothing")
    title(c, "VICTORY OF SHAKTI", f, _starts[10] + 6, 620, 86, GOLD, hold=60)
    if f >= t_end_phrase + 15:
        follow_button(c, W / 2, 1750, prog(f, t_end_phrase + 15, T.total - 10))

FN = dict(
    intro=s_intro,
    penance=s_penance,
    boon=s_boon,
    pride=s_pride,
    fatal_flaw=s_fatal_flaw,
    conquest=s_conquest,
    durga_rise=s_durga_rise,
    goddess=s_goddess,
    clash=s_clash,
    defeat=s_defeat,
    outro=s_outro,
)

def render_frame(f):
    c = Canvas()
    name, a, b = shot_at(f)
    lf = f - a
    n = b - a
    FN[name](c, f, lf, n)
    c.vignette(0.36)
    if name in FLASH_SHOTS:
        c.flash(0.8 * max(0.0, 1.0 - lf / 7.0))
    sub(c, f)
    return c.finish()

# ---------------- Sound Cues ----------------

def _cues():
    C = [
        (0, "swell", 0.8),
        (T.start("A demon conquers"), "dhol", 0.9),
        (T.start("because he made one fatal calculation"), "thunk", 0.9),
        (T.start("Mahishasura spends centuries"), "bell", 0.8),
        (T.start("When Brahma appears"), "chime", 0.9),
        (T.start("the buffalo king asks"), "swell", 0.7),
        (T.start("Brahma refuses"), "thunk", 1.0),
        (T.start("All that is born must die"), "bell", 0.8),
        (T.start("Mahishasura laughs"), "dhol", 0.9),
        (T.start("He considers himself invincible"), "riser", 0.8),
        (T.start("So he asks: no man, no god"), "swell", 0.8),
        (T.start("and no demon may ever slay him"), "thunk", 0.9),
        (T.start("To a warrior of his pride"), "pop", 0.8),
        (T.start("women are frail, soft"), "heart", 0.8),
        (T.start("Brahma grants it"), "chime", 1.0),
        (T.start("And Mahishasura unleashes"), "rumble", 1.0),
        (T.start("He dethrones Indra"), "thunk", 1.0),
        (T.start("He scatters the gods"), "slice", 0.8),
        (T.start("The heavens fall"), "rumble", 1.0),
        (T.start("In despair,"), "heart", 0.9),
        (T.start("the gods gather"), "swell", 0.8),
        (T.start("their blazing energies"), "sparkle", 1.0),
        (T.start("Out steps Durga"), "chime", 1.0),
        (T.start("riding a golden lion"), "bell", 0.9),
        (T.start("Mahishasura sneers"), "pop", 0.8),
        (T.start("offering her his hand"), "heart", 0.7),
        (T.start("Durga offers him battle"), "slice", 1.0),
        (T.start("His mighty buffalo hide"), "thunk", 1.0),
        (T.start("The king of demons falls"), "rumble", 1.0),
        (T.start("undone by the very thing"), "chime", 0.9),
        (T.start("his pride dismissed as nothing"), "swell", 0.9),
        (T.end("his pride dismissed as nothing") + 25, "bell", 0.8),
    ]
    return sorted(C)

CUES = _cues()
MUSIC = dict(style="bells", sa=146.83)
