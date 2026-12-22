#!/usr/bin/env python3
"""Give a Short that the Shorts feed never showed a second upload (task `reupload` of the Maintain workflow).

On these channels a Short is either picked up by the Shorts feed in its first day and gets hundreds of views, or it is
not and stays under 20 (story channel, 11 to 22 Dec 2026: 1, 8, 12, 20 next to 350, 452, 763 on the same days). A
video the feed never showed has not been judged, so it gets one more upload: the same file, title, description,
thumbnail and owner comment (pipeline/notebooklm/upload_youtube.py, the script the Upload workflow runs).

The first copy is deleted BEFORE the second is uploaded. YouTube rejects a file that is byte for byte one the channel
already holds ("Rejected (duplicate upload)"), so the two cannot be up together. Nothing is deleted until the folder
with the video is in hand and the channel answers, and from the moment the first copy is gone the log says that a
second copy is owed: an upload that fails, or that YouTube turns down, is tried again on the following runs.

What is uploaded again
  - a video on a YouTube channel that one of the pipelines made: its title is in the index of a generator whose
    YouTube uploads the channel takes (videos.json, nlm.json, mythology.json ...). A video uploaded by hand is in no
    index and is never touched;
  - published MIN_AGE_H to MAX_AGE_H hours ago (1 to 3 days: younger, and the feed may still pick it up; older, and its
    folder may be gone) with fewer than MAX_VIEWS public views;
  - once: a video that was uploaded again is in the log and is left alone, and so is its second copy;
  - at most PER_DAY per channel and day (IST), the oldest first, one per run.

When
  - never at or after STOP_IST (7 pm IST), whoever starts the run;
  - only after the day's own videos are out: every generator has reached its daily target or its last window has closed
    (pipeline/published_today.py), and no generator or upload run is making or posting a video right now;
  - at a time of its own each day: per channel, PER_DAY random times between FROM_IST and UNTIL_IST (seeded by the date
    and the account, so every run of the day agrees on them). The workflow ticks every hour and the first tick after
    such a time does the upload. A run started by hand (--manual) does not wait for the time, and neither does a
    second copy that is owed.

The log, notes/reuploads.json on the videos branch: per re-upload the folder, the first copy's id and views, the second
copy's id and, on later runs, its views - so after a week the log itself says whether a second upload helps.
Repository variable REUPLOAD=off switches the task off.

usage: reupload.py --repo owner/name --site <videos branch checkout> [--workflows .github/workflows] [--dry] [--manual]
env:   GITHUB_TOKEN (runs, slots), the YT_* upload secrets (pipeline/notebooklm/upload_accounts.py), REUPLOAD,
       GITHUB_STEP_SUMMARY
Exit code 1 when a deletion or an upload failed, 0 otherwise.
"""
import argparse, datetime, json, os, random, re, subprocess, sys, time, urllib.error, urllib.parse, urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE / 'notebooklm'))
import learn_feedback as lf  # noqa: E402  norm(): a title as the indexes and the channels both spell it
import published_today as pt  # noqa: E402  the guard's due times, windows and job names
import told  # noqa: E402  bare(): a title without its hashtags
import tune_slots as ts  # noqa: E402  parse_workflow(): a generator's index, due times and target
import upload_accounts as ua  # noqa: E402
import yt_analytics as ya  # noqa: E402  channel_videos(): the uploads of a channel with their public views

MAX_VIEWS = 100          # fewer public views than this: the feed never picked it up
MIN_AGE_H = 24
MAX_AGE_H = 72
MAX_SECONDS = 180        # a Short
PER_DAY = 2              # re-uploads started per channel and IST day
FROM_IST = 12 * 60       # the random times lie between 12:00 noon ...
UNTIL_IST = 18 * 60      # ... and 6:00 pm IST, so the hourly tick after one still comes before the stop
STOP_IST = 19 * 60       # nothing is uploaded at or after 7:00 pm IST
MAX_FAILS = 4            # uploads of an owed second copy that may fail before it is given up
AFTER_DELETE_S = 30      # YouTube is given this long to forget the first copy before the same file arrives again
LOG = 'notes/reuploads.json'
KEEP = 300               # log entries kept
WATCH_DAYS = 8           # how long a second copy is followed
LIST = 80                # latest uploads of a channel that are looked at
VIDEO_FILES = ('shorts.mp4', 'reel.mp4', 'final.mp4')
UPLOAD_CALL = re.compile(r'uses:\s*\./\.github/workflows/upload-video\.yml[^\n]*\n((?:[ \t]+\S[^\n]*\n)+)')
REFUSED = ('rejected', 'failed', 'deleted')
ABOUT = ('Shorts that were uploaded a second time because the first copy stayed under 100 views (pipeline/reupload.py, task '
         'reupload of the Maintain workflow). old = the first copy, deleted before the second upload; new = the second '
         'copy, null while it is still owed; failed = uploads of the second copy that did not work.')


