#!/usr/bin/env python3
"""How many videos of this kind went out today, and is there room for another one? Used by the scheduled slots:
each slot does work only while fewer than the current target exist for today (UTC), so a dropped or failed slot is
picked up by the next one and nothing is produced beyond the daily target.

Two sources are read and the HIGHER count wins:
  1. the index on the videos branch (nlm.json / videos.json / stickman.json / explainer.json / mythology.json): entries dated today;
  2. this workflow's runs created today (Actions API): every other run whose "video made" job (--made-job) succeeded
     or is still running counts as a video, whether or not it ever reached the index.
Source 2 is the failsafe. On 27 Nov one publish step hung and cron runs never published at all, so the index stayed
at 1/2 and every following slot made one more video (six Shorts in one day). Any read error now stops the slot
(go=false) instead of assuming "nothing published yet"; the next 30-minute slot simply tries again. Only a 404 on
the index (first ever run) counts as empty.

The target is --max, or with --due the number of due times that have already passed today (never more than --max):
with --due "03:37 09:37" a slot before 03:37 UTC does nothing (a stale cron event GitHub delivered hours late), one
before 09:37 UTC makes at most 1 video, later slots at most 2, so retry slots never make a video ahead of its time.
A missing video is pursued for --window minutes (default 150) after the latest due time only: the crons tick all day,
and a video that could not be made in that time is skipped rather than posted hours later (on the story channel every
upload after 4:30 pm IST got under 20 views). The next due time opens a new window, and a video missed in the morning
is made up for in the afternoon window, as the target still counts it.
With --slots <id> the due times come from notes/slots.json on the videos branch instead (the slot tuning of the
Maintain workflow, pipeline/tune_slots.py) while that file is under 4 days old; --due stays the fallback.
--not-after HH:MM (UTC) is a workflow's latest start: no slot makes a video after it, whatever is due and however the
due times were tuned (story: 10:30 UTC = 4:00 pm IST, as nothing that channel published after 4:30 pm IST was shown).

usage: published_today.py --repo owner/name --index nlm.json|videos.json [--branch videos] [--max 2] [--due "HH:MM HH:MM"]
                          [--window 150] [--slots mythology] [--not-after HH:MM] [--workflow generate-notebooklm-short.yml]
                          [--made-job REGEX] [--today YYYY-MM-DD]
env: GITHUB_TOKEN (reads the index and the run list), GITHUB_WORKFLOW_REF (default for --workflow),
     GITHUB_RUN_ID (the current run is never counted), GITHUB_OUTPUT (gets go=true|false, count=N and target=N)

Prints the decision; exit code is always 0.
"""
import argparse, datetime, json, os, re, sys, urllib.error, urllib.parse, urllib.request

# the job that produces the video in each workflow (name as shown in the Actions UI)
MADE_JOBS = (r'^(Research \+ Video Overview|Voice \+ scene code|Fact \+ voice \+ scene code'
             r'|Script, storyboard, SVG scenes, voice, render|Plan, paintings, cutout rig, voice, render)$')
API = 'https://api.github.com'
SLOTS_FILE = 'notes/slots.json'
SLOTS_MAX_AGE_H = 96   # an older file means Maintain stopped writing it: the configured due times apply again
WINDOW_MIN = 150       # a missing video is pursued this long after the latest due time (dashboard: WINDOW_MIN in slots.ts)


class NotFound(Exception):
    pass


class Unreadable(Exception):
    pass


def due_times(spec):
    times = []
    for t in spec.replace(',', ' ').split():
        try:
            times.append(datetime.datetime.strptime(t, '%H:%M').strftime('%H:%M'))
        except ValueError:
            raise argparse.ArgumentTypeError(f'--due expects HH:MM (UTC) times, got {t!r}')
    return sorted(times)


def current_target(max_per_day, due, now_hhmm):
    """How many videos should exist by now: the due times already passed, at most max_per_day. 0 before the first one:
    GitHub delivers cron events hours late at times (15-17 h in Dec 2026), so yesterday's evening slot can land this
    morning; every real slot fires after its due time, and a run before it is such a stale delivery and does nothing."""
    if not due:
        return max_per_day
    passed = sum(1 for t in due if t <= now_hhmm)
    return min(max_per_day, passed)


def window_closed(due, now_hhmm, window_min):
    """The latest due time passed more than window_min minutes ago: '' while a video may still be made, otherwise the
    reason. The retries follow a due time for a while and then stop, so a failed morning is not posted in the evening."""
    passed = [t for t in due if t <= now_hhmm]
    if not passed or window_min <= 0:
        return ''
    last = passed[-1]
    since = (int(now_hhmm[:2]) * 60 + int(now_hhmm[3:])) - (int(last[:2]) * 60 + int(last[3:]))
    if since < window_min:
        return ''
    return (f'the {last} UTC ({clock_ist(last)} IST) due time passed {since // 60} h {since % 60:02d} min ago, more than the '
            f'{window_min}-minute window - skip (too late in the day to post; the next due time opens a new window)')


