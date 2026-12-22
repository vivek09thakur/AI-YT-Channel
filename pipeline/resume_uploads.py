#!/usr/bin/env python3
"""Run the failed upload legs of a finished run again, so a video that reached one platform reaches the other one too.

An upload leg ("Upload instagram/user2") tries three times, 90 seconds apart, and then fails. Until 22 Dec 2026 that
was the end of it: the video was on YouTube and never on Instagram (or the other way round) unless someone ran the
upload workflow by hand, because the day's guard counts the video as delivered and no later slot touches it. Now the
upload workflow asks for this script when a leg fails (job "Try the failed uploads again later" in upload-video.yml
starts maintain.yml with task resume). It waits until the run is over, waits DELAY_MIN more, and tells GitHub to re-run the failed
jobs of that run: the same video, the same captions, only the legs that failed. A run gets MAX_ATTEMPTS attempts in
all, so two more tries: 10 minutes after the first failure and 30 minutes after the second.
A re-run joins its workflow's concurrency group again. Behind a run that is in progress it would wait as "pending",
and GitHub cancels a pending run as soon as the next one joins the group (a cron tick), which would end the re-run
before it began. So the re-run is only asked for once no other run of that workflow is queued or in progress
(up to IDLE_WAIT_MIN minutes; then it is asked for anyway).

Nothing is re-run when
  - anything but an upload leg failed (a failed publish or render step is not this script's to repair, and re-running
    it would re-run the uploads that did work);
  - Instagram refused the video (step REFUSED_STEP ran in the leg): the same file is refused the same way, and
    repeated refusals are what gets an account flagged. Another leg of the same run that only had bad luck is still
    re-run, on its own;
  - the run is on another attempt than the one that asked (someone, or an earlier request, already re-ran it);
  - the run is older than MAX_AGE_H hours: a video is not posted half a day late by a forgotten request.

The guard (published_today.py) knows about this: a run whose uploads all failed keeps its slot while a re-run of them
is still to come (pending()), so no second video is made for the slot in the meantime.

usage: resume_uploads.py --repo owner/name --run-id N [--attempt A] [--dry]
env:   GITHUB_TOKEN with actions: write, GITHUB_STEP_SUMMARY (optional)
Exit code 0 unless GitHub refused the re-run itself.
"""
import argparse, datetime, json, os, re, sys, time, urllib.error, urllib.request

API = 'https://api.github.com'
UPLOAD_JOBS = r'Upload (youtube|instagram)/'                 # a leg of upload-video.yml, as a run lists it
RESUME_JOB = r'Try the failed uploads again later$'         # the job of upload-video.yml that asks for this script
REFUSED_STEP = 'Refused by Instagram (not tried again)'     # the step of a leg that ran because Instagram refused the video
BYSTANDERS = r'^Report$'                                    # jobs that may be red because an upload was
MAX_ATTEMPTS = 3                                            # attempts of one run in all: the first and two re-runs
DELAY_MIN = {1: 10, 2: 30}                                  # minutes between the end of attempt n and its re-run
MAX_AGE_H = 6
WAIT_MIN = 25                                               # longest wait for the run to finish (its report job is all that is left)
IDLE_WAIT_MIN = 45                                          # longest wait for the workflow's other runs to finish before the re-run is asked for
FAILED = ('failure', 'timed_out', 'cancelled')


class Refused(Exception):
    pass


def api(path, token, method='GET'):
    req = urllib.request.Request(API + path, method=method, headers={
        'Accept': 'application/vnd.github+json', 'User-Agent': 'resume-uploads', 'X-GitHub-Api-Version': '2022-11-28',
        **({'Authorization': f'Bearer {token}'} if token else {})})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            body = r.read().decode('utf-8')
            return json.loads(body) if body.strip() else {}
    except urllib.error.HTTPError as e:
        text = e.read().decode('utf-8', 'replace')
        try:
            text = json.loads(text).get('message', text)
        except (json.JSONDecodeError, AttributeError):
            pass
        raise Refused(f'HTTP {e.code} from {method} {path}: {str(text)[:300]}')
    except (urllib.error.URLError, OSError, json.JSONDecodeError) as e:
        raise Refused(f'{e} from {method} {path}')