# ---------------------------------------------------------------- which video belongs to which folder
def key(title):
    """A title as the index and the channel both spell it: no hashtags, no ' | series' tail, lower case."""
    return lf.norm(told.bare(title).split('|')[0])


def same(a, b):
    """Two keys of one title; a long title is cut at YouTube's 100 characters, so one may be the start of the other."""
    return bool(a) and (a == b or (min(len(a), len(b)) >= 40 and (a.startswith(b) or b.startswith(a))))


def series_of(title):
    """The ' | series' tail the first copy carries, so the second gets the same title."""
    t = told.bare(title)
    return t.rsplit('|', 1)[1].strip() if '|' in t else ''


def pipelines(workflows_dir):
    """The generators that upload to YouTube: tune_slots' spec plus `video` (the file) and `group` (the upload group of
    its YouTube upload job). A generator whose crons are commented out still counts: its videos may be on a channel."""
    out = []
    for p in sorted(Path(workflows_dir).glob('generate-*.yml')):
        spec = ts.parse_workflow(p)
        if not spec:
            continue
        for m in UPLOAD_CALL.finditer(p.read_text(encoding='utf-8', errors='replace')):
            def field(name, default=''):
                hit = re.search(rf'^[ \t]+{name}:[ \t]*(\S+)', m.group(1), re.M)
                return hit.group(1) if hit else default
            if 'youtube' in field('platforms', 'youtube,instagram'):
                out.append({**spec, 'video': field('video', 'reel.mp4'), 'group': field('group').lower()})
    return out


def entries_for(acc, pipes, indexes):
    """[(index entry, pipeline)] of every video a pipeline made for this account's channel."""
    return [(e, p) for p in pipes if ua.allowed(acc, p['group'])
            for e in indexes.get(p['index']) or [] if isinstance(e, dict) and e.get('dir') and not e.get('pruned')]


def find_entry(video, entries):
    """The index entry of a channel video: same title, listed within a day of the upload; the nearest date wins."""
    k, best = key(video.get('title')), None
    try:
        day = datetime.date.fromisoformat(str(video.get('published_at'))[:10])
    except ValueError:
        return None
    for e, p in entries:
        if not same(k, key(e.get('title'))):
            continue
        try:
            off = abs((day - datetime.date.fromisoformat(str(e.get('date'))[:10])).days)
        except ValueError:
            continue
        if off <= 1 and (best is None or off < best[0]):
            best = (off, e, p)
    return best[1:] if best else None


def age_h(video, now):
    try:
        at = datetime.datetime.fromisoformat(str(video.get('published_at')).replace('Z', '+00:00'))
    except ValueError:
        return None
    return (now - at).total_seconds() / 3600


def candidates(videos, entries, items, now):
    """The channel videos to upload again, oldest first: [{'video', 'entry', 'pipe', 'age_h'}]."""
    second = {i['new']['id'] for i in items if i.get('new')}
    logged = {i['dir'] for i in items}
    titles = [key(v.get('title')) for v in videos]
    out = []
    for v in videos:
        age = age_h(v, now)
        if age is None or not MIN_AGE_H <= age <= MAX_AGE_H:
            continue
        if int(v.get('public_views') or 0) >= MAX_VIEWS or int(v.get('seconds') or 0) > MAX_SECONDS or v['id'] in second:
            continue
        hit = find_entry(v, entries)
        if not hit or hit[0]['dir'] in logged:
            continue
        if sum(same(key(v.get('title')), t) for t in titles) > 1:
            continue   # the title is on the channel twice: a second copy exists already, put there by hand
        out.append({'video': v, 'entry': hit[0], 'pipe': hit[1], 'age_h': age})
    return sorted(out, key=lambda c: -c['age_h'])


