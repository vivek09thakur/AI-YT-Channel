#!/usr/bin/env python3
"""Watch job of the Maintain workflow (task secrets): check every login the pipeline depends on that can
expire and publish what has to be renewed, when, and how, as one small JSON feed (status/secrets.json on the videos
branch). GWUA (the Google-Workspace-Update-Automation Apps Script) reads the feed and puts the items into the morning
brief / Chat with the renewal steps; anything else can read it too. Values never leave the run: the feed carries names,
states, dates and instructions only.

What is checked, and how
  IG_USERn_TOKEN               Graph API debug_token: exact expiry (and the 90-day data-access expiry), asked with the
                               app token when the optional secrets META_APP_ID + META_APP_SECRET are set (a token asking
                               about itself is only answered for a login that owns or develops the app). Otherwise the
                               ledger of the extend job that ran just before (status/
                               instagram.json on the videos branch: that job identifies every token daily, swaps
                               a 60-day Facebook user token for the connected Page token, which has no expiry date,
                               refreshes an Instagram-login token, and records what Meta answered) when the ledger is
                               newer than the current value, else it is estimated: 60 days after the value last changed
                               (the watcher keeps a salted fingerprint in its private state to notice a change). Either
                               way the token is probed for life.
  YT_USERn_REFRESH_TOKEN       one token refresh. Personal-mode tokens do not expire, and the daily refresh counts as
                               use, so Google's six-months-unused rule never applies either.
  META_AI_DATR + ECTO_1_SESS   no cheap probe exists (meta.ai needs a browser), so the latest finished run of each
                               workflow that uses the cookies (of Maintain: its latest notes or check run) is the evidence: a
                               failed step whose log says the cookies
                               expired = expired; otherwise the last green run is the last proof they work.
  NOTEBOOKLM_MASTER_TOKEN_JSON `notebooklm auth check --test` when notebooklm-py is installed (the workflow installs
                               it), else the same run evidence from the NotebookLM workflow.
  BILLING_TOKEN                GitHub answers every call with the token's expiry header.
  SECRETS_WRITE_TOKEN          the same header; this is the fine-grained token the extend job writes with.
  VERCEL_TOKEN                 Vercel's tokens/current call has expiresAt.

Feed (--out):
  {"generated_at", "repo", "warn_days", "items": [{"id", "kind", "name", "label", "used_by", "state", "expires_on",
   "days_left", "estimated", "since", "since_approx", "last_ok", "detail", "renew": {"summary", "steps", "command", "docs"}}]}
  state: ok | expiring (expires_on within warn_days) | expired | unknown (could not be checked this time)

Private state (--state; the workflow keeps it in the Actions cache, never on a branch): a random salt, 12-hex salted
fingerprints per value (to date a change), first / last ok dates. --seed NAME=YYYY-MM-DD tells a first run when a
value was set (the dates GitHub shows under Settings > Secrets), so the estimates start right.

    python pipeline/secret_watch.py --out status/secrets.json --state .watch/state.json --repo owner/repo
    python pipeline/secret_watch.py --out - --no-evidence            # local look, GitHub runs not consulted

Exit code 0 unless the feed could not be written: the feed itself carries the bad news.
"""
import argparse
import base64
import datetime as dt
import hashlib
import json
import os
import re
import secrets
import shutil
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / 'notebooklm'))
import upload_accounts as ua  # noqa: E402  accounts() + the two token probes the precheck uses

TODAY = dt.datetime.now(dt.timezone.utc).date()
DOCS = 'https://ai-yt-channel-dashboard.vercel.app/docs'
IG_TOKEN_DAYS = 60          # long-lived Instagram tokens
STALE_UNKNOWN_DAYS = 3      # "unknown" is only reported when nothing proved the login alive for this long
LOG_LIMIT = 4 * 1024 * 1024

