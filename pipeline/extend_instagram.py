#!/usr/bin/env python3
"""Extend job of "Secrets - Extend Instagram tokens, watch expiry": keep every Instagram upload token alive without a
human, and write any new value back to the repo secret, so an Instagram login never has to be renewed by hand.

Two kinds of token upload to Instagram, and each stops expiring in its own way:

  Facebook-login token (graph.facebook.com, the pipeline's default)
      A user token lives 60 days. The Page connected to the Instagram account has a token of its own, and a Page
      token taken from a long-lived user token has no expiry date (Meta only invalidates it on a password change or
      when the app is removed - the daily probe then turns red). Meta's publishing endpoints accept a Page token, so
      the user token is swapped once for the Page token; after that there is nothing left to extend.
  Instagram-login token (graph.instagram.com)
      Lives 60 days; graph.instagram.com/refresh_access_token (grant_type ig_refresh_token) gives it another 60 days
      from now, provided it is at least 24 hours old and not yet expired. The old token keeps working too.

Per account, in this order, nothing destructive before the proofs:

  1. probe    - the current token looks its own account up (the same check the upload precheck does); a dead token
                cannot be extended and is reported as expired (renew it by hand, the watcher's feed carries the steps)
  2. identify - /me?metadata=1 says user or Page (when that answer has no metadata block, /me/accounts settles it:
                a user lists Pages, a Page is told it has no 'accounts' field); debug_token gives the exact dates,
                asked with the app token META_APP_ID|META_APP_SECRET when those two optional secrets are set (Meta
                answers a token asking about itself only for a login that owns or develops the app)
  3. extend   - Page token: nothing to do (permanent). User token: the connected Page's token from /me/accounts; a
                Page token that Meta dates (the login was short-lived, which the app token reveals) is refused -
                extend the user token first, then paste it again.
                Anything else: the Instagram-login refresh; an unchanged answer (token younger than 24 h) is fine
  4. verify   - a NEW token is probed, and a Page token must also answer content_publishing_limit (the publishing
                permission); one that Instagram rejects is never stored
  5. write    - `gh secret set NAME --repo owner/repo` with SECRETS_WRITE_TOKEN, a fine-grained GitHub token with
                Secrets: read and write on this repo (IG_USERn_TOKEN, IG_ACCESS_TOKEN, or the entry inside
                IG_ACCOUNTS_JSON), then the secret's "updated" time is read back as the confirmation
  Without SECRETS_WRITE_TOKEN a new token that could not be stored is not asked for: the workflow then passes --check
  (probe and report only, with a warning) so its watch job still runs; called without --check and without the token,
  this script stops the run itself before step 3 (grey Cancelled, reason in the summary).

Ledger (--out, published to the videos branch by the workflow, read by the watch job for the exact dates):
  {"generated_at", "repo", "items": [{"id", "name", "label", "state", "expires_on", "days_left", "checked_on", "detail"}]}
  state: permanent (a token without an expiry date: nothing to do; also the run that stored the Page token) |
         extended (new token stored) | unchanged (nothing new to store; the date was read when Meta gives one) |
         expired (dead, renew by hand) | unsupported (works, but cannot be extended here: a user token whose Page
         is not visible to it) | not_written (a new token could not be verified or stored; the old one still works) |
         unknown (no answer)

Values never leave the run: not printed, not in the ledger, not in the summary.

    python pipeline/extend_instagram.py --out status/instagram.json --repo owner/repo
    python pipeline/extend_instagram.py --check --out -      # probe, identify and report only; no refresh, no write

Exit code 1 when a token is expired or a new value could not be stored (the run turns red); 0 otherwise.
"""
import argparse
import datetime as dt
import json
import os
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / 'notebooklm'))
import upload_accounts as ua  # noqa: E402  accounts() + probe_instagram(); it also puts pipeline/ on the path
import stop_run  # noqa: E402

TODAY = dt.datetime.now(dt.timezone.utc).date()
GRAPH = 'https://graph.facebook.com/v21.0'
REFRESH_URL = 'https://graph.instagram.com/refresh_access_token'
WORKFLOW = 'Secrets - Extend Instagram tokens, watch expiry'
NEEDS_HUMAN = ('expired', 'not_written')


def env(k):
    return (os.environ.get(k) or '').strip()


def iso(d):
    return d.isoformat() if d else None