def owed(items, account):
    """The log entries of an account whose first copy is deleted and whose second is not up yet, oldest first."""
    return [i for i in reversed(items) if i.get('account') == account and i.get('deleted') and not i.get('new')
            and int(i.get('failed') or 0) < MAX_FAILS]


# ---------------------------------------------------------------- when
def ist(now):
    return now + datetime.timedelta(minutes=330)


def ist_minute(now=None):
    t = ist(now or datetime.datetime.now(datetime.timezone.utc))
    return t.hour * 60 + t.minute


def clock(minutes):
    h, m = divmod(int(minutes), 60)
    return f'{h % 12 or 12}:{m:02d} {"am" if h < 12 else "pm"}'


def slot_times(day, account, n=PER_DAY):
    """The day's n random times (IST minutes of the day, ascending) for an account: the same on every run of the day."""
    rnd = random.Random(f'{day}|{account}')
    return sorted(rnd.randint(FROM_IST, UNTIL_IST) for _ in range(n))


def turn(day, account, started, minute, manual=False):
    """'' when the account may start a re-upload now, else why not. `started`: re-uploads it began today."""
    if started >= PER_DAY:
        return f'{started} of {PER_DAY} re-uploads done today'
    at = slot_times(day, account)[started]
    if not manual and minute < at:
        return f"today's time for re-upload {started + 1} is {clock(at)} IST"
    return ''


def main_done(states, now_hhmm):
    """'' when the day's own videos are out, else the generators that may still post: [{'id', 'due', 'target', 'count'}]."""
    still = []
    for s in states:
        if s['count'] >= s['target']:
            continue
        due = s['due']
        if due and all(t <= now_hhmm for t in due) and pt.window_closed(due, now_hhmm, pt.WINDOW_MIN):
            continue
        still.append(f"{s['id']} ({s['count']} of {s['target']})")
    return ', '.join(still)


def gh(path, token):
    return pt.api(f'{pt.API}{path}', token)


def generator_states(repo, specs, token, now):
    today, states = now.strftime('%Y-%m-%d'), []
    for s in specs:
        due, _ = pt.tuned_due(repo, 'videos', s['id'], token, s['configured'], now)
        states.append({'id': s['id'], 'due': due, 'target': s['target'], 'count': len(pt.index_today(repo, s['index'], 'videos', token, today))})
    return states


def busy(repo, token, self_id=''):
    """The generator and upload runs that are making or posting a video right now (a guard that found nothing due is not one)."""
    out = []
    for status in ('in_progress', 'queued'):
        for r in gh(f'/repos/{repo}/actions/runs?status={status}&per_page=50', token).get('workflow_runs', []):
            file = str(r.get('path') or '').rsplit('/', 1)[-1]
            if str(r.get('id')) == str(self_id) or not (file.startswith('generate-') or file == 'upload-video.yml'):
                continue
            tag = f"{r.get('name')} #{r.get('run_number')}"
            if file == 'upload-video.yml':
                out.append(tag)
                continue
            jobs = gh(f"/repos/{repo}/actions/runs/{r['id']}/jobs?per_page=100", token).get('jobs', [])
            if any(re.search(pt.MADE_JOBS, j.get('name') or '') and (j.get('status') in ('queued', 'in_progress') or j.get('conclusion') == 'success')
                   for j in jobs):
                out.append(tag)
    return out


# ---------------------------------------------------------------- YouTube
def access_token(acc):
    data = urllib.parse.urlencode({'client_id': acc['client_id'], 'client_secret': acc['client_secret'],
                                   'refresh_token': acc['refresh_token'], 'grant_type': 'refresh_token'}).encode()
    with urllib.request.urlopen(urllib.request.Request('https://oauth2.googleapis.com/token', data=data), timeout=30) as r:
        return json.loads(r.read().decode('utf-8'))['access_token']