# the predefined renewal notes; {name} {label} {n} {command} {docs} are filled per item
TEMPLATES = {
    'instagram': {
        'summary': 'Generate a new long-lived token for {label} and update the secret {name}.',
        'steps': [
            'developers.facebook.com > your app > Instagram > API setup (with Instagram login, or with Facebook login) '
            '> Generate access tokens: Generate token next to {label}, log in as that account, Allow, copy the token',
            'With Facebook login, tick pages_show_list and the Facebook Page connected to {label} as well: that is what '
            'lets the daily extender swap the 60-day token for the Page token, which has no expiry date',
            'GitHub > the repo > Settings > Secrets and variables > Actions > {name} > Update, paste the token',
            'Check: run "Upload - YouTube / Instagram" by hand with platforms=instagram, or wait for the next daily run '
            '(its precheck tries the token first)',
            'From then on the extend job of "Maintain" (task secrets, daily 6:05 am IST) keeps '
            'it alive: a Facebook-login user token is swapped once for the connected Page token (no expiry date), an '
            'Instagram-login token is refreshed before it can expire; make sure its latest run is green (a warning '
            '"Check-only" in its summary = the secret SECRETS_WRITE_TOKEN is missing)',
        ],
        'command': '',
        'docs': '{docs}/notebooklm#2-instagram-upload-optional',
    },
    'youtube': {
        'summary': 'Mint a new refresh token for {label}; one command, Google sign-in as that channel, it pushes the secrets.',
        'steps': [
            'On your PC, in the repo checkout: {command}',
            'Sign in as the Google account of {label} in the window that opens and allow',
            'The command names the channel it got a token for and pushes {name} with the client id and secret',
        ],
        'command': 'python pipeline/renew_secrets.py --only youtube --yt-user {n}',
        'docs': '{docs}/notebooklm#3-youtube-upload-optional',
    },
    'meta_ai': {
        'summary': 'Log in to meta.ai once on your PC; the command reads the cookies and pushes them.',
        'steps': [
            'On your PC, in the repo checkout: {command}',
            'Log in to meta.ai in the window that opens (Facebook or Instagram login)',
            'The command pushes META_AI_DATR and META_AI_ECTO_1_SESS and starts the Meta AI check ("Maintain", task check-metaai) to test them',
        ],
        'command': 'python pipeline/renew_secrets.py --only meta',
        'docs': '{docs}#when-a-login-dies-1-command',
    },
    'notebooklm': {
        'summary': 'Re-mint the NotebookLM master token on your PC; the command pushes it.',
        'steps': [
            'On your PC, in the repo checkout: {command}',
            'Sign in as the NotebookLM Google account in the window that opens',
            'The next "Generate - NotebookLM fact short" run checks the token in its first job',
        ],
        'command': 'python pipeline/renew_secrets.py --only notebooklm',
        'docs': '{docs}#when-a-login-dies-1-command',
    },
    'github_pat': {
        'summary': 'Make a new fine-grained GitHub token (Account permissions > Plan: Read-only) and update {name}.',
        'steps': [
            'github.com > Settings > Developer settings > Fine-grained tokens > the token > Regenerate, or Generate new '
            'token with Account permissions > Plan: Read-only (expiry up to 1 year)',
            'GitHub > the repo > Settings > Secrets and variables > Actions > {name} > Update',
            'Without it the pre-run check only skips the runner-minutes guard, videos still run',
        ],
        'command': '',
        'docs': '{docs}#all-secrets-and-variables',
    },
    'github_pat_secrets': {
        'summary': 'Make a new fine-grained GitHub token (this repo only, Secrets: Read and write) and update {name}.',
        'steps': [
            'github.com > Settings > Developer settings > Fine-grained tokens > the token > Regenerate, or Generate new '
            'token: Only select repositories = this repo, Repository permissions > Secrets: Read and write (expiry up to 1 year)',
            'GitHub > the repo > Settings > Secrets and variables > Actions > {name} > Update',
            'Check: run "Maintain" by hand (task = secrets-extend); without this token '
            'the extend job only probes (warning "Check-only") and the Instagram tokens have to be renewed by hand every '
            '60 days again',
        ],
        'command': '',
        'docs': '{docs}#instagram-tokens-that-renew-themselves',
    },
    'vercel': {
        'summary': 'Create a new Vercel token and update {name}; only the dashboard deploy uses it.',
        'steps': [
            'vercel.com > Account settings > Tokens > Create, scoped to the team that owns the dashboard project',
            'GitHub > the repo > Settings > Secrets and variables > Actions > {name} > Update',
            'Check: run "Maintain" by hand (task = deploy)',
        ],
        'command': '',
        'docs': '{docs}#all-secrets-and-variables',
    },
}

