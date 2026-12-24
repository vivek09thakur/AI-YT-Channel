#!/usr/bin/env python3
"""Upload a video to YouTube (Data API v3) using a long-lived OAuth refresh token.

usage: upload_youtube.py --video final/reel.mp4 --meta final/meta.json [--privacy public|unlisted|private] [--kind short|video]
                         [--series "Indian Folk Tales"] [--no-comment] --out yt.json

--kind short (default) adds #Shorts to the title; --kind video is a normal landscape upload (no #Shorts, youtu.be link).
--series adds " | <series>" to the title when it still fits (so a channel's videos read as one series on the channel page,
search and suggested); it is dropped, never truncated, when the title would pass the 100-character limit.

After the upload the channel posts one comment on its own video: meta.json "comment" (a question the generators ask the
LLM for) or a stock question (COMMENT_FALLBACK). A question in the first comment gets replies, and replies are the
engagement signal YouTube rewards; it is also the one place to ask for the subscribe without taking narration time.
Posting needs the youtube.force-ssl scope: a token minted without it gets a 403, which is only a warning here (the upload
is done), with the re-mint hint. --no-comment skips it.

env: YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN  (mint the refresh token once with yt_get_refresh_token.py)
deps: pip install google-api-python-client google-auth

Title / description / tags come from meta.json (title, caption_youtube, hashtags). Writes {"id", "url", "comment"} to --out
as soon as the video is up, before the thumbnail and the comment (the workflow reads the file as "uploaded, do not upload
again"), and once more when the comment has an id.
Note: YouTube forces videos uploaded by an UNVERIFIED Google Cloud OAuth app to private; see https://gwua-dashboard.vercel.app/yt/docs/notebooklm .
"""
import argparse, http.client, json, os, re, sys, time
from pathlib import Path

import httplib2
from google.auth.exceptions import TransportError
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from googleapiclient.http import MediaFileUpload

# what yt_get_refresh_token.py / renew_secrets.py ask for. Not passed to Credentials: a refresh that asks for a scope the
# token was not minted with is refused (invalid_scope), and older tokens lack youtube.force-ssl (comments) - the upload
# must still work with them, so the missing scope is found out at the comment call instead.
SCOPES = ['https://www.googleapis.com/auth/youtube.upload', 'https://www.googleapis.com/auth/youtube',
          'https://www.googleapis.com/auth/youtube.force-ssl']
CATEGORY_EDUCATION = '27'
CATEGORIES = {'education': '27', 'entertainment': '24', 'film': '1', 'people': '22'}
COMMENT_FALLBACK = 'Which one should we cover next? Tell us below, and subscribe so you do not miss it.'
TITLE_MAX = 100
# the network failing, as opposed to YouTube answering with an error: sockets and TLS (OSError), http.client, httplib2,
# and google-auth's wrapper around those two when it refreshes the token
NETWORK_ERRORS = (OSError, http.client.HTTPException, httplib2.HttpLib2Error, TransportError)


def creds_from_env():
    missing = [k for k in ('YT_CLIENT_ID', 'YT_CLIENT_SECRET', 'YT_REFRESH_TOKEN') if not os.environ.get(k)]
    if missing:
        sys.exit(f'::error::missing env {", ".join(missing)}')
    return Credentials(None, refresh_token=os.environ['YT_REFRESH_TOKEN'], token_uri='https://oauth2.googleapis.com/token',
                       client_id=os.environ['YT_CLIENT_ID'], client_secret=os.environ['YT_CLIENT_SECRET'])


def make_title(title, kind, series=''):
    """'<title> | <series> #Shorts' within 100 characters: the series tag only when it fits, #Shorts (Shorts only) when the
    rest leaves room for it. A title that already carries #shorts or the series is left alone."""
    title = ' '.join(str(title).split())[:TITLE_MAX]
    tail = ' #Shorts' if kind == 'short' and '#shorts' not in title.lower() else ''
    series = ' '.join(str(series or '').split())
    if series and series.lower() not in title.lower() and len(title) + 3 + len(series) + len(tail) <= TITLE_MAX:
        title = f'{title} | {series}'
    if tail and len(title) + len(tail) <= TITLE_MAX:
        title += tail
    return title


