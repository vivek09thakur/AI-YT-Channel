"""story.py - "Why Ekalavya Cut Off His Own Thumb" in folk2d."""
import math
from folk2d import *
from folk2d.timeline import Timeline

T = Timeline()
GY = 1560

SHOT_DEFS = [
    ("intro", "What kind of archer gives away"),
    ("outcast", "Ekalavya is no prince"),
    ("forest_statue", "Yet, in the shadows of the woods"),
    ("practice", "He practices day and night"),
    ("outshoot", "Soon, his bow outshoots every noble student"),
    ("dog", "Even Arjuna's jaw drops"),
    ("drona_meets", "Drona tracks down the mysterious prodigy"),
    ("fee", "So Drona asks for the ultimate fee"),
    ("thumb", "Ekalavya's right thumb"),
    ("sacrifice", "Without a flicker of doubt"),
    ("ending", "A tragic price for"),
]
_starts = [0] + [T.start(s) for _, s in SHOT_DEFS[1:]]
SHOTS = [(n, _starts[i], _starts[i + 1] if i + 1 < len(_starts) else T.total) for i, (n, _) in enumerate(SHOT_DEFS)]
FLASH_SHOTS = {"forest_statue", "drona_meets", "thumb"}

def shot_at(f):
    for n, a, b in SHOTS:
        if a <= f < b: return n, a, b
    return SHOTS[-1]

def cam(c, lf, n, z=(1.0, 1.0), x=(W / 2, W / 2), y=(1130, 1130), roll=0.0, kicks=()):
    p = smooth(lf / max(1, n)); creep = lf * 0.0004
    kx = ky = 0.0
    for f0, amp in kicks:
        d = lf - f0
        if 0 <= d < 9: kx += amp * math.sin(d * 2.4) * (1 - d / 9); ky += amp * 0.6 * math.cos(d * 3.1) * (1 - d / 9)
    c.set_cam(lerp(x[0], x[1], p) + kx, lerp(y[0], y[1], p) + ky, lerp(z[0], z[1], p) + creep, roll)

def pop(f, f0, dur=9): return back(prog(f, f0, f0 + dur))
def title(c, s, f, f0, y=700, size=118, col=GOLD, hold=None):
    if f < f0: return
    a = 1.0 if hold is None else clamp(1 - (f - f0 - hold) / 12)
    if a > 0: c.text(s, W / 2, y, size, col, INK, 9, scale=max(0.01, pop(f, f0)), alpha=a)
def talk(f, a, b): return 0.5 * abs(math.sin(f * 0.6)) if a <= f < b else 0.0

def sub(c, f):
    s, t = T.sub(f)
    if s: c.subtitle(s, t)

def s_intro(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.15), y=(1060, 1130)); sky(c, "dusk"); stars(c, f, 60); moon(c, 200, 480, 80)
    hills(c, 1480, 110, (74, 44, 130), 3, 0.5); ground(c, GY, (90, 52, 80))
    draw_char(c, W / 2, GY, 1.5, "ekalavya", act(f, "aim", 1, holdL="bow", expr="stern"))
    title(c, "THE PRICE", f, T.start("What kind of archer gives away"), 560, 130, GOLD, hold=50)

def s_outcast(c, f, lf, n):
    cam(c, lf, n, (1.05, 1.15), x=(W / 2, 540)); sky(c, "day"); sun(c, 820, 560, 110, f, True, 0.25)
    hills(c, 1420, 120, (190, 90, 120), 5, 0.4); tree(c, 200, GY, 1.2, 0.9); ground(c, GY, (170, 110, 80))
    draw_char(c, 360, GY, 1.4, "ekalavya", act(f, "stand", 1, expr="sad"))
    draw_char(c, 720, GY, 1.35, "drona", act(f, "shout", 2, hold="staff", expr="stern"), flip=True)

