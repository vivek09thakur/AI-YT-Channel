"""story.py - Why Draupadi Laughed When Duryodhana Fell.
Folk-art animation of the Maya Sabha illusion and the fateful spark of Kurukshetra."""
import math
from folk2d import *
from folk2d.timeline import Timeline

T = Timeline()
GY = 1560

SHOT_DEFS = [
    ("hook", "Duryodhana drowns on dry marble floors."),
    ("illusion1", "He hikes his royal robes,"),
    ("fall", "Then he walks boldly forward"),
    ("pool", "a real pool disguised as a pristine floor."),
    ("terrace", "From the high terrace above,"),
    ("echo", "Her cruel words echo through the hall:"),
    ("humiliation", "Duryodhana climbs out drenched in cold water,"),
    ("spark", "That single laugh lit"),
    ("subscribe", "Subscribe for a new story every day."),
]

_starts = [0] + [T.start(s) for _, s in SHOT_DEFS[1:]]
SHOTS = [(n, _starts[i], _starts[i + 1] if i + 1 < len(_starts) else T.total) for i, (n, _) in enumerate(SHOT_DEFS)]
FLASH_SHOTS = {"hook", "fall", "terrace", "humiliation", "spark"}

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

def title(c, s, f, f0, y=660, size=110, col=GOLD, hold=None):
    if f < f0: return
    a = 1.0 if hold is None else clamp(1 - (f - f0 - hold) / 12)
    if a > 0:
        c.text(s, W / 2, y, size, col, INK, 8, scale=max(0.01, pop(f, f0)), alpha=a)

def talk(f, a, b):
    return 0.5 * abs(math.sin(f * 0.6)) if a <= f < b else 0.0

def sub(c, f):
    s, t = T.sub(f)
    if s: c.subtitle(s, t)

def maya_palace(c, f):
    """Ornate Maya Sabha palace backdrop with shimmering columns and archways."""
    palace(c, 540, 1360, 0.95, 0.6, (140, 100, 170), (230, 190, 80))
    pillar(c, 160, GY, 900, 1.0, 0.8)
    pillar(c, 920, GY, 900, 1.0, 0.8)
    # crystal floor illusion shimmer
    for i in range(5):
        px = 220 + i * 160
        py = 1460 + (i % 2) * 20
        c.glow(px, py, 60, (180, 230, 255), 0.35 + 0.15 * math.sin(f * 0.1 + i), 1.0)

# ---------------- SHOT FUNCTIONS ----------------

def s_hook(c, f, lf, n):
    # Hook: Duryodhana big in ornate armor, bewildered on gleaming dry floor
    cam(c, lf, n, (1.25, 1.35), y=(1100, 1080), kicks=[(0, 14)])
    sky(c, "dream")
    palace(c, 540, 1380, 1.0, 0.6, (120, 90, 160), GOLD)
    ground(c, GY, (210, 220, 240))
    # Ripples and crystal sparks on dry floor
    ring_wave(c, 540, GY - 30, f, 0, 480, (140, 220, 255), 1.0, 30)
    sparks(c, 540, GY - 80, f, 2, 20, 1, (200, 240, 255), 260)
    draw_char(c, 540, GY, 1.65, "duryodhana", act(f, "raise", 1, hold="mace", expr="shock"))
    title(c, "DRY MARBLE", f, 4, 620, 115, GOLD, hold=45)