# workflows whose latest run is the evidence for logins without a cheap probe, and what their logs say when it died.
# Maintain runs many tasks and names each run after its task: only the ones that open meta.ai count, so a green
# deploy or slots run is not taken as proof that the cookies work. (file, pattern the run's title must match in full)
EVIDENCE = {
    'meta_ai': (['generate-fact-video.yml', 'generate-mythology-video.yml', ('maintain.yml', r'notes|check|check-metaai')],
                re.compile(r'Meta AI cookies expired|logged-out page|Meta AI logged out|cookies expired or meta\.ai blocks', re.I)),
    'notebooklm': (['generate-notebooklm-short.yml'], re.compile(r'NotebookLM auth failed', re.I)),
}


def env(k):
    return (os.environ.get(k) or '').strip()


def secret_of(platform, acc):
    """-> (secret name that holds the account's token, user number or '') for a userN / jsonN / default account."""
    m = re.fullmatch(r'user(\d+)', acc['name'])
    prefix, suffix, legacy, json_var = {'instagram': ('IG_USER', 'TOKEN', 'IG_ACCESS_TOKEN', 'IG_ACCOUNTS_JSON'),
                                        'youtube': ('YT_USER', 'REFRESH_TOKEN', 'YT_REFRESH_TOKEN', 'YT_ACCOUNTS_JSON')}[platform]
    if m:
        return f'{prefix}{m.group(1)}_{suffix}', m.group(1)
    return (json_var if acc['name'].startswith('json') else legacy), ''


def iso(d):
    return d.isoformat() if d else None


def parse_day(s):
    try:
        return dt.date.fromisoformat(str(s)[:10])
    except ValueError:
        return None


def from_epoch(sec):
    try:
        sec = int(sec)
    except (TypeError, ValueError):
        return None
    return dt.datetime.fromtimestamp(sec, dt.timezone.utc).date() if sec > 0 else None


def http(req, timeout=25):
    """-> (status, headers, body bytes); network trouble -> (0, {}, b'')."""
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, dict(r.headers), r.read(LOG_LIMIT)
    except urllib.error.HTTPError as e:
        return e.code, dict(e.headers), e.read(LOG_LIMIT)
    except (urllib.error.URLError, OSError, ValueError):
        return 0, {}, b''


def http_json(req, timeout=25):
    status, headers, body = http(req, timeout)
    try:
        data = json.loads(body.decode('utf-8', 'replace') or '{}')
    except ValueError:
        data = {}
    return status, headers, data if isinstance(data, (dict, list)) else {}


# ---------------------------------------------------------------- private state: fingerprints and ok dates
class State:
    def __init__(self, path, seeds):
        self.path = Path(path) if path else None
        self.data = {'salt': '', 'items': {}}
        if self.path and self.path.is_file():
            try:
                self.data = json.loads(self.path.read_text(encoding='utf-8'))
            except (ValueError, OSError):
                pass
        self.data.setdefault('items', {})
        if not self.data.get('salt'):
            self.data['salt'] = secrets.token_hex(16)
        self.seeds = seeds

    def item(self, key):
        return self.data['items'].setdefault(key, {})

    def since(self, key, value, seed_name=None):
        """Date since when this value is unchanged (first sight: the seed date, else today marked approximate)."""
        it = self.item(key)
        fp = hashlib.sha256((self.data['salt'] + value).encode('utf-8')).hexdigest()[:12] if value else ''
        if it.get('fp') != fp:
            seeded = self.seeds.get(seed_name or key) if not it.get('fp') else None
            it.update({'fp': fp, 'since': iso(seeded or TODAY), 'since_approx': not seeded, 'first_ok': None})
        return parse_day(it.get('since')), bool(it.get('since_approx'))

    def mark(self, key, state, day=None):
        it = self.item(key)
        if state in ('ok', 'expiring'):
            it['last_ok'] = iso(day or TODAY)
            if not it.get('first_ok'):
                it['first_ok'] = iso(TODAY)
        elif state == 'expired':
            it['first_ok'] = None
        it['last_state'] = state
        return parse_day(it.get('last_ok'))

    def save(self):
        if not self.path:
            return
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(json.dumps(self.data, indent=1), encoding='utf-8')
        try:
            os.chmod(self.path, 0o600)
        except OSError:
            pass


