#!/usr/bin/env python3
"""Poster-style thumbnails for the Meta AI channels, composed from the pipeline's own assets instead of a frame grab.

story_poster  mythology shorts: the scene's background plate darkened, the divine rays, the hero cutout blown up and
              bottom-anchored like a film poster, and a 2-4 word hook set in Yatra One (a Devanagari-flavoured Latin face).
facts_poster  explainer videos: the hook drawing zoomed in with the question stacked on highlighter blocks in Poppins.

CLI (manual re-dos):
  thumbnail.py story --bg rig/s3_bg.png --cut rig/cut/s3_hero.png [--rays rig/rays.png --light 0.5 0.2] --text "Shiva Heard Him" --out thumb.jpg
  thumbnail.py facts --frame hook.jpg --text "Why do you see lightning before thunder?" [--palette default] --out thumb.jpg
"""
import argparse
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

HERE = Path(__file__).resolve().parent
FONT_DIRS = [HERE / 'fonts', HERE.parent / '.github' / 'skills' / 'folk-art-video' / 'fonts']
STORY_FONT, FACTS_FONT = 'YatraOne-Regular.ttf', 'Poppins-Bold.ttf'

INK = (42, 15, 30)          # plum, the mythology channel's shadow colour
CREAM = (246, 231, 200)
SAFFRON = (242, 163, 58)
GLOW = (255, 186, 90)

FACT_PALETTES = {   # mirrors pipeline/explainer/make_video.py PALETTES: ink = scene background, block = highlighter colour
    'default': dict(ink=(26, 26, 46), block=(249, 237, 105)),
    'warm': dict(ink=(45, 27, 46), block=(254, 202, 87)),
    'ocean': dict(ink=(10, 22, 40), block=(116, 185, 255)),
    'nature': dict(ink=(26, 46, 26), block=(255, 234, 167)),
}


def font_path(name):
    for d in FONT_DIRS:
        if (d / name).is_file():
            return str(d / name)
    for d in FONT_DIRS:
        if (d / FACTS_FONT).is_file():
            return str(d / FACTS_FONT)
    raise FileNotFoundError(f'{name} not found in {", ".join(map(str, FONT_DIRS))}')


def wrap(text, max_chars, max_lines):
    """Greedy word wrap; widens the line when the text would not fit in max_lines."""
    words = text.split()
    while True:
        lines, cur = [], ''
        for w in words:
            if cur and len(cur) + 1 + len(w) > max_chars:
                lines.append(cur); cur = w
            else:
                cur = f'{cur} {w}'.strip()
        if cur:
            lines.append(cur)
        if len(lines) <= max_lines:
            return lines
        max_chars += 2


def fit_font(path, lines, max_w, max_h, start, floor=60, leading=1.0):
    size = start
    while size > floor:
        f = ImageFont.truetype(path, size)
        if max(f.getlength(l) for l in lines) <= max_w and size * leading * len(lines) <= max_h:
            return f
        size -= 4
    return ImageFont.truetype(path, floor)


def cover(img, W, H, zoom=1.0, anchor=(0.5, 0.5)):
    s = max(W / img.width, H / img.height) * zoom
    img = img.resize((round(img.width * s), round(img.height * s)), Image.LANCZOS)
    left = min(max(round(img.width * anchor[0] - W / 2), 0), img.width - W)
    top = min(max(round(img.height * anchor[1] - H / 2), 0), img.height - H)
    return img.crop((left, top, left + W, top + H))


def vgradient(W, H, color, stops):
    """Vertical alpha ramp: stops = [(y_frac, alpha), ...] sorted by y."""
    g = Image.new('L', (1, H))
    px = g.load()
    for y in range(H):
        f = y / (H - 1)
        a = stops[0][1] if f <= stops[0][0] else stops[-1][1]
        for (y0, a0), (y1, a1) in zip(stops, stops[1:]):
            if y0 <= f <= y1:
                t = (f - y0) / max(y1 - y0, 1e-6)
                t = t * t * (3 - 2 * t)
                a = a0 + (a1 - a0) * t
        px[0, y] = int(a)
    layer = Image.new('RGBA', (W, H), color + (0,))
    layer.putalpha(g.resize((W, H)))
    return layer


def radial_glow(W, H, center, radius, color, peak):
    small = Image.new('L', (W // 8, H // 8), 0)
    d = ImageDraw.Draw(small)
    cx, cy, r = center[0] / 8, center[1] / 8, radius / 8
    for i in range(24, 0, -1):
        rr = r * i / 24
        d.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), fill=int(peak * (1 - i / 24) ** 1.6))
    mask = small.filter(ImageFilter.GaussianBlur(r / 6)).resize((W, H), Image.BILINEAR)
    layer = Image.new('RGBA', (W, H), color + (0,))
    layer.putalpha(mask)
    return layer


