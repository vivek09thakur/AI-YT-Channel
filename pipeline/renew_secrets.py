#!/usr/bin/env python3
"""Renew the logins the pipeline cannot renew by itself, in one run on your PC (not in CI).

  Meta AI cookies    META_AI_DATR, META_AI_ECTO_1_SESS (+ META_AI_ABRA_SESS when present) -> fact + mythology videos, Meta-written notes
  NotebookLM token   NOTEBOOKLM_MASTER_TOKEN_JSON                                        -> NotebookLM fact short
  YouTube token      YT_USERn_CLIENT_ID, YT_USERn_CLIENT_SECRET, YT_USERn_REFRESH_TOKEN  -> every YouTube upload of channel n

    python pipeline/renew_secrets.py                                   # Meta AI + NotebookLM; NotebookLM reuses the saved account e-mail
    python pipeline/renew_secrets.py --only meta
    python pipeline/renew_secrets.py --only notebooklm --account throwaway@gmail.com
    python pipeline/renew_secrets.py --only youtube --yt-user 1 --client-id ID --client-secret SECRET   # first time for channel 1
    python pipeline/renew_secrets.py --only youtube --yt-user 1                                        # later: client kept in ~/.ai-yt-channel/youtube
    python pipeline/renew_secrets.py --out secrets.env                 # do not push: write NAME=value lines for setup.ps1 -Secrets

Meta AI: opens a browser window on meta.ai with its own profile (~/.ai-yt-channel/meta-ai-profile), waits until you are
logged in, reads the cookies and closes the window. After the first login the profile usually still is logged in, so a
later run needs no typing at all.
NotebookLM: runs `notebooklm login --master-token --account EMAIL` (a browser window for the Google sign-in; saved on
its own), checks the token, then flattens ~/.notebooklm/profiles/default/master_token.json to ONE line (a multi-line
secret makes GitHub mask "{" and "}" and silently drop job outputs).
YouTube: the Google sign-in in a browser window with channel n's own Desktop OAuth client (the Personal-mode project
of docs > NotebookLM guide > section 3; tokens of such a project never expire), then asks YouTube which channel the
token belongs to and names it, so a wrong account is caught before anything is pushed.
Then every value goes to the repo with `gh secret set` (origin remote of this checkout, or --repo) and, for Meta AI,
the Meta AI check (Maintain workflow, task check-metaai) is started so the new cookies are tested on a runner. No value is printed.

When to run it: the failure issue or run log says "Meta AI cookies expired" / "Meta AI logged out" / "NotebookLM auth
failed - re-mint the master token" / YouTube "invalid_grant" (token revoked, or still one of the old 7-day tokens).

Needs: gh auth login                                                   (to push; or use --out)
       pip install playwright && playwright install chromium            (Meta AI; present with pipeline/metaai/requirements.txt)
       pip install "notebooklm-py[headless,browser]"                    (NotebookLM)
       pip install google-auth-oauthlib                                 (YouTube; present with pipeline/requirements.txt)
"""
import argparse
import json
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
META_URL = 'https://www.meta.ai/'
# same check pipeline/metaai/server.py uses to notice a logged-out tab
LOGGED_OUT_JS = "(() => !!document.querySelector('[data-testid=\"login-button\"]'))()"
TOKEN_FILE = Path.home() / '.notebooklm' / 'profiles' / 'default' / 'master_token.json'
YT_DIR = Path.home() / '.ai-yt-channel' / 'youtube'  # userN.json = client id + secret of that channel's Personal-mode project
YT_SCOPES = [
    'https://www.googleapis.com/auth/youtube.upload',
    'https://www.googleapis.com/auth/youtube',
    'https://www.googleapis.com/auth/youtube.force-ssl',   # the channel's comment under its own upload
    'https://www.googleapis.com/auth/yt-analytics.readonly',
    'https://www.googleapis.com/auth/yt-analytics-monetary.readonly',
]


def repo_from_origin():
    try:
        url = subprocess.run(['git', '-C', str(ROOT), 'remote', 'get-url', 'origin'], capture_output=True, text=True, check=True).stdout.strip()
    except (subprocess.CalledProcessError, FileNotFoundError):
        return ''
    m = re.search(r'[:/]([^/:]+/[^/]+?)(?:\.git)?/?$', url)
    return m.group(1) if m else ''


def gh_ready(repo):
    if not shutil.which('gh'):
        return 'gh CLI not found (winget install GitHub.cli, then gh auth login)'
    if subprocess.run(['gh', 'auth', 'status'], capture_output=True).returncode != 0:
        return 'gh is not signed in: run `gh auth login`'
    if not repo:
        return 'no GitHub repo found: pass --repo owner/name'
    return ''