def s_forest_statue(c, f, lf, n):
    cam(c, lf, n, (1.1, 1.25), y=(1130, 1100)); sky(c, "heaven"); stars(c, f, 40)
    hills(c, 1430, 120, (50, 40, 90), 4, 0.5); tree(c, 850, GY, 1.4, 1.0); ground(c, GY, (80, 60, 70))
    pillar(c, 300, GY, 300, 0.9); draw_char(c, 650, GY, 1.4, "ekalavya", act(f, "meditate", 1, expr="smile"))
    rays_burst(c, 300, 1100, f, 60, None, 14, (255, 230, 150, 40), 0.9, 0.5)
    title(c, "DEVOTION", f, T.start("he molds an earthen statue"), 560, 120, GOLD, hold=40)

def s_practice(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.2), x=(540, 600)); sky(c, "dusk"); sun(c, 880, 500, 100, f, True, 0.25)
    hills(c, 1420, 110, (90, 50, 80), 6, 0.5); ground(c, GY, (140, 90, 70))
    draw_char(c, 540, GY, 1.5, "ekalavya", act(f, "aim", 1, holdL="bow", expr="smile"))
    title(c, "PRACTICE", f, T.start("He practices day and night"), 520, 110, (255, 200, 120), hold=40)

def s_outshoot(c, f, lf, n):
    t_s = T.start("Soon, his bow outshoots every noble student")
    cam(c, lf, n, (1.0, 1.15)); sky(c, "day"); sun(c, 200, 400, 90, f, True, 0.25)
    palace(c, 540, 1340, 0.8, 0.6); ground(c, GY, (170, 120, 70))
    draw_char(c, 330, GY, 1.3, "arjuna", act(f, "aim", 1, holdL="bow", expr="stern"))
    draw_char(c, 740, GY, 1.3, "ekalavya", act(f, "aim", 2, holdL="bow", expr="smile"), flip=True)
    if f >= t_s:
        arrow(c, 540, 1100, 0, 200, 1.2, 1.0, (255, 230, 150))
        title(c, "UNRIVALED", f, t_s + 10, 520, 120, GOLD, hold=50)

def s_dog(c, f, lf, n):
    t_d = T.start("is silenced by a wall of flying arrows")
    cam(c, lf, n, (1.1, 1.25), kicks=[(t_d - _starts[5], 10)]); sky(c, "day"); ground(c, GY, (160, 110, 70))
    draw_char(c, 300, GY, 1.3, "arjuna", act(f, "stand", 1, expr="sad"))
    draw_animal(c, "dog", 750, GY, 0.8, f, flip=True)
    if f >= t_d:
        for i in (-1, 0, 1): arrow(c, 540 + i * 40, 1150, 0, 180, 1.1, 1.0, (255, 220, 150))
        sparks(c, 750, 1200, f, t_d, 16, 5, (255, 230, 150), 200)

def s_drona_meets(c, f, lf, n):
    t_f = T.start("And instead of pride, he feels cold dread")
    cam(c, lf, n, (1.0, 1.2)); sky(c, "dusk"); ground(c, GY, (120, 80, 70))
    draw_char(c, 360, GY, 1.4, "drona", act(f, "stand", 1, hold="staff", expr="stern"))
    draw_char(c, 720, GY, 1.4, "ekalavya", act(f, "namaste", 2, expr="smile"), flip=True)
    if f >= t_f:
        title(c, "COLD DREAD", f, t_f + 10, 520, 120, (255, 120, 100), hold=50)

def s_fee(c, f, lf, n):
    t_g = T.start("Not gold"); t_c = T.start("Not cattle"); t_t = T.start("Ekalavya's right thumb")
    cam(c, lf, n, (1.1, 1.3), y=(1130, 1100)); sky(c, "night"); stars(c, f, 50)
    ground(c, GY, (80, 50, 60))
    draw_char(c, 360, GY, 1.4, "drona", act(f, "point", 1, hold="staff", expr="stern"))
    draw_char(c, 720, GY, 1.4, "ekalavya", act(f, "stand", 2, expr="neutral"), flip=True)
    if f >= t_g: title(c, "NOT GOLD", f, t_g, 520, 110, (255, 210, 150), hold=30)
    if f >= t_c: title(c, "NOT CATTLE", f, t_c, 520, 110, (255, 210, 150), hold=30)
    if f >= t_t: title(c, "THE THUMB", f, t_t, 520, 130, (255, 100, 100), hold=60)

