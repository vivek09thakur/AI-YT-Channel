"""folk2d.overlay - the words on a Short, written by the renderer over the finished frame.

Until Dec 2026 a story wrote its own words: the spoken phrase on a plate at the top of the frame and a 1-3 word keyword
in gold across the figure. On 21 Dec 2026 the first 10 seconds of the channel's Shorts were laid next to those of the
channels that tell the same stories in the same flat animation and typically get 10,000 to 200,000 views a Short. None
of them writes a keyword over the figure. They open on a headline that states the claim of the story, and they show
the spoken words low in the frame, two or three at a time, the word being spoken in another colour. So for a Short the
renderer (fit.Renderer) switches the story's own plate and keywords off (draw.NO_PLATE, draw.NO_TITLES) and writes:

  the card     phrases.json "card" (pipeline/folk/pick_story.py -> phrases.py), in capitals at the top of the frame
               from frame 0 for CARD_FRAMES frames: what a viewer reads before deciding to stay
  the words    the phrase being spoken in groups of at most GROUP words, centred at WORDS_Y of the frame height, the
               spoken word in gold; the first group stands on frame 0, before the voice starts

Both go on after the colour grade, so they keep their own colours. Word times inside a phrase are shared out by letter
count (pipeline/folk/phrases.py), close enough for the highlight. Landscape renders keep the plate; FOLK_WORDS=0 gives
a Short its old plate and keywords back.

    img = overlay.draw(img, story.T, f)
"""
import os, re
from PIL import Image, ImageDraw
from . import draw as D

ON = os.environ.get("FOLK_WORDS", "1") != "0"
CARD_FRAMES, CARD_FADE = 96, 8        # the card stands for the first 3.2 s and goes over the last 8 frames of them
CARD_Y = 0.135                        # its centre, as a share of the frame height: under the player's top bar, above the heads (fit.HEAD_TOP)
CARD_SIZE, CARD_MIN, CARD_W = 96, 50, 0.88
WORDS_Y = 0.715                       # centre of the spoken words: over the legs of a standing figure, above the player's own text
WORDS_SIZE, WORDS_MIN, WORDS_W = 84, 52, 0.78      # the like and comment buttons of the player take the right edge
GROUP, GROUP_CHARS = 3, 22            # words and letters a group holds at most
HOLD = 10                             # frames a group stays after its phrase ends, unless the next phrase starts
POP = 4                               # frames a new group takes to reach full size
WHITE, GOLD, EDGE = (255, 250, 238), (255, 206, 64), (26, 14, 44)
PAUSE = re.compile(r"[.,;:!?\u2026]$")
_SPRITES = {}


def _narrow(words, a, b):
    if b - a < 2 or len(" ".join(words[a:b])) <= GROUP_CHARS: return [(a, b)]
    m = min(range(a + 1, b), key=lambda j: abs(len(" ".join(words[a:j])) - len(" ".join(words[j:b]))))
    return _narrow(words, a, m) + _narrow(words, m, b)


