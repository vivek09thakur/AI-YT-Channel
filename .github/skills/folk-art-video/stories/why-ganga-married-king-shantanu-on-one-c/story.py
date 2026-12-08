"""story.py - "Why Ganga Married King Shantanu on One Condition" in folk2d."""
import math
from folk2d import *
from folk2d.timeline import Timeline

T = Timeline()
GY = 1560

SHOT_DEFS = [
    ("intro", "What would you do if the love"),
    ("meeting", "King Shantanu falls for"),
    ("condition", "She agrees to marry him under one dark condition"),
    ("marriage", "He agrees blindly."),
    ("first_born", "Soon, a child is born."),
    ("river_act", "To his horror,"),
    ("agony", "Shantanu watches in silent agony."),
    ("seven_sons", "One by one,"),
    ("eighth_son", "When the eighth son is born,"),
    ("reveal", "She reveals her true identity as the goddess Ganga."),
    ("curse", "She explains the curse that forced her"),
    ("depart", "But the promise is broken,"),
    ("heir", "leaving behind a baby who will shape"),
    ("moral", "Silence can cost you everything."),
]

_starts = [0] + [T.start(s) for _, s in SHOT_DEFS[1:]]
SHOTS = [(n, _starts[i], _starts[i + 1] if i + 1 < len(_starts) else T.total) for i, (n, _) in enumerate(SHOT_DEFS)]
FLASH_SHOTS = {"river_act", "reveal", "depart"}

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
    cam(c, lf, n, (1.0, 1.1), y=(1100, 1130)); sky(c, "dusk"); stars(c, f, 50)
    hills(c, 1440, 120, (60, 40, 90), 3, 0.5); ground(c, GY, (80, 50, 70))
    draw_char(c, W / 2, GY, 1.5, "king", act(f, "think", 1, expr="sad"))
    title(c, "SILENCE?", f, _starts[0], 560, 110, GOLD, hold=30)

def s_meeting(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.15)); sky(c, "day"); sun(c, 850, 450, 100, f, True, 0.25)
    river(c, GY, 200, f, 0.5); ground(c, GY, (150, 110, 70))
    draw_char(c, 360, GY, 1.4, "king", act(f, "stand", 1, expr="smile"))
    draw_char(c, 720, GY, 1.4, "ganga", act(f, "bless", 2, expr="smile"), flip=True)
    title(c, "GANGA", f, T.start("King Shantanu falls for"), 560, 130, (150, 220, 255), hold=40)

def s_condition(c, f, lf, n):
    cam(c, lf, n, (1.1, 1.2), x=(W / 2, 600)); sky(c, "dusk")
    river(c, GY, 200, f, 0.5); ground(c, GY, (120, 80, 70))
    draw_char(c, 380, GY, 1.4, "king", act(f, "plead", 1, expr="shock"))
    draw_char(c, 700, GY, 1.4, "ganga", act(f, "raise", 2, expr="stern"), flip=True)
    title(c, "ONE CONDITION", f, _starts[2], 520, 110, CRIMSON, hold=50)

def s_marriage(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.05)); sky(c, "day"); palace(c, 540, 1350, 0.8, 0.5); ground(c, GY, (160, 120, 80))
    draw_char(c, 400, GY, 1.4, "king", act(f, "namaste", 1, expr="smile"))
    draw_char(c, 680, GY, 1.4, "ganga", act(f, "namaste", 2, expr="smile"), flip=True)

def s_first_born(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.1)); sky(c, "day"); palace(c, 540, 1350, 0.8, 0.5); ground(c, GY, (160, 120, 80))
    draw_char(c, 440, GY, 1.4, "queen", act(f, "cradle", 1, expr="smile", hold="newborn"))
    draw_char(c, 640, GY, 1.4, "king", act(f, "bless", 2, expr="smile"), flip=True)
    title(c, "A CHILD", f, _starts[4], 560, 120, GOLD, hold=30)

def s_river_act(c, f, lf, n):
    cam(c, lf, n, (1.1, 1.25), kicks=[(10, 8)]); sky(c, "storm"); river(c, GY, 250, f, 0.7); ground(c, GY, (70, 50, 60))
    draw_char(c, 300, GY, 1.3, "king", act(f, "shout", 1, expr="shock"))
    draw_char(c, 700, GY, 1.4, "ganga", act(f, "give", 2, expr="stern", hold="newborn"), flip=True)
    title(c, "HORROR", f, _starts[5], 520, 120, CRIMSON, hold=40)

def s_agony(c, f, lf, n):
    cam(c, lf, n, (1.2, 1.2)); sky(c, "night"); river(c, GY, 250, f, 0.6); ground(c, GY, (50, 40, 50))
    draw_char(c, 540, GY, 1.5, "king", act(f, "kneel", 1, expr="sad"))
    title(c, "SILENT AGONY", f, _starts[6], 560, 110, (180, 180, 220), hold=40)