def video_state(token, vid):
    """{'privacy', 'upload', 'reason'} of a video, None when YouTube does not list it."""
    found = ya.get(f'{ya.DATA}/videos', token, {'part': 'status', 'id': vid}).get('items', [])
    if not found:
        return None
    st = found[0].get('status', {})
    return {'privacy': st.get('privacyStatus'), 'upload': st.get('uploadStatus'), 'reason': st.get('rejectionReason') or st.get('failureReason') or ''}


def settled(token, vid, tries=7, pause=20):
    """The state of a fresh upload once YouTube has looked at it (processed or turned down), or what it is after two minutes."""
    state = None
    for n in range(tries):
        try:
            state = video_state(token, vid)
        except ya.ApiError:
            state = None
        if state and state['upload'] in ('processed',) + REFUSED:
            break
        if n < tries - 1:
            time.sleep(pause)
    return state


def refused(state):
    """YouTube turned the upload down: a duplicate of a file the channel still holds, a file it could not read ..."""
    return bool(state) and state.get('upload') in REFUSED


def delete_video(token, vid):
    """'' when the video is gone (deleted now, or not there any more), else what YouTube said."""
    req = urllib.request.Request(f'{ya.DATA}/videos?id={urllib.parse.quote(vid)}', method='DELETE', headers={'Authorization': f'Bearer {token}'})
    try:
        with urllib.request.urlopen(req, timeout=60):
            return ''
    except urllib.error.HTTPError as e:
        return '' if e.code == 404 else f'HTTP {e.code} {e.read().decode("utf-8", "replace")[:200]}'
    except (urllib.error.URLError, OSError) as e:
        return str(e)


def fetch_folder(site, folder, video=''):
    """The folder of a video from the videos branch (a sparse checkout that only had notes/). -> the video file or None."""
    if subprocess.run(['git', '-C', str(site), 'sparse-checkout', 'add', folder]).returncode != 0:
        return None
    for name in dict.fromkeys((video,) + VIDEO_FILES):
        if name and (Path(site) / folder / name).is_file() and (Path(site) / folder / 'meta.json').is_file():
            return Path(site) / folder / name
    return None


def upload(acc, video, series, privacy, out):
    """The Upload workflow's YouTube step: three tries, and a try that got the video up is never repeated."""
    env = {**os.environ, 'YT_CLIENT_ID': acc['client_id'], 'YT_CLIENT_SECRET': acc['client_secret'], 'YT_REFRESH_TOKEN': acc['refresh_token']}
    cmd = [sys.executable, str(HERE / 'notebooklm' / 'upload_youtube.py'), '--video', str(video), '--meta', str(video.with_name('meta.json')),
           '--kind', 'short', '--series', series, '--privacy', privacy, '--out', str(out)]
    out.unlink(missing_ok=True)
    for attempt in (1, 2, 3):
        done = subprocess.run(cmd, env=env).returncode == 0
        if out.is_file():
            return json.loads(out.read_text(encoding='utf-8'))
        if done or attempt == 3:
            return None
        print(f'attempt {attempt} failed, trying again in 90 s', flush=True)
        time.sleep(90)


# ---------------------------------------------------------------- the log
def stamp(now=None):
    return (now or datetime.datetime.now(datetime.timezone.utc)).strftime('%Y-%m-%dT%H:%M:%SZ')


def read_log(site):
    try:
        doc = json.loads((Path(site) / LOG).read_text(encoding='utf-8'))
        return [i for i in doc.get('items', []) if isinstance(i, dict) and i.get('dir') and isinstance(i.get('old'), dict)]
    except (OSError, ValueError, AttributeError):
        return []


def write_log(site, items):
    path = Path(site) / LOG
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps({'about': ABOUT, 'updated': stamp(), 'items': items[:KEEP]}, indent=1, ensure_ascii=False) + '\n', encoding='utf-8')