# ---------------------------------------------------------------- GitHub run evidence
class Evidence:
    def __init__(self, repo, token, enabled=True):
        self.repo, self.token, self.enabled = repo, token, enabled and bool(repo and token)
        self.cache = {}

    def api(self, path, raw=False):
        req = urllib.request.Request('https://api.github.com' + path, headers={
            'Authorization': f'Bearer {self.token}', 'Accept': 'application/vnd.github+json', 'X-GitHub-Api-Version': '2022-11-28'})
        if not raw:
            status, _, data = http_json(req)
            return data if status == 200 else None
        # job logs answer with a redirect to a signed URL that must be fetched WITHOUT the GitHub token
        class NoRedirect(urllib.request.HTTPRedirectHandler):
            def redirect_request(self, *a, **k):
                return None
        try:
            with urllib.request.build_opener(NoRedirect).open(req, timeout=25) as r:
                return r.read(LOG_LIMIT).decode('utf-8', 'replace')
        except urllib.error.HTTPError as e:
            if e.code in (301, 302, 303, 307) and e.headers.get('Location'):
                status, _, body = http(urllib.request.Request(e.headers['Location']), timeout=60)
                return body.decode('utf-8', 'replace') if status == 200 else ''
        except (urllib.error.URLError, OSError):
            pass
        return ''

    def latest_run(self, workflow):
        """Latest finished run that ended green or red (cancelled / skipped runs prove nothing). `workflow` is a file
        name, or (file name, title pattern) for a workflow of which only the runs with such a title count."""
        if workflow in self.cache:
            return self.cache[workflow]
        file, title = workflow if isinstance(workflow, tuple) else (workflow, None)
        data = self.api(f'/repos/{self.repo}/actions/workflows/{file}/runs?status=completed&per_page={60 if title else 6}') or {}
        run = next((r for r in data.get('workflow_runs', []) if r.get('conclusion') in ('success', 'failure')
                    and (not title or re.fullmatch(title, r.get('display_title') or ''))), None)
        self.cache[workflow] = run
        return run

    def failure_text(self, run):
        """Error / warning annotations of every job plus the log of the failed jobs, one string."""
        jobs = (self.api(f"/repos/{self.repo}/actions/runs/{run['id']}/jobs?per_page=50") or {}).get('jobs', [])
        parts = []
        for j in jobs:
            notes = self.api(f"/repos/{self.repo}/check-runs/{j['id']}/annotations") or []
            parts += [str(a.get('message', '')) for a in notes if isinstance(a, dict) and a.get('annotation_level') in ('failure', 'warning')]
            if j.get('conclusion') == 'failure':
                parts.append(self.api(f"/repos/{self.repo}/actions/jobs/{j['id']}/logs", raw=True))
        return '\n'.join(parts)

    def check(self, kind):
        """-> (state, last_ok date, detail). unknown when the API is off or nothing ran yet."""
        if not self.enabled:
            return 'unknown', None, 'GitHub runs not consulted'
        workflows, pattern = EVIDENCE[kind]
        last_ok, hits = None, []
        for wf in workflows:
            run = self.latest_run(wf)
            if not run:
                continue
            day = parse_day(run.get('updated_at'))
            text = self.failure_text(run)
            m = pattern.search(text)
            if m:
                hits.append((day, run.get('name') or str(wf), run.get('html_url', ''), m.group(0)))
            elif run.get('conclusion') == 'success' and day and (not last_ok or day > last_ok):
                last_ok = day
        if hits:
            hits.sort(key=lambda h: h[0] or dt.date.min, reverse=True)
            day, name, url, what = hits[0]
            if not last_ok or (day and day >= last_ok):
                return 'expired', last_ok, f'{name} on {iso(day)} said "{what}" ({url})'
        if last_ok:
            return 'ok', last_ok, f'last proven working by a green run on {iso(last_ok)}'
        return 'unknown', None, 'no finished run to learn from yet'


