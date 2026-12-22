"""story.py - "Why Sage Bhrigu Kicked Lord Vishnu" in folk2d."""
import math
from folk2d import *
from folk2d.timeline import Timeline

T = Timeline()
GY = 1560

SHOT_DEFS = [
    ("hook", "A sage walked straight up"),
    ("kick", "of the universe and kicked him in the chest."),
    ("trinity", "Three great gods sit"),
    ("rule", "to rule the cosmic worlds."),
    ("debate", "A council of sages"),
    ("bhrigu_mission", "Sage Bhrigu takes"),
    ("brahma", "He visits Brahma first"),
    ("shiva", "Next, Bhrigu finds Shiva"),
    ("vaikuntha", "Finally, the angry sage"),
    ("strike", "Bhrigu raises his foot"),
    ("wake", "Vishnu wakes up immediately"),
    ("grace", "Instead of burning the sage"),
    ("massage", "Vishnu massages the sage's foot"),
    ("mark", "That is why the mark"),
    ("subscribe", "Subscribe for a new story"),
]

_starts = [0] + [T.start(s) for _, s in SHOT_DEFS[1:]]
SHOTS = [(n, _starts[i], _starts[i + 1] if i + 1 < len(_starts) else T.total) for i, (n, _) in enumerate(SHOT_DEFS)]
FLASH_SHOTS = {"hook", "kick", "strike", "grace", "subscribe"}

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

# --- Shots ---
def s_hook(c, f, lf, n):
    cam(c, lf, n, (1.6, 1.7), x=(W/2, W/2), y=(1100, 1100))
    sky(c, "heaven"); sun(c, W/2, 500, 120, f, True, 0.3); ground(c, GY, (140, 90, 60))
    draw_char(c, W/2, GY, 1.6, "sage", act(f, "walk", 1, hold="staff", expr="stern"))

def s_kick(c, f, lf, n):
    t_strike = T.word("and kicked him in the chest.", 5)
    cam(c, lf, n, (1.5, 1.6), kicks=[(t_strike, 15)])
    sky(c, "heaven"); ground(c, GY, (140, 90, 60))
    draw_char(c, 360, GY, 1.5, "vishnu", act(f, "sit", 1, hold="chakra", expr="shock" if f >= t_strike else "smile"))
    draw_char(c, 720, GY, 1.5, "sage", act(f, "strike" if f >= t_strike else "raise", 2, hold="staff", expr="stern"), flip=True)
    if f >= t_strike: sparks(c, 520, 1100, f, t_strike, 16, 3, (255, 220, 120), 200); ring_wave(c, 520, 1100, f, t_strike, 400)

def s_trinity(c, f, lf, n):
    cam(c, lf, n, (1.1, 1.15)); sky(c, "heaven"); sun(c, W/2, 400, 140, f, True, 0.2)
    hills(c, 1440, 120, (110, 70, 120), 3, 0.4); ground(c, GY, (150, 100, 70))
    draw_char(c, 540, GY, 1.4, "vishnu", act(f, "sit", 1, hold="conch", expr="smile"))

def s_rule(c, f, lf, n):
    t_rule = T.word("to rule the cosmic worlds.", 2)
    cam(c, lf, n, (1.2, 1.3)); sky(c, "heaven"); ground(c, GY, (150, 100, 70))
    draw_char(c, 240, GY, 1.2, "brahma", act(f, "sit" if f < t_rule else "bless", 1, hold="book", expr="neutral"))
    draw_char(c, 540, GY, 1.2, "vishnu", act(f, "sit" if f < t_rule else "bless", 2, hold="conch", expr="smile"))
    draw_char(c, 840, GY, 1.2, "shiva", act(f, "sit" if f < t_rule else "bless", 3, hold="trident", expr="smile"))
    if f >= t_rule: sparks(c, 540, 1100, f, t_rule, 14, 5, (255, 230, 150), 180)
    title(c, "THE TRINITY", f, _starts[2], 520, 110)

def s_debate(c, f, lf, n):
    t_pure = T.word("the purest quality of goodness", 4)
    cam(c, lf, n, (1.2, 1.3)); sky(c, "day"); ground(c, GY, (160, 120, 80))
    draw_char(c, 300, GY, 1.3, "sage", act(f, "shout", 1, hold="scroll", expr="stern"))
    draw_char(c, 780, GY, 1.3, "brahmin", act(f, "think", 2, expr="neutral"), flip=True)
    if f >= t_pure: sparks(c, 540, 1100, f, t_pure, 12, 4, (255, 230, 150), 180)

