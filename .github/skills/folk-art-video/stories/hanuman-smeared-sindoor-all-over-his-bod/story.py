import math
from folk2d import *
from folk2d.timeline import Timeline

T = Timeline()
GY = 1560

SHOT_DEFS = [
    ("hook", "Why did Hanuman cover his entire body with sindoor?"),
    ("sita_applies", "Sita applies vermilion to"),
    ("sita_parting", "her hair parting in the palace garden."),
    ("hanuman_watches", "Hanuman watches, never having seen the ritual."),
    ("red_dust_ask", "The red dust catches the morning light."),
    ("pinch_lengthens", "She says a pinch of sindoor lengthens Rama's life."),
    ("hanuman_nods_decides", "Hanuman nods, thinking."),
    ("pinch_grants", "If a pinch grants years,"),
    ("waits_plunges", "He waits until she leaves the box."),
    ("smears_face_arms", "He smears the powder over his face,"),
    ("hair_glows", "Every hair turns deep orange."),
    ("rama_enters_embrace", "Rama enters and sees his transformed servant."),
    ("gesture_boon_bow", "The gesture itself secures the boon."),
    ("devotees_offer", "Since then, devotees offer sindoor to Hanuman for strength."),
    ("orange_priests", "His orange coat marks every temple."),
    ("subscribe", "Subscribe for a new story every day."),
]

_starts = [0] + [T.start(s) for _, s in SHOT_DEFS[1:]]
SHOTS = [(n, _starts[i], _starts[i + 1] if i + 1 < len(_starts) else T.total) for i, (n, _) in enumerate(SHOT_DEFS)]
FLASH_SHOTS = {"sita_applies", "hanuman_watches", "rama_enters_embrace", "subscribe"}

def shot_at(f):
    for n, a, b in SHOTS:
        if a <= f < b:
            return n, a, b
    return SHOTS[-1]

def cam(c, lf, n, z=(1.0, 1.0), x=(W / 2, W / 2), y=(1130, 1130), roll=0.0, kicks=()):
    p = smooth(lf / max(1, n))
    kx = ky = 0.0
    for f0, amp in kicks:
        d = lf - f0
        if 0 <= d < 9:
            kx += amp * math.sin(d * 2.4) * (1 - d / 9)
            ky += amp * 0.6 * math.cos(d * 3.1) * (1 - d / 9)
    c.set_cam(lerp(x[0], x[1], p) + kx, lerp(y[0], y[1], p) + ky, lerp(z[0], z[1], p), roll)

def pop(f, f0, dur=9):
    return back(prog(f, f0, f0 + dur))

def sub(c, f):
    s, t = T.sub(f)
    if s:
        c.subtitle(s, t)

# ---------------- shots ----------------
def s_hook(c, f, lf, n):
    # Frame 0: Hanuman already glowing orange, the "fact" the question names.
    cam(c, lf, n, (1.5, 1.5), y=(1100, 1100))
    sky(c, "dawn")
    hills(c, 1440, 120, (80, 40, 90), 5, 0.5)
    ground(c, GY, (120, 60, 60))
    # Hanuman center, scale 1.7, glowing
    draw_char(c, W / 2, GY, 1.7, "hanuman", act(f, "raise", 1, hold="bowl", expr="smile"))
    rays_burst(c, W / 2, 1150, f, 80, None, 18, (255, 200, 100, 80), 0.9, 0.4)
    sparks(c, W / 2, 1150, f, 0, 12, 1, (255, 180, 60), 200)

def s_sita_applies(c, f, lf, n):
    cam(c, lf, n, (1.2, 1.2), y=(1150, 1130))
    sky(c, "day")
    sun(c, 880, 480, 90, f, True, 0.25)
    hills(c, 1420, 110, (80, 160, 120), 6, 0.5)
    tree(c, -100, GY, 1.2, 1.0)
    tree(c, 1200, GY, 1.2, 1.0)
    ground(c, GY, (150, 110, 70))
    palace(c, 540, 1340, 0.7, 0.6)
    # Sita applying sindoor from a bowl
    t_apply = T.word("Sita applies vermilion to", 3)  # "vermilion"
    draw_char(c, 420, GY, 1.4, "sita", act(f, "give" if f >= t_apply else "hold", 1, hold="bowl", expr="smile"))
    # small sparkle at the bowl when she applies
    if f >= t_apply:
        sparks(c, 420, 1180, f, t_apply, 10, 2, (255, 100, 100), 120)

