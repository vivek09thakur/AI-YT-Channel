#!/usr/bin/env python3
"""Extend - Instagram tokens: refresh every long-lived Instagram token before it can expire and write the new value back
to the repo secret, so an Instagram login never has to be renewed by hand.

A long-lived Instagram token lives 60 days. Meta's refresh call (graph.instagram.com/refresh_access_token, grant_type
ig_refresh_token) gives it another 60 days from now, provided the token is at least 24 hours old and not yet expired.
The call answers with a (usually new) token string; the old one keeps working with the extended date too, which is
why a failed write-back never breaks an upload. Per account, in this order, nothing destructive before the proofs:

  1. probe   - the current token looks its own account up (the same check the upload precheck does); a dead token
               cannot be refreshed and is reported as expired (renew it by hand, the watcher's feed carries the steps)
  2. refresh - the Meta call; an unchanged answer (token younger than 24 h) is fine, the expiry date is still read
  3. verify  - a NEW token is probed too; one that Instagram rejects is never stored
  4. write   - `gh secret set NAME --repo owner/repo` with SECRETS_WRITE_TOKEN, a fine-grained GitHub token with
               Secrets: read and write on this repo (IG_USERn_TOKEN, IG_ACCESS_TOKEN, or the entry inside
               IG_ACCOUNTS_JSON), then the secret's "updated" time is read back as the confirmation
  Without SECRETS_WRITE_TOKEN the run stops itself before step 2 (grey Cancelled, reason in the summary): a refresh
  whose result could not be stored is not attempted.

Ledger (--out, published to the videos branch by the workflow, read by Watch - Expiring secrets for the exact dates):
  {"generated_at", "repo", "items": [{"id", "name", "label", "state", "expires_on", "days_left", "checked_on", "detail"}]}
  state: extended (new token stored) | unchanged (Meta kept the token, date read) | expired (dead, renew by hand) |
         unsupported (works, but this token type is not refreshed here: a Facebook-login token) |
         not_written (refreshed but the secret could not be updated; the old token still works) | unknown (no answer)

Values never leave the run: not printed, not in the ledger, not in the summary.

    python pipeline/extend_instagram.py --out status/instagram.json --repo owner/repo
    python pipeline/extend_instagram.py --check --out -      # probe and report only; no refresh, no write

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
REFRESH_URL = 'https://graph.instagram.com/refresh_access_token'
WORKFLOW = 'Extend - Instagram tokens'
NEEDS_HUMAN = ('expired', 'not_written')


def env(k):
    return (os.environ.get(k) or '').strip()


def iso(d):
    return d.isoformat() if d else None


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


def refresh(token):
    """-> (state ok|dead|unknown, new token or None, expires_in seconds, detail)."""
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

    def done(state, detail, seconds=0):
        item['state'], item['detail'] = state, detail
        if seconds > 0:
            day = TODAY + dt.timedelta(seconds=seconds)
            item['expires_on'], item['days_left'] = iso(day), (day - TODAY).days
        return item

    probe, why = ua.probe_instagram(acc)
    if probe == 'dead':
        return done('expired', f'rejected by Instagram ({why}); a dead token cannot be refreshed - renew it by hand')
    if probe == 'unknown':
        return done('unknown', f'could not verify the current token ({why}); nothing changed')
    if check_only:
        return done('unchanged', 'check only: the current token works; refresh and write-back skipped')

    state, token, seconds, why = refresh(acc['access_token'])
    if state == 'dead':
        return done('unsupported', f'works, but Meta does not refresh it with ig_refresh_token ({why}); a Facebook-login '
                                   'token is extended by logging in again on the Meta app')
    if state == 'unknown':
        return done('unknown', f'refresh call failed ({why}); the current token still works, retried tomorrow')
    if token == acc['access_token']:
        return done('unchanged', 'Meta kept the token (younger than 24 h); nothing to store', seconds)

    print(f'::add-mask::{token}')
    ok, why = ua.probe_instagram({**acc, 'access_token': token})
    if ok != 'ok':
        return done('not_written', f'Meta returned a new token that Instagram then rejected ({why}); the current one '
                                   'was kept and still works', seconds)
    try:
        value = new_value(acc, name, index, token)
    except (ValueError, json.JSONDecodeError) as e:
        return done('not_written', f'could not build the new value ({e}); the current token still works', seconds)
    err = write_secret(repo, name, value, write_token)
    if err:
        return done('not_written', f'refreshed, but {name} could not be updated ({err}); the current token still works '
                                   'with the extended date', seconds)
    return done('extended', f'new token stored in {name}', seconds)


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