def s_seven_sons(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.1)); sky(c, "storm"); river(c, GY, 250, f, 0.8); ground(c, GY, (60, 40, 50))
    draw_char(c, 540, GY, 1.4, "ganga", act(f, "strike", 1, expr="stern"))
    title(c, "SEVEN SONS", f, _starts[7], 520, 130, CRIMSON, hold=50)

def s_eighth_son(c, f, lf, n):
    cam(c, lf, n, (1.1, 1.3), kicks=[(15, 12)]); sky(c, "storm"); river(c, GY, 250, f, 0.9); ground(c, GY, (60, 40, 50))
    draw_char(c, 320, GY, 1.4, "king", act(f, "shout", 1, expr="shock"))
    draw_char(c, 720, GY, 1.4, "ganga", act(f, "raise", 2, expr="stern", hold="newborn"), flip=True)
    title(c, "THE EIGHTH", f, _starts[8], 520, 120, GOLD, hold=50)

def s_reveal(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.2)); sky(c, "heaven"); river(c, GY, 250, f, 0.8); ground(c, GY, (90, 70, 110))
    rays_burst(c, 540, 1150, f, 90, None, 18, (255, 240, 180, 60), 0.9, 0.6)
    draw_char(c, 540, GY, 1.6, "durga", act(f, "bless", 1, expr="smile"))
    title(c, "GANGA REVEALED", f, _starts[9], 520, 130, (150, 220, 255), hold=60)

def s_curse(c, f, lf, n):
    cam(c, lf, n, (1.1, 1.1)); sky(c, "heaven"); ground(c, GY, (90, 70, 110))
    draw_char(c, 540, GY, 1.5, "durga", act(f, "give", 1, expr="neutral"))
    title(c, "THE CURSE", f, _starts[10], 560, 110, GOLD, hold=40)

def s_depart(c, f, lf, n):
    cam(c, lf, n, (1.1, 1.2)); sky(c, "dusk"); river(c, GY, 250, f, 0.8); ground(c, GY, (80, 60, 80))
    q = prog(f, _starts[11], _starts[11] + 50)
    draw_char(c, lerp(540, 800, q), GY, max(0.01, 1.5 * (1 - q * 0.5)), "durga", act(f, "fly", 1, expr="sad"))
    title(c, "VANISHED", f, _starts[11], 520, 120, CRIMSON, hold=40)

def s_heir(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.1)); sky(c, "day"); river(c, GY, 200, f, 0.5); ground(c, GY, (150, 110, 70))
    draw_char(c, 400, GY, 1.4, "king", act(f, "sad", 1, expr="sad"))
    draw_char(c, 680, GY, 0.8, "child", act(f, "stand", 2, expr="smile"), flip=True)
    title(c, "BHISHMA", f, _starts[12], 560, 130, GOLD, hold=50)

def s_moral(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.0)); sky(c, "night"); stars(c, f, 60); ground(c, GY, (50, 40, 60))
    draw_char(c, 540, GY, 1.5, "king", act(f, "think", 1, expr="sad"))
    title(c, "SILENCE COSTS ALL", f, _starts[13], 560, 100, (255, 120, 120), hold=None)

FN = dict(intro=s_intro, meeting=s_meeting, condition=s_condition, marriage=s_marriage, first_born=s_first_born, river_act=s_river_act, agony=s_agony, seven_sons=s_seven_sons, eighth_son=s_eighth_son, reveal=s_reveal, curse=s_curse, depart=s_depart, heir=s_heir, moral=s_moral)

def render_frame(f):
    c = Canvas(); name, a, b = shot_at(f); lf = f - a; n = b - a
    FN[name](c, f, lf, n)
    c.vignette(0.38)
    if name in FLASH_SHOTS: c.flash(0.85 * max(0.0, 1 - lf / 6.0))
    sub(c, f)
    return c.finish()

def _cues():
    C = [(0, "swell", 0.8), (T.start("King Shantanu falls for"), "chime", 0.7), (T.start("She agrees to marry him under one dark condition"), "whoosh", 0.7),
         (T.start("Soon, a child is born."), "sparkle", 0.8), (T.start("To his horror,"), "rumble", 0.9), (T.start("and calmly drops the newborn in."), "splash", 0.9),
         (T.start("Shantanu watches in silent agony."), "heart", 0.8), (T.start("seven sons meet this exact watery fate."), "dhol", 0.9),
         (T.start("When the eighth son is born,"), "riser", 0.8), (T.start("the king finally snaps."), "thunk", 1.0),
         (T.start("She reveals her true identity as the goddess Ganga."), "swell", 1.0), (T.start("But the promise is broken,"), "heart", 0.8),
         (T.start("and she vanishes into the waves,"), "whoosh", 0.8), (T.start("Silence can cost you everything."), "chime", 1.0)]
    return sorted(C)
CUES = _cues()
MUSIC = dict(stop=T.start("She reveals her true identity as the goddess Ganga."), back=T.start("But the promise is broken,"), sa=146.83, mood="calm", tempo=72)