def s_illusion1(c, f, lf, n):
    # Duryodhana lifts robes mistaking stone for water, then taps solid stone
    t_mistake = T.start("mistaking polished crystal")
    t_solid = T.start("but finds only solid stone.")
    cam(c, lf, n, (1.1, 1.2), x=(500, 560), y=(1130, 1100))
    sky(c, "dream")
    maya_palace(c, f)
    ground(c, GY, (180, 210, 235))
    for i in range(4):
        swirl(c, 300 + i * 180, GY - 20, f, 0.6, 1.0, (160, 230, 255))
    if f < t_solid:
        draw_char(c, 520, GY, 1.5, "duryodhana", act(f, "walk", 2, hold="mace", expr="shock"))
        if f >= t_mistake:
            title(c, "CRYSTAL FLOOR", f, t_mistake + 4, 620, 95, (200, 240, 255), hold=50)
            c.glow(520, GY - 100, 180, (160, 230, 255), 0.5, 1.0)
    else:
        # taps solid stone with mace, sparks burst
        draw_char(c, 520, GY, 1.55, "duryodhana", act(f, "strike", 3, hold="mace", expr="stern"))
        sparks(c, 590, GY - 20, f, t_solid, 22, 4, GOLD, 220)
        ring_wave(c, 590, GY - 20, f, t_solid, 340, GOLD, 1.0, 24)
        title(c, "SOLID STONE", f, t_solid + 4, 620, 105, GOLD, hold=35)

def s_fall(c, f, lf, n):
    # Walks boldly forward and plunges into pool
    t_bold = T.start("Then he walks boldly forward")
    cam(c, lf, n, (1.15, 1.35), x=(500, 580), y=(1140, 1100))
    sky(c, "dusk")
    maya_palace(c, f)
    # disguised pool starts at x=580
    c.rrect(560, GY - 10, 1040, GY + 180, 24, (40, 110, 160), INK, 5)
    c.line([(560, GY - 10), (1040, GY - 10)], (160, 240, 255), 6)
    ground(c, GY, (190, 170, 150))
    p_step = prog(f, t_bold, T.end("Then he walks boldly forward"))
    cx = lerp(360, 680, p_step)
    draw_char(c, cx, GY, 1.5, "duryodhana", act(f, "walk", 4, hold="mace", expr="neutral"))
    title(c, "WALKS BOLDLY", f, t_bold + 4, 620, 100, GOLD, hold=40)

def s_pool(c, f, lf, n):
    # Plunges straight into real pool, huge water splash
    t_pool = T.start("a real pool disguised as a pristine floor.")
    cam(c, lf, n, (1.2, 1.3), y=(1150, 1110), kicks=[(0, 16)])
    sky(c, "night")
    maya_palace(c, f)
    ocean(c, GY - 20, f)
    ground(c, GY + 40, (30, 80, 120))
    # Duryodhana falling / submerged to chest
    submerge_y = GY + 140
    c.glow(540, GY, 240, (120, 200, 255), 0.7, 1.0)
    draw_char(c, 540, submerge_y, 1.55, "duryodhana", act(f, "cry", 5, hold="mace", expr="shock"))
    ring_wave(c, 540, GY - 10, f, t_pool, 550, (180, 240, 255), 1.0, 36)
    ring_wave(c, 540, GY - 10, f, t_pool + 8, 400, (220, 255, 255), 1.0, 28)
    sparks(c, 540, GY - 40, f, t_pool, 30, 8, (180, 240, 255), 320)
    sparks(c, 540, GY - 70, f, t_pool + 6, 20, 12, (255, 255, 255), 260)
    title(c, "SPLASH!", f, t_pool + 4, 620, 135, (160, 230, 255), hold=45)

def s_terrace(c, f, lf, n):
    # Draupadi high above on terrace laughing
    t_burst = T.start("Draupadi bursts into mocking laughter.")
    cam(c, lf, n, (1.1, 1.25), y=(1050, 1020))
    sky(c, "dawn")
    sun(c, 880, 480, 120, f, True, 0.25)
    # High palace terrace balcony
    palace(c, 540, 1420, 1.1, 0.7, (150, 70, 90), GOLD)
    c.rrect(200, 1180, 880, 1360, 16, (120, 40, 60), INK, 6)
    for q in range(230, 860, 50):
        c.line([(q, 1180), (q, 1360)], GOLD, 5)
    ground(c, GY, (140, 90, 80))
    # Draupadi on terrace
    is_laugh = f >= t_burst
    pose_d = "cheer" if is_laugh else "stand"
    draw_char(c, 540, 1200, 1.45, "draupadi", act(f, pose_d, 6, expr="smile", mouth=talk(f, t_burst, T.end("Draupadi bursts into mocking laughter."))))
    # Maid / sister behind her
    draw_char(c, 730, 1200, 1.1, "woman", act(f, "namaste", 7, expr="smile"), flip=True)
    if is_laugh:
        rays_burst(c, 540, 880, f, 60, None, 14, (255, 220, 130, 50), 0.9, 0.5)
        title(c, "DRAUPADI LAUGHS", f, t_burst + 4, 600, 90, (255, 210, 170), hold=45)