def from_epoch(v):
    """Unix seconds -> date; 0 / missing (Meta's "never") -> None."""
    try:
        v = int(v)
    except (TypeError, ValueError):
        return None
    return dt.datetime.fromtimestamp(v, dt.timezone.utc).date() if v > 0 else None


def http_json(req, timeout=25):
    """-> (status, dict); network trouble -> (0, {'error': {'message': text}})."""
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            status, raw = r.status, r.read()
    except urllib.error.HTTPError as e:
        status, raw = e.code, e.read()
    except (urllib.error.URLError, OSError, ValueError) as e:
        return 0, {'error': {'message': str(e)[:120]}}
    try:
        data = json.loads(raw.decode('utf-8', 'replace') or '{}')
    except ValueError:
        data = {}
    return status, data if isinstance(data, dict) else {}


def secret_of(acc):
    """-> (secret name, json index or None) for the account's token: userN -> IG_USERn_TOKEN, default -> IG_ACCESS_TOKEN,
    jsonN -> entry N-1 of IG_ACCOUNTS_JSON."""
    name = acc['name']
    if name.startswith('user') and name[4:].isdigit():
        return f'IG_USER{name[4:]}_TOKEN', None
    if name.startswith('json') and name[4:].isdigit():
        return 'IG_ACCOUNTS_JSON', int(name[4:]) - 1
    return 'IG_ACCESS_TOKEN', None


def graph(path, token, **params):
    """GET graph.facebook.com/{path} with the token. -> (status, dict)"""
    q = urllib.parse.urlencode({**params, 'access_token': token})
    return http_json(urllib.request.Request(f'{GRAPH}/{path}?{q}'))


def error_of(body):
    err = body.get('error') if isinstance(body.get('error'), dict) else {}
    return f"code {err.get('code', '?')}: {str(err.get('message', ''))[:160]}"


def kind_of(token):
    """What graph.facebook.com says the token stands for. -> ('user' | 'page' | '', the reason when it is neither)
    /me?metadata=1 names the type; when the answer has no metadata block, /me/accounts settles it (a user token lists
    Pages, a Page token is told that a Page has no 'accounts' field)."""
    status, body = graph('me', token, metadata='1')
    meta = body.get('metadata') if status == 200 and isinstance(body.get('metadata'), dict) else {}
    kind = str(meta.get('type', '')).lower()
    if kind in ('user', 'page'):
        return kind, ''
    status2, body2 = graph('me/accounts', token, fields='id', limit='1')
    if status2 == 200 and isinstance(body2.get('data'), list):
        return 'user', ''
    if 'node type (Page)' in error_of(body2):
        return 'page', ''
    fields = ','.join(sorted(str(k) for k in body)) or 'nothing'
    first = (f'/me says it is a "{kind}"' if kind
             else f'/me?metadata=1 gave no type (HTTP {status}, fields {fields}, {error_of(body)})')
    return '', f'{first}; /me/accounts: HTTP {status2}, {error_of(body2)}'


def app_token():
    """META_APP_ID|META_APP_SECRET when both secrets are set (optional): debug_token then answers for every token of
    that app, which gives exact dates and lets a short-lived login be refused before the swap."""
    i, s = env('META_APP_ID'), env('META_APP_SECRET')
    return f'{i}|{s}' if i and s else ''


def dates_of(token):
    """debug_token, asked with the app token when there is one, else with the token itself (Meta only answers that
    for a login that owns or develops the app). An answer of is_valid=false from the app token means the token is
    not this app's (the probe already proved it works) and is not taken as a date.
    -> (answered, token end or None, data-access end or None, detail when Meta would not answer)"""
    reasons = []
    for asker, how in ((app_token(), 'the app token'), (token, 'the token itself')):
        if not asker:
            continue
        status, body = graph('debug_token', asker, input_token=token)
        data = body.get('data') if status == 200 and isinstance(body.get('data'), dict) else None
        if data and data.get('is_valid'):
            return True, from_epoch(data.get('expires_at')), from_epoch(data.get('data_access_expires_at')), ''
        if data and 'is_valid' in data:
            err = data.get('error') if isinstance(data.get('error'), dict) else {}
            reasons.append(f'{how}: not a token of this app ({str(err.get("message", ""))[:100]})')
        else:
            reasons.append(f'{how}: {error_of(body)}')
    return False, None, None, 'debug_token gave no date (' + '; '.join(reasons) + ')'


