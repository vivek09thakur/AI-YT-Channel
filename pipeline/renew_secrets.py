#!/usr/bin/env python3
"""Renew the two logins the pipeline cannot renew by itself, in one run on your PC (not in CI).

  Meta AI cookies    META_AI_DATR, META_AI_ECTO_1_SESS (+ META_AI_ABRA_SESS when present) -> fact + mythology videos, Meta-written notes
  NotebookLM token   NOTEBOOKLM_MASTER_TOKEN_JSON                                        -> NotebookLM fact short

    python pipeline/renew_secrets.py                                   # both; NotebookLM reuses the saved account e-mail
    python pipeline/renew_secrets.py --only meta
    python pipeline/renew_secrets.py --only notebooklm --account throwaway@gmail.com
    python pipeline/renew_secrets.py --out secrets.env                 # do not push: write NAME=value lines for setup.ps1 -Secrets

Meta AI: opens a browser window on meta.ai with its own profile (~/.ai-yt-channel/meta-ai-profile), waits until you are
logged in, reads the cookies and closes the window. After the first login the profile usually still is logged in, so a
later run needs no typing at all.
NotebookLM: runs `notebooklm login --master-token --account EMAIL` (a browser window for the Google sign-in; saved on
its own), checks the token, then flattens ~/.notebooklm/profiles/default/master_token.json to ONE line (a multi-line
secret makes GitHub mask "{" and "}" and silently drop job outputs).
Then every value goes to the repo with `gh secret set` (origin remote of this checkout, or --repo) and, for Meta AI,
the "Check - Quotas and Meta AI" workflow is started so the new cookies are tested on a runner. No value is printed.

When to run it: the failure issue or run log says "Meta AI cookies expired" / "Meta AI logged out" / "NotebookLM auth
failed - re-mint the master token". YouTube tokens are a different script: pipeline/notebooklm/yt_get_refresh_token.py.

Needs: gh auth login                                                   (to push; or use --out)
       pip install playwright && playwright install chromium            (Meta AI; present with pipeline/metaai/requirements.txt)
       pip install "notebooklm-py[headless,browser]"                    (NotebookLM)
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
    ap.add_argument('--only', choices=['meta', 'notebooklm'], help='renew just one of the two (default: both)')
    ap.add_argument('--account', default='', help='NotebookLM Google account e-mail (default: the one saved in master_token.json)')
    ap.add_argument('--fresh', action='store_true', help='NotebookLM: start a clean browser session (switch Google account)')
    ap.add_argument('--browser', default='chromium', choices=['chromium', 'chrome', 'msedge'], help='browser for the logins (default: bundled Chromium)')
    ap.add_argument('--browser-timeout', type=int, default=300, help='seconds to wait for the meta.ai login')
    ap.add_argument('--repo', default='', help='owner/name (default: origin remote of this checkout)')
    ap.add_argument('--out', default='', help='write NAME=value lines to this file instead of pushing (then: setup.ps1 -Secrets FILE)')
    ap.add_argument('--no-check', action='store_true', help='do not start the Check workflow after pushing Meta AI cookies')
    a = ap.parse_args()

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

    if a.out:
        Path(a.out).write_text(''.join(f'{k}={v}\n' for k, v in values.items()), encoding='utf-8')
        print(f'wrote {len(values)} values to {a.out} (git-ignored when named secrets.env); push with: setup.ps1 -Secrets {a.out}  |  then delete the file')
        return

    print(f'pushing to {repo}:')
    failed = push(repo, values)
    if failed:
        raise SystemExit(f'{len(failed)} secret(s) not set: {", ".join(failed)}')
    if 'META_AI_DATR' in values and not a.no_check:
        r = subprocess.run(['gh', 'workflow', 'run', 'check.yml', '--repo', repo, '-f', 'what=metaai'], capture_output=True, text=True)
        print('Check - Quotas and Meta AI:', 'started, see https://github.com/%s/actions/workflows/check.yml' % repo if r.returncode == 0 else 'not started: ' + r.stderr.strip())
    if 'NOTEBOOKLM_MASTER_TOKEN_JSON' in values:
        print('NotebookLM: the next "Generate - NotebookLM fact short" run checks the token in its first job.')
    print('done')


if __name__ == '__main__':
    main()