def record(site, items):
    """Writes the log and puts it on the videos branch at once: a first copy that is deleted has to be on record
    before anything else can go wrong with the run. The workflow's last step pushes once more as a safety net."""
    write_log(site, items)
    git = ['git', '-C', str(site)]
    subprocess.run(git + ['add', LOG])
    if subprocess.run(git + ['diff', '--cached', '--quiet']).returncode == 0:
        return True
    subprocess.run(git + ['-c', 'user.name=github-actions[bot]', '-c', 'user.email=41898282+github-actions[bot]@users.noreply.github.com',
                          'commit', '-q', '-m', f'notes: re-uploads {stamp()[:10]}'])
    for _ in range(3):   # a generation workflow may publish to the videos branch at the same time
        try:
            if subprocess.run(git + ['push', '-q', 'origin', 'HEAD:videos'], timeout=180).returncode == 0:
                return True
        except subprocess.TimeoutExpired:
            pass
        subprocess.run(git + ['pull', '-q', '--rebase', 'origin', 'videos'])
        time.sleep(5)
    print('::warning::the log of re-uploads could not be pushed to the videos branch yet; the last step of the job tries again', flush=True)
    return False


def follow(items, account, videos, token, now):
    """Looks after the second copies of a channel while they are young: notes their views, and when YouTube turned one
    down after the run that uploaded it had ended, the copy is owed again. One that is simply gone was removed by its
    owner and stays gone. -> changed"""
    views = {v['id']: int(v.get('public_views') or 0) for v in videos}
    changed = False
    for i in items:
        new = i.get('new')
        if i.get('account') != account or not new:
            continue
        try:
            if (now - datetime.datetime.fromisoformat(str(new.get('at')).replace('Z', '+00:00'))).days > WATCH_DAYS:
                continue
        except ValueError:
            continue
        if new['id'] in views:
            if new.get('views') != views[new['id']]:
                new['views'], new['checked'], changed = views[new['id']], stamp(now), True
            continue
        try:
            state = video_state(token, new['id'])
        except ya.ApiError:
            continue
        if refused(state):
            i['note'] = f"YouTube turned the second copy {new['id']} down ({state['upload']}{': ' + state['reason'] if state['reason'] else ''})"
            i['new'], i['failed'], changed = None, int(i.get('failed') or 0) + 1, True
    return changed


def table(items, n=12):
    rows = [i for i in items if i.get('new') or i.get('deleted')][:n]
    if not rows:
        return []
    out = ['', '### Re-uploads so far', '', '| Day | Channel | Video | First copy | Second copy |', '|---|---|---|---:|---:|']
    for i in rows:
        new = i.get('new')
        if not new:
            second = 'given up' if int(i.get('failed') or 0) >= MAX_FAILS else 'owed'
        else:
            second = f"{new['views']} views" if new.get('views') is not None else 'not counted yet'
        name = f"[{i.get('title', '')}]({new['url']})" if new and new.get('url') else i.get('title', '')
        out.append(f"| {i.get('day', '')} | {i.get('channel', '')} | {name} | {i['old'].get('views')} views | {second} |")
    return out


# ---------------------------------------------------------------- main
class Report:
    def __init__(self, title):
        self.lines, self.failed = [title, ''], False

    def say(self, text, level=''):
        """One line for the log and the run summary; `level` (warning / error) also makes it an annotation of the run."""
        print(f'::{level}::{text}' if level else text, flush=True)
        self.lines.append(f'- {text}')
        self.failed |= level == 'error'

    def close(self, items):
        if os.environ.get('GITHUB_STEP_SUMMARY'):
            with open(os.environ['GITHUB_STEP_SUMMARY'], 'a', encoding='utf-8') as f:
                f.write('\n'.join(self.lines + table(items)) + '\n')
        return 1 if self.failed else 0