def page_token_for(acc):
    """The token of the Page connected to this Instagram account, from the user token's own /me/accounts.
    -> (Page token or None, reason when there is none)"""
    after, seen = None, 0
    for _ in range(5):
        params = {'fields': 'id,access_token,instagram_business_account{id}', 'limit': 100}
        if after:
            params['after'] = after
        status, body = graph('me/accounts', acc['access_token'], **params)
        pages = body.get('data') if status == 200 and isinstance(body.get('data'), list) else None
        if pages is None:
            return None, f'/me/accounts did not answer ({error_of(body)})'
        for p in pages:
            if not isinstance(p, dict):
                continue
            seen += 1
            linked = p.get('instagram_business_account') if isinstance(p.get('instagram_business_account'), dict) else {}
            if str(linked.get('id', '')) == str(acc['user_id']) and p.get('access_token'):
                return str(p['access_token']), ''
        paging = body.get('paging') if isinstance(body.get('paging'), dict) else {}
        after = (paging.get('cursors') or {}).get('after') if paging.get('next') else None
        if not after:
            break
    if seen:
        return None, f'none of the {seen} Page(s) this user manages is connected to this Instagram account'
    return None, f'the login lists no Page at all ({permissions_of(acc["access_token"])}); a login that also grants ' \
                 f'pages_show_list for the connected Page is needed for the swap'


def permissions_of(token):
    """The permission names the login granted, for the reason text (names only, nothing secret)."""
    status, body = graph('me/permissions', token)
    rows = body.get('data') if status == 200 and isinstance(body.get('data'), list) else None
    if rows is None:
        return f'/me/permissions did not answer: {error_of(body)}'
    names = sorted(str(r.get('permission')) for r in rows if isinstance(r, dict) and r.get('status') == 'granted')
    return 'granted permissions: ' + (', '.join(names) if names else 'none')


def can_publish(acc, token):
    """A Page token must prove it can publish before it replaces the user token. -> '' when it can, else the reason"""
    ok, why = ua.probe_instagram({**acc, 'access_token': token})
    if ok != 'ok':
        return f'Instagram rejected it ({why})'
    status, body = graph(f"{urllib.parse.quote(acc['user_id'])}/content_publishing_limit", token, fields='quota_usage')
    if status != 200:
        return f'it cannot publish ({error_of(body)})'
    return ''


def refresh(token):
    """Instagram-login refresh. -> (state ok|dead|unknown, new token or None, expires_in seconds, detail)."""
    q = urllib.parse.urlencode({'grant_type': 'ig_refresh_token', 'access_token': token})
    status, body = http_json(urllib.request.Request(f'{REFRESH_URL}?{q}'))
    if status == 200 and body.get('access_token'):
        try:
            seconds = int(body.get('expires_in') or 0)
        except (TypeError, ValueError):
            seconds = 0
        return 'ok', str(body['access_token']), seconds, ''
    err = body.get('error') if isinstance(body.get('error'), dict) else {}
    code, msg = err.get('code'), str(err.get('message', ''))[:160]
    if status == 0:
        return 'unknown', None, 0, f'could not reach Instagram ({msg})'
    if code == 190:
        return 'dead', None, 0, f'code 190: {msg}'
    return 'unknown', None, 0, f'HTTP {status} code {code}: {msg}'.replace('code None', '').strip()


def new_value(acc, name, index, new_token):
    """The value to store: the token itself, or IG_ACCOUNTS_JSON with this entry's token replaced."""
    if index is None:
        return new_token
    raw = json.loads(env(name))
    entries = [raw] if isinstance(raw, dict) else raw
    if not (isinstance(entries, list) and 0 <= index < len(entries) and isinstance(entries[index], dict)
            and str(entries[index].get('access_token', '')).strip() == acc['access_token']):
        raise ValueError(f'{name} entry {index + 1} is not the account that was refreshed')
    entries[index]['access_token'] = new_token
    return json.dumps(entries, separators=(',', ':'))