def s_bhrigu_mission(c, f, lf, n):
    cam(c, lf, n, (1.3, 1.4), x=(400, 680)); sky(c, "dawn"); ground(c, GY, (170, 110, 80))
    draw_char(c, W/2, GY, 1.6, "sage", act(f, "walk", 1, hold="staff", expr="stern"))
    title(c, "THE TEST", f, _starts[4], 520, 120)

def s_brahma(c, f, lf, n):
    t_ign = T.word("but the creator ignores", 4)
    cam(c, lf, n, (1.2, 1.3)); sky(c, "heaven"); palace(c, 540, 1300, 0.7, 0.5); ground(c, GY, (140, 100, 70))
    draw_char(c, 300, GY, 1.3, "sage", act(f, "namaste", 1, hold="staff", expr="stern"))
    draw_char(c, 760, GY, 1.3, "brahma", act(f, "meditate" if f >= t_ign else "sit", 2, hold="book", expr="closed"), flip=True)
    if f >= t_ign: sparks(c, 760, 1050, f, t_ign, 10, 2, (255, 200, 100), 150)

def s_shiva(c, f, lf, n):
    t_laugh = T.word("who laughs off the sage's", 2)
    cam(c, lf, n, (1.2, 1.3)); sky(c, "dusk"); hills(c, 1420, 110, (80, 50, 90), 5, 0.5); ground(c, GY, (110, 70, 70))
    draw_char(c, 300, GY, 1.3, "sage", act(f, "point", 1, hold="staff", expr="stern"))
    draw_char(c, 760, GY, 1.3, "shiva", act(f, "shout" if f >= t_laugh else "sit", 2, hold="trident", expr="smile"), flip=True)
    if f >= t_laugh: ring_wave(c, 760, 1100, f, t_laugh, 300, (255, 220, 150))

def s_vaikuntha(c, f, lf, n):
    cam(c, lf, n, (1.2, 1.3)); sky(c, "heaven"); sun(c, 200, 400, 100, f, True, 0.2); ground(c, GY, (150, 110, 80))
    draw_char(c, 300, GY, 1.3, "sage", act(f, "walk", 1, hold="staff", expr="stern"))
    draw_char(c, 780, GY, 1.3, "vishnu", act(f, "sit", 2, hold="chakra", expr="closed"), flip=True)

def s_strike(c, f, lf, n):
    t_strike = T.word("and strikes the divine chest", 2)
    cam(c, lf, n, (1.4, 1.6), kicks=[(t_strike, 18)]); sky(c, "heaven"); ground(c, GY, (150, 110, 80))
    draw_char(c, 360, GY, 1.5, "sage", act(f, "strike" if f >= t_strike else "raise", 1, hold="staff", expr="stern"))
    draw_char(c, 760, GY, 1.5, "vishnu", act(f, "sit", 2, hold="chakra", expr="shock"), flip=True)
    if f >= t_strike: sparks(c, 700, 1100, f, t_strike, 22, 5, (255, 220, 120), 280); ring_wave(c, 700, 1100, f, t_strike, 500)

def s_wake(c, f, lf, n):
    t_wake = T.word("Vishnu wakes up immediately", 1)
    cam(c, lf, n, (1.2, 1.3)); sky(c, "heaven"); ground(c, GY, (150, 110, 80))
    draw_char(c, 360, GY, 1.4, "sage", act(f, "stand", 1, hold="staff", expr="shock"))
    draw_char(c, 760, GY, 1.4, "vishnu", act(f, "shout" if f >= t_wake else "sit", 2, hold="conch", expr="shock"), flip=True)
    if f >= t_wake: rays_burst(c, 760, 1100, f, 60, None, 14, (255, 240, 180, 50), 0.9, 0.5)