def save_jpeg(img, out, limit=2_000_000):
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    q = 92
    while True:
        img.convert('RGB').save(out, 'JPEG', quality=q, optimize=True, progressive=True)
        if out.stat().st_size < limit or q <= 60:
            return out
        q -= 6


# ----------------------------------------------------------------------------- mythology

def story_poster(bg, cut, hook, out, rays=None, light=None, W=1080, H=1920):
    """bg / cut / rays: PIL images or paths. light = (x, y) frame fractions of the divine light source, None = behind the hero."""
    bg = Image.open(bg) if not isinstance(bg, Image.Image) else bg
    cut = Image.open(cut) if not isinstance(cut, Image.Image) else cut
    img = cover(bg.convert('RGB'), W, H, zoom=1.06).convert('RGBA')
    # push the painting back: darker and a touch less saturated so the cream type and the lit hero carry the frame
    img = Image.blend(img, Image.new('RGBA', (W, H), INK + (255,)), 0.22)
    img.alpha_composite(vgradient(W, H, INK, [(0.0, 150), (0.40, 0), (0.72, 0), (1.0, 170)]))

    # hero: 84 % of the width; a tall full-body figure keeps its head in the lower two thirds and lets the feet run
    # off the bottom edge like a poster
    cut = cut.convert('RGBA')
    bbox = cut.getbbox()
    if bbox:
        cut = cut.crop(bbox)
    aspect = cut.width / cut.height
    hw = int(W * (0.98 if aspect > 1.1 else 0.84))
    hh = int(hw / aspect)
    top_min = int(H * 0.40)
    if hh > H - top_min:
        hy = top_min
    else:
        hy = H - hh + int(H * 0.012)
    hx = (W - hw) // 2
    hero = cut.resize((hw, hh), Image.LANCZOS)

    lx, ly = (light[0] * W, light[1] * H) if light else (W / 2, hy + hh * 0.18)
    img.alpha_composite(radial_glow(W, H, (lx, ly), W * 0.9, GLOW, 150))
    if rays:
        rays = Image.open(rays) if not isinstance(rays, Image.Image) else rays
        rs = int(W * 2.2)
        r = rays.convert('RGBA').resize((rs, rs), Image.BILINEAR)
        r.putalpha(r.getchannel('A').point(lambda a: int(a * 0.75)))
        img.alpha_composite(r, (int(lx - rs / 2), int(ly - rs / 2)))

    # hook: cream Yatra One over the darkened sky, with a plum edge so it still reads over a bright plate
    path = font_path(STORY_FONT)
    lines = wrap(hook, 11, 3)
    pad = int(W * 0.07)
    font = fit_font(path, lines, W - 2 * pad, H * 0.30, int(W * 0.22), floor=90, leading=0.98)
    lh = font.size * 0.98
    y = int(H * 0.075)
    text = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    td = ImageDraw.Draw(text)
    for i, line in enumerate(lines):
        x = (W - font.getlength(line)) / 2
        td.text((x, y + i * lh), line, font=font, fill=INK + (255,), stroke_width=int(font.size * 0.06), stroke_fill=INK + (255,))
    shadow = text.filter(ImageFilter.GaussianBlur(font.size * 0.07))
    shadow.putalpha(shadow.getchannel('A').point(lambda a: int(a * 0.7)))
    img.alpha_composite(shadow, (0, int(font.size * 0.08)))
    img.alpha_composite(text)
    td2 = ImageDraw.Draw(img)
    for i, line in enumerate(lines):
        x = (W - font.getlength(line)) / 2
        td2.text((x, y + i * lh), line, font=font, fill=CREAM + (255,))

    # hero shadow then hero
    sil = Image.new('RGBA', hero.size, INK + (255,))
    sil.putalpha(hero.getchannel('A'))
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    sh.alpha_composite(sil, (hx + 22, hy + 30))
    sh = sh.filter(ImageFilter.GaussianBlur(28))
    sh.putalpha(sh.getchannel('A').point(lambda a: int(a * 0.55)))
    img.alpha_composite(sh)
    img.alpha_composite(hero, (hx, hy))

    # a thin saffron frame inset from the edge: the one piece of channel chrome, same on every poster
    d = ImageDraw.Draw(img)
    m, t = int(W * 0.028), 6
    d.rectangle((m, m, W - m, H - m), outline=SAFFRON + (255,), width=t)
    return save_jpeg(img, out)


# ----------------------------------------------------------------------------- explainer

def stage_background(frame):
    """The stage behind the drawing is a flat colour or a vertical gradient: read it off the left edge, row by row."""
    return frame.crop((0, 0, 6, frame.height)).resize((1, frame.height), Image.BOX)


