import math
from folk2d import *
from folk2d.timeline import Timeline

T = Timeline()
GY = 1560

SHOT_DEFS = [
    ("hook", "Why did an angry sage curse"),
    ("arrest", "Royal guards arrest innocent sage Mandavya"),
    ("orders", "The wicked king quickly orders soldiers"),
    ("stake", "Mandavya hangs alive upon"),
    ("birds", "Other forest sages take bird forms"),
    ("karma", "They softly ask whose bad"),
    ("reply", "Mandavya calmly replies that he"),
    ("summon", "He uses his great mystic powers"),
    ("confess", "The god admits"),
    ("fury", "Mandavya is furious that"),
    ("curse", "He bitterly curses the judge"),
    ("portion", "A portion of"),
    ("birth", "The divine ruler is finally born"),
    ("subscribe", "Subscribe for a new story every day."),
]

_starts = [0] + [T.start(s) for _, s in SHOT_DEFS[1:]]
SHOTS = [(n, _starts[i], _starts[i + 1] if i + 1 < len(_starts) else T.total) for i, (n, _) in enumerate(SHOT_DEFS)]
FLASH_SHOTS = {"arrest", "stake", "summon", "curse", "birth"}

def shot_at(f):
    for n, a, b in SHOTS:
        if a <= f < b: return n, a, b
    return SHOTS[-1]

def cam(c, lf, n, z=(1.0, 1.0), x=(W / 2, W / 2), y=(1130, 1130), roll=0.0, kicks=()):
    p = smooth(lf / max(1, n))
    kx = ky = 0.0
    for f0, amp in kicks:
        d = lf - f0
        if 0 <= d < 9: kx += amp * math.sin(d * 2.4) * (1 - d / 9); ky += amp * 0.6 * math.cos(d * 3.1) * (1 - d / 9)
    c.set_cam(lerp(x[0], x[1], p) + kx, lerp(y[0], y[1], p) + ky, lerp(z[0], z[1], p), roll)

def pop(f, f0, dur=9): return back(prog(f, f0, f0 + dur))
def title(c, s, f, f0, y=700, size=118, col=GOLD, hold=None):
    if f < f0: return
    a = 1.0 if hold is None else clamp(1 - (f - f0 - hold) / 12)
    if a > 0: c.text(s, W / 2, y, size, col, INK, 9, scale=max(0.01, pop(f, f0)), alpha=a)

def sub(c, f):
    s, t = T.sub(f)
    if s: c.subtitle(s, t)

def s_hook(c, f, lf, n):
    t_no = T.word("the god of justice?", 3)
    cam(c, lf, n, (1.6, 1.6), y=(1100, 1100), kicks=[(0, 8), (t_no, 10)])
    sky(c, "fire"); hills(c, 1440, 120, (120, 50, 50), 4, 0.5); ground(c, GY, (90, 50, 50))
    draw_char(c, W / 2, GY, 1.7, "sage", act(f, "raise" if f < t_no else "shout", 1, hold="staff", expr="stern" if f < t_no else "shock"))
    if f >= t_no: sparks(c, W / 2, 1100, f, t_no, 16, 3, (255, 220, 120), 220)

def s_arrest(c, f, lf, n):
    cam(c, lf, n, (1.2, 1.2)); sky(c, "dawn"); hills(c, 1440, 100, (140, 90, 60), 5, 0.5); ground(c, GY, (120, 80, 50))
    draw_char(c, 360, GY, 1.4, "soldier", act(f, "hold", 1, hold="sword", expr="stern"))
    draw_char(c, 720, GY, 1.4, "sage", act(f, "stand", 2, expr="sad"), flip=True)

def s_orders(c, f, lf, n):
    cam(c, lf, n, (1.3, 1.3)); sky(c, "day"); palace(c, 540, 1340, 0.8, 0.5); ground(c, GY, (130, 90, 60))
    draw_char(c, 300, GY, 1.3, "tyrant", act(f, "point", 1, expr="stern"))
    draw_char(c, 780, GY, 1.3, "soldier", act(f, "strike", 2, hold="spear", expr="stern"), flip=True)

def s_stake(c, f, lf, n):
    cam(c, lf, n, (1.4, 1.4), y=(1050, 1050)); sky(c, "dusk"); ground(c, GY, (90, 60, 40))
    pillar(c, W / 2, GY, 700, 1.2, 1.0)
    draw_char(c, W / 2, GY - 180, 1.4, "sage", act(f, "meditate", 1, expr="closed"))
    sparks(c, W / 2, 1200, f, 0, 12, 4, (255, 180, 100), 160)

def s_birds(c, f, lf, n):
    cam(c, lf, n, (1.3, 1.3)); sky(c, "day"); tree(c, 540, GY, 1.2, 1.0); ground(c, GY, (100, 70, 50))
    draw_char(c, 540, GY, 1.4, "sage", act(f, "meditate", 1, expr="sad"))
    for i, x in enumerate((300, 420, 680, 800)): draw_animal(c, "bird", x, GY - 400 - i * 40, 0.6, f + i * 10)

def s_karma(c, f, lf, n):
    cam(c, lf, n, (1.3, 1.3)); sky(c, "day"); tree(c, 540, GY, 1.2, 1.0); ground(c, GY, (100, 70, 50))
    draw_char(c, 540, GY, 1.4, "sage", act(f, "meditate", 1, expr="sad"))
    draw_animal(c, "bird", 400, GY - 500, 0.7, f); draw_animal(c, "bird", 680, GY - 460, 0.7, f + 5, flip=True)

