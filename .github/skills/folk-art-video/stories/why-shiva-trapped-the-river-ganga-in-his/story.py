"""story.py - Why Shiva Trapped the River Ganga in His Hair."""
import math
from folk2d import *
from folk2d.timeline import Timeline

T = Timeline()
GY = 1560

SHOT_DEFS = [
    ("heavens", "A flood descends from heaven"),
    ("bhagiratha", "King Bhagiratha begs"),
    ("pride", "But Ganga is proud"),
    ("shiva_kailash", "Only one being can break"),
    ("locks", "He unties his wild"),
    ("descent", "As Ganga plummets"),
    ("trapped", "She roars in circles"),
    ("stream", "Only when"),
]

_starts = [0] + [T.start(s) for _, s in SHOT_DEFS[1:]]
SHOTS = [(n, _starts[i], _starts[i + 1] if i + 1 < len(_starts) else T.total) for i, (n, _) in enumerate(SHOT_DEFS)]
FLASH_SHOTS = {"descent", "trapped"}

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

def sub(c, f):
    s, t = T.sub(f)
    if s: c.subtitle(s, t)

# ----------------- SHOTS -----------------

def s_heavens(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.15), y=(1100, 1150))
    sky(c, "storm")
    stars(c, f, 60, ymax=600)
    lightning(c, 780, 80, 800, f, 30, 2)
    mountain(c, 540, 1500, 950, 480, (40, 30, 70), False, 0.4)
    hills(c, 1480, 100, (30, 25, 55), 4, 0.5)
    ocean(c, 1420, f, 0.9)
    ground(c, GY, (25, 30, 50))
    
    # Celestial celestial river cascade preview
    for i in range(5):
        swirl(c, 340 + i * 100, 700 + (f * 12 + i * 80) % 700, f, 0.9, 0.8, (210, 240, 255))
    draw_char(c, 540, 980, 1.3, "ganga", act(f, "fly", 1, expr="stern"), par=0.9)
    title(c, "CELESTIAL FLOOD", f, 24, 660, 90, (190, 230, 255), hold=45)

def s_bhagiratha(c, f, lf, n):
    t_anc = T.start("to purify the ashes")
    cam(c, lf, n, (1.05, 1.18), x=(480, 540), y=(1160, 1130))
    sky(c, "dusk")
    sun(c, 850, 520, 100, f, True, 0.25)
    mountain(c, 300, 1460, 800, 400, (90, 50, 80), False, 0.4)
    hills(c, 1440, 90, (120, 60, 80), 5, 0.5)
    ground(c, GY, (140, 80, 60))
    
    # King Bhagiratha doing severe tapas / penance
    draw_char(c, 380, GY, 1.35, "king", act(f, "kneel" if f < t_anc else "namaste", 2, expr="sad" if f < t_anc else "neutral"))
    draw_animal(c, "deer", 820, GY, 0.65, f, True)
    
    # Ash mounds & sacred prayer
    c.ell(380, GY - 10, 110, 25, (80, 60, 60), INK, 3)
    fire(c, 580, GY, 0.7, f, 0.9)
    title(c, "KING BHAGIRATHA", f, _starts[1] + 6, 640, 90, GOLD, hold=50)
    if f >= t_anc:
        rays_burst(c, 380, 1100, f, 60, None, 14, (255, 230, 160, 50), 0.9, 0.5)
        title(c, "ANCESTORS' ASHES", f, t_anc + 4, 640, 80, (255, 220, 180), hold=40)

def s_pride(c, f, lf, n):
    t_fury = T.start("with such fury that")
    cam(c, lf, n, (1.1, 1.25), y=(1100, 1080), kicks=[(t_fury - _starts[2], 12)])
    sky(c, "storm")
    clouds_p = (lf * 2) % 300
    cloud(c, 240 + clouds_p, 420, 1.3, 0.3)
    cloud(c, 800 - clouds_p, 480, 1.2, 0.3)
    lightning(c, 540, 100, 900, f, _starts[2] + 15, 3)
    ground(c, GY, (35, 40, 60))
    
    # Goddess Ganga in arrogant heavenly form
    draw_char(c, 540, 1220, 1.55, "ganga", act(f, "hips" if f < t_fury else "shout", 3, expr="stern", hold="lotus"))
    rays_burst(c, 540, 950, f, 90, None, 16, (180, 230, 255, 60), 0.9, 0.8)
    for i in (-250, 250):
        swirl(c, 540 + i, 1100, f, 1.2, 0.9, (220, 245, 255))
        
    title(c, "PROUD GANGA", f, _starts[2] + 4, 620, 110, (200, 240, 255), hold=40)
    if f >= t_fury:
        ring_wave(c, 540, 1200, f, t_fury, 550, (180, 230, 255))
        title(c, "SHATTER THE EARTH", f, t_fury + 4, 620, 85, CRIMSON, hold=45)