def past_latest_start(not_after, now_hhmm):
    """'' while a run may still start, otherwise the reason: the workflow's latest start (--not-after) has passed.
    On the story channel, 11 to 17 Dec, 15 of 15 Shorts published before 4:30 pm IST got 300+ views and 0 of 7
    published after it; a story posted there is lost and, as nothing is told twice, cannot be posted again."""
    if not not_after or now_hhmm <= not_after:
        return ''
    return (f'{now_hhmm} UTC is past the latest start of this workflow, {not_after} UTC ({clock_ist(not_after)} IST) - skip '
            '(a video started now would be published too late in the day to be shown; tomorrow\'s slots make the next one)')


def api(url, token, raw=False):
    req = urllib.request.Request(url, headers={
        'Accept': 'application/vnd.github.raw' if raw else 'application/vnd.github+json',
        'User-Agent': 'published-today', 'X-GitHub-Api-Version': '2022-11-28'})
    if token:
        req.add_header('Authorization', f'Bearer {token}')
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.loads(r.read().decode('utf-8'))
    except urllib.error.HTTPError as e:
        if e.code == 404:
            raise NotFound(url)
        raise Unreadable(f'HTTP {e.code} from {url}')
    except (urllib.error.URLError, OSError, json.JSONDecodeError) as e:
        raise Unreadable(f'{e} from {url}')


def index_today(repo, index, branch, token, today):
    try:
        entries = api(f'{API}/repos/{repo}/contents/{index}?ref={branch}', token, raw=True)
    except NotFound:
        print(f'{index} is not on branch {branch} yet - nothing published')
        return []
    if not isinstance(entries, list):
        raise Unreadable(f'{index} is not a JSON list')
    return [e for e in entries if isinstance(e, dict) and e.get('date') == today]


def clock_ist(hhmm):
    m = (int(hhmm[:2]) * 60 + int(hhmm[3:]) + 330) % 1440
    h, mm = divmod(m, 60)
    return f'{h % 12 or 12}:{mm:02d} {"am" if h < 12 else "pm"}'


def tuned_due(repo, branch, key, token, configured, now):
    """The due times notes/slots.json holds for this workflow, or the configured ones with the reason. Never raises: a
    missing, unreadable, stale or malformed file means the configured slot applies, as it does when Maintain is off."""
    fallback = ', '.join(configured) or 'none'
    try:
        doc = api(f'{API}/repos/{repo}/contents/{SLOTS_FILE}?ref={branch}', token, raw=True)
    except NotFound:
        return configured, f'no {SLOTS_FILE} on branch {branch} yet - configured due times apply ({fallback})'
    except Unreadable as e:
        return configured, f'::warning::{SLOTS_FILE} unreadable ({e}) - configured due times apply ({fallback})'
    try:
        written = datetime.datetime.fromisoformat(str(doc.get('generated')).replace('Z', '+00:00'))
        if written.tzinfo is None:
            written = written.replace(tzinfo=datetime.timezone.utc)
        age_h = (now - written).total_seconds() / 3600
        if age_h > SLOTS_MAX_AGE_H:
            return configured, f'{SLOTS_FILE} is {age_h / 24:.1f} days old (Maintain has not run) - configured due times apply ({fallback})'
        st = doc['workflows'][key]
        active = due_times(' '.join(st['active']))
        phase = st.get('phase', '')
    except (AttributeError, KeyError, TypeError, ValueError, argparse.ArgumentTypeError) as e:
        return configured, f'{SLOTS_FILE} has nothing usable for {key} ({type(e).__name__}) - configured due times apply ({fallback})'
    was = st.get('configured')
    if configured and (len(active) != len(configured) or (isinstance(was, list) and sorted(str(t) for t in was) != configured)):
        # DAILY_TARGET / DUE_UTC of the workflow changed after the file was written: the tuner starts over on its next run
        return configured, (f'{SLOTS_FILE} was written for other due times of {key} ({", ".join(str(t) for t in was or active)}), '
                            f'the workflow file changed since - configured due times apply ({fallback})')
    if active == configured:
        return active, f'slot tuning ({phase}): on the configured due times {", ".join(active)} UTC'
    return active, (f'slot tuning ({phase}): due at {", ".join(active)} UTC ({", ".join(clock_ist(t) for t in active)} IST) '
                    f'instead of the configured {fallback}')


def runs_today(repo, workflow, made_job, token, today, self_id):
    """Today's other runs of this workflow in which the video-making job succeeded (done) or is still going (running)."""
    q = urllib.parse.urlencode({'created': f'>={today}', 'per_page': 100})
    try:
        runs = api(f'{API}/repos/{repo}/actions/workflows/{workflow}/runs?{q}', token).get('workflow_runs', [])
    except NotFound:
        raise Unreadable(f'workflow {workflow} not found in {repo}')
    done, running = [], []
    for r in runs:
        if str(r.get('id')) == str(self_id) or not str(r.get('created_at', '')).startswith(today):
            continue
        try:
            jobs = api(f"{API}/repos/{repo}/actions/runs/{r['id']}/jobs?per_page=100", token).get('jobs', [])
        except NotFound:
            continue
        for j in jobs:
            if not re.search(made_job, j.get('name') or ''):
                continue
            if j.get('conclusion') == 'success':
                done.append(f"#{r.get('run_number')}")
            elif j.get('status') in ('queued', 'in_progress'):
                running.append(f"#{r.get('run_number')}")
            break
    return done, running