def latest(jobs):
    """Each job of a run as it last ran. A re-run of the failed jobs leaves the others as they were, and GitHub lists
    a job once for every attempt it ran in; the highest attempt is the one that counts."""
    out = {}
    for j in jobs:
        name = j.get('name') or ''
        if name not in out or (j.get('run_attempt') or 1) >= (out[name].get('run_attempt') or 1):
            out[name] = j
    return list(out.values())


def all_jobs(repo, run_id, token):
    jobs, page = [], 1
    while True:
        got = api(f'/repos/{repo}/actions/runs/{run_id}/jobs?filter=all&per_page=100&page={page}', token).get('jobs', [])
        jobs += got
        if len(got) < 100:
            return latest(jobs)
        page += 1


def busy(repo, run, token):
    """True while another run of the same workflow is queued or in progress (the re-run would wait behind it)."""
    wf = run.get('workflow_id')
    if not wf:
        return False
    runs = api(f'/repos/{repo}/actions/workflows/{wf}/runs?per_page=30', token).get('workflow_runs', [])
    return any(r.get('status') != 'completed' and r.get('id') != run.get('id') for r in runs)


def refused(job):
    return any(s.get('name') == REFUSED_STEP and s.get('conclusion') == 'success' for s in job.get('steps') or [])


def plan(run, jobs, now=None):
    """What to do with a finished run: ('rerun-failed', [], why) = re-run every failed job, ('rerun-job', [job], why) =
    re-run that one leg, ('none', [], why) = leave it. `jobs` is latest()'s list."""
    attempt = int(run.get('run_attempt') or 1)
    if run.get('status') != 'completed':
        return 'none', [], f"the run is {run.get('status')}, not finished"
    if run.get('conclusion') != 'failure':
        return 'none', [], f"the run ended as {run.get('conclusion')}: nothing failed"
    now = now or datetime.datetime.now(datetime.timezone.utc)
    try:
        age_h = (now - datetime.datetime.fromisoformat(str(run.get('created_at')).replace('Z', '+00:00'))).total_seconds() / 3600
    except ValueError:
        age_h = 0.0
    if age_h > MAX_AGE_H:
        return 'none', [], f'the run started {age_h:.1f} hours ago, more than {MAX_AGE_H}: too late to post its video by itself'
    failed = [j for j in jobs if j.get('conclusion') in FAILED]
    legs = [j for j in failed if re.search(UPLOAD_JOBS, j.get('name') or '')]
    others = [j['name'] for j in failed if j not in legs and not re.search(BYSTANDERS, j.get('name') or '') and not re.search(RESUME_JOB, j.get('name') or '')]
    if others:
        return 'none', [], 'more than an upload failed (' + ', '.join(others) + '): not this script\'s to repair'
    if not legs:
        return 'none', [], 'no upload leg failed'
    if attempt >= MAX_ATTEMPTS:
        return 'none', [], (f'attempt {attempt} of {MAX_ATTEMPTS} failed too (' + ', '.join(j['name'] for j in legs) + '): '
                            'run "Upload - YouTube / Instagram" by hand with the folder once the platform is back')
    stay = [j for j in legs if refused(j)]
    again = [j for j in legs if j not in stay]
    if not again:
        return 'none', [], 'Instagram refused the video (' + ', '.join(j['name'] for j in stay) + '): the same file would be refused again'
    if stay:
        # one leg at a time is all GitHub re-runs next to a leg that must stay: the one whose last try is the oldest
        again.sort(key=lambda j: (str(j.get('completed_at') or ''), j.get('run_attempt') or 1))
        return 'rerun-job', again[:1], (f"{again[0]['name']} is run again on its own: " + ', '.join(j['name'] for j in stay) + ' was refused by Instagram and stays as it is')
    return 'rerun-failed', [], 'run again: ' + ', '.join(j['name'] for j in again)