# ---------------------------------------------------------------- the checks
def app_token():
    """META_APP_ID|META_APP_SECRET when both optional secrets are set: debug_token then answers for every token of
    that app instead of only for a login that owns or develops it."""
    i, s = (os.environ.get('META_APP_ID') or '').strip(), (os.environ.get('META_APP_SECRET') or '').strip()
    return f'{i}|{s}' if i and s else ''


def ig_check(acc):
    """-> (state, expires_on, estimated, since from the platform or None, detail)"""
    tok = acc['access_token']
    for asker in (app_token(), tok):
        if not asker:
            continue
        q = urllib.parse.urlencode({'input_token': tok, 'access_token': asker})
        status, _, body = http_json(urllib.request.Request(f'https://graph.facebook.com/v21.0/debug_token?{q}'))
        data = body.get('data') if status == 200 and isinstance(body, dict) else None
        if not (isinstance(data, dict) and 'is_valid' in data):
            continue
        if not data.get('is_valid'):
            if asker == tok:
                return 'expired', None, False, None, 'Graph API says the token is no longer valid'
            continue  # the app token says "not mine" (another app's token, or dead): the probe below decides
        ends = [(from_epoch(data.get('expires_at')), 'token'), (from_epoch(data.get('data_access_expires_at')), 'data access')]
        ends = [e for e in ends if e[0]]
        if not ends:
            return 'ok', None, False, from_epoch(data.get('issued_at')), 'token without an expiry date'
        day, what = min(ends)
        return 'ok', day, False, from_epoch(data.get('issued_at')), f'{what} expires {iso(day)}' + (' (log in again on the Meta app to extend data access)' if what == 'data access' else '')
    state, detail = ua.probe_instagram(acc)
    if state == 'dead':
        return 'expired', None, False, None, f'rejected by Instagram ({detail})'
    if state == 'unknown':
        return 'unknown', None, False, None, f'could not reach Instagram ({detail})'
    hint = '' if app_token() else '; the secrets META_APP_ID + META_APP_SECRET of the Meta app would make it'
    return 'ok', None, True, None, f'no exact date from Meta (debug_token did not answer this token{hint}); a long-lived token lives 60 days from the day it was made'


IG_LEDGER = 'status/instagram.json'
IG_EXTENDER = 'the secrets task of Maintain (extend job)'


def ig_ledger(ev):
    """{item id: ledger item} from the extender's ledger on the videos branch, {} when there is none."""
    if not ev.enabled:
        return {}
    data = ev.api(f'/repos/{ev.repo}/contents/{IG_LEDGER}?ref=videos') or {}
    try:
        text = base64.b64decode(data.get('content') or '').decode('utf-8', 'replace')
        items = json.loads(text).get('items', []) if text else []
    except (ValueError, TypeError):
        items = []
    return {i['id']: i for i in items if isinstance(i, dict) and i.get('id')}


def ig_from_ledger(entry, since):
    """What the extender knows about the value the watcher is looking at. -> (day or None, detail) or None.
    None for a day means the token has no expiry date (a Page token). Only counts when the extender saw the value no
    earlier than the watcher first did: a token replaced by hand after the extender's run makes `since` newer, and the
    estimate is used until the next run."""
    state = entry.get('state') if entry else None
    if state not in ('permanent', 'extended', 'unchanged', 'unsupported'):
        return None
    checked = parse_day(entry.get('checked_on'))
    if not checked or (since and checked < since):
        return None
    if state == 'permanent':
        return None, f'no expiry date (a Page token), as {IG_EXTENDER} confirmed on {iso(checked)}; it is probed every day'
    day = parse_day(entry.get('expires_on'))
    if not day:
        return None
    if state == 'extended':
        return day, f'refreshed by {IG_EXTENDER} on {iso(checked)}; Meta dated the new token to {iso(day)}'
    return day, f'checked by {IG_EXTENDER} on {iso(checked)}; Meta dates it to {iso(day)}'


def yt_check(acc):
    state, detail = ua.probe_youtube(acc)
    if state == 'ok':
        return 'ok', 'token refresh works (Personal-mode tokens have no expiry; the daily refresh keeps them in use)'
    if state == 'dead':
        return 'expired', f'Google rejected the refresh token ({detail})'
    return 'unknown', f'could not reach Google ({detail})'