def s_thumb(c, f, lf, n):
    cam(c, lf, n, (1.2, 1.4), kicks=[(5, 15)]); sky(c, "storm"); ground(c, GY, (70, 40, 50))
    draw_char(c, 540, GY, 1.6, "ekalavya", act(f, "strike", 1, hold="dagger", expr="stern"))
    ring_wave(c, 540, 1150, f, _starts[8], 400, (255, 150, 100))
    sparks(c, 540, 1150, f, _starts[8], 25, 3, (255, 200, 120), 300)
    title(c, "SACRIFICE", f, _starts[8] + 4, 520, 150, (255, 100, 100))

def s_sacrifice(c, f, lf, n):
    cam(c, lf, n, (1.1, 1.2)); sky(c, "night"); stars(c, f, 70); moon(c, 860, 420, 70)
    ground(c, GY, (80, 50, 70))
    draw_char(c, 540, GY, 1.5, "ekalavya", act(f, "kneel", 1, expr="sad"))
    title(c, "DEVOTION", f, _starts[9] + 10, 520, 120, GOLD, hold=50)

def s_ending(c, f, lf, n):
    t_e = T.start("a master who never taught him a single word")
    cam(c, lf, n, (1.0, 1.08), y=(1100, 1130)); sky(c, "dusk"); sun(c, W / 2, 820, 200, f, True, 0.2); stars(c, f, 50)
    ground(c, GY, (110, 60, 70))
    draw_char(c, W / 2, GY, 1.5, "ekalavya", act(f, "meditate", 1, expr="smile"))
    rays_burst(c, W / 2, 1150, f, 80, None, 18, (255, 240, 170, 60), 0.9, 0.6)
    c.text("EKALAVYA", W / 2, 480, 180, GOLD, INK, 12, scale=max(0.01, pop(f, _starts[10], 14)))
    if f >= t_e: follow_button(c, W / 2, 1750, prog(f, t_e, T.total - 10))

FN = dict(intro=s_intro, outcast=s_outcast, forest_statue=s_forest_statue, practice=s_practice, outshoot=s_outshoot, dog=s_dog, drona_meets=s_drona_meets, fee=s_fee, thumb=s_thumb, sacrifice=s_sacrifice, ending=s_ending)

def render_frame(f):
    c = Canvas(); name, a, b = shot_at(f); lf = f - a; n = b - a
    FN[name](c, f, lf, n)
    c.vignette(0.38)
    if name in FLASH_SHOTS: c.flash(0.85 * max(0.0, 1 - lf / 6.0))
    sub(c, f)
    return c.finish()

def _cues():
    C = [(0, "swell", 0.8), (T.start("What kind of archer gives away"), "chime", 0.8), (T.start("Ekalavya is no prince"), "dhol", 0.8),
         (T.start("Yet, in the shadows of the woods"), "whoosh", 0.7), (T.start("He practices day and night"), "sparkle", 0.8),
         (T.start("Soon, his bow outshoots every noble student"), "riser", 0.7), (T.start("Even Arjuna's jaw drops"), "thunk", 0.9),
         (T.start("Drona tracks down the mysterious prodigy"), "whoosh", 0.7), (T.start("So Drona asks for the ultimate fee"), "bell", 0.8),
         (T.start("Ekalavya's right thumb"), "slice", 1.0), (T.start("Without a flicker of doubt"), "heart", 0.9), (T.start("A tragic price for"), "swell", 0.8)]
    return sorted(C)
CUES = _cues()
MUSIC = dict(style="bells", sa=146.83)