def write_secret(repo, name, value, token):
    """gh secret set, then the secret's updated time read back. -> '' when stored, else the reason."""
    r = subprocess.run(['gh', 'secret', 'set', name, '--repo', repo], input=value, text=True, capture_output=True,
                       env={**os.environ, 'GH_TOKEN': token, 'GITHUB_TOKEN': token})
    if r.returncode != 0:
        return (r.stderr or r.stdout or f'gh exited {r.returncode}').strip()[:200]
    req = urllib.request.Request(f'https://api.github.com/repos/{repo}/actions/secrets/{name}', headers={
        'Authorization': f'Bearer {token}', 'Accept': 'application/vnd.github+json', 'X-GitHub-Api-Version': '2022-11-28'})
    status, body = http_json(req)
    if status != 200:
        return ''  # stored (gh said so); only the read-back confirmation is missing
    try:
        updated = dt.datetime.fromisoformat(str(body.get('updated_at', '')).replace('Z', '+00:00'))
    except ValueError:
        return ''
    age = (dt.datetime.now(dt.timezone.utc) - updated).total_seconds()
    return '' if age < 600 else f'gh reported success but GitHub shows the secret last updated {body.get("updated_at")}'


def handle(acc, repo, write_token, check_only):
    """-> ledger item for one account."""
    name, index = secret_of(acc)
    item = {'id': f'instagram/{acc["name"]}', 'name': name, 'label': acc['label'], 'state': 'unknown',
            'expires_on': None, 'days_left': None, 'checked_on': iso(TODAY), 'detail': ''}

    def done(state, detail, until=None):
        item['state'], item['detail'] = state, detail
        if until:
            item['expires_on'], item['days_left'] = iso(until), (until - TODAY).days
        return item

    def store(token):
        """Build the value and write it. -> '' when stored, else the reason"""
        try:
            value = new_value(acc, name, index, token)
        except (ValueError, json.JSONDecodeError) as e:
            return f'could not build the new value ({e})'
        return write_secret(repo, name, value, write_token)

    probe, why = ua.probe_instagram(acc)
    if probe == 'dead':
        return done('expired', f'rejected by Instagram ({why}); a dead token cannot be extended - renew it by hand')
    if probe == 'unknown':
        return done('unknown', f'could not verify the current token ({why}); nothing changed')

    kind, what = kind_of(acc['access_token'])
    answered, ends, data_ends, no_date = dates_of(acc['access_token'])
    if kind == 'page':
        if ends:
            return done('unchanged', f'Page token that Meta dates to {iso(ends)} (it came from a short-lived login); '
                                     'a Page token from a long-lived login would have no expiry date', ends)
        note = 'Page token: no expiry date, nothing to extend; the daily probe turns red if Meta ever invalidates it'
        if not answered:
            note += f' ({no_date})'
        elif data_ends:
            note += f'; debug_token also shows a data-access date of {iso(data_ends)}'
        return done('permanent', note)

    if kind == 'user':
        until = min(d for d in (ends, data_ends) if d) if (ends or data_ends) else None
        if answered and not until:
            return done('permanent', 'user token without an expiry date (debug_token); nothing to extend')
        when = f'Meta dates it to {iso(until)}' if until else no_date
        page_token, why = page_token_for(acc)
        short = ''
        if page_token:
            print(f'::add-mask::{page_token}')
            p_answered, p_ends, _, _ = dates_of(page_token)
            if p_answered and p_ends:  # a Page token from a long-lived login has no date; a dated one came from a short login
                short = (f"the connected Page's token was found but Meta dates it to {iso(p_ends)}, so the login behind "
                         f'{name} is short-lived: extend that token first (developers.facebook.com > Tools > Access Token '
                         'Debugger > Extend Access Token) and paste the extended one')
        if check_only:
            plan = short or ("the connected Page's token (no expiry date) would replace it" if page_token
                             else f'it cannot be swapped for a Page token: {why}')
            return done('unchanged', f'check only: 60-day user token, {when}; {plan}', until)
        if not page_token:
            return done('unsupported', f'60-day user token, {when}; it cannot be swapped for a Page token ({why}) - '
                                       'log in again on the Meta app before it ends', until)
        if short:
            return done('not_written', f'{short}; the current token was kept ({when})', until)
        bad = can_publish(acc, page_token)
        if bad:
            return done('not_written', f"the connected Page's token was found but {bad}; the user token was kept "
                                       f'({when})', until)
        err = store(page_token)
        if err:
            return done('not_written', f'the Page token works but {name} could not be updated ({err}); the user token '
                                       f'was kept ({when})', until)
        return done('permanent', f"the 60-day user token ({when}) was replaced by the connected Page's token, which has "
                                 f'no expiry date; stored in {name}')

    # neither a user nor a Page token on graph.facebook.com: refreshed in place the Instagram-login way
    if check_only:
        return done('unchanged', f'check only: the current token works but is neither a Facebook user nor a Page token '
                                 f'({what}; {no_date}); a real run would try the Instagram-login refresh')
    state, token, seconds, why = refresh(acc['access_token'])
    until = TODAY + dt.timedelta(seconds=seconds) if seconds > 0 else None
    if state == 'dead':
        return done('unsupported', f'works, but Meta does not refresh it with ig_refresh_token ({why}) and it is not a '
                                   f'Facebook user or Page token either ({what}); log in again on the Meta app to extend it')
    if state == 'unknown':
        return done('unknown', f'refresh call failed ({why}); the current token still works, retried tomorrow')
    if token == acc['access_token']:
        return done('unchanged', 'Meta kept the token (younger than 24 h); nothing to store', until)

    print(f'::add-mask::{token}')
    ok, why = ua.probe_instagram({**acc, 'access_token': token})
    if ok != 'ok':
        return done('not_written', f'Meta returned a new token that Instagram then rejected ({why}); the current one '
                                   'was kept and still works', until)
    err = store(token)
    if err:
        return done('not_written', f'refreshed, but {name} could not be updated ({err}); the current token still works '
                                   'with the extended date', until)
    return done('extended', f'new token stored in {name}', until)