def drawing_mask(frame, bgcol, tol=22, speck=9):
    """Where the drawing is: pixels that differ from the stage background, with specks (stars, dust, thin rain lines)
    eroded away so a starfield does not count as the drawing. Returned at quarter resolution."""
    diff = ImageChops.difference(frame, bgcol.resize(frame.size)).convert('L')
    small = diff.resize((frame.width // 4, frame.height // 4), Image.BOX).point(lambda v: 255 if v > tol else 0)
    return small.filter(ImageFilter.MinFilter(speck)).filter(ImageFilter.MaxFilter(speck + 6))


def drawing_bbox(frame, bgcol):
    """Box around the dense part of the drawing. frame may be a 2x screenshot."""
    box = drawing_mask(frame, bgcol).getbbox()
    if not box:
        return (0, 0, frame.width, frame.height)
    return tuple(min(max(v * 4 + o, 0), lim) for v, o, lim in zip(box, (-12, -12, 12, 12), (frame.width, frame.height) * 2))


def facts_poster(frame, question, out, palette='default', W=None, H=None):
    """frame: the hook-scene screenshot without caption or labels (PIL image or path; a 2x render keeps the lines crisp),
    question: the video's title. The drawing is re-fitted into the space left under the question."""
    frame = Image.open(frame) if not isinstance(frame, Image.Image) else frame
    frame = frame.convert('RGB')
    W, H = W or frame.width, H or frame.height
    portrait = H > W
    pal = FACT_PALETTES.get(palette, FACT_PALETTES['default'])
    bgcol = stage_background(frame)
    path = font_path(FACTS_FONT)
    img = bgcol.resize((W, H), Image.BILINEAR)
    d = ImageDraw.Draw(img)

    if portrait:
        lines = wrap(question, 13, 4)
        pad = int(W * 0.06)
        font = fit_font(path, lines, W - 2 * pad - int(W * 0.1), H * 0.33, int(W * 0.125), floor=64, leading=1.22)
        x0, y = pad, int(H * 0.06)
        region = (int(W * 0.04), int(y + font.size * 1.22 * len(lines) + H * 0.05), int(W * 0.96), int(H * 0.965))
    else:
        lines = wrap(question, 16, 4)
        pad = int(W * 0.05)
        font = fit_font(path, lines, W * 0.46, H * 0.80, int(W * 0.062), floor=48, leading=1.22)
        x0, y = pad, int((H - font.size * 1.22 * len(lines)) / 2)
        region = (int(W * 0.52), int(H * 0.06), int(W * 0.97), int(H * 0.94))

    # the drawing, as big as the region allows (capped so a tiny icon does not turn into a blurry giant); pasted with
    # a mask so the stage gradient under it stays continuous
    bx0, by0, bx1, by1 = drawing_bbox(frame, bgcol)
    art = frame.crop((bx0, by0, bx1, by1))
    mask = ImageChops.difference(art, bgcol.resize(frame.size).crop((bx0, by0, bx1, by1))).convert('L')
    mask = mask.point(lambda v: 255 if v > 12 else 0).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.MaxFilter(9))
    mask = mask.filter(ImageFilter.GaussianBlur(1.5))
    rw, rh = region[2] - region[0], region[3] - region[1]
    s = min(rw / art.width, rh / art.height, 1.7 * W / frame.width)
    size = (max(1, int(art.width * s)), max(1, int(art.height * s)))
    img.paste(art.resize(size, Image.LANCZOS), (region[0] + (rw - size[0]) // 2, region[1] + (rh - size[1]) // 2),
              mask.resize(size, Image.LANCZOS))

    # the question on highlighter blocks, one per line, ragged like a marker over the sketch; blocks first so a
    # descender never hides under the next line's block
    lh = font.size * 1.22
    bxp, byp = int(font.size * 0.28), int(font.size * 0.12)
    asc, desc = font.getmetrics()
    for i, line in enumerate(lines):
        ty = y + i * lh
        d.rectangle((x0, ty - byp, x0 + font.getlength(line) + 2 * bxp, ty + asc + desc * 0.7 + byp), fill=pal['block'])
    for i, line in enumerate(lines):
        d.text((x0 + bxp, y + i * lh), line, font=font, fill=pal['ink'])
    return save_jpeg(img, out)


# ----------------------------------------------------------------------------- CLI

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest='kind', required=True)
    s = sub.add_parser('story')
    s.add_argument('--bg', required=True); s.add_argument('--cut', required=True); s.add_argument('--rays')
    s.add_argument('--light', nargs=2, type=float); s.add_argument('--text', required=True); s.add_argument('--out', required=True)
    f = sub.add_parser('facts')
    f.add_argument('--frame', required=True); f.add_argument('--text', required=True)
    f.add_argument('--palette', default='default', choices=sorted(FACT_PALETTES)); f.add_argument('--out', required=True)
    a = ap.parse_args()
    if a.kind == 'story':
        out = story_poster(a.bg, a.cut, a.text, a.out, rays=a.rays, light=tuple(a.light) if a.light else None)
    else:
        out = facts_poster(a.frame, a.text, a.out, a.palette)
    print(f'{out} {Path(out).stat().st_size // 1024} KB')


if __name__ == '__main__':
    main()