def s_sita_parting(c, f, lf, n):
    cam(c, lf, n, (1.3, 1.3), x=(400, 450), y=(1100, 1080))
    sky(c, "day")
    sun(c, 880, 480, 90, f, True, 0.25)
    hills(c, 1420, 110, (80, 160, 120), 6, 0.5)
    ground(c, GY, (150, 110, 70))
    tree(c, -100, GY, 1.2, 1.0)
    palace(c, 540, 1340, 0.7, 0.6)
    # Close-up on Sita's hair parting
    t_part = T.word("her hair parting in the palace garden.", 2)  # "hair"
    draw_char(c, 420, GY, 1.5, "sita", act(f, "give" if f >= t_part else "hold", 1, hold="bowl", expr="smile", head=-10 if f >= t_part else 0))
    # vermilion dust in air
    if f >= t_part:
        for i in range(6):
            ang = -0.5 + i * 0.2
            sparks(c, 420 + 60 * math.cos(ang), 1050 + 60 * math.sin(ang), f, t_part, 6, 3 + i, (255, 80, 80), 80)

def s_hanuman_watches(c, f, lf, n):
    cam(c, lf, n, (1.1, 1.1), x=(700, 650), y=(1150, 1130))
    sky(c, "day")
    sun(c, 880, 480, 90, f, True, 0.25)
    hills(c, 1420, 110, (80, 160, 120), 6, 0.5)
    ground(c, GY, (150, 110, 70))
    tree(c, -100, GY, 1.2, 1.0)
    palace(c, 540, 1340, 0.7, 0.6)
    # Sita in background applying
    draw_char(c, 420, GY, 1.1, "sita", act(f, "hold", 1, hold="bowl", expr="smile"), flip=True)
    # Hanuman watching from behind a pillar/tree
    t_watch = T.word("Hanuman watches, never having seen the ritual.", 3)  # "never"
    hx = 820 if f < t_watch else 780
    draw_char(c, hx, GY, 1.3, "hanuman", act(f, "think" if f < t_watch else "point", 2, expr="neutral" if f < t_watch else "shock"))
    if f >= t_watch:
        sparks(c, hx, 1150, f, t_watch, 8, 4, (255, 220, 120), 150)

def s_red_dust_ask(c, f, lf, n):
    cam(c, lf, n, (1.2, 1.2), y=(1130, 1110))
    sky(c, "day")
    sun(c, 880, 480, 90, f, True, 0.25)
    hills(c, 1420, 110, (80, 160, 120), 6, 0.5)
    ground(c, GY, (150, 110, 70))
    palace(c, 540, 1340, 0.7, 0.6)
    # Morning light catches red dust
    t_dust = T.word("The red dust catches the morning light.", 3)  # "catches"
    draw_char(c, 420, GY, 1.2, "sita", act(f, "hold", 1, hold="bowl", expr="smile"), flip=True)
    hx = 780
    draw_char(c, hx, GY, 1.3, "hanuman", act(f, "think", 2, expr="neutral"))
    if f >= t_dust:
        rays_burst(c, 420, 1180, f, 60, None, 14, (255, 150, 150, 60), 0.8, 0.5)
        sparks(c, 420, 1180, f, t_dust, 12, 5, (255, 100, 100), 180)
    # He asks why at phrase 5 (next phrase) but we can show mouth movement at phrase 5 start
    t_ask = T.start("He asks why.")
    if f >= t_ask:
        draw_char(c, hx, GY, 1.3, "hanuman", act(f, "point", 2, expr="shock", mouth=0.5))

