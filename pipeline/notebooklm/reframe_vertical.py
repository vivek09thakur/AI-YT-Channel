"""Re-frame a 16:9 NotebookLM Video Overview as a 9:16 short.

NotebookLM's own vertical `short` format has a fixed visual style, so a styled video (whiteboard,
stick figures, ...) only comes out 16:9. This lays that video into a 1080x1920 canvas in the same
paper tone as the video, drawn as a rounded whiteboard panel, with the hook question above it in a
marker hand. Audio is copied untouched.

    python pipeline/notebooklm/reframe_vertical.py --in work/raw.mp4 --out final/reel.mp4 \
        --title "Why does ice float on water?"
"""
import argparse
import json
import math
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageStat

W, H = 1080, 1920
PANEL_W = 1000                       # 40 px paper margin either side
INK = (28, 28, 30)
HIGHLIGHT = (247, 232, 96)           # the marker yellow NotebookLM uses for its own labels
FONT_DIRS = [Path(__file__).resolve().parents[1] / 'fonts',
             Path(__file__).resolve().parents[2] / '.github' / 'skills' / 'folk-art-video' / 'fonts']


def find_font(name):
    for d in FONT_DIRS:
        p = d / name
        if p.exists():
            return p
    for d in FONT_DIRS:
        p = d / 'Poppins-Bold.ttf'
        if p.exists():
            print(f'font {name} not found, using {p.name}', file=sys.stderr)
            return p
    raise SystemExit(f'no font found in {FONT_DIRS}')


def probe(path):
    out = subprocess.check_output(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries',
                                   'stream=width,height:format=duration', '-of', 'json', str(path)])
    d = json.loads(out)
    s = d['streams'][0]
    return int(s['width']), int(s['height']), float(d['format']['duration'])


def paper_tone(video, duration, tmp):
    """Median colour of the frame border over a few samples, so the canvas melts into the video."""
    cols = []
    for frac in (0.15, 0.35, 0.55, 0.75):
        f = tmp / f'p{int(frac * 100)}.png'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{duration * frac:.2f}', '-i', str(video),
                        '-frames:v', '1', str(f)], check=True)
        im = Image.open(f).convert('RGB')
        w, h = im.size
        for box in ((0, 0, w, 12), (0, h - 12, w, h), (0, 0, 12, h), (w - 12, 0, w, h)):
            cols.append(ImageStat.Stat(im.crop(box)).median)
    cols.sort(key=lambda c: sum(c))
    return tuple(int(v) for v in cols[len(cols) // 2])


def wrap(text, font, max_w, draw):
    if '\n' in text:
        return text.split('\n')
    words, lines, cur = text.split(), [], ''
    for w_ in words:
        t = (cur + ' ' + w_).strip()
        if draw.textlength(t, font=font) <= max_w or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = w_
    if cur:
        lines.append(cur)
    return lines


def fit(font_path, text, max_w, max_h, draw, start=120, floor=56):
    size = start
    while size >= floor:
        font = ImageFont.truetype(str(font_path), size)
        lines = wrap(text, font, max_w, draw)
        lh = int(size * 1.22)
        if len(lines) <= 3 and lh * len(lines) <= max_h and all(draw.textlength(l, font=font) <= max_w for l in lines):
            return font, lines, lh
        size -= 4
    font = ImageFont.truetype(str(font_path), floor)
    lines = wrap(text, font, max_w, draw)
    return font, lines, int(floor * 1.22)


def highlight_bar(layer, x0, y0, x1, y1, tilt=-0.7):
    """A marker swipe: a slightly tilted bar with soft ends, like a real highlighter."""
    bar = Image.new('RGBA', (int(x1 - x0) + 60, int(y1 - y0) + 30), (0, 0, 0, 0))
    bd = ImageDraw.Draw(bar)
    bd.rounded_rectangle((30, 15, bar.width - 30, bar.height - 15), radius=int((y1 - y0) * 0.25),
                         fill=HIGHLIGHT + (225,))
    bar = bar.filter(ImageFilter.GaussianBlur(1.2)).rotate(tilt, resample=Image.BICUBIC, expand=True)
    layer.alpha_composite(bar, (int(x0) - 30 - (bar.width - int(x1 - x0) - 60) // 2,
                                int(y0) - 15 - (bar.height - int(y1 - y0) - 30) // 2))


def build_canvas(paper, title, font_path, panel_w, panel_h, panel_y, out_png):
    img = Image.new('RGBA', (W, H), paper + (255,))
    d = ImageDraw.Draw(img)

    # faint dotted grid, the same texture NotebookLM draws its whiteboard on
    dot = tuple(max(0, c - 22) for c in paper)
    for y in range(40, H, 48):
        for x in range(40, W, 48):
            d.ellipse((x - 1.5, y - 1.5, x + 1.5, y + 1.5), fill=dot)

    pad = 72
    max_w = W - 2 * pad
    font, lines, lh = fit(font_path, title, max_w, panel_y - 300 - 60, d)
    block_h = lh * len(lines)
    y = panel_y - 70 - block_h                          # title sits just above the panel
    y = max(y, 260)                                     # and clear of the phone status bar

    bars = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    for i, line in enumerate(lines):
        tw = d.textlength(line, font=font)
        asc = font.getbbox('x')[1]
        xh = font.getbbox('x')[3] - asc
        cy = y + i * lh + asc + xh / 2
        highlight_bar(bars, pad - 10, cy - xh * 0.95, pad + tw + 10, cy + xh * 0.95, tilt=-0.7 if i % 2 == 0 else 0.5)
    img.alpha_composite(bars)
    d = ImageDraw.Draw(img)
    for i, line in enumerate(lines):
        d.text((pad, y + i * lh), line, font=font, fill=INK)

    # the whiteboard panel: rounded ink outline with a soft shadow, drawn by hand not by CSS
    px = (W - panel_w) // 2
    shadow = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(shadow).rounded_rectangle((px + 6, panel_y + 10, px + panel_w + 6, panel_y + panel_h + 10),
                                             radius=34, fill=(0, 0, 0, 70))
    img.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(14)))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((px - 5, panel_y - 5, px + panel_w + 5, panel_y + panel_h + 5), radius=36, fill=INK)
    img.convert('RGB').save(out_png)
    return lines, font.size


def build_mask(panel_w, panel_h, out_png):
    m = Image.new('L', (panel_w, panel_h), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, panel_w - 1, panel_h - 1), radius=30, fill=255)
    m.save(out_png)


def crop_box(vw, vh, zoom, aspect):
    """Centre crop of the source: zoom > 1 trims all sides evenly, aspect (e.g. 3:2) trims the sides to that ratio."""
    cw, ch = vw / zoom, vh / zoom
    if aspect:
        aw, ah = (float(x) for x in aspect.split(':'))
        if cw / ch > aw / ah:
            cw = ch * aw / ah
        else:
            ch = cw * ah / aw
    cw, ch = int(cw) // 2 * 2, int(ch) // 2 * 2
    return cw, ch, (vw - cw) // 2, (vh - ch) // 2


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--in', dest='src', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--title', required=True, help='hook question shown above the video; \\n forces a line break')
    ap.add_argument('--font', default='Kalam-Bold.ttf')
    # 0.33 keeps the panel above the Shorts / Reels icon column (right side, roughly y 1100-1700) and the
    # title clear of the "Shorts" header at the top
    ap.add_argument('--panel-top', type=float, default=0.33, help='panel top as a fraction of the height')
    ap.add_argument('--panel-width', type=int, default=PANEL_W, help=f'panel width in px, max {W} (default {PANEL_W})')
    ap.add_argument('--zoom', type=float, default=1.0, help='crop the centre of the video by this factor (1.0 = whole frame)')
    ap.add_argument('--aspect', help='crop the video to this aspect, e.g. 3:2 or 4:3 (default: keep its own)')
    ap.add_argument('--keep', help='directory to keep the canvas/mask PNGs in')
    a = ap.parse_args()

    src, out = Path(a.src), Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    vw, vh, dur = probe(src)
    cw, ch, cx, cy = crop_box(vw, vh, a.zoom, a.aspect)
    panel_w = min(a.panel_width, W) // 2 * 2
    panel_h = int(round(panel_w * ch / cw / 2) * 2)
    panel_y = int(H * a.panel_top)
    font_path = find_font(a.font)

    with tempfile.TemporaryDirectory() as td:
        tmp = Path(a.keep) if a.keep else Path(td)
        tmp.mkdir(parents=True, exist_ok=True)
        paper = paper_tone(src, dur, tmp)
        canvas, mask = tmp / 'canvas.png', tmp / 'mask.png'
        lines, size = build_canvas(paper, a.title.replace('\\n', '\n'), font_path, panel_w, panel_h, panel_y, canvas)
        build_mask(panel_w, panel_h, mask)
        px = (W - panel_w) // 2
        fc = (f'[0:v]crop={cw}:{ch}:{cx}:{cy},scale={panel_w}:{panel_h}:flags=lanczos,format=rgba[v];'
              f'[v][2:v]alphamerge[vr];'
              f'[1:v][vr]overlay={px}:{panel_y}:format=auto,format=yuv420p[out]')
        cmd = ['ffmpeg', '-v', 'error', '-y', '-i', str(src), '-loop', '1', '-i', str(canvas), '-loop', '1', '-i', str(mask),
               '-filter_complex', fc, '-map', '[out]', '-map', '0:a?', '-c:v', 'libx264', '-preset', 'medium', '-crf', '20',
               '-r', '30', '-c:a', 'aac', '-b:a', '160k', '-shortest', '-movflags', '+faststart', str(out)]
        subprocess.run(cmd, check=True)
    print(f'reframed {src.name} ({vw}x{vh}, {dur:.0f}s, crop {cw}x{ch}) -> {out} {W}x{H}; paper {paper}; '
          f'panel {panel_w}x{panel_h} at y={panel_y}; title {size}px {lines!r}')


if __name__ == '__main__':
    main()