def groups(words):
    """[(a, b)]: the words of a phrase in the groups they are shown in. A group ends where the voice pauses (a comma, a
    full stop) and holds at most GROUP words and GROUP_CHARS letters; the words between two pauses are shared out
    evenly, so none is left standing alone after a full group."""
    out, a = [], 0
    for i, w in enumerate(words):
        if i < len(words) - 1 and not PAUSE.search(w): continue
        n = i + 1 - a; k = -(-n // GROUP); j = a
        for size in [n // k + (1 if g < n % k else 0) for g in range(k)]:
            out += _narrow(words, j, j + size); j += size
        a = i + 1
    return out


def spoken(T, f):
    """(words, a, b, k, age) at frame f: the words of the phrase on screen, the group [a, b) shown, the word k being
    spoken and the frames that group has been up. None in a pause. The first group is up from frame 0."""
    ph = T.ph
    for i, p in enumerate(ph):
        nxt = ph[i + 1]["f0"] if i + 1 < len(ph) else T.total
        if not ((i == 0 or p["f0"] <= f) and f < min(nxt, p["f1"] + HOLD)): continue
        words = str(p["text"]).split()
        if not words: return None
        at = [w["f"] for w in p.get("words") or []]
        if len(at) != len(words): at = [p["f0"] + (p["f1"] - p["f0"]) * j // len(words) for j in range(len(words))]
        k = max([j for j, x in enumerate(at) if x <= f], default=0)
        a, b = next(g for g in groups(words) if g[0] <= k < g[1])
        return words, a, b, k, (f - at[a] if i or a else POP)
    return None


def card_lines(text, maxw):
    """(lines, size): the card on one line when it fits at full size, else on its two most even lines, shrunk until they fit."""
    words = text.split(); f = D.font(CARD_SIZE)
    if len(words) < 2 or f.getlength(text) <= maxw: lines = [text]
    else:
        m = min(range(1, len(words)), key=lambda j: max(f.getlength(" ".join(words[:j])), f.getlength(" ".join(words[j:]))))
        lines = [" ".join(words[:m]), " ".join(words[m:])]
    size = CARD_SIZE
    while size > CARD_MIN and max(D.font(size).getlength(l) for l in lines) > maxw: size -= 4
    return lines, size


def _sprite(rows, size):
    """Rows of (word, colour) lists as one RGBA sprite on a soft dark halo: every edge first, then every fill, so the
    edge of one word never cuts into its neighbour."""
    f = D.font(size); sw = max(2, round(size * 0.095)); pad = sw + 4; gap = f.getlength(" "); lh = size * 1.16
    widths = [sum(f.getlength(w) for w, _ in row) + gap * (len(row) - 1) for row in rows]
    im = Image.new("RGBA", (int(max(widths)) + 2 * pad, int(lh * len(rows) + size * 0.3) + 2 * pad), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for edge in (True, False):
        for r, row in enumerate(rows):
            x = im.width / 2 - widths[r] / 2; y = pad + size * 0.15 + lh * (r + 0.5)
            for w, col in row:
                if edge: d.text((x, y), w, font=f, fill=EDGE + (255,), anchor="lm", stroke_width=sw, stroke_fill=EDGE + (255,))
                else: d.text((x, y), w, font=f, fill=tuple(col) + (255,), anchor="lm")
                x += f.getlength(w) + gap
    halo = D.Canvas._halo(im, size)
    halo.alpha_composite(im, ((halo.width - im.width) // 2, (halo.height - im.height) // 2))
    return halo


def _memo(key, make, cap=48):
    sp = _SPRITES.get(key)
    if sp is None:
        if len(_SPRITES) >= cap: del _SPRITES[next(iter(_SPRITES))]
        sp = _SPRITES[key] = make()
    return sp


def _put(img, sp, cy, alpha=1.0, scale=1.0):
    if scale < 0.999: sp = sp.resize((max(1, round(sp.width * scale)), max(1, round(sp.height * scale))), Image.LANCZOS)
    if alpha < 0.999: sp = sp.copy(); sp.putalpha(sp.getchannel("A").point(lambda v: int(v * max(0.0, alpha))))
    img.paste(sp, (round(D.OW / 2 - sp.width / 2), round(cy - sp.height / 2)), sp)


def card_sprite(text):
    lines, size = card_lines(" ".join(str(text).upper().split()), D.OW * CARD_W)
    return _sprite([[(w, GOLD) for w in line.split()] for line in lines], size)


def words_sprite(words, hi):
    size = WORDS_SIZE
    while size > WORDS_MIN and D.font(size).getlength(" ".join(words)) > D.OW * WORDS_W: size -= 4
    return _sprite([[(w, GOLD if j == hi else WHITE) for j, w in enumerate(words)]], size)


def draw(img, T, f):
    """The finished frame f with its words on it: the card of the first seconds and the group being spoken."""
    if img is None or not hasattr(img, "paste") or T is None: return img
    card = str(getattr(T, "card", "") or "").strip()
    if card and f < CARD_FRAMES:
        _put(img, _memo(("card", card), lambda: card_sprite(card)), D.OH * CARD_Y, min(1.0, (CARD_FRAMES - f) / CARD_FADE))
    now = spoken(T, f)
    if now:
        words, a, b, k, age = now
        sp = _memo((tuple(words[a:b]), k - a), lambda: words_sprite(words[a:b], k - a))
        _put(img, sp, D.OH * WORDS_Y, 1.0, 0.9 + 0.1 * min(1.0, (age + 1) / POP))
    return img