def s_pinch_lengthens(c, f, lf, n):
    cam(c, lf, n, (1.2, 1.2), y=(1130, 1110))
    sky(c, "day")
    sun(c, 880, 480, 90, f, True, 0.25)
    hills(c, 1420, 110, (80, 160, 120), 6, 0.5)
    ground(c, GY, (150, 110, 70))
    palace(c, 540, 1340, 0.7, 0.6)
    # Sita explains
    t_pin = T.word("She says a pinch of sindoor lengthens Rama's life.", 4)  # "pinch"
    draw_char(c, 420, GY, 1.3, "sita", act(f, "give" if f >= t_pin else "hold", 1, hold="bowl", expr="smile", mouth=0.5 if f >= t_pin else 0), flip=True)
    draw_char(c, 780, GY, 1.3, "hanuman", act(f, "think", 2, expr="neutral"))
    if f >= t_pin:
        # visual: pinch gesture, sparkle from bowl to Rama (implied)
        sparks(c, 420, 1180, f, t_pin, 14, 6, (255, 200, 100), 200)
        rays_burst(c, 420, 1180, f, 80, None, 16, (255, 230, 150, 50), 0.9, 0.4)

def s_hanuman_nods_decides(c, f, lf, n):
    cam(c, lf, n, (1.2, 1.2), x=(700, 750), y=(1130, 1110))
    sky(c, "day")
    sun(c, 880, 480, 90, f, True, 0.25)
    hills(c, 1420, 110, (80, 160, 120), 6, 0.5)
    ground(c, GY, (150, 110, 70))
    palace(c, 540, 1340, 0.7, 0.6)
    # Hanuman nods (phrase 7), then decides (phrase 8)
    t_nod = T.word("Hanuman nods, thinking.", 1)  # "nods"
    t_decide = T.start("He decides to test the logic.")
    draw_char(c, 780, GY, 1.3, "hanuman", act(f, "think" if f < t_nod else ("think" if f < t_decide else "raise"), 2, expr="neutral" if f < t_nod else ("closed" if f < t_decide else "stern")))
    if f >= t_nod:
        # nod motion: head tilt
        pass  # act handles
    if f >= t_decide:
        k = pop(f, t_decide, 12)
        sparks(c, 780, 1150, f, t_decide, 16, 7, (255, 220, 120), 220)
        rays_burst(c, 780, 1150, f, 60, None, 14, (255, 230, 150, 60), 0.9, 0.5)

def s_pinch_grants(c, f, lf, n):
    cam(c, lf, n, (1.3, 1.3), x=(540, 540), y=(1100, 1080))
    sky(c, "dream")
    stars(c, f, 40, ymax=800)
    hills(c, 1440, 120, (90, 40, 110), 7, 0.5)
    ground(c, GY, (110, 60, 70))
    # Hanuman thinking through the logic
    t_pinch = T.word("If a pinch grants years,", 3)  # "pinch"
    t_whole = T.start("the whole body grants immortality.")
    draw_char(c, 540, GY, 1.5, "hanuman", act(f, "think" if f < t_pinch else ("raise" if f < t_whole else "shout"), 1, hold="bowl" if f < t_whole else None, expr="neutral" if f < t_pinch else ("stern" if f < t_whole else "shock")))
    if f >= t_pinch:
        # visual: pinch -> years
        sparks(c, 540, 1150, f, t_pinch, 10, 4, (255, 200, 100), 180)
    if f >= t_whole:
        # whole body -> immortality
        rays_burst(c, 540, 1150, f, 100, None, 20, (255, 230, 150, 80), 0.9, 0.6)
        ring_wave(c, 540, 1150, f, t_whole, 500, (255, 200, 100))

def s_waits_plunges(c, f, lf, n):
    cam(c, lf, n, (1.1, 1.1), x=(700, 650), y=(1150, 1130))
    sky(c, "day")
    sun(c, 880, 480, 90, f, True, 0.25)
    hills(c, 1420, 110, (80, 160, 120), 6, 0.5)
    ground(c, GY, (150, 110, 70))
    palace(c, 540, 1340, 0.7, 0.6)
    # Sita leaves the box (phrase 11), Hanuman plunges hands (phrase 12)
    t_leaves = T.word("He waits until she leaves the box.", 5)  # "leaves"
    t_plunge = T.word("Then he plunges his hands in.", 3)  # "plunges"
    draw_char(c, 420, GY, 1.2, "sita", act(f, "walk" if f >= t_leaves else "hold", 1, hold="bowl", expr="smile"), flip=True)
    hx = 780
    draw_char(c, hx, GY, 1.3, "hanuman", act(f, "think" if f < t_leaves else ("think" if f < t_plunge else "cry"), 2, expr="neutral" if f < t_plunge else "stern"))
    if f >= t_plunge:
        k = pop(f, t_plunge, 10)
        sparks(c, 420, 1180, f, t_plunge, 20, 8, (255, 100, 100), 240)
        # hands in bowl: we can't animate hands separately, but we can show sparks at bowl

