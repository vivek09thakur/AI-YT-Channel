#!/usr/bin/env python3
"""A note that says when a workflow that could not make its video is worth starting again: notes/retry.json on the
videos branch, one entry per workflow.

A missing video is pursued for 150 minutes after its due time (published_today.py --window) and then given up for the
day, so that a failed morning is not posted in the evening. One cause makes those 150 minutes pointless: NotebookLM's
quota. The account has a five-hour allowance, and once it is used up every retry is stopped by the pre-run check until
the allowance comes back, which can be after the window has closed; the day's video was then never made although
making it would have worked an hour later. So the pre-run check writes down when the allowance comes back
(quota_reset, write), and both the guard job (published_today.py --retry) and the dashboard's trigger (lib/slots.ts,
reopened) open the window once more from that moment, for the usual 150 minutes and not past the end of the
publishing day. A weekly allowance that comes back on another day opens nothing.

    {"nlm": {"seen": "2026-12-22T03:35:44+00:00", "after": "2026-12-22T08:04:19+00:00", "why": "NotebookLM quota"}}

usage: retry_note.py write --repo owner/name --key nlm --after ISO [--why TEXT] [--branch videos]
env:   GITHUB_TOKEN with contents: write
"""
import argparse, base64, datetime, json, os, sys, urllib.error, urllib.request

API = 'https://api.github.com'
FILE = 'notes/retry.json'
DAY_END_UTC = '15:30'      # 9 pm IST: nothing is started after it (dashboard: DAY_END_IST in lib/slots.ts)


def _call(url, token, method='GET', body=None):
    req = urllib.request.Request(url, method=method, data=json.dumps(body).encode('utf-8') if body is not None else None, headers={
        'Accept': 'application/vnd.github+json', 'User-Agent': 'retry-note', 'X-GitHub-Api-Version': '2022-11-28',
        **({'Authorization': f'Bearer {token}'} if token else {})})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode('utf-8'))


def _when(text):
    """An ISO time as an aware UTC datetime, or None."""
    try:
        t = datetime.datetime.fromisoformat(str(text).strip().replace('Z', '+00:00'))
    except ValueError:
        return None
    return (t if t.tzinfo else t.replace(tzinfo=datetime.timezone.utc)).astimezone(datetime.timezone.utc)


def quota_reset(usage):
    """When an exhausted NotebookLM account can be used again, as an ISO time, or '': the latest reset among the
    allowances that are used up (among all of them when none says how full it is). `usage` is `notebooklm usage --json`."""
    windows = [w for w in (usage or {}).get('windows') or [] if isinstance(w, dict) and _when(w.get('resets_at'))]
    full = [w for w in windows if isinstance(w.get('used_percent'), (int, float)) and w['used_percent'] >= 100]
    times = [_when(w['resets_at']) for w in (full or windows)]
    return max(times).isoformat(timespec='seconds') if times else ''


def read(repo, branch, token):
    """The note as a dict; {} when it is not there. Raises on any other trouble."""
    try:
        doc = _call(f'{API}/repos/{repo}/contents/{FILE}?ref={branch}', token)
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return {}
        raise
    data = json.loads(base64.b64decode(doc.get('content') or '').decode('utf-8') or '{}')
    return data if isinstance(data, dict) else {}


def write(repo, branch, key, after, why, token, now=None):
    """Sets the entry of one workflow. Two tries: another commit to the branch between the read and the write changes
    the file's sha."""
    now = now or datetime.datetime.now(datetime.timezone.utc)
    for attempt in (1, 2):
        sha = None
        try:
            doc = _call(f'{API}/repos/{repo}/contents/{FILE}?ref={branch}', token)
            sha = doc.get('sha')
            data = json.loads(base64.b64decode(doc.get('content') or '').decode('utf-8') or '{}')
        except urllib.error.HTTPError as e:
            if e.code != 404:
                raise
            data = {}
        except (ValueError, UnicodeDecodeError):
            data = {}
        if not isinstance(data, dict):
            data = {}
        data[key] = {'seen': now.isoformat(timespec='seconds'), 'after': after, 'why': why}
        body = {'message': f'notes: {key} is worth another try after {after} ({why})', 'branch': branch,
                'content': base64.b64encode((json.dumps(data, indent=1, sort_keys=True) + '\n').encode('utf-8')).decode('ascii')}
        if sha:
            body['sha'] = sha
        try:
            _call(f'{API}/repos/{repo}/contents/{FILE}', token, 'PUT', body)
            return
        except urllib.error.HTTPError as e:
            if attempt == 2 or e.code not in (409, 422):
                raise


def reopened(note, key, now, window_min):
    """'' or why the window of workflow `key` is open again right now: the note was written today (UTC), the moment it
    names has come, less than window_min minutes ago, and the publishing day is not over."""
    entry = (note or {}).get(key)
    if not isinstance(entry, dict):
        return ''
    seen, after = _when(entry.get('seen')), _when(entry.get('after'))
    if not seen or not after or seen.date() != now.date() or after.date() != now.date():
        return ''
    since = (now - after).total_seconds() / 60
    if not 0 <= since < window_min or now.strftime('%H:%M') >= DAY_END_UTC:
        return ''
    return (f"open again: {entry.get('why') or 'what stopped the earlier tries'} ended at {after:%H:%M} UTC, "
            f'{int(since)} min ago (noted at {seen:%H:%M} UTC); a missing video is made for {window_min} minutes from then')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('action', choices=['write'])
    ap.add_argument('--repo', required=True)
    ap.add_argument('--key', required=True)
    ap.add_argument('--after', required=True)
    ap.add_argument('--why', default='')
    ap.add_argument('--branch', default='videos')
    a = ap.parse_args()
    if not _when(a.after):
        print(f'--after must be an ISO time, got {a.after!r}')
        return 1
    write(a.repo, a.branch, a.key, _when(a.after).isoformat(timespec='seconds'), a.why, os.environ.get('GITHUB_TOKEN', ''))
    print(f'{FILE}: {a.key} after {a.after}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