def s_echo(c, f, lf, n):
    # Words echo: "a blind man's son is also blind"
    t_words = T.start("a blind man's son is also blind.")
    cam(c, lf, n, (1.05, 1.18), y=(1080, 1060), roll=0.8 * math.sin(lf * 0.08))
    sky(c, "storm")
    hills(c, 1400, 110, (70, 40, 60), 3, 0.4)
    palace(c, 540, 1380, 0.9, 0.6, (90, 40, 60), (180, 90, 60))
    ground(c, GY, (80, 45, 55))
    # Terrace balcony split: Draupadi above left, Duryodhana looking up right
    c.rrect(120, 1050, 480, 1200, 12, (100, 30, 50), INK, 5)
    draw_char(c, 300, 1060, 1.25, "draupadi", act(f, "point", 8, expr="smile", mouth=talk(f, _starts[5], T.end("a blind man's son is also blind."))))
    draw_char(c, 780, GY, 1.4, "duryodhana", act(f, "shout", 9, hold="mace", expr="shock"), flip=True)
    title(c, "MOCKING WORDS", f, _starts[5] + 4, 580, 92, (255, 160, 160), hold=40)
    if f >= t_words:
        ring_wave(c, 300, 800, f, t_words, 600, (255, 120, 120), 1.0, 35)
        c.text("BLIND SON", W / 2, 690, 95, CRIMSON, INK, 8, scale=pop(f, t_words, 10))

def s_humiliation(c, f, lf, n):
    # Duryodhana climbs out drenched, shivering, seething with humiliation
    t_shiver = T.start("shivering with humiliation.")
    cam(c, lf, n, (1.2, 1.35), y=(1120, 1090), kicks=[(0, 10)])
    sky(c, "fire" if f >= t_shiver else "storm")
    hills(c, 1420, 120, (60, 30, 45), 5, 0.45)
    ground(c, GY, (70, 35, 45))
    # Water puddles dripping around him
    c.ell(540, GY - 10, 260, 35, (50, 120, 170), INK, 4)
    for sx in (420, 540, 660):
        c.dots([(sx, GY - 15)], 8, (160, 220, 255))
    shake_x = 3.0 * math.sin(f * 1.8) if f >= t_shiver else 0.0
    draw_char(c, 540 + shake_x, GY, 1.6, "duryodhana", act(f, "angry", 10, hold="mace", expr="stern"))
    title(c, "HUMILIATION", f, _starts[6] + 4, 620, 110, (255, 140, 110), hold=40)
    if f >= t_shiver:
        fire(c, 240, GY, 0.7, f)
        fire(c, 840, GY, 0.7, f)
        sparks(c, 540, 1200, f, t_shiver, 24, 7, (255, 160, 80), 280)
        title(c, "VOW OF REVENGE", f, t_shiver + 4, 620, 95, CRIMSON, hold=45)