def s_smears_face_arms(c, f, lf, n):
    cam(c, lf, n, (1.3, 1.3), x=(540, 540), y=(1100, 1080))
    sky(c, "day")
    sun(c, 880, 480, 90, f, True, 0.25)
    hills(c, 1420, 110, (80, 160, 120), 6, 0.5)
    ground(c, GY, (150, 110, 70))
    palace(c, 540, 1340, 0.7, 0.6)
    # Hanuman smearing face (phrase 13), arms chest tail (phrase 14)
    t_face = T.word("He smears the powder over his face,", 4)  # "face"
    t_arms = T.start("arms, chest and tail.")
    draw_char(c, 540, GY, 1.5, "hanuman", act(f, "raise" if f < t_face else ("cry" if f < t_arms else "raise"), 1, hold="bowl" if f < t_arms else None, expr="stern"))
    if f >= t_face:
        # orange dust on face
        sparks(c, 540, 1100, f, t_face, 18, 6, (255, 140, 40), 180)
    if f >= t_arms:
        # smearing arms, chest, tail
        sparks(c, 540, 1150, f, t_arms, 24, 8, (255, 140, 40), 220)
        sparks(c, 540, 1300, f, t_arms, 12, 8, (255, 140, 40), 200)  # tail area

def s_hair_glows(c, f, lf, n):
    cam(c, lf, n, (1.4, 1.4), y=(1100, 1080))
    sky(c, "fire")
    hills(c, 1430, 130, (60, 30, 60), 9, 0.45)
    ground(c, GY, (80, 40, 50))
    # Every hair turns deep orange (phrase 15), glows like second sun (phrase 16)
    t_hair = T.word("Every hair turns deep orange.", 2)  # "hair"
    t_glow = T.start("He glows like a second sun.")
    draw_char(c, 540, GY, 1.6, "hanuman", act(f, "raise" if f < t_hair else ("shout" if f < t_glow else "bless"), 1, expr="stern" if f < t_hair else ("shock" if f < t_glow else "smile")))
    if f >= t_hair:
        # orange transformation
        for i in range(30):
            ang = i * 0.21
            sparks(c, 540 + 120 * math.cos(ang), 1150 + 120 * math.sin(ang), f, t_hair, 8, 3 + i % 3, (255, 160, 40), 250)
    if f >= t_glow:
        rays_burst(c, 540, 1150, f, 120, None, 24, (255, 220, 100, 100), 0.9, 0.7)
        ring_wave(c, 540, 1150, f, t_glow, 700, (255, 200, 80))
        c.glow(540, 1150, 400, (255, 180, 60), 0.8, 1.0)

def s_rama_enters_embrace(c, f, lf, n):
    cam(c, lf, n, (1.2, 1.2), x=(540, 540), y=(1130, 1110), kicks=[(T.start("Rama enters and sees his transformed servant.") - _starts[11], 12)])
    sky(c, "heaven")
    stars(c, f, 60, ymax=800)
    hills(c, 1440, 120, (90, 40, 110), 7, 0.5)
    ground(c, GY, (110, 60, 70))
    palace(c, 540, 1340, 0.8, 0.7)
    # Rama enters (phrase 17), sees glowing Hanuman, laughs and embraces (phrase 18)
    t_rama = T.word("Rama enters and sees his transformed servant.", 1)  # "Rama"
    t_embrace = T.start("He laughs and embraces Hanuman.")
    # Rama enters from left
    rx = lerp(100, 400, prog(f, t_rama, t_rama + 30)) if f >= t_rama else 100
    draw_char(c, rx, GY, 1.4, "rama", act(f, "walk" if f < t_embrace else "give", 1, hold="bow", expr="smile" if f >= t_rama else "neutral"))
    # Hanuman glowing
    draw_char(c, 680, GY, 1.5, "hanuman", act(f, "bless", 2, expr="smile"))
    if f >= t_embrace:
        k = pop(f, t_embrace, 14)
        # embrace: Rama moves closer, Hanuman kneels
        draw_char(c, lerp(400, 500, prog(f, t_embrace, t_embrace + 20)), GY, 1.4, "rama", act(f, "give", 1, hold="bow", expr="smile"))
        draw_char(c, 680, GY, 1.5 * k, "hanuman", act(f, "kneel", 2, expr="smile")) if k > 0.05 else None
        rays_burst(c, 540, 1150, f, 80, None, 18, (255, 240, 170, 80), 0.9, 0.6)
        sparks(c, 540, 1150, f, t_embrace, 20, 10, (255, 220, 120), 260)