def meta_cookies(browser, timeout):
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        raise SystemExit('playwright is not installed: pip install playwright && playwright install chromium')
    profile = Path.home() / '.ai-yt-channel' / 'meta-ai-profile'
    profile.mkdir(parents=True, exist_ok=True)
    opts = {'headless': False, 'viewport': {'width': 1180, 'height': 860}}
    if browser != 'chromium':
        opts['channel'] = browser
    with sync_playwright() as p:
        try:
            ctx = p.chromium.launch_persistent_context(str(profile), **opts)
        except Exception as e:  # browser binary missing
            raise SystemExit(f'could not start the browser ({e}); run `playwright install chromium` or pass --browser chrome / msedge')
        page = ctx.pages[0] if ctx.pages else ctx.new_page()
        page.goto(META_URL, wait_until='domcontentloaded')
        print('A browser window opened on meta.ai. Log in there (Facebook, Instagram or e-mail). It closes by itself once you are in.')
        deadline = time.time() + timeout
        jar = {}
        while time.time() < deadline:
            if page.is_closed():
                ctx.close()
                raise SystemExit('the browser window was closed before the login finished')
            jar = {c['name']: c['value'] for c in ctx.cookies(META_URL)}
            try:
                logged_out = page.evaluate(LOGGED_OUT_JS)
            except Exception:  # page is navigating
                logged_out = True
            if jar.get('datr') and jar.get('ecto_1_sess') and not logged_out:
                break
            time.sleep(2)
        else:
            ctx.close()
            raise SystemExit(f'no meta.ai login after {timeout} s; run again (the browser profile keeps what you typed)')
        time.sleep(2)  # let the post-login cookies settle
        jar = {c['name']: c['value'] for c in ctx.cookies(META_URL)}
        ctx.close()
    out = {'META_AI_DATR': jar['datr'], 'META_AI_ECTO_1_SESS': jar['ecto_1_sess']}
    if jar.get('abra_sess'):
        out['META_AI_ABRA_SESS'] = jar['abra_sess']
    print(f'meta.ai: logged in, {len(out)} cookies read')
    return out


def notebooklm_token(account, browser, fresh):
    exe = shutil.which('notebooklm')
    if not exe:
        raise SystemExit('notebooklm CLI not found: pip install "notebooklm-py[headless,browser]"')
    if not account and TOKEN_FILE.is_file():
        try:
            account = json.loads(TOKEN_FILE.read_text(encoding='utf-8')).get('email') or ''
        except (json.JSONDecodeError, OSError):
            account = ''
    while not account:
        account = input('Google account e-mail used for NotebookLM (the throwaway account): ').strip()
    cmd = [exe, 'login', '--master-token', '--account', account, '--browser', browser, '--force'] + (['--fresh'] if fresh else [])
    print(f'A browser window opens for Google: sign in as {account}. Saved by itself once the sign-in is detected.')
    if subprocess.call(cmd) != 0:
        raise SystemExit('notebooklm login failed (see the lines above); try again with --fresh to start a clean browser session')
    if not TOKEN_FILE.is_file():
        raise SystemExit(f'{TOKEN_FILE} was not written')
    data = json.loads(TOKEN_FILE.read_text(encoding='utf-8'))
    if not isinstance(data, dict) or not data.get('master_token'):
        raise SystemExit(f'{TOKEN_FILE} has no master_token; run again with --fresh')
    ok = subprocess.call([exe, 'auth', 'refresh', '--verify']) == 0
    print('notebooklm: token minted,', 'session check ok' if ok else 'session check FAILED (pushing anyway; the workflow preflight will show the error)')
    return {'NOTEBOOKLM_MASTER_TOKEN_JSON': json.dumps(data)}


def youtube_channel(creds):
    """Title of the channel the credentials belong to ('' when YouTube cannot be asked)."""
    try:
        from google.auth.transport.requests import AuthorizedSession
        r = AuthorizedSession(creds).get('https://www.googleapis.com/youtube/v3/channels', params={'part': 'snippet', 'mine': 'true'}, timeout=30)
        items = r.json().get('items') or []
        return items[0]['snippet']['title'] if items else ''
    except Exception:
        return ''


def youtube_token(user, client_id, client_secret):
    try:
        from google_auth_oauthlib.flow import InstalledAppFlow
    except ImportError:
        raise SystemExit('google-auth-oauthlib is not installed: pip install google-auth-oauthlib')
    saved = YT_DIR / f'user{user}.json'
    if saved.is_file() and not (client_id and client_secret):
        try:
            d = json.loads(saved.read_text(encoding='utf-8'))
        except (json.JSONDecodeError, OSError):
            d = {}
        client_id, client_secret = client_id or d.get('client_id', ''), client_secret or d.get('client_secret', '')
    if not (client_id and client_secret):
        raise SystemExit(f'channel {user} has no saved OAuth client yet: pass --client-id and --client-secret of its Personal-mode project once '
                         f'(docs > NotebookLM guide > section 3); they are kept in {saved} for later runs')
    cfg = {'installed': {'client_id': client_id, 'client_secret': client_secret,
                         'auth_uri': 'https://accounts.google.com/o/oauth2/auth',
                         'token_uri': 'https://oauth2.googleapis.com/token',
                         'redirect_uris': ['http://localhost']}}
    print(f'A browser window opens for Google: sign in as the account that owns channel {user} (the one that created its Personal-mode project) and allow.')
    creds = InstalledAppFlow.from_client_config(cfg, YT_SCOPES).run_local_server(port=0, access_type='offline', prompt='consent select_account')
    if not creds.refresh_token:
        raise SystemExit('Google returned no refresh token; run again and tick every permission')
    title = youtube_channel(creds)
    print(f'youtube: token minted for channel "{title}"' if title else 'youtube: token minted (channel title not readable; the first upload will tell)')
    YT_DIR.mkdir(parents=True, exist_ok=True)
    saved.write_text(json.dumps({'client_id': client_id, 'client_secret': client_secret, 'channel': title}), encoding='utf-8')
    return {f'YT_USER{user}_CLIENT_ID': client_id, f'YT_USER{user}_CLIENT_SECRET': client_secret, f'YT_USER{user}_REFRESH_TOKEN': creds.refresh_token}