def s_shiva_kailash(c, f, lf, n):
    t_shiva = T.start("Shiva stands tall")
    cam(c, lf, n, (1.05, 1.2), y=(1130, 1110))
    sky(c, "heaven")
    stars(c, f, 50, ymax=600)
    # Snowy Mount Kailash
    mountain(c, 540, 1500, 1100, 680, (200, 220, 245), True, 0.35)
    mountain(c, 180, 1530, 700, 420, (160, 190, 225), True, 0.45)
    mountain(c, 900, 1530, 700, 420, (160, 190, 225), True, 0.45)
    ground(c, GY, (215, 230, 245))
    
    draw_animal(c, "bull", 860, GY, 0.8, f, True)
    draw_char(c, 460, GY, 1.55, "shiva", act(f, "stand" if f < t_shiva else "bless", 4, hold="trident", expr="smile"))
    mandala(c, 460, 1020, 360, f, GOLD, 14, 0.9, 0.3)
    title(c, "ONLY ONE", f, _starts[3] + 4, 650, 110, GOLD, hold=35)
    if f >= t_shiva:
        title(c, "MOUNT KAILASH", f, t_shiva + 6, 650, 95, CREAM, hold=45)
        rays_burst(c, 460, 1020, f, 70, None, 18, (255, 240, 170, 50), 0.9, 0.5)

def s_locks(c, f, lf, n):
    t_sky = T.start("and looks up at the sky")
    cam(c, lf, n, (1.2, 1.35), x=(540, 540), y=(1120, 1080))
    sky(c, "night")
    stars(c, f, 80)
    moon(c, 840, 430, 75)
    mountain(c, 540, 1520, 1000, 600, (180, 205, 235), True, 0.35)
    ground(c, GY, (210, 225, 240))
    
    # Shiva unties his wild matted locks spreading across the sky
    draw_char(c, 540, GY, 1.65, "shiva", act(f, "raise" if f < t_sky else "shout", 4, holdL="trident", expr="stern"))
    spread = prog(f, _starts[4], _starts[4] + 45)
    for sign in (-1, 1):
        for j in range(4):
            sx = 540 + sign * (120 + j * 90) * spread
            sy = 820 - j * 45 * spread + 25 * math.sin(f * 0.2 + j)
            c.arc(540, 950, abs(sx - 540), 220 + j * 40, 180, 360, INK, int(18 * spread))
            swirl(c, sx, sy, f, 0.7 * spread, 0.9, (40, 40, 65))
            
    title(c, "WILD LOCKS UNTIED", f, _starts[4] + 6, 620, 85, GOLD, hold=40)
    if f >= t_sky:
        c.glow(540, 620, 260, (255, 220, 140), 0.5, 0.9)

def s_descent(c, f, lf, n):
    t_catch = T.start("Shiva catches the entire")
    cam(c, lf, n, (1.25, 1.45), y=(1120, 1070), kicks=[(t_catch - _starts[5], 16)])
    sky(c, "storm")
    lightning(c, 320, 50, 950, f, _starts[5] + 5, 4)
    lightning(c, 780, 50, 950, f, t_catch + 4, 5)
    ground(c, GY, (190, 210, 230))
    
    # Waterfall cascade descending from above
    progress = prog(f, _starts[5], t_catch)
    stream_y = lerp(300, 1020, progress)
    c.poly([(480, 200), (600, 200), (580, stream_y), (500, stream_y)], (230, 245, 255), (160, 210, 245), 4)
    draw_char(c, 540, GY, 1.6, "shiva", act(f, "raise", 4, holdL="trident", expr="stern"))
    
    if f < t_catch:
        draw_char(c, 540, stream_y - 80, 1.1, "ganga", act(f, "strike", 3, expr="stern"))
        title(c, "THUNDERBOLT", f, _starts[5] + 4, 630, 95, (200, 240, 255), hold=30)
    else:
        sparks(c, 540, 980, f, t_catch, 30, 10, (210, 240, 255), 340)
        ring_wave(c, 540, 980, f, t_catch, 650, (200, 235, 255))
        title(c, "TORRENT CAUGHT", f, t_catch + 4, 630, 95, GOLD, hold=40)
        for i in range(6):
            ang = f * 0.2 + i * (math.pi / 3)
            cx = 540 + 180 * math.cos(ang)
            cy = 920 + 80 * math.sin(ang)
            swirl(c, cx, cy, f, 0.8, 0.9, (190, 230, 255))