def s_gesture_boon_bow(c, f, lf, n):
    cam(c, lf, n, (1.1, 1.1), y=(1130, 1110))
    sky(c, "heaven")
    stars(c, f, 60, ymax=800)
    hills(c, 1440, 120, (90, 40, 110), 7, 0.5)
    ground(c, GY, (110, 60, 70))
    palace(c, 540, 1340, 0.8, 0.7)
    # Gesture secures boon (phrase 19), Hanuman bows (phrase 20)
    t_boon = T.word("The gesture itself secures the boon.", 3)  # "secures"
    t_bow = T.start("Hanuman bows, his fur still sticky.")
    draw_char(c, 500, GY, 1.4, "rama", act(f, "bless", 1, hold="bow", expr="smile"))
    draw_char(c, 680, GY, 1.4, "hanuman", act(f, "stand" if f < t_bow else "bow", 2, expr="smile" if f < t_bow else "closed"))
    if f >= t_boon:
        mandala(c, 540, 1150, 400, f, GOLD, 16, 0.9, 0.3)
    if f >= t_bow:
        sparks(c, 680, 1150, f, t_bow, 12, 5, (255, 180, 80), 180)

def s_devotees_offer(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.0), y=(1130, 1130))
    sky(c, "day")
    sun(c, 880, 480, 90, f, True, 0.25)
    hills(c, 1420, 110, (80, 160, 120), 6, 0.5)
    ground(c, GY, (150, 110, 70))
    temple(c, 540, 1340, 0.9, 0.8)
    # Devotees offering sindoor (phrase 21)
    t_offer = T.word("Since then, devotees offer sindoor to Hanuman for strength.", 3)  # "offer"
    draw_char(c, 540, GY, 1.5, "hanuman", act(f, "bless", 1, expr="smile"))
    # crowd of devotees
    crowd(c, GY - 10, f, 12, 100, 1000, 0.85, 11, ((150, 80, 60), (200, 150, 100), (180, 120, 80)))
    if f >= t_offer:
        # sindoor powder from devotees to Hanuman
        for i in range(8):
            sparks(c, 200 + i * 100, GY - 50, f, t_offer + i * 2, 6, 1, (255, 120, 80), 300)

def s_orange_priests(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.0), y=(1130, 1130))
    sky(c, "dusk")
    sun(c, 200, 420, 100, f, True, 0.25)
    hills(c, 1440, 100, (80, 160, 120), 6, 0.5)
    ground(c, GY, (170, 120, 70))
    temple(c, 540, 1340, 1.0, 0.9)
    flag(c, 120, GY, 1.0, f, 0.9)
    flag(c, 960, GY, 1.0, f, 0.9)
    # Orange coat marks every temple (phrase 22), priests smear daily (phrase 23)
    t_orange = T.word("His orange coat marks every temple.", 2)  # "orange"
    t_priests = T.start("Priests smear it on his idols daily.")
    draw_char(c, 540, GY, 1.5, "hanuman", act(f, "stand", 1, expr="smile"))
    if f >= t_orange:
        rays_burst(c, 540, 1150, f, 60, None, 14, (255, 180, 80, 60), 0.8, 0.5)
    if f >= t_priests:
        # priest smearing idol
        k = pop(f, t_priests, 12)
        draw_char(c, 380, GY, 1.1 * k, "brahmin", act(f, "give", 2, hold="bowl", expr="smile")) if k > 0.05 else None
        sparks(c, 380, 1180, f, t_priests, 10, 4, (255, 140, 40), 200)

