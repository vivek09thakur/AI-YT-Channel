"""story.py - "The Deadly Prank Played by Krishna's Son" in folk2d."""
import math
from folk2d import *
from folk2d.timeline import Timeline

T = Timeline()
GY = 1560

SHOT_DEFS = [
    ("hook", "How did a foolish royal prank"),
    ("samba", "Prince Samba wears women's silk robes"),
    ("pestle", "a heavy iron pestle beneath his garments"),
    ("sages", "The holy sages"),
    ("curse", "They curse the royal youths"),
    ("pestle_drop", "Fear strikes the boys"),
    ("grind", "King Ugrasena orders"),
    ("ocean", "Servants throw the gray powder"),
    ("fragment", "Only one sharp iron fragment"),
    ("war", "Dwarka burns as iron arrows"),
    ("dynasty", "That tiny metal piece ends"),
    ("title", "Subscribe for a new story every day."),
]

_starts = [0] + [T.start(s) for _, s in SHOT_DEFS[1:]]
SHOTS = [(n, _starts[i], _starts[i + 1] if i + 1 < len(_starts) else T.total) for i, (n, _) in enumerate(SHOT_DEFS)]
FLASH_SHOTS = {"curse", "war"}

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
def sub(c, f):
    s, t = T.sub(f)
    if s: c.subtitle(s, t)

def s_hook(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.15), y=(1100, 1130)); sky(c, "fire"); ground(c, GY, (120, 60, 50))
    palace(c, W / 2, 1340, 0.8, 0.5)
    draw_char(c, W / 2, GY, 1.6, "krishna", act(f, "shout", 1, hold="chakra", expr="shock"))
    sparks(c, W / 2, 1150, f, 0, 20, 3, (255, 200, 120), 220)

def s_samba(c, f, lf, n):
    cam(c, lf, n, (1.1, 1.2), x=(W / 2, 540)); sky(c, "day"); sun(c, 850, 500, 100, f, True, 0.25)
    palace(c, 540, 1340, 0.8, 0.5); ground(c, GY, (170, 120, 70))
    draw_char(c, 540, GY, 1.6, "woman", act(f, "cradle", 1, expr="smile", hold="newborn"))

def s_pestle(c, f, lf, n):
    t_h = T.start("His friends hide")
    cam(c, lf, n, (1.0, 1.1), y=(1130, 1110)); sky(c, "day"); ground(c, GY, (170, 120, 70))
    draw_char(c, 480, GY, 1.5, "woman", act(f, "cradle", 1, expr="smile", hold="newborn"))
    if f >= t_h:
        k = pop(f, t_h, 10)
        draw_char(c, 720, GY, 1.3 * k, "warrior", act(f, "give", 2, expr="smile", hold="mace"), flip=True) if k > 0.05 else None

def s_sages(c, f, lf, n):
    t_q = T.start("The laughing princes ask")
    cam(c, lf, n, (1.0, 1.15), x=(540, 500)); sky(c, "dawn"); hills(c, 1420, 120, (190, 90, 120), 5, 0.4); ground(c, GY, (170, 110, 80))
    draw_char(c, 340, GY, 1.4, "woman", act(f, "give", 1, expr="smile", hold="newborn"), flip=True)
    draw_char(c, 760, GY, 1.4, "sage", act(f, "meditate" if f < t_q else "point", 2, expr="stern", hold="staff"))

def s_curse(c, f, lf, n):
    t_c = T.start("They curse the royal youths")
    cam(c, lf, n, (1.1, 1.3), y=(1100, 1080), kicks=[(t_c - _starts[4], 12)]); sky(c, "storm"); ground(c, GY, (80, 40, 50))
    lightning(c, 540, 60, 980, f, t_c, 4)
    draw_char(c, 340, GY, 1.4, "woman", act(f, "cry", 1, expr="shock"), flip=True)
    draw_char(c, 760, GY, 1.5, "sage", act(f, "shout", 2, expr="stern", hold="staff"))
    ring_wave(c, 760, 1150, f, t_c, 400, (255, 100, 100))

def s_pestle_drop(c, f, lf, n):
    t_d = T.start("a heavy pestle drops out")
    cam(c, lf, n, (1.2, 1.0), y=(1080, 1130)); sky(c, "storm"); ground(c, GY, (80, 40, 50))
    draw_char(c, 540, GY, 1.5, "woman", act(f, "cry", 1, expr="shock"))
    if f >= t_d:
        k = pop(f, t_d, 10)
        c.text("IRON PESTLE", 540, 1300, 80, (200, 200, 200), INK, 6, scale=k)