def workflow_from_env():
    ref = os.environ.get('GITHUB_WORKFLOW_REF', '')   # owner/repo/.github/workflows/file.yml@refs/heads/main
    return ref.split('@', 1)[0].rsplit('/', 1)[-1] if '/' in ref else ''


def write_output(go, count, target):
    if os.environ.get('GITHUB_OUTPUT'):
        with open(os.environ['GITHUB_OUTPUT'], 'a', encoding='utf-8') as f:
            f.write(f'go={"true" if go else "false"}\ncount={count}\ntarget={target}\n')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--repo', required=True)
    ap.add_argument('--index', required=True)
    ap.add_argument('--branch', default='videos')
    ap.add_argument('--max', type=int, default=1, help='daily target; go while fewer than this went out today')
    ap.add_argument('--due', type=due_times, default=[],
                    help='UTC times "HH:MM HH:MM" when the 1st, 2nd, ... video of the day is due; the target becomes the number of these already passed')
    ap.add_argument('--window', type=int, default=WINDOW_MIN, metavar='MIN',
                    help=f'minutes after the latest due time during which a missing video is still made (default {WINDOW_MIN}; 0 = all day)')
    ap.add_argument('--slots', default='', metavar='ID',
                    help=f'this workflow\'s key in {SLOTS_FILE} on the videos branch; its active due times replace --due while the file is fresh')
    ap.add_argument('--not-after', type=lambda s: (due_times(s) or [''])[0], default='', metavar='HH:MM',
                    help='UTC time after which no slot starts a video, whatever is due (empty = no limit)')
    ap.add_argument('--workflow', default=workflow_from_env(),
                    help='workflow file whose runs are cross-checked (default: the running workflow, from GITHUB_WORKFLOW_REF)')
    ap.add_argument('--made-job', default=MADE_JOBS, help='regex of the job that produces the video (default covers all five generators)')
    ap.add_argument('--today', default='', help='UTC date to evaluate instead of now (testing)')
    a = ap.parse_args()

    now = datetime.datetime.now(datetime.timezone.utc)
    today = a.today or now.strftime('%Y-%m-%d')
    token = os.environ.get('GITHUB_TOKEN', '')
    if a.slots:
        a.due, why = tuned_due(a.repo, a.branch, a.slots, token, a.due, now)
        print(why)
    now_hhmm = '23:59' if a.today else now.strftime('%H:%M')
    target = current_target(a.max, a.due, now_hhmm)
    if a.due:
        print(f'{target} of {a.max} due by {now:%H:%M} UTC (due at {", ".join(a.due)} UTC)')
    closed = '' if a.today else (past_latest_start(a.not_after, now_hhmm) or window_closed(a.due, now_hhmm, a.window))
    if closed:
        print(closed)
        write_output(False, -1, target)
        return

    try:
        in_index = index_today(a.repo, a.index, a.branch, token, today)
        made = runs_today(a.repo, a.workflow, a.made_job, token, today, os.environ.get('GITHUB_RUN_ID', '')) if a.workflow else None
    except Unreadable as e:
        print(f'::warning::cannot tell how many videos went out today ({e}) - skipping this slot rather than risking an extra video; the next slot retries')
        print('skip')
        write_output(False, -1, target)
        return

    titles = '; '.join(str(e.get('title') or e.get('slug')) for e in in_index) or '-'
    print(f'{len(in_index)} published today ({today}) in {a.index}: {titles}')
    if made is None:
        print('no workflow to cross-check (not running in Actions and no --workflow) - index only')
        count = len(in_index)
    else:
        done, running = made
        print(f'{len(done)} other run(s) of {a.workflow} made a video today: {", ".join(done) or "-"}')
        if running:
            print(f'{len(running)} run(s) still making one: {", ".join(running)} - counted as made')
        count = max(len(in_index), len(done) + len(running))
        if len(done) > len(in_index):
            print(f'::warning::{len(done)} finished run(s) made a video today but {a.index} lists {len(in_index)} - a publish step failed or was skipped; counting {len(done)}')

    go = count < target
    if go:
        verdict = 'go'
    elif count >= a.max:
        verdict = 'daily target reached - skip'
    elif target == 0:
        verdict = 'nothing due yet - skip (a cron event GitHub delivered hours late; the slot after the due time makes the video)'
    else:
        verdict = 'nothing due yet - skip'
    print(f'{count}/{target} -> {verdict}')
    write_output(go, count, target)


if __name__ == '__main__':
    main()