def second_copy(acc, token, entry, site, items, rep):
    """Uploads the second copy of a log entry whose first copy is gone. -> True when it is up."""
    channel, title, tried = entry['channel'], entry['title'], int(entry.get('failed') or 0)
    video = fetch_folder(site, entry['dir'], entry.get('video', ''))
    if not video:
        entry['failed'] = MAX_FAILS
        record(site, items)
        rep.say(f"{channel}: \"{title}\" is owed a second copy, but {entry['dir']} is no longer on the videos branch: given up", 'error')
        return False
    privacy = acc.get('privacy') or 'public'
    res = upload(acc, video, entry.get('series', ''), privacy, Path(site).resolve().parent / f"yt-{acc['name']}.json")
    if not res or not res.get('id'):
        entry['failed'] = tried + 1
        record(site, items)
        rep.say(f'{channel}: the second upload of "{title}" failed (try {tried + 1} of {MAX_FAILS}); the first copy is deleted, the next run tries again', 'error')
        return False
    entry['new'] = {'id': res['id'], 'url': res.get('url', ''), 'privacy': privacy, 'at': stamp(), 'views': None}
    entry.pop('failed', None)
    entry.pop('note', None)
    record(site, items)   # before anything else can go wrong: the copy is up and must not be uploaded a third time
    state = settled(token, res['id'])
    if refused(state):
        entry['note'] = f"YouTube turned the second copy {res['id']} down ({state['upload']}{': ' + state['reason'] if state['reason'] else ''})"
        entry['new'], entry['failed'] = None, tried + 1
        record(site, items)
        rep.say(f'{channel}: {entry["note"]} - "{title}" (try {tried + 1} of {MAX_FAILS}); the next run uploads it again', 'error')
        return False
    if state and state['privacy'] != privacy:
        rep.say(f"{channel}: \"{title}\" is up again ({res.get('url', '')}) but YouTube lists it as {state['privacy']}, not {privacy}", 'warning')
    else:
        rep.say(f"{channel}: \"{title}\" is up again: {res.get('url', '')} (the first copy had {entry['old'].get('views')} views)")
    return True


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--repo', required=True)
    ap.add_argument('--site', required=True, help='checkout of the videos branch (sparse: the indexes and notes/)')
    ap.add_argument('--workflows', default=str(HERE.parent / '.github' / 'workflows'))
    ap.add_argument('--dry', action='store_true', help='say what would be uploaded again; delete, upload and write nothing')
    ap.add_argument('--manual', action='store_true', help='started by hand: do not wait for the day\'s random time')
    a = ap.parse_args()

    now = datetime.datetime.now(datetime.timezone.utc)
    day, minute = ist(now).strftime('%Y-%m-%d'), ist_minute(now)
    token = os.environ.get('GITHUB_TOKEN', '')
    rep = Report(f'## Re-upload of low-view Shorts{" (dry run: nothing is deleted or uploaded)" if a.dry else ""}')
    items = read_log(a.site)
    wait = a.manual or a.dry   # a run by hand, or one that only looks, does not wait for the day's time

    if (os.environ.get('REUPLOAD') or '').strip().lower() == 'off':
        rep.say('Repository variable REUPLOAD is off: nothing is uploaded again.')
        return rep.close(items)
    accounts = ua.accounts()['youtube']
    if not accounts:
        rep.say('No YouTube upload account is configured.')
        return rep.close(items)

    def started(acc):
        return sum(1 for i in items if i.get('account') == acc['name'] and i.get('day') == day)

    turns = {acc['name']: turn(day, acc['name'], started(acc), minute, wait) for acc in accounts}
    stop = []
    if minute >= STOP_IST:
        stop.append(f'it is {clock(minute)} IST, and nothing is uploaded at or after {clock(STOP_IST)} IST')
    elif all(turns[acc['name']] and not owed(items, acc['name']) for acc in accounts):
        for acc in accounts:
            rep.say(f"{acc['label']}: {turns[acc['name']]}")
        return rep.close(items)
    if not stop or a.dry:
        try:
            specs = [s for s in (ts.parse_workflow(p) for p in sorted(Path(a.workflows).glob('generate-*.yml'))) if s and s['ticks']]
            still = main_done(generator_states(a.repo, specs, token, now), now.strftime('%H:%M'))
            if still:
                stop.append(f"the day's own videos are not all out yet: {still}")
            running = busy(a.repo, token, os.environ.get('GITHUB_RUN_ID', ''))
            if running:
                stop.append('a video is being made or posted right now: ' + ', '.join(running))
        except (pt.Unreadable, pt.NotFound) as e:
            stop.append(f'GitHub could not be read ({e})')
    if stop:
        rep.say(('A real run would do nothing now: ' if a.dry else 'Nothing is uploaded now: ') + '; '.join(stop) + '.')
        if not a.dry:
            return rep.close(items)

    pipes = pipelines(a.workflows)
    indexes = {}
    for name in {p['index'] for p in pipes}:
        try:
            indexes[name] = json.loads((Path(a.site) / name).read_text(encoding='utf-8'))
        except (OSError, ValueError):
            indexes[name] = []
    installed = False

    def install():
        nonlocal installed
        if not installed:
            subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', 'google-api-python-client', 'google-auth'], check=True)
            installed = True

    for acc in accounts:
        name, label = acc['name'], acc['label']
        due = owed(items, name)
        if turns[name] and not due and not a.dry:
            rep.say(f'{label}: {turns[name]}')
            continue
        try:
            tok = access_token(acc)
            info = ya.channel_videos(tok, LIST)
        except (ya.ApiError, urllib.error.URLError, OSError, KeyError, ValueError) as e:
            rep.say(f'{label}: the channel could not be read ({e})', 'warning')
            continue
        channel, videos = info['channel'], info['videos']
        if not a.dry and follow(items, name, videos, tok, now):
            record(a.site, items)
            due = owed(items, name)
        found = candidates(videos, entries_for(acc, pipes, indexes), items, now)
        if a.dry:
            times = ' and '.join(clock(t) for t in slot_times(day, name))
            for i in due:
                rep.say(f"{channel}: \"{i['title']}\" is owed a second copy (first copy deleted, {int(i.get('failed') or 0)} failed uploads): would upload it now")
            if not found:
                rep.say(f'{channel}: no pipeline Short of the last {MAX_AGE_H // 24} days is older than a day and under {MAX_VIEWS} views')
            for n, c in enumerate(found):
                v = c['video']
                rep.say(f"{channel}: {'would delete and upload again' if n == 0 else 'then'} \"{told.bare(v['title'])}\" "
                        f"({v['public_views']} views after {c['age_h']:.0f} h, {c['entry']['dir']})")
            rep.say(f"{channel}: today's times are {times} IST, {started(acc)} of {PER_DAY} started today")
            continue
        if ist_minute() >= STOP_IST:
            rep.say(f'{channel}: it is {clock(STOP_IST)} IST or later by now: nothing more is uploaded')
            break
        if due:   # a second copy that is owed comes before any new first copy is touched
            install()
            second_copy(acc, tok, due[0], a.site, items, rep)
            continue
        if turns[name]:
            rep.say(f'{channel}: {turns[name]}')
            continue
        if not found:
            rep.say(f'{channel}: no pipeline Short of the last {MAX_AGE_H // 24} days is older than a day and under {MAX_VIEWS} views')
            continue
        c = found[0]
        v, title = c['video'], told.bare(c['video']['title'])
        more = f'; {len(found) - 1} more wait their turn' if len(found) > 1 else ''
        # nothing is deleted before the file is in hand and the upload can start
        if not fetch_folder(a.site, c['entry']['dir'], c['pipe']['video']):
            items.insert(0, {'day': '', 'account': name, 'channel': channel, 'dir': c['entry']['dir'], 'title': title, 'failed': MAX_FAILS,
                             'old': {'id': v['id'], 'views': v['public_views'], 'published_at': v['published_at']}, 'new': None, 'deleted': False,
                             'note': 'no video file on the videos branch: left as it is'})
            record(a.site, items)
            rep.say(f"{channel}: \"{title}\" has no video file under {c['entry']['dir']} on the videos branch: left as it is", 'warning')
            continue
        install()
        err = delete_video(tok, v['id'])
        if err:
            rep.say(f'{channel}: the first copy of "{title}" could not be deleted ({err}): nothing is uploaded, a later run tries again', 'error')
            continue
        entry = {'day': day, 'account': name, 'channel': channel, 'dir': c['entry']['dir'], 'video': c['pipe']['video'], 'title': title,
                 'series': series_of(v['title']), 'old': {'id': v['id'], 'views': v['public_views'], 'published_at': v['published_at'], 'deleted_at': stamp()},
                 'new': None, 'deleted': True}
        items.insert(0, entry)
        record(a.site, items)   # from here on the second copy is owed, whatever happens to this run
        print(f"{channel}: first copy of \"{title}\" deleted ({v['public_views']} views after {c['age_h']:.0f} h){more}", flush=True)
        time.sleep(AFTER_DELETE_S)
        second_copy(acc, tok, entry, a.site, items, rep)
    return rep.close(items)


if __name__ == '__main__':
    sys.exit(main())