def post_comment(yt, vid, text):
    """One top-level comment by the channel on its own video. Returns the comment id, '' when it could not be posted."""
    text = ' '.join(str(text or '').split())[:9000]
    if not text:
        return ''
    body = {'snippet': {'videoId': vid, 'topLevelComment': {'snippet': {'textOriginal': text}}}}
    for attempt in range(3):
        try:
            resp = yt.commentThreads().insert(part='snippet', body=body).execute()
            print(f'comment posted: {text[:80]}')
            return resp.get('id', '')
        except HttpError as e:
            detail = ''
            try:
                detail = json.loads(e.content.decode('utf-8', 'replace'))['error']['errors'][0].get('reason', '')
            except (ValueError, KeyError, IndexError, AttributeError):
                pass
            if e.resp.status == 403 and detail in ('insufficientPermissions', 'forbidden', 'ACCESS_TOKEN_SCOPE_INSUFFICIENT'):
                print('::warning::comment not posted: the refresh token lacks the youtube.force-ssl scope. Re-mint it '
                      '(python pipeline/renew_secrets.py --only youtube --yt-user N) and the next upload will comment.')
                return ''
            if e.resp.status in (400, 404, 409, 500, 502, 503, 504) and attempt < 2:
                # a just-uploaded video can take a few seconds to accept comments
                time.sleep(15)
                continue
            print(f'::warning::comment not posted ({e.resp.status} {detail or e})')
            return ''
    return ''


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--video', required=True)
    ap.add_argument('--meta', required=True)
    ap.add_argument('--privacy', default='public', choices=['public', 'unlisted', 'private'])
    ap.add_argument('--kind', default='short', choices=['short', 'video'])
    ap.add_argument('--series', default='', help='series tag appended to the title as " | <series>" when it fits')
    ap.add_argument('--no-comment', action='store_true', help='do not post the owner comment after the upload')
    ap.add_argument('--out', required=True)
    a = ap.parse_args()

    meta = json.loads(Path(a.meta).read_text(encoding='utf-8'))
    title = make_title(meta.get('title') or meta.get('topic') or 'Short', a.kind, a.series)
    description = (meta.get('caption_youtube') or meta.get('description') or '')
    if a.kind == 'video':
        description = re.sub(r'(?i)\s*#shorts\b', '', description).strip()
    description = description[:5000]
    category = CATEGORIES.get(str(meta.get('category', '')).lower(), CATEGORY_EDUCATION)
    tags = [t.lstrip('#') for t in meta.get('hashtags', [])]
    tags = [t for t in tags if t]
    while sum(len(t) + 2 for t in tags) > 480:
        tags.pop()

    body = {
        'snippet': {'title': title, 'description': description, 'tags': tags, 'categoryId': category},
        'status': {'privacyStatus': a.privacy, 'selfDeclaredMadeForKids': False},
    }
    yt = build('youtube', 'v3', credentials=creds_from_env(), cache_discovery=False)
    media = MediaFileUpload(a.video, mimetype='video/mp4', chunksize=8 * 1024 * 1024, resumable=True)
    req = yt.videos().insert(part='snippet,status', body=body, media_body=media)

    resp, attempt = None, 0
    while resp is None:
        try:
            status, resp = req.next_chunk()
            if status:
                print(f'uploading: {int(status.progress() * 100)}%')
        except HttpError as e:
            if e.resp.status in (500, 502, 503, 504) and attempt < 5:
                attempt += 1
                wait = 2 ** attempt
                print(f'retryable HTTP {e.resp.status}, retrying in {wait}s')
                time.sleep(wait)
                continue
            sys.exit(f'::error::YouTube upload failed: {e}')
        except NETWORK_ERRORS as e:
            # as retryable as a 5xx: the next next_chunk() asks YouTube how much of the file it has and goes on from there
            if attempt < 5:
                attempt += 1
                wait = 2 ** attempt
                print(f'network error ({type(e).__name__}: {e}), retrying in {wait}s')
                time.sleep(wait)
                continue
            sys.exit(f'::error::YouTube upload failed: {type(e).__name__}: {e}')

    vid = resp['id']
    url = f'https://youtube.com/shorts/{vid}' if a.kind == 'short' else f'https://youtu.be/{vid}'
    print(f'uploaded: {url} (privacy {resp.get("status", {}).get("privacyStatus", a.privacy)})')
    # written now, not at the end: the workflow uploads again when the script fails and there is no yt.json, so a failure
    # in the thumbnail or the comment would put the same video on the channel twice. Neither may fail the run from here on.
    result = {'id': vid, 'url': url, 'privacy': a.privacy, 'title': title, 'comment': ''}
    Path(a.out).write_text(json.dumps(result), encoding='utf-8')

    thumb = Path(a.video).with_name('thumb.jpg')
    if thumb.exists():
        try:
            yt.thumbnails().set(videoId=vid, media_body=MediaFileUpload(str(thumb), mimetype='image/jpeg')).execute()
            print('thumbnail set')
        except HttpError as e:
            print(f'::warning::thumbnail not set ({e.resp.status}) - custom thumbnails need a phone-verified channel')
        except Exception as e:
            print(f'::warning::thumbnail not set ({type(e).__name__}: {e})')

    if not a.no_comment:
        try:
            result['comment'] = post_comment(yt, vid, meta.get('comment') or COMMENT_FALLBACK)
        except Exception as e:
            # not tried again: the request may have reached YouTube, and a second one would leave two comments
            print(f'::warning::comment not posted ({type(e).__name__}: {e})')
    if result['comment']:
        Path(a.out).write_text(json.dumps(result), encoding='utf-8')


if __name__ == '__main__':
    main()