def s_grace(c, f, lf, n):
    t_kneel = T.word("the god kneels down softly", 4)
    cam(c, lf, n, (1.2, 1.3)); sky(c, "heaven"); ground(c, GY, (150, 110, 80))
    draw_char(c, 360, GY, 1.4, "sage", act(f, "stand", 1, hold="staff", expr="sad"))
    draw_char(c, 740, GY, 1.4, "vishnu", act(f, "kneel" if f >= t_kneel else "sit", 2, hold="chakra", expr="smile"), flip=True)
    if f >= t_kneel: sparks(c, 740, 1200, f, t_kneel, 16, 3, (255, 230, 150), 200)

def s_massage(c, f, lf, n):
    t_ask = T.word("and asks if his hard chest hurt him", 2)
    cam(c, lf, n, (1.3, 1.4)); sky(c, "heaven"); ground(c, GY, (150, 110, 80))
    draw_char(c, 400, GY, 1.4, "sage", act(f, "plead", 1, hold="staff", expr="sad"))
    draw_char(c, 680, GY, 1.4, "vishnu", act(f, "kneel", 2, expr="smile"), flip=True)
    if f >= t_ask: sparks(c, 540, 1250, f, t_ask, 14, 6, (255, 230, 150), 180)

def s_mark(c, f, lf, n):
    t_mark = T.word("of Bhrigu's foot stays on Vishnu's", 2)
    cam(c, lf, n, (1.2, 1.4)); sky(c, "heaven"); ground(c, GY, (150, 110, 80))
    draw_char(c, 540, GY, 1.5, "vishnu", act(f, "bless", 1, hold="chakra", expr="smile"))
    if f >= t_mark:
        c.glow(540, 1100, 120, (255, 220, 120), 0.7, 1.0)
        sparks(c, 540, 1100, f, t_mark, 20, 8, (255, 220, 120), 220)
    title(c, "SRIVATSA", f, _starts[12] + 10, 520, 110)

def s_subscribe(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.08)); sky(c, "dawn"); sun(c, W/2, 600, 180, f, True, 0.2)
    hills(c, 1440, 120, (110, 70, 120), 3, 0.4); ground(c, GY, (150, 100, 70))
    draw_char(c, W/2, GY, 1.6, "vishnu", act(f, "bless", 1, hold="chakra", expr="smile"))
    c.text("BHRIGU & VISHNU", W/2, 480, 110, GOLD, INK, 8, scale=pop(f, _starts[13], 12))
    if f >= T.start("Subscribe for a new story every day.") + 20:
        follow_button(c, W / 2, 1750, prog(f, T.start("Subscribe for a new story every day.") + 20, T.total - 10))

FN = dict(
    hook=s_hook, kick=s_kick, trinity=s_trinity, rule=s_rule, debate=s_debate, bhrigu_mission=s_bhrigu_mission,
    brahma=s_brahma, shiva=s_shiva, vaikuntha=s_vaikuntha, strike=s_strike,
    wake=s_wake, grace=s_grace, massage=s_massage, mark=s_mark, subscribe=s_subscribe
)

def render_frame(f):
    c = Canvas(); name, a, b = shot_at(f); lf = f - a; n = b - a
    FN[name](c, f, lf, n)
    c.vignette(0.38)
    if name in FLASH_SHOTS: c.flash(0.85 * max(0.0, 1 - lf / 6.0))
    sub(c, f)
    return c.finish()

def _cues():
    C = [
        (0, "swell", 0.8), (T.start("A sage walked straight up"), "whoosh", 0.7),
        (T.start("of the universe and kicked him in the chest."), "thunk", 1.0), (T.start("Three great gods sit"), "chime", 0.8),
        (T.start("to rule the cosmic worlds."), "bell", 0.8),
        (T.start("A council of sages"), "bell", 0.7), (T.start("Sage Bhrigu takes"), "pop", 0.7),
        (T.start("He visits Brahma first"), "whoosh", 0.7), (T.start("Next, Bhrigu finds Shiva"), "whoosh", 0.7),
        (T.start("Finally, the angry sage"), "riser", 0.8), (T.start("Bhrigu raises his foot"), "thunk", 0.9),
        (T.start("Vishnu wakes up immediately"), "chime", 0.9), (T.start("Instead of burning the sage"), "swell", 0.8),
        (T.start("Vishnu massages the sage's foot"), "sparkle", 0.8), (T.start("That is why the mark"), "bell", 0.9),
        (T.start("Subscribe for a new story"), "pop", 0.8)
    ]
    return sorted(C)

CUES = _cues()
MUSIC = dict(style="bells", sa=146.83)