def s_subscribe(c, f, lf, n):
    cam(c, lf, n, (1.0, 1.0), y=(1100, 1130))
    sky(c, "dusk")
    sun(c, W / 2, 820, 240, f, True, 0.2)
    stars(c, f, 50, ymax=600)
    hills(c, 1450, 130, (90, 40, 110), 7, 0.5)
    ground(c, GY, (110, 60, 70))
    for i, r in enumerate((420, 560, 700)):
        mandala(c, W / 2, 1180, r, f * (1 if i % 2 else -1), GOLD, 14 + i * 4, 0.9, 0.3)
    k = pop(f, _starts[15], 14)
    draw_char(c, W / 2, GY, 1.6, "hanuman", act(f, "bless", 1, hold="mace", expr="smile"))
    if f >= T.end("Subscribe for a new story every day.") + 20:
        follow_button(c, W / 2, 1750, prog(f, T.end("Subscribe for a new story every day.") + 20, T.total - 10))

FN = dict(
    hook=s_hook,
    sita_applies=s_sita_applies,
    sita_parting=s_sita_parting,
    hanuman_watches=s_hanuman_watches,
    red_dust_ask=s_red_dust_ask,
    pinch_lengthens=s_pinch_lengthens,
    hanuman_nods_decides=s_hanuman_nods_decides,
    pinch_grants=s_pinch_grants,
    waits_plunges=s_waits_plunges,
    smears_face_arms=s_smears_face_arms,
    hair_glows=s_hair_glows,
    rama_enters_embrace=s_rama_enters_embrace,
    gesture_boon_bow=s_gesture_boon_bow,
    devotees_offer=s_devotees_offer,
    orange_priests=s_orange_priests,
    subscribe=s_subscribe,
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

# ---------------- sound ----------------
def _cues():
    C = [
        (0, "sparkle", 0.9),
        (T.start("Sita applies vermilion to"), "chime", 0.8),
        (T.word("Sita applies vermilion to", 3), "pop", 0.6),
        (T.start("her hair parting in the palace garden."), "twinkle", 0.7),
        (T.start("Hanuman watches, never having seen the ritual."), "whoosh", 0.7),
        (T.word("Hanuman watches, never having seen the ritual.", 3), "sparkle", 0.6),
        (T.start("The red dust catches the morning light."), "chime", 0.8),
        (T.start("He asks why."), "pop", 0.7),
        (T.start("She says a pinch of sindoor lengthens Rama's life."), "bell", 0.8),
        (T.word("She says a pinch of sindoor lengthens Rama's life.", 4), "sparkle", 0.7),
        (T.start("Hanuman nods, thinking."), "click", 0.6),
        (T.start("He decides to test the logic."), "riser", 0.7),
        (T.start("If a pinch grants years,"), "chime", 0.7),
        (T.start("the whole body grants immortality."), "swell", 0.8),
        (T.start("He waits until she leaves the box."), "whoosh", 0.6),
        (T.start("Then he plunges his hands in."), "thunk", 0.8),
        (T.start("He smears the powder over his face,"), "slice", 0.7),
        (T.start("arms, chest and tail."), "slice", 0.7),
        (T.start("Every hair turns deep orange."), "sparkle", 0.9),
        (T.start("He glows like a second sun."), "swell", 0.9),
        (T.start("Rama enters and sees his transformed servant."), "whoosh", 0.8),
        (T.start("He laughs and embraces Hanuman."), "heart", 0.9),
        (T.start("The gesture itself secures the boon."), "chime", 0.9),
        (T.start("Hanuman bows, his fur still sticky."), "thunk", 0.7),
        (T.start("Since then, devotees offer sindoor to Hanuman for strength."), "bell", 0.8),
        (T.start("His orange coat marks every temple."), "sparkle", 0.8),
        (T.start("Priests smear it on his idols daily."), "click", 0.7),
        (T.start("Subscribe for a new story every day."), "pop", 0.8),
    ]
    return sorted(C)

CUES = _cues()
MUSIC = dict(style="bells")