def s_spark(c, f, lf, n):
    # Kurukshetra war spark: fire, warriors, armies
    t_war = T.start("the spark for the Kurukshetra war.")
    cam(c, lf, n, (1.1, 1.25), y=(1100, 1080), kicks=[(t_war - _starts[7], 15)])
    sky(c, "fire")
    stars(c, f, 30, ymax=450)
    hills(c, 1440, 130, (80, 30, 30), 8, 0.45)
    ground(c, GY, (90, 35, 35))
    for fx in (140, 540, 940):
        fire(c, fx, GY, 0.9, f)
    crowd(c, GY - 10, f, 12, -200, W + 200, 0.8, 5, ((180, 40, 40), (70, 70, 130), (190, 120, 40)))
    # Faceoff: Duryodhana vs Pandava warrior
    draw_char(c, 340, GY, 1.45, "duryodhana", act(f, "strike", 11, hold="mace", expr="stern"))
    draw_char(c, 740, GY, 1.45, "arjuna", act(f, "aim", 12, holdL="bow", expr="stern"), flip=True)
    title(c, "THE SPARK", f, _starts[7] + 4, 600, 120, GOLD, hold=35)
    if f >= t_war:
        lightning(c, 540, 60, 1100, f, t_war, 5)
        ring_wave(c, 540, 1180, f, t_war, 600, (255, 180, 100))
        sparks(c, 540, 1180, f, t_war + 4, 30, 10, (255, 220, 110), 320)
        title(c, "KURUKSHETRA", f, t_war + 4, 600, 115, CRIMSON, hold=None)

def s_subscribe(c, f, lf, n):
    # Final outro card with Duryodhana & Draupadi framing message
    cam(c, lf, n, (1.0, 1.08), y=(1120, 1120))
    sky(c, "dusk")
    mandala(c, W / 2, 1150, 450, f, GOLD, 16, 0.9, 0.25)
    mandala(c, W / 2, 1150, 600, -f, (200, 90, 70), 20, 0.9, 0.2)
    ground(c, GY, (100, 55, 65))
    draw_char(c, 260, GY, 1.35, "draupadi", act(f, "namaste", 13, expr="smile"))
    draw_char(c, 820, GY, 1.35, "duryodhana", act(f, "stand", 14, hold="mace", expr="neutral"), flip=True)
    title(c, "MAHABHARATA", f, _starts[8] + 4, 600, 105, GOLD, hold=None)
    follow_button(c, W / 2, 1720, prog(f, _starts[8] + 15, T.total - 10))

FN = dict(
    hook=s_hook,
    illusion1=s_illusion1,
    fall=s_fall,
    pool=s_pool,
    terrace=s_terrace,
    echo=s_echo,
    humiliation=s_humiliation,
    spark=s_spark,
    subscribe=s_subscribe,
)

def render_frame(f):
    c = Canvas()
    name, a, b = shot_at(f)
    lf = f - a
    n = b - a
    FN[name](c, f, lf, n)
    c.vignette(0.36)
    if name in FLASH_SHOTS:
        c.flash(0.85 * max(0.0, 1 - lf / 6.0))
    sub(c, f)
    return c.finish()

# ---------------- SOUND CUES ----------------
def _cues():
    C = [
        (0, "whoosh", 0.8),
        (4, "thunk", 0.9),
        (T.start("He hikes his royal robes,"), "chime", 0.7),
        (T.start("mistaking polished crystal for shimmering water,"), "sparkle", 0.8),
        (T.start("but finds only solid stone."), "thunk", 0.9),
        (T.start("Then he walks boldly forward and plunges straight into"), "riser", 0.8),
        (T.start("a real pool disguised as a pristine floor."), "thunk", 1.0),
        (T.start("a real pool disguised as a pristine floor.") + 4, "dhol", 0.9),
        (T.start("From the high terrace above,"), "whoosh", 0.7),
        (T.start("Draupadi bursts into mocking laughter."), "sparkle", 0.9),
        (T.start("Draupadi bursts into mocking laughter.") + 10, "bell", 0.8),
        (T.start("Her cruel words echo through the hall:"), "heart", 0.8),
        (T.start("a blind man's son is also blind."), "rumble", 0.9),
        (T.start("Duryodhana climbs out drenched in cold water,"), "dhol", 0.9),
        (T.start("shivering with humiliation."), "swell", 0.8),
        (T.start("That single laugh lit"), "riser", 0.9),
        (T.start("the spark for the Kurukshetra war."), "thunk", 1.0),
        (T.start("the spark for the Kurukshetra war.") + 10, "slice", 0.9),
        (T.start("Subscribe for a new story every day."), "chime", 0.8),
    ]
    return sorted(C)

CUES = _cues()
MUSIC = dict(style="bells", sa=146.83)