def s_reply(c, f, lf, n):
    cam(c, lf, n, (1.4, 1.4), y=(1050, 1050)); sky(c, "dawn"); ground(c, GY, (90, 60, 40))
    pillar(c, W / 2, GY, 700, 1.2, 1.0)
    draw_char(c, W / 2, GY - 180, 1.4, "sage", act(f, "meditate", 1, expr="neutral"))

def s_summon(c, f, lf, n):
    t_sum = T.word("to summon Lord Dharma forward.", 3)
    cam(c, lf, n, (1.2, 1.2)); sky(c, "heaven"); ground(c, GY, (80, 60, 90))
    draw_char(c, 330, GY, 1.4, "sage", act(f, "raise", 1, expr="stern"))
    if f >= t_sum:
        k = pop(f, t_sum, 12)
        draw_char(c, 780, GY, 1.4 * k, "yama", act(f, "stand", 2, expr="neutral"), flip=True)
        sparks(c, 780, 1100, f, t_sum, 20, 5, (255, 230, 150), 220)

def s_confess(c, f, lf, n):
    cam(c, lf, n, (1.2, 1.2)); sky(c, "heaven"); ground(c, GY, (80, 60, 90))
    draw_char(c, 330, GY, 1.4, "sage", act(f, "stand", 1, expr="stern"))
    draw_char(c, 780, GY, 1.4, "yama", act(f, "plead", 2, expr="sad"), flip=True)

def s_fury(c, f, lf, n):
    cam(c, lf, n, (1.3, 1.3), kicks=[(0, 10)]); sky(c, "storm"); ground(c, GY, (60, 40, 50))
    draw_char(c, 540, GY, 1.6, "sage", act(f, "shout", 1, hold="staff", expr="stern"))
    ring_wave(c, 540, 1150, f, 0, 500, (255, 120, 100))

def s_curse(c, f, lf, n):
    t_c = T.word("of justice to take earthly birth.", 1)
    cam(c, lf, n, (1.3, 1.3)); sky(c, "storm"); ground(c, GY, (60, 40, 50))
    draw_char(c, 360, GY, 1.5, "sage", act(f, "raise", 1, hold="staff", expr="stern"))
    draw_char(c, 720, GY, 1.3, "yama", act(f, "kneel", 2, expr="shock"), flip=True)
    sparks(c, 540, 1100, f, t_c, 24, 7, (255, 200, 120), 300)

def s_portion(c, f, lf, n):
    cam(c, lf, n, (1.3, 1.3)); sky(c, "dusk"); ground(c, GY, (100, 70, 60))
    draw_char(c, W / 2, GY, 1.5, "yama", act(f, "meditate", 1, expr="closed"))
    rays_burst(c, W / 2, 1150, f, 80, None, 16, (255, 240, 180, 50), 0.9, 0.5)

def s_birth(c, f, lf, n):
    cam(c, lf, n, (1.2, 1.2)); sky(c, "dawn"); ground(c, GY, (130, 100, 70)); palace(c, 540, 1340, 0.6, 0.5)
    draw_char(c, W / 2, GY, 1.5, "sage", act(f, "bless", 1, expr="smile"))
    title(c, "VIDURA", f, _starts[12], 560, 140, GOLD, hold=60)

def s_subscribe(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.0)); sky(c, "day"); ground(c, GY, (130, 100, 70))
    draw_char(c, W / 2, GY, 1.6, "sage", act(f, "bless", 1, expr="smile"))
    c.text("SAGE MANDAVYA", W / 2, 480, 120, GOLD, INK, 8, scale=pop(f, _starts[13], 12))
    follow_button(c, W / 2, 1750, prog(f, _starts[13] + 20, T.total - 10))

FN = dict(hook=s_hook, arrest=s_arrest, orders=s_orders, stake=s_stake, birds=s_birds, karma=s_karma, reply=s_reply, summon=s_summon, confess=s_confess, fury=s_fury, curse=s_curse, portion=s_portion, birth=s_birth, subscribe=s_subscribe)

def render_frame(f):
    c = Canvas(); name, a, b = shot_at(f); lf = f - a; n = b - a
    FN[name](c, f, lf, n)
    c.vignette(0.38)
    if name in FLASH_SHOTS: c.flash(0.85 * max(0.0, 1 - lf / 6.0))
    sub(c, f)
    return c.finish()

def _cues():
    C = [(0, "swell", 0.8), (T.start("Why did an angry sage curse"), "chime", 0.8),
         (T.start("Royal guards arrest innocent sage Mandavya"), "thunk", 0.8),
         (T.start("The wicked king quickly orders soldiers"), "whoosh", 0.7),
         (T.start("Mandavya hangs alive upon"), "rumble", 0.8),
         (T.start("Other forest sages take bird forms"), "sparkle", 0.8),
         (T.start("They softly ask whose bad"), "chime", 0.7),
         (T.start("Mandavya calmly replies that he"), "bell", 0.8),
         (T.start("He uses his great mystic powers"), "riser", 0.8),
         (T.start("The god admits"), "thunk", 0.9),
         (T.start("Mandavya is furious that"), "rumble", 0.9),
         (T.start("He bitterly curses the judge"), "dhol", 1.0),
         (T.start("A portion of"), "chime", 0.8),
         (T.start("The divine ruler is finally born"), "sparkle", 0.9),
         (T.start("Subscribe for a new story every day."), "bell", 1.0)]
    return sorted(C)
CUES = _cues()
MUSIC = dict(style="bells", sa=146.83)
