"""Builds the icon files and the share image from the logo.

Run from the dashboard folder: python brand/make.py
Needs Pillow and Edge or Chrome. The logo is src/app/icon.svg and the share image layout is brand/og.html.
Writes favicon.ico, apple-icon.png and opengraph-image.png into src/app.
"""
import os
import subprocess
import tempfile
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
APP = ROOT / 'src' / 'app'
BROWSERS = [
    r'%ProgramFiles(x86)%\Microsoft\Edge\Application\msedge.exe',
    r'%ProgramFiles%\Microsoft\Edge\Application\msedge.exe',
    r'%ProgramFiles%\Google\Chrome\Application\chrome.exe',
    '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
    '/usr/bin/google-chrome',
    '/usr/bin/chromium',
]
TILE = (14, 16, 19, 255)


def browser():
    for path in BROWSERS:
        path = os.path.expandvars(path)
        if os.path.exists(path):
            return path
    raise SystemExit('Edge or Chrome was not found.')


def shot(page, out, width, height, clear=False):
    args = [browser(), '--headless=new', '--disable-gpu', '--hide-scrollbars', '--force-device-scale-factor=1',
            '--virtual-time-budget=10000', f'--window-size={width},{height}', f'--screenshot={out}']
    if clear:
        args.append('--default-background-color=00000000')
    with tempfile.TemporaryDirectory() as profile:
        subprocess.run(args + [f'--user-data-dir={profile}', page.as_uri()], check=True, capture_output=True, timeout=120)
    im = Image.open(out)
    if im.size != (width, height):
        raise SystemExit(f'{out.name} came out as {im.size}, not {(width, height)}.')
    return im


def main():
    with tempfile.TemporaryDirectory() as tmp:
        logo = shot(APP / 'icon.svg', Path(tmp) / 'logo.png', 1024, 1024, clear=True).convert('RGBA')
        logo.load()
    logo.save(APP / 'favicon.ico', sizes=[(16, 16), (32, 32), (48, 48)])

    tile = Image.new('RGBA', (180, 180), TILE)
    face = logo.resize((132, 132), Image.LANCZOS)
    tile.alpha_composite(face, (24, 24))
    tile.convert('RGB').save(APP / 'apple-icon.png', optimize=True)

    share = shot(ROOT / 'brand' / 'og.html', APP / 'opengraph-image.png', 1200, 630)
    share.convert('RGB').save(APP / 'opengraph-image.png', optimize=True)
    for name in ('favicon.ico', 'apple-icon.png', 'opengraph-image.png'):
        print(name, (APP / name).stat().st_size, 'bytes')


if __name__ == '__main__':
    main()