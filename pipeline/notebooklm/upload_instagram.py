#!/usr/bin/env python3
"""Publish a video as an Instagram Reel through the Instagram Graph API (no third-party packages).

usage: upload_instagram.py --video-url https://public.host/reel.mp4 --meta final/meta.json --out ig.json
                           [--cover-url https://public.host/thumb.jpg]

--cover-url is the Reel's cover (poster) image: a publicly reachable JPEG, ideally the video's own aspect ratio.
Without it Instagram picks a frame from the video.

env: IG_USER_ID       Instagram professional (Business / Creator) account id
     IG_ACCESS_TOKEN  long-lived token with instagram_content_publish (Facebook Login) or
                      instagram_business_content_publish (Instagram Login)
     IG_GRAPH_HOST    optional: graph.facebook.com (default) or graph.instagram.com for Instagram-Login tokens

The API downloads the video itself, so --video-url MUST be publicly reachable. Flow: create REELS container -> poll
until FINISHED -> media_publish -> read permalink. Writes {"id", "permalink"} to --out as soon as the Reel is published
(the workflow reads the file as "published, do not publish again"); the permalink is "" when it could not be read.

Exit codes: 0 published; 2 transient trouble (network, 5xx, Instagram's documented "try again" subcodes) - the caller
may retry; 3 Instagram rejected the request or could not process this video - retrying with the same file and URL
only adds more failed attempts to the account (which is what Instagram's spam detection looks at), so do not.
"""
import argparse, contextlib, io, json, os, re, sys, time
import urllib.error, urllib.parse, urllib.request
from pathlib import Path

API_VERSION = 'v21.0'
POLL_SECONDS = 10
POLL_TIMEOUT = 15 * 60
MAX_HASHTAGS = 30  # Instagram rejects a caption with more
TRANSIENT, PERMANENT = 2, 3
# https://developers.facebook.com/documentation/instagram-platform/instagram-graph-api/reference/error-codes
TRANSIENT_SUBCODES = {2207001, 2207003, 2207008, 2207027, 2207032, 2207053}


def cap_hashtags(caption, limit=MAX_HASHTAGS):
    """Drop hashtags past the limit (keeps the first ones, which the captions put the most specific tags in)."""
    seen = 0
    def keep(m):
        nonlocal seen
        seen += 1
        return m.group(0) if seen <= limit else ''
    return ' '.join(re.sub(r'#\w+', keep, caption).split(' ')).replace('  ', ' ').strip()


def fail(code, msg):
    print(f'::error::{msg}', file=sys.stderr)
    sys.exit(code)


def call(host, path, params, method='GET'):
    params = {k: v for k, v in params.items() if v is not None}
    url = f'https://{host}/{API_VERSION}/{path}'
    data = urllib.parse.urlencode(params).encode()
    req = urllib.request.Request(url + ('?' + data.decode() if method == 'GET' else ''),
                                 data=None if method == 'GET' else data, method=method)
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            return json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        body = e.read().decode(errors='replace')
        try:
            err = json.loads(body).get('error', {})
            msg = f"{err.get('message')} (code {err.get('code')}, subcode {err.get('error_subcode')}) {err.get('error_user_msg') or ''}"
        except json.JSONDecodeError:
            err, msg = {}, body[:500]
        transient = e.code >= 500 or err.get('is_transient') is True or err.get('error_subcode') in TRANSIENT_SUBCODES
        fail(TRANSIENT if transient else PERMANENT, f'Instagram API {e.code} on {path}: {msg}')
    except (urllib.error.URLError, OSError) as e:
        fail(TRANSIENT, f'Instagram API unreachable on {path}: {e}')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--video-url', required=True)
    ap.add_argument('--cover-url', default=None, help='public JPEG used as the Reel cover; omit to let Instagram pick a frame')
    ap.add_argument('--meta', required=True)
    ap.add_argument('--out', required=True)
    a = ap.parse_args()

    user = os.environ.get('IG_USER_ID', '').strip()
    token = os.environ.get('IG_ACCESS_TOKEN', '').strip()
    host = os.environ.get('IG_GRAPH_HOST', '').strip() or 'graph.facebook.com'
    if not user or not token:
        fail(PERMANENT, 'missing env IG_USER_ID / IG_ACCESS_TOKEN')

    meta = json.loads(Path(a.meta).read_text(encoding='utf-8'))
    caption = cap_hashtags(meta.get('caption_instagram') or meta.get('description') or meta.get('title') or '')[:2200]

    print('creating reel container' + (' with cover' if a.cover_url else ''))
    container = call(host, f'{user}/media', {
        'media_type': 'REELS', 'video_url': a.video_url, 'cover_url': a.cover_url or None, 'caption': caption,
        'share_to_feed': 'true', 'access_token': token}, method='POST')
    cid = container.get('id')
    if not cid:
        fail(TRANSIENT, f'no container id in response: {container}')

    deadline = time.time() + POLL_TIMEOUT
    while True:
        st = call(host, cid, {'fields': 'status_code,status', 'access_token': token})
        code = st.get('status_code', '')
        print(f'container {cid}: {code} {st.get("status", "")}'.strip())
        if code == 'FINISHED':
            break
        if code in ('ERROR', 'EXPIRED'):
            fail(PERMANENT, f'Instagram could not process the video: {st}')
        if time.time() > deadline:
            fail(TRANSIENT, 'timed out waiting for Instagram to process the video')
        time.sleep(POLL_SECONDS)

    pub = call(host, f'{user}/media_publish', {'creation_id': cid, 'access_token': token}, method='POST')
    mid = pub.get('id')
    if not mid:
        fail(TRANSIENT, f'publish returned no media id: {pub}')
    # written now, not after the permalink: the workflow publishes again when the script fails and there is no ig.json,
    # which would put the same Reel on the account twice
    Path(a.out).write_text(json.dumps({'id': mid, 'permalink': ''}), encoding='utf-8')
    link, said = '', io.StringIO()
    try:
        # call() ends the script with an ::error:: line when the request fails; the Reel is up, so here that is a warning
        with contextlib.redirect_stderr(said):
            link = call(host, mid, {'fields': 'permalink', 'access_token': token}).get('permalink') or ''
    except (Exception, SystemExit) as e:
        why = said.getvalue().replace('::error::', '').strip() or f'{type(e).__name__}: {e}'
        print(f'::warning::Reel {mid} is published, but its permalink could not be read: {why}')
    if link:
        Path(a.out).write_text(json.dumps({'id': mid, 'permalink': link}), encoding='utf-8')
    print(f'published: {link or mid}')


if __name__ == '__main__':
    main()