def github_pat_check(token):
    req = urllib.request.Request('https://api.github.com/user', headers={'Authorization': f'Bearer {token}', 'User-Agent': 'secret-watch'})
    status, headers, _ = http(req)
    if status == 401:
        return 'expired', None, 'GitHub rejects the token (expired or revoked)'
    if status != 200:
        return 'unknown', None, f'GitHub answered HTTP {status}'
    raw = next((v for k, v in headers.items() if k.lower() == 'github-authentication-token-expiration'), '')
    day = parse_day(raw)
    return 'ok', day, f'expires {iso(day)}' if day else 'token without an expiry date'


def vercel_check(token):
    req = urllib.request.Request('https://api.vercel.com/v5/user/tokens/current', headers={'Authorization': f'Bearer {token}'})
    status, _, data = http_json(req)
    if status in (401, 403):
        return 'expired', None, 'Vercel rejects the token (expired or revoked)'
    if status != 200 or not isinstance(data, dict):
        return 'unknown', None, f'Vercel answered HTTP {status}'
    ms = (data.get('token') or {}).get('expiresAt')
    day = from_epoch(int(ms) // 1000) if ms else None
    return 'ok', day, f'expires {iso(day)}' if day else 'token without an expiry date'


def notebooklm_check(raw_json, evidence):
    if not shutil.which('notebooklm'):
        return evidence.check('notebooklm')
    home = Path.home() / '.notebooklm' / 'profiles' / 'default'
    try:
        home.mkdir(parents=True, exist_ok=True)
        f = home / 'master_token.json'
        f.write_text(raw_json, encoding='utf-8')
        os.chmod(f, 0o600)
        run = lambda *a: subprocess.run(['notebooklm', *a], capture_output=True, text=True, timeout=180)  # noqa: E731
        if run('login', '--master-token-refresh').returncode != 0:
            run('auth', 'refresh', '--verify')
        out = run('auth', 'check', '--test', '--json')
        m = re.search(r'\{.*\}', out.stdout or '', re.S)
        status = json.loads(m.group(0)).get('status') if m else ''
    except (OSError, subprocess.SubprocessError, ValueError) as e:
        return 'unknown', None, f'notebooklm check did not run ({type(e).__name__})'
    if status == 'ok':
        return 'ok', TODAY, 'notebooklm auth check --test passed'
    return 'expired', None, f'notebooklm auth check --test: {status or "failed"} (re-mint the master token)'


# ---------------------------------------------------------------- feed assembly
def renew(kind, docs, **fmt):
    t = TEMPLATES[kind]
    fmt = {'docs': docs, **fmt}
    fmt['command'] = t['command'].format(**fmt)
    return {'summary': t['summary'].format(**fmt), 'steps': [s.format(**fmt) for s in t['steps']],
            'command': fmt['command'], 'docs': t['docs'].format(**fmt)}


def finish(item, state, expires_on, warn_days, st, key, last_ok=None):
    item['days_left'] = (expires_on - TODAY).days if expires_on else None
    if expires_on and state == 'ok':
        left = item['days_left']
        state = 'expired' if left < 0 else 'expiring' if left <= warn_days else 'ok'
    item['state'] = state
    item['expires_on'] = iso(expires_on)
    item['last_ok'] = iso(st.mark(key, state, last_ok))
    if state == 'unknown':
        # a hiccup right after a proof is not worth a reminder; days without proof are
        last = parse_day(item['last_ok'])
        item['unknown_days'] = (TODAY - last).days if last else STALE_UNKNOWN_DAYS
    return item


def build(args):
    seeds = {}
    for s in args.seed or []:
        if '=' in s and parse_day(s.split('=', 1)[1]):
            seeds[s.split('=', 1)[0].strip()] = parse_day(s.split('=', 1)[1])
    st = State(args.state, seeds)
    ev = Evidence(args.repo, env('GITHUB_TOKEN'), enabled=not args.no_evidence)
    items = []
    accounts = ua.accounts()
    ledger = ig_ledger(ev) if accounts['instagram'] else {}

    for acc in accounts['instagram']:
        name, n = secret_of('instagram', acc)
        key = f'instagram/{acc["name"]}'
        since, approx = st.since(key, acc['access_token'], seed_name=name)
        state, day, estimated, issued, detail = ig_check(acc)
        if issued:
            since, approx = issued, False
        exact = ig_from_ledger(ledger.get(key), since) if estimated else None
        if exact:
            day, detail = exact[0], exact[1]
            estimated = False
        elif estimated and since:
            day = since + dt.timedelta(days=IG_TOKEN_DAYS)
            detail += f'; set {"about " if approx else ""}{iso(since)}, so it ends around {iso(day)}'
            if ledger:
                detail += f' (the ledger of {IG_EXTENDER} does not date this value yet)'
        item = {'id': key, 'kind': 'instagram', 'name': name, 'label': f'Instagram token of {acc["label"]}',
                'used_by': f'every Instagram upload of {acc["label"]}', 'estimated': estimated, 'since': iso(since), 'since_approx': approx,
                'detail': detail, 'renew': renew('instagram', args.docs, name=name, label=acc['label'], n=n)}
        items.append(finish(item, state, day, args.warn_days, st, key))

    for acc in accounts['youtube']:
        name, n = secret_of('youtube', acc)
        key = f'youtube/{acc["name"]}'
        since, approx = st.since(key, acc['refresh_token'], seed_name=name)
        state, detail = yt_check(acc)
        item = {'id': key, 'kind': 'youtube', 'name': name, 'label': f'YouTube token of {acc["label"]}',
                'used_by': f'every YouTube upload of {acc["label"]} and its analytics', 'estimated': False, 'since': iso(since),
                'since_approx': approx, 'detail': detail, 'renew': renew('youtube', args.docs, name=name, label=acc['label'], n=n or 'N')}
        items.append(finish(item, state, None, args.warn_days, st, key))

    if env('META_AI_DATR') and env('META_AI_ECTO_1_SESS'):
        name = 'META_AI_ECTO_1_SESS'
        since, approx = st.since(name, env('META_AI_DATR') + '|' + env(name))
        state, last_ok, detail = ev.check('meta_ai')
        item = {'id': 'meta_ai', 'kind': 'meta_ai', 'name': 'META_AI_DATR + META_AI_ECTO_1_SESS', 'label': 'Meta AI login (meta.ai cookies)',
                'used_by': 'fact video, mythology video, audience notes', 'estimated': False, 'since': iso(since), 'since_approx': approx,
                'detail': detail + (f'; cookies unchanged since {"about " if approx else ""}{iso(since)}' if since else ''),
                'renew': renew('meta_ai', args.docs, name=name, label='meta.ai', n='')}
        items.append(finish(item, state, None, args.warn_days, st, name, last_ok))

    if env('NOTEBOOKLM_MASTER_TOKEN_JSON'):
        name = 'NOTEBOOKLM_MASTER_TOKEN_JSON'
        since, approx = st.since(name, env(name))
        state, last_ok, detail = notebooklm_check(env(name), ev)
        item = {'id': 'notebooklm', 'kind': 'notebooklm', 'name': name, 'label': 'NotebookLM login (master token)',
                'used_by': 'NotebookLM fact short', 'estimated': False, 'since': iso(since), 'since_approx': approx,
                'detail': detail + (f'; token unchanged since {"about " if approx else ""}{iso(since)}' if since else ''),
                'renew': renew('notebooklm', args.docs, name=name, label='NotebookLM', n='')}
        items.append(finish(item, state, None, args.warn_days, st, name, last_ok))

    if env('BILLING_TOKEN'):
        name = 'BILLING_TOKEN'
        since, approx = st.since(name, env(name))
        state, day, detail = github_pat_check(env(name))
        item = {'id': 'billing_token', 'kind': 'github_pat', 'name': name, 'label': 'GitHub token for the runner-minutes guard',
                'used_by': 'pre-run check of the story and stickman workflows', 'estimated': False, 'since': iso(since), 'since_approx': approx,
                'detail': detail, 'renew': renew('github_pat', args.docs, name=name, label='GitHub', n='')}
        items.append(finish(item, state, day, args.warn_days, st, name))

    if env('SECRETS_WRITE_TOKEN'):
        name = 'SECRETS_WRITE_TOKEN'
        since, approx = st.since(name, env(name))
        state, day, detail = github_pat_check(env(name))
        item = {'id': 'secrets_write_token', 'kind': 'github_pat', 'name': name, 'label': 'GitHub token that writes the refreshed Instagram tokens',
                'used_by': f'{IG_EXTENDER} (daily)', 'estimated': False, 'since': iso(since), 'since_approx': approx,
                'detail': detail, 'renew': renew('github_pat_secrets', args.docs, name=name, label='GitHub', n='')}
        items.append(finish(item, state, day, args.warn_days, st, name))

    if env('VERCEL_TOKEN'):
        name = 'VERCEL_TOKEN'
        since, approx = st.since(name, env(name))
        state, day, detail = vercel_check(env(name))
        item = {'id': 'vercel_token', 'kind': 'vercel', 'name': name, 'label': 'Vercel token for the dashboard deploy',
                'used_by': 'Maintain workflow, deploy task', 'estimated': False, 'since': iso(since), 'since_approx': approx,
                'detail': detail, 'renew': renew('vercel', args.docs, name=name, label='Vercel', n='')}
        items.append(finish(item, state, day, args.warn_days, st, name))

    st.save()
    order = {'expired': 0, 'expiring': 1, 'unknown': 2, 'ok': 3}
    items.sort(key=lambda i: (order[i['state']], i.get('days_left') if i.get('days_left') is not None else 10 ** 6, i['id']))
    return {'generated_at': dt.datetime.now(dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'), 'repo': args.repo or '',
            'warn_days': args.warn_days, 'items': items}


def summary(feed):
    lines = ['## Expiring secrets', '', f'{len(feed["items"])} logins checked, warning {feed["warn_days"]} days ahead.', '',
             '| State | Login | Secret | Expires | Note |', '|---|---|---|---|---|']
    for i in feed['items']:
        when = (('about ' if i.get('estimated') else '') + i['expires_on'] + f' ({i["days_left"]} days)') if i.get('expires_on') else '-'
        lines.append(f"| {i['state']} | {i['label']} | `{i['name']}` | {when} | {i['detail'][:160]} |")
    todo = [i for i in feed['items'] if i['state'] in ('expired', 'expiring')]
    if todo:
        lines += ['', '### To renew', '']
        for i in todo:
            lines.append(f"- **{i['label']}**: {i['renew']['summary']}" + (f" `{i['renew']['command']}`" if i['renew']['command'] else '') + f" ([guide]({i['renew']['docs']}))")
    return '\n'.join(lines) + '\n'


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--out', default='status/secrets.json', help='feed file, or - for stdout')
    ap.add_argument('--state', default='', help='private state file (fingerprints, ok dates); empty = remember nothing')
    ap.add_argument('--repo', default=env('GITHUB_REPOSITORY'), help='owner/repo whose runs are the evidence for Meta AI / NotebookLM')
    ap.add_argument('--docs', default=DOCS, help='base URL of the docs the renewal notes link to')
    ap.add_argument('--warn-days', type=int, default=14, help='"expiring" this many days before the date')
    ap.add_argument('--seed', action='append', metavar='NAME=YYYY-MM-DD', help='first run: the day a value was set')
    ap.add_argument('--no-evidence', action='store_true', help='do not read GitHub runs (Meta AI / NotebookLM become unknown)')
    ap.add_argument('--summary', default=env('GITHUB_STEP_SUMMARY'), help='append a markdown table to this file')
    a = ap.parse_args()

    feed = build(a)
    text = json.dumps(feed, indent=1, ensure_ascii=False) + '\n'
    if a.out == '-':
        sys.stdout.write(text)
    else:
        Path(a.out).parent.mkdir(parents=True, exist_ok=True)
        Path(a.out).write_text(text, encoding='utf-8')
    if a.summary:
        with open(a.summary, 'a', encoding='utf-8') as f:
            f.write(summary(feed))
    for i in feed['items']:
        print(f"{i['state']:9} {i['label']} - {i['detail']}")
    todo = [i for i in feed['items'] if i['state'] in ('expired', 'expiring')]
    print(f'{len(todo)} to renew, {len(feed["items"])} checked' if todo else f'all {len(feed["items"])} logins fine')


if __name__ == '__main__':
    main()