def pending(run, jobs, now):
    """True while a re-run of this run's failed uploads is still to come: the run asked for one (its RESUME_JOB job ran),
    plan() would grant it, and the wait for it (DELAY_MIN, plus 10 minutes for the queue) is not over. Used by the
    guard so that a slot whose video is about to be uploaded again is not given to a second video."""
    if not any(re.search(RESUME_JOB, j.get('name') or '') and j.get('conclusion') == 'success' for j in jobs):
        return False
    if plan(run, jobs, now)[0] == 'none':
        return False
    try:
        ended = datetime.datetime.fromisoformat(str(run.get('updated_at')).replace('Z', '+00:00'))
    except ValueError:
        return False
    return (now - ended).total_seconds() / 60 < DELAY_MIN.get(int(run.get('run_attempt') or 1), 0) + 10


def note(text):
    print(text)
    path = os.environ.get('GITHUB_STEP_SUMMARY')
    if path:
        with open(path, 'a', encoding='utf-8') as f:
            f.write(text + '\n\n')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--repo', required=True)
    ap.add_argument('--run-id', required=True)
    ap.add_argument('--attempt', default='', help='the attempt of the run that asked; another attempt by now means someone else re-ran it')
    ap.add_argument('--dry', action='store_true', help='say what would be done; wait for nothing, re-run nothing')
    a = ap.parse_args()
    token = os.environ.get('GITHUB_TOKEN', '')
    run_id = re.sub(r'\D', '', a.run_id)
    if not run_id:
        note(f'no run id in {a.run_id!r}')
        return 1
    asked = int(a.attempt) if a.attempt.strip().isdigit() else None

    def read():
        run = api(f'/repos/{a.repo}/actions/runs/{run_id}', token)
        return run, int(run.get('run_attempt') or 1)

    try:
        run, attempt = read()
        url = run.get('html_url') or f'run {run_id}'
        if asked is not None and attempt != asked:
            note(f'{url} is on attempt {attempt}, this request was made by attempt {asked}: already re-run, nothing to do')
            return 0
        waited = 0
        while run.get('status') != 'completed' and not a.dry and waited < WAIT_MIN * 60:
            time.sleep(20); waited += 20
            run, attempt = read()
        action, legs, why = plan(run, all_jobs(a.repo, run_id, token))
        if action == 'none' or a.dry:
            note(f'{url} (attempt {attempt}): ' + ('would be ' if a.dry and action != 'none' else '') + (why if action != 'none' else f'left as it is - {why}'))
            return 0
        delay = DELAY_MIN.get(attempt, 0)
        print(f'{url} (attempt {attempt}): {why}; waiting {delay} minutes first, the platform may need them', flush=True)
        time.sleep(delay * 60)
        idle = 0
        while idle < IDLE_WAIT_MIN * 60 and busy(a.repo, run, token):
            if not idle:
                print('another run of this workflow is queued or in progress: the re-run waits until it is over', flush=True)
            time.sleep(30); idle += 30
        run, now_attempt = read()
        if now_attempt != attempt or run.get('status') != 'completed':
            note(f'{url} was re-run by someone else meanwhile (attempt {now_attempt}, {run.get("status")}): nothing to do')
            return 0
        action, legs, why = plan(run, all_jobs(a.repo, run_id, token))
        if action == 'none':
            note(f'{url} (attempt {attempt}): left as it is - {why}')
            return 0
        if action == 'rerun-job':
            api(f"/repos/{a.repo}/actions/jobs/{legs[0]['id']}/rerun", token, 'POST')
        else:
            api(f'/repos/{a.repo}/actions/runs/{run_id}/rerun-failed-jobs', token, 'POST')
        note(f'{url}: attempt {attempt + 1} of {MAX_ATTEMPTS} started - {why}')
        return 0
    except Refused as e:
        note(f'::error::could not run the failed uploads of run {run_id} again: {e}')
        return 1


if __name__ == '__main__':
    sys.exit(main())