def push(repo, values):
    failed = []
    for name, value in values.items():
        r = subprocess.run(['gh', 'secret', 'set', name, '--repo', repo], input=value, text=True, capture_output=True)
        print(f'{name} = {"set" if r.returncode == 0 else "FAILED: " + r.stderr.strip()}')
        if r.returncode != 0:
            failed.append(name)
    return failed


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0], epilog='Values are never printed.')
    ap.add_argument('--only', choices=['meta', 'notebooklm', 'youtube'], help='renew just one login (default: Meta AI + NotebookLM; YouTube only when asked, it needs --yt-user)')
    ap.add_argument('--account', default='', help='NotebookLM Google account e-mail (default: the one saved in master_token.json)')
    ap.add_argument('--fresh', action='store_true', help='NotebookLM: start a clean browser session (switch Google account)')
    ap.add_argument('--yt-user', type=int, metavar='N', help='YouTube: channel number n of the YT_USERn_* secrets (1-5)')
    ap.add_argument('--client-id', default='', help='YouTube: client id of that channel\'s Personal-mode project (needed once, then kept locally)')
    ap.add_argument('--client-secret', default='', help='YouTube: its client secret (needed once, then kept locally)')
    ap.add_argument('--browser', default='chromium', choices=['chromium', 'chrome', 'msedge'], help='browser for the logins (default: bundled Chromium)')
    ap.add_argument('--browser-timeout', type=int, default=300, help='seconds to wait for the meta.ai login')
    ap.add_argument('--repo', default='', help='owner/name (default: origin remote of this checkout)')
    ap.add_argument('--out', default='', help='write NAME=value lines to this file instead of pushing (then: setup.ps1 -Secrets FILE)')
    ap.add_argument('--no-check', action='store_true', help='do not start the Meta AI check after pushing Meta AI cookies')
    a = ap.parse_args()
    if a.only == 'youtube' and not (a.yt_user and 1 <= a.yt_user <= 5):
        ap.error('--only youtube needs --yt-user N (1-5): which YT_USERn_* secrets to renew')
    if a.yt_user and a.only != 'youtube':
        ap.error('--yt-user goes with --only youtube')

    repo = a.repo or repo_from_origin()
    if not a.out:
        problem = gh_ready(repo)
        if problem:
            raise SystemExit(problem + '\n(or rerun with --out secrets.env and push that file with setup.ps1 -Secrets secrets.env, or paste the values in Settings > Secrets)')

    values = {}
    if a.only in (None, 'meta'):
        values.update(meta_cookies(a.browser, a.browser_timeout))
    if a.only in (None, 'notebooklm'):
        values.update(notebooklm_token(a.account, a.browser, a.fresh))
    if a.only == 'youtube':
        values.update(youtube_token(a.yt_user, a.client_id, a.client_secret))

    if a.out:
        Path(a.out).write_text(''.join(f'{k}={v}\n' for k, v in values.items()), encoding='utf-8')
        print(f'wrote {len(values)} values to {a.out} (git-ignored when named secrets.env); push with: setup.ps1 -Secrets {a.out}  |  then delete the file')
        return

    print(f'pushing to {repo}:')
    failed = push(repo, values)
    if failed:
        raise SystemExit(f'{len(failed)} secret(s) not set: {", ".join(failed)}')
    if 'META_AI_DATR' in values and not a.no_check:
        r = subprocess.run(['gh', 'workflow', 'run', 'maintain.yml', '--repo', repo, '-f', 'task=check-metaai'], capture_output=True, text=True)
        print('Meta AI check (Maintain, task check-metaai):', 'started, see https://github.com/%s/actions/workflows/maintain.yml' % repo if r.returncode == 0 else 'not started: ' + r.stderr.strip())
    if 'NOTEBOOKLM_MASTER_TOKEN_JSON' in values:
        print('NotebookLM: the next "Generate - NotebookLM fact short" run checks the token in its first job.')
    if a.only == 'youtube':
        print(f'YouTube: channel {a.yt_user} uploads with the new token from the next run on; to test now, run "Upload - YouTube / Instagram" on a folder of the videos branch with platforms=youtube.')
    print('done')


if __name__ == '__main__':
    main()
