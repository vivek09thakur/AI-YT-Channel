"""Builds the icon files, the still logo and the share image from the logo.

Run from the dashboard folder: python brand/make.py
Needs Pillow and Edge or Chrome. The logo is brand/logo.png and its lively form is brand/logo-blink.gif; both are
GWUA's (assets/logo.png and assets/logo-blink.gif in that repo, the second made there by assets/make_avatar.py), so
the two dashboards carry one mark. The share image layout is brand/og.html.
Writes icon.png, favicon.ico, apple-icon.png and opengraph-image.png into src/app, and brand/logo-still.png.
"""
import os
import subprocess
import tempfile
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
BRAND = ROOT / 'brand'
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
# The frame of the lively logo (GWUA's make_avatar.py): the face fills 80 % of it and stands on a floor at 95 %,
# which leaves the room it hops into. The still logo is drawn in the same place, so swapping one for the other
# does not move anything.
STILL = 216
BODY = 0.8
FLOOR = 0.95


def browser():
    for path in BROWSERS:
        path = os.path.expandvars(path)
        if os.path.exists(path):
            return path
    raise SystemExit('Edge or Chrome was not found.')


def shot(page, out, width, height):
    args = [browser(), '--headless=new', '--disable-gpu', '--hide-scrollbars', '--force-device-scale-factor=1',
            '--virtual-time-budget=10000', f'--window-size={width},{height}', f'--screenshot={out}']
    with tempfile.TemporaryDirectory() as profile:
        subprocess.run(args + [f'--user-data-dir={profile}', page.as_uri()], check=True, capture_output=True, timeout=120)
    im = Image.open(out)
    if im.size != (width, height):
        raise SystemExit(f'{out.name} came out as {im.size}, not {(width, height)}.')
    return im


def main():
    logo = Image.open(BRAND / 'logo.png').convert('RGBA')

    logo.resize((256, 256), Image.LANCZOS).save(APP / 'icon.png', optimize=True)
    logo.save(APP / 'favicon.ico', sizes=[(16, 16), (32, 32), (48, 48)])

    tile = Image.new('RGBA', (180, 180), TILE)
    tile.alpha_composite(logo.resize((132, 132), Image.LANCZOS), (24, 24))
    tile.convert('RGB').save(APP / 'apple-icon.png', optimize=True)

    side = round(STILL * BODY)
    still = Image.new('RGBA', (STILL, STILL), (0, 0, 0, 0))
    still.alpha_composite(logo.resize((side, side), Image.LANCZOS), ((STILL - side) // 2, round(STILL * FLOOR) - side))
    still.save(BRAND / 'logo-still.png', optimize=True)

    share = shot(BRAND / 'og.html', APP / 'opengraph-image.png', 1200, 630)
    share.convert('RGB').save(APP / 'opengraph-image.png', optimize=True)
    for path in (APP / 'icon.png', APP / 'favicon.ico', APP / 'apple-icon.png', APP / 'opengraph-image.png', BRAND / 'logo-still.png'):
        print(path.name, path.stat().st_size, 'bytes')


if __name__ == '__main__':
    main()