def s_grind(c, f, lf, n):
    t_g = T.start("the cursed metal ground to fine dust")
    cam(c, lf, n, (1.0, 1.1), y=(1130, 1110)); sky(c, "day"); palace(c, 540, 1340, 0.8, 0.5); ground(c, GY, (170, 120, 70))
    draw_char(c, 540, GY, 1.5, "king", act(f, "raise", 1, expr="stern", hold="staff"))
    if f >= t_g: sparks(c, 540, 1400, f, t_g, 20, 5, (200, 200, 200), 200)

def s_ocean(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.15)); sky(c, "dusk"); ocean(c, 1500, f); ground(c, GY + 100, (100, 70, 70))
    draw_char(c, 540, GY + 100, 1.4, "villager", act(f, "give", 1, expr="neutral"))

def s_fragment(c, f, lf, n):
    cam(c, lf, n, (1.2, 1.3), y=(1100, 1050)); sky(c, "night"); stars(c, f, 40); ocean(c, 1500, f)
    c.glow(540, 1350, 120, (150, 220, 255), 0.8, 1.0)
    arrow(c, 540, 1350, -45, 120, 1.5, 1.0, (150, 220, 255))
    draw_char(c, 540, GY, 1.2, "narasimha", act(f, "stand", 1, expr="stern"))

def s_war(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.3), y=(1100, 1050), kicks=[(0, 15)]); sky(c, "fire"); ground(c, GY, (80, 40, 50))
    draw_char(c, 320, GY, 1.4, "warrior", act(f, "fight", 1, expr="stern", hold="sword"), flip=True)
    draw_char(c, 760, GY, 1.4, "warrior", act(f, "fight", 2, expr="stern", hold="sword"))
    fire(c, W / 2, GY, 1.0, f)

def s_dynasty(c, f, lf, n):
    t_e = T.start("the great dynasty at last")
    cam(c, lf, n, (1.1, 1.0), y=(1130, 1150)); sky(c, "night"); stars(c, f, 60); ground(c, GY, (60, 40, 50))
    draw_char(c, W / 2, GY, 1.5, "krishna", act(f, "cry", 1, expr="sad", hold="flute"))
    if f >= t_e: c.text("END OF YADAVAS", W / 2, 600, 100, GOLD, INK, 8, scale=pop(f, t_e, 12))

def s_title(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.05)); sky(c, "night"); stars(c, f, 70); ground(c, GY, (60, 40, 50))
    mandala(c, W / 2, 1150, 400, f, GOLD, 16, 0.9, 0.3)
    draw_char(c, W / 2, GY, 1.5, "krishna", act(f, "bless", 1, expr="smile", hold="flute"))
    c.text("THE DEADLY PRANK", W / 2, 700, 130, GOLD, INK, 10, scale=pop(f, _starts[-1], 12))
    follow_button(c, W / 2, 1750, prog(f, _starts[-1] + 20, T.total - 10))

FN = dict(
    hook=s_hook, samba=s_samba, pestle=s_pestle, sages=s_sages, curse=s_curse,
    pestle_drop=s_pestle_drop, grind=s_grind, ocean=s_ocean, fragment=s_fragment,
    war=s_war, dynasty=s_dynasty, title=s_title
)

def render_frame(f):
    c = Canvas(); name, a, b = shot_at(f); lf = f - a; n = b - a
    FN[name](c, f, lf, n)
    c.vignette(0.35)
    if name in FLASH_SHOTS: c.flash(0.8 * max(0.0, 1 - lf / 6.0))
    sub(c, f)
    return c.finish()

def _cues():
    C = [
        (0, "swell", 0.8), (T.start("How did a foolish royal prank"), "whoosh", 0.7),
        (T.start("Prince Samba wears women's silk robes"), "pop", 0.7),
        (T.start("a heavy iron pestle beneath his garments"), "thunk", 0.8),
        (T.start("The holy sages"), "chime", 0.7),
        (T.start("They curse the royal youths"), "rumble", 1.0),
        (T.start("a heavy pestle drops out"), "thunk", 0.9),
        (T.start("King Ugrasena orders"), "dhol", 0.8),
        (T.start("Servants throw the gray powder"), "whoosh", 0.7),
        (T.start("Only one sharp iron fragment"), "sparkle", 0.9),
        (T.start("Dwarka burns as iron arrows"), "dhol", 1.0),
        (T.start("Brothers fight brothers"), "slice", 0.9),
        (T.start("That tiny metal piece ends"), "heart", 0.9),
        (T.start("Subscribe for a new story every day."), "bell", 1.0)
    ]
    return sorted(C)

CUES = _cues()
MUSIC = dict(stop=T.start("Dwarka burns as iron arrows"), back=T.start("Brothers fight brothers"), sa=146.83, mood="dark", tempo=72)