def s_trapped(c, f, lf, n):
    t_dissolve = T.start("Her pride dissolves")
    cam(c, lf, n, (1.15, 1.25), y=(1120, 1100))
    sky(c, "night")
    stars(c, f, 50, ymax=600)
    mountain(c, 540, 1500, 950, 520, (180, 205, 230), True, 0.35)
    ground(c, GY, (195, 215, 235))
    
    # Intricate hair coils circling Shiva
    draw_char(c, 540, GY, 1.6, "shiva", act(f, "meditate", 4, expr="smile"))
    mandala(c, 540, 1150, 380, f, (45, 50, 75), 18, 0.9, 0.5)
    
    # Ganga trapped swirling inside the maze
    r_orbit = lerp(260, 140, prog(f, _starts[6], _starts[6] + 90))
    ang = f * 0.14
    gx = 540 + r_orbit * math.cos(ang)
    gy = 1080 + r_orbit * 0.6 * math.sin(ang)
    draw_char(c, gx, gy, 0.75, "ganga", act(f, "fly" if f < t_dissolve else "namaste", 3, expr="shock" if f < t_dissolve else "sad"))
    c.glow(gx, gy - 80, 120, (180, 225, 255), 0.6, 0.9)
    
    title(c, "TRAPPED IN THE MAZE", f, _starts[6] + 6, 620, 80, (210, 235, 255), hold=45)
    if f >= t_dissolve:
        title(c, "PRIDE DISSOLVED", f, t_dissolve + 4, 620, 85, GOLD, hold=40)

def s_stream(c, f, lf, n):
    t_flow = T.start("letting Ganga flow out")
    cam(c, lf, n, (1.05, 1.15), x=(520, 500), y=(1140, 1120))
    sky(c, "dawn")
    sun(c, 860, 500, 120, f, True, 0.25)
    mountain(c, 540, 1500, 1000, 600, (200, 220, 245), True, 0.35)
    ground(c, GY, (160, 180, 150))
    
    # Shiva standing serenely
    draw_char(c, 360, GY, 1.5, "shiva", act(f, "bless", 4, holdL="trident", expr="smile"))
    draw_char(c, 820, GY, 1.25, "king", act(f, "namaste", 2, expr="smile"), flip=True)
    
    # Single lock opens releasing a gentle stream
    if f >= t_flow:
        stream_prog = prog(f, t_flow, t_flow + 50)
        c.arc(360, 950, 80, 160, 0, 180, (180, 230, 255), 8)
        # Gentle river meandering through landscape
        river(c, GY - 30, 120, f, 0.9)
        draw_char(c, 580, GY + 40, 1.0, "ganga", act(f, "kneel", 3, expr="smile"))
        c.glow(580, GY - 100, 160, (200, 240, 255), 0.7, 0.9)
        rays_burst(c, 360, 960, f, 60, None, 16, (255, 240, 180, 50), 0.9, 0.4)
        title(c, "A GENTLE STREAM", f, t_flow + 8, 620, 90, GOLD, hold=50)
    else:
        title(c, "A SINGLE LOCK", f, _starts[7] + 6, 620, 95, CREAM, hold=35)
    
    if f >= T.end("letting Ganga flow out") + 15:
        follow_button(c, W / 2, 1740, prog(f, T.end("letting Ganga flow out") + 15, T.total - 10))

FN = {
    "heavens": s_heavens,
    "bhagiratha": s_bhagiratha,
    "pride": s_pride,
    "shiva_kailash": s_shiva_kailash,
    "locks": s_locks,
    "descent": s_descent,
    "trapped": s_trapped,
    "stream": s_stream,
}

def render_frame(f):
    c = Canvas()
    name, a, b = shot_at(f)
    lf = f - a
    n = b - a
    FN[name](c, f, lf, n)
    c.vignette(0.35)
    if name in FLASH_SHOTS:
        c.flash(0.85 * max(0.0, 1 - lf / 6.0))
    sub(c, f)
    return c.finish()

# ----------------- SOUND -----------------

def _cues():
    C = [
        (0, "rumble", 0.8),
        (T.start("A flood descends from heaven"), "whoosh", 0.9),
        (T.start("the earth in seconds"), "swell", 0.8),
        (T.start("King Bhagiratha begs"), "bell", 0.8),
        (T.start("to purify the ashes"), "chime", 0.8),
        (T.start("But Ganga is proud"), "thunk", 0.9),
        (T.start("She plans to rush down"), "riser", 0.8),
        (T.start("with such fury that"), "dhol", 1.0),
        (T.start("the earth shatters under her weight"), "rumble", 0.9),
        (T.start("Only one being can break"), "chime", 0.9),
        (T.start("Shiva stands tall"), "bell", 1.0),
        (T.start("He unties his wild"), "whoosh", 0.8),
        (T.start("matted locks and looks up"), "swell", 0.8),
        (T.start("As Ganga plummets like a liquid thunderbolt"), "riser", 1.0),
        (T.start("Shiva catches the entire"), "thunk", 1.0),
        (T.start("Shiva catches the entire") + 4, "slice", 0.9),
        (T.start("She roars in circles"), "rumble", 0.8),
        (T.start("Her pride dissolves"), "heart", 0.8),
        (T.start("Only when"), "chime", 0.7),
        (T.start("her arrogance dies does Shiva open"), "bell", 0.9),
        (T.start("letting Ganga flow out"), "sparkle", 1.0),
        (T.start("letting Ganga flow out") + 25, "chime", 0.8),
        (T.end("letting Ganga flow out") + 20, "pop", 0.7),
    ]
    return sorted(C)

CUES = _cues()
MUSIC = dict(style="bells", sa=146.83)