def summary(ledger):
    lines = [f'## {WORKFLOW}', '', '| State | Account | Secret | Expires | Note |', '|---|---|---|---|---|']
    for i in ledger['items']:
        when = f"{i['expires_on']} ({i['days_left']} days)" if i.get('expires_on') else '-'
        lines.append(f"| {i['state']} | {i['label']} | `{i['name']}` | {when} | {i['detail'][:200]} |")
    if not ledger['items']:
        lines.append('| - | no Instagram account configured | | | |')
    return '\n'.join(lines) + '\n'


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--out', default='status/instagram.json', help='ledger file, or - for stdout')
    ap.add_argument('--repo', default=env('GITHUB_REPOSITORY'), help='owner/repo whose secrets hold the tokens')
    ap.add_argument('--check', action='store_true', help='probe and report only: no refresh, no write')
    ap.add_argument('--summary', default=env('GITHUB_STEP_SUMMARY'), help='append a markdown table to this file')
    a = ap.parse_args()

    write_token = env('SECRETS_WRITE_TOKEN')
    if not a.check and not write_token:
        # grey Cancelled with the reason in the summary (exit 1 outside Actions); nothing is refreshed
        stop_run.stop(f'{WORKFLOW}: the secret SECRETS_WRITE_TOKEN is not set, so a refreshed token could not be '
                      'stored - nothing was refreshed. Add a fine-grained GitHub token with Secrets: read and write on '
                      'this repo as SECRETS_WRITE_TOKEN (Settings > Secrets and variables > Actions), or run with '
                      'check_only.')
    if not a.check and not a.repo:
        print('::error::--repo owner/repo is needed to write the secrets back', file=sys.stderr)
        sys.exit(2)

    items = [handle(acc, a.repo, write_token, a.check) for acc in ua.accounts()['instagram']]
    ledger = {'generated_at': dt.datetime.now(dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'), 'repo': a.repo or '',
              'check_only': bool(a.check), 'items': items}
    text = json.dumps(ledger, indent=1, ensure_ascii=False) + '\n'
    if a.out == '-':
        sys.stdout.write(text)
    else:
        Path(a.out).parent.mkdir(parents=True, exist_ok=True)
        Path(a.out).write_text(text, encoding='utf-8')
    if a.summary:
        with open(a.summary, 'a', encoding='utf-8') as f:
            f.write(summary(ledger))

    bad = False
    for i in items:
        line = f"{i['state']:12} {i['label']} ({i['name']}) - {i['detail']}"
        if i['state'] in NEEDS_HUMAN:
            bad = True
            print(f"::error title={WORKFLOW}::{line}")
        elif i['state'] == 'unknown':
            print(f"::warning title={WORKFLOW}::{line}")
        else:
            print(line)
    if not items:
        print('::notice::no Instagram account configured (IG_USERn_ID + IG_USERn_TOKEN); nothing to extend')
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
