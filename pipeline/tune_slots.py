#!/usr/bin/env python3
"""Move each guarded workflow's publishing slot to the hour of the day that gets its channel the most views, and move
it back when that did not work. The daily `slots` task of the Maintain workflow runs this right after
pipeline/yt_analytics.py; the decision is written to notes/slots.json on the videos branch.

The loop, per workflow (the ones whose guard line carries --slots <id>):

  watch   Every day: every video the workflow's channels published in the last 3 days (from any workflow, manual uploads
          too; at least 20 hours old so the counts had time) is bucketed by the IST hour it went live. The best hour wins
          a trial when it beats the slot's own median by 25 % or more and is backed by 2+ videos on 2+ days, lies inside
          the workflow's cron range, is 30 min clear of every other workflow's slot and 2 h clear of the workflow's own
          other slot, leaves 30 min before the workflow's latest start (LAST_START_UTC, the guard's --not-after: the
          story channel's uploads after 4:30 pm IST were never shown), and is not cooling down from a failed trial.
          The workflow's due time nearest to that hour moves.
  trial   After 3 days the workflow's own videos published in the new slot (the 3 hours after the due time) are compared
          with the median the old slot had (the reference). Worked (median >= reference and > 0): the slot stays and the
          watch starts again from there. Did not work, or fewer than 2 videos in 6 days: back to the configured DUE_UTC
          of the workflow file (the original slot), and that hour is not tried again for 14 days.

Guard and dashboard read the active due times from notes/slots.json while it is less than 4 days old
(pipeline/published_today.py --slots <id>, dashboard/src/lib/slots.ts), so when Maintain stops running the configured
slots apply again by themselves. The repository variable SLOT_TUNING=off (passed here as --reset) puts every workflow
back on its configured slot and forgets the state.

usage: tune_slots.py --analytics DIR --workflows .github/workflows --indexes SITE --out notes/slots.json
                     [--previous SITE/notes/slots.json] [--now ISO-8601] [--reset]
Writes a readable summary to $GITHUB_STEP_SUMMARY when set. Exit code 0 unless the inputs cannot be read.
"""
import argparse, json, os, re, statistics, sys
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from learn_feedback import fetch_index, norm  # noqa: E402  (same title matching as the audience notes)

IST = timezone(timedelta(hours=5, minutes=30))
WATCH_DAYS = 3          # the hours are judged on the videos of the last 3 days
TRIAL_DAYS = 3          # a moved slot is judged after 3 days
TRIAL_MAX_DAYS = 6      # ... or given up when it still has too few videos after 6
COOLDOWN_DAYS = 14      # an hour that failed its trial is not tried again for 2 weeks
MIN_GAIN = 1.25         # the best hour must beat the slot's own median by 25 % ...
MIN_VIEWS = 20          # ... and have a median of at least this many views (no chasing noise among flops)
MIN_N = 2               # videos behind an hour (on 2+ days) and own videos in a slot before any comparison
MIN_AGE_H = 20          # a video counts once it is this old (the views had a day to come in)
SLOT_HOURS = 3          # a video published within this many hours after a due time belongs to that slot
SPACING_MIN = 30        # a slot stays this far from every other workflow's slot ...
OWN_SPACING_MIN = 120   # ... and this far from the workflow's own other slot
LATEST_MARGIN_MIN = 30  # ... and this far before the workflow's latest start (LAST_START_UTC), so one retry still fits
HISTORY_KEEP = 30


# ---------- time helpers (all clocks are minutes of the day; UTC unless named ist) ----------

def to_min(hhmm):
    h, m = hhmm.split(':')
    return int(h) * 60 + int(m)


def to_hhmm(m):
    m %= 1440
    return f'{m // 60:02d}:{m % 60:02d}'


def utc_to_ist(m):
    return (m + 330) % 1440


def ist_to_utc(m):
    return (m - 330) % 1440


def clock_ist(m_utc):
    m = utc_to_ist(m_utc)
    h, mm = divmod(m, 60)
    return f'{h % 12 or 12}:{mm:02d} {"am" if h < 12 else "pm"}'


def hour_ist(h):
    return f'{h % 12 or 12} {"am" if h < 12 else "pm"}'


def median(xs):
    return round(statistics.median(xs), 1) if xs else None


# ---------- the workflow files: due times, crons, index, group ----------

def cron_field(field, lo, hi):
    """The values a cron minute / hour field stands for (lists, ranges, steps, *)."""
    out = set()
    for part in field.split(','):
        step = 1
        if '/' in part:
            part, s = part.split('/', 1)
            step = int(s)
        if part == '*':
            a, b = lo, hi
        elif '-' in part:
            a, b = (int(x) for x in part.split('-', 1))
        else:
            a = b = int(part)
        out |= set(range(a, b + 1, step))
    return out


def cron_ticks(expr):
    """Minutes of the UTC day a daily cron fires at (day fields are ignored: every schedule here is daily)."""
    fields = expr.split()
    if len(fields) < 2:
        return set()
    return {h * 60 + m for h in cron_field(fields[1], 0, 23) for m in cron_field(fields[0], 0, 59)}


def parse_workflow(path):
    """{id, file, index, group, configured (UTC HH:MM list), target, ticks, last} for a workflow whose guard carries
    --slots, None for every other file. last = LAST_START_UTC in minutes (the guard's --not-after) or None."""
    text = Path(path).read_text(encoding='utf-8', errors='replace')
    guard = re.search(r'published_today\.py[^\n]*--index\s+(\S+)[^\n]*--slots\s+([A-Za-z0-9_-]+)', text)
    due = re.search(r"^\s+DUE_UTC:\s*'([^']*)'", text, re.M)
    if not guard or not due:
        return None
    target = re.search(r"^\s+DAILY_TARGET:\s*'(\d+)'", text, re.M)
    last = re.search(r"^\s+LAST_START_UTC:\s*'(\d{1,2}:\d{2})'", text, re.M)
    group = re.search(r'uses:\s*\./\.github/workflows/upload-video\.yml[^\n]*\n(?:[ \t]+\S[^\n]*\n)*?[ \t]+group:[ \t]*([A-Za-z0-9_-]+)', text)
    ticks = set()
    for m in re.finditer(r"^\s+-\s+cron:\s*'([^']+)'", text, re.M):   # commented-out crons do not match (the # comes first)
        ticks |= cron_ticks(m.group(1))
    configured = sorted(to_hhmm(to_min(t)) for t in due.group(1).replace(',', ' ').split())
    return {'id': guard.group(2), 'file': Path(path).name, 'index': guard.group(1), 'group': (group.group(1) if group else '').lower(),
            'configured': configured, 'target': int(target.group(1)) if target else len(configured), 'ticks': ticks,
            'last': to_min(last.group(1)) if last else None}


def load_specs(workflows_dir):
    """The tunable workflows: a guard with --slots and a live schedule (one whose crons are commented out, like the
    paused stickman reel, is neither moved nor in anyone's way)."""
    specs = [parse_workflow(p) for p in sorted(Path(workflows_dir).glob('generate-*.yml'))]
    return [s for s in specs if s and s['ticks']]


# ---------- the videos: analytics rows tagged with the workflow that made them ----------

def load_rows(analytics_dir, specs, indexes_dir, now):
    """Per upload group the channel videos: [{'at' (UTC datetime), 'ist_min', 'ist_date', 'hour', 'age_h', 'views', 'wf', 'title'}]."""
    tags = {}
    for s in specs:
        for e in fetch_index(None, s['index'], indexes_dir) or []:
            if isinstance(e, dict):
                for key in ('title', 'topic'):
                    if e.get(key):
                        tags.setdefault(norm(e[key]), s['id'])
    by_group, skipped = {}, 0
    for p in sorted(Path(analytics_dir).glob('*.json')):
        try:
            info = json.loads(p.read_text(encoding='utf-8'))
        except (OSError, json.JSONDecodeError):
            continue
        if not isinstance(info, dict) or not isinstance(info.get('videos'), list):
            continue
        groups = {g.lower() for g in (info.get('groups') or [])}
        rows = []
        for v in info['videos']:
            at = v.get('published_at')
            if not at:
                skipped += 1   # analytics written before published_at existed (dates only): no hour to learn from
                continue
            try:
                at = datetime.fromisoformat(str(at).replace('Z', '+00:00')).astimezone(timezone.utc)
            except ValueError:
                continue
            ist = at.astimezone(IST)
            rows.append({'at': at, 'ist_min': ist.hour * 60 + ist.minute, 'ist_date': ist.date(), 'hour': ist.hour,
                         'age_h': (now - at).total_seconds() / 3600, 'views': int(v.get('public_views') or 0),
                         'wf': tags.get(norm(v.get('title'))), 'title': str(v.get('title') or '')[:60], 'channel': info.get('channel', '')})
        # a channel without a group receives every workflow's uploads, so its videos count for every group
        for g in groups or {s['group'] for s in specs}:
            by_group.setdefault(g, []).extend(rows)
    return by_group, skipped


def in_slot(row, due_utc_min):
    """Published within SLOT_HOURS after this due time (IST clock, same for every day)."""
    start = utc_to_ist(due_utc_min)
    return 0 <= (row['ist_min'] - start) % 1440 < SLOT_HOURS * 60


def recent(rows, today, days=WATCH_DAYS):
    first = today - timedelta(days=days)
    return [r for r in rows if r['ist_date'] >= first and r['age_h'] >= MIN_AGE_H]


def hour_table(rows):
    table = {}
    for r in rows:
        b = table.setdefault(r['hour'], {'views': [], 'days': set()})
        b['views'].append(r['views'])
        b['days'].add(r['ist_date'])
    return {h: {'n': len(b['views']), 'days': len(b['days']), 'median': median(b['views'])} for h, b in table.items()}


# ---------- the state machine ----------

def fresh_state(spec, today, note):
    return {'configured': spec['configured'], 'active': list(spec['configured']), 'phase': 'watch', 'since': today.isoformat(),
            'trial': None, 'cooldown': {}, 'history': [{'date': today.isoformat(), 'event': note}], 'summary': note}


def note(st, today, text):
    st['history'] = ([*st.get('history', []), {'date': today.isoformat(), 'event': text}])[-HISTORY_KEEP:]
    st['summary'] = text


def covered(spec, due_min):
    """Cron ticks fall in each of the two hours after this due time, so GitHub's schedule can make the video and retry it."""
    gaps = [(t - due_min) % 1440 for t in spec['ticks']]
    return any(g < 60 for g in gaps) and any(60 <= g < 120 for g in gaps)


def spacing_ok(new_due, others, own):
    gap = lambda a, b: min((a - b) % 1440, (b - a) % 1440)
    return all(gap(new_due, o) >= SPACING_MIN for o in others) and all(gap(new_due, o) >= OWN_SPACING_MIN for o in own)


def choose(spec, st, rows, today, others):
    """Watch phase: start a trial when a better hour exists, else stay. Returns the log line."""
    window = recent(rows, today)
    table = hour_table(window)
    active = [to_min(t) for t in st['active']]
    own_views = [[r['views'] for r in window if r['wf'] == spec['id'] and in_slot(r, d)] for d in active]
    ranked = sorted(table.items(), key=lambda kv: (-(kv[1]['median'] or 0), -kv[1]['n']))
    cooldown = {int(h): date.fromisoformat(d) for h, d in (st.get('cooldown') or {}).items()}
    reasons = []
    tail = lambda: f' ({"; ".join(reasons)})' if reasons else ''
    for hour, b in ranked:
        if b['n'] < MIN_N or b['days'] < MIN_N:
            continue
        i = min(range(len(active)), key=lambda k: abs(utc_to_ist(active[k]) - hour * 60))
        if utc_to_ist(active[i]) // 60 == hour:
            return f'stays at {clock_ist(active[i])}: the best usable hour of the last {WATCH_DAYS} days is its own ({hour_ist(hour)}, median {b["median"]} views over {b["n"]}){tail()}'
        if len(own_views[i]) < MIN_N:
            return f'stays at {clock_ist(active[i])}: only {len(own_views[i])} of its own videos in that slot in the last {WATCH_DAYS} days, nothing to compare {hour_ist(hour)} with yet{tail()}'
        ref = median(own_views[i])
        if b['median'] < max(ref * MIN_GAIN, MIN_VIEWS):
            return f'stays at {clock_ist(active[i])}: {hour_ist(hour)} (median {b["median"]} over {b["n"]}) does not beat its own median {ref} by {int((MIN_GAIN - 1) * 100)} % (and {MIN_VIEWS} views at least){tail()}'
        if hour in cooldown and cooldown[hour] > today:
            reasons.append(f'{hour_ist(hour)} cooling down until {cooldown[hour]}')
            continue
        new_due = ist_to_utc(hour * 60)
        if spec.get('last') is not None and new_due + LATEST_MARGIN_MIN > spec['last']:
            reasons.append(f'{hour_ist(hour)} is too close to the workflow\'s latest start ({clock_ist(spec["last"])})')
            continue
        if not covered(spec, new_due):
            reasons.append(f'{hour_ist(hour)} has no cron slot')
            continue
        if not spacing_ok(new_due, others, [d for k, d in enumerate(active) if k != i]):
            reasons.append(f'{hour_ist(hour)} too close to another slot')
            continue
        new_active = sorted(to_hhmm(d) for d in active[:i] + [new_due] + active[i + 1:])
        st.update({'active': new_active, 'phase': 'trial', 'since': today.isoformat(),
                   'trial': {'from': to_hhmm(active[i]), 'to': to_hhmm(new_due), 'hour_ist': hour, 'reference': ref,
                             'candidate_median': b['median'], 'candidate_n': b['n']}})
        return (f'trial: {clock_ist(active[i])} -> {clock_ist(new_due)} IST; {hour_ist(hour)} had median {b["median"]} views over {b["n"]} videos '
                f'against {ref} in its own slot; judged on {(today + timedelta(days=TRIAL_DAYS)).isoformat()}{tail()}')
    where = ' and '.join(clock_ist(d) for d in active)
    return f'stays at {where}: no better hour with {MIN_N}+ videos on {MIN_N}+ days in the last {WATCH_DAYS} days{tail()}'


def evaluate(spec, st, rows, today):
    """Trial phase: keep the moved slot, keep waiting, or fall back to the configured one. Returns the log line."""
    t = st['trial']
    since = date.fromisoformat(st['since'])
    elapsed = (today - since).days
    own = [r['views'] for r in rows if r['wf'] == spec['id'] and r['ist_date'] >= since and r['age_h'] >= MIN_AGE_H and in_slot(r, to_min(t['to']))]
    where = clock_ist(to_min(t['to']))
    if elapsed < TRIAL_DAYS:
        return f'trial at {where}, day {elapsed + 1} of {TRIAL_DAYS}: {len(own)} video(s) so far'
    med = median(own)
    if len(own) < MIN_N:
        if elapsed < TRIAL_MAX_DAYS:
            return f'trial at {where}: only {len(own)} video(s) in the slot after {elapsed} days, waiting up to {TRIAL_MAX_DAYS}'
        verdict = f'did not work: only {len(own)} video(s) landed in the slot in {elapsed} days'
    elif med > 0 and med >= t['reference']:
        st.update({'phase': 'watch', 'since': today.isoformat(), 'trial': None})
        return f'kept {where}: median {med} views over {len(own)} against {t["reference"]} before; watching again from here'
    else:
        verdict = f'did not work: median {med} views over {len(own)} against {t["reference"]} before'
    cooldown = dict(st.get('cooldown') or {})
    cooldown[str(t['hour_ist'])] = (today + timedelta(days=COOLDOWN_DAYS)).isoformat()
    st.update({'active': list(st['configured']), 'phase': 'watch', 'since': today.isoformat(), 'trial': None, 'cooldown': cooldown})
    back = ' and '.join(clock_ist(to_min(d)) for d in st['configured'])
    return f'{where} {verdict}; back to {back} (the configured slot), {hour_ist(t["hour_ist"])} not tried again until {cooldown[str(t["hour_ist"])]}'


def step(spec, st, rows, today, others):
    """One daily decision for one workflow. Mutates and returns the state; the log line is in st['summary']."""
    if not st or st.get('configured') != spec['configured'] or len(st.get('active') or []) != len(spec['configured']):
        why = 'first run' if not st else 'the configured slot changed'
        st = fresh_state(spec, today, f'{why}: on the configured slot ' + ' and '.join(clock_ist(to_min(d)) for d in spec['configured']))
    st['cooldown'] = {h: d for h, d in (st.get('cooldown') or {}).items() if date.fromisoformat(d) > today}
    if st['phase'] == 'trial' and st.get('trial'):
        line = evaluate(spec, st, rows, today)
        if st['phase'] == 'watch' and not st['trial']:
            note(st, today, line)
            return st
    else:
        line = choose(spec, st, rows, today, others)
    if line.startswith(('trial:',)) or st.get('summary') != line:
        note(st, today, line)
    return st


def run(specs, by_group, previous, today, reset=False):
    """Every workflow's new state. A slot keeps its distance from the other workflows' current slots: the ones decided
    earlier in this run as they are now, the rest as the previous file (or the workflow file) has them."""
    prev_all = (previous.get('workflows') or {}) if isinstance(previous, dict) else {}
    current = {s['id']: list((prev_all.get(s['id']) or {}).get('active') or s['configured']) for s in specs}
    out = {}
    for spec in specs:
        if reset:
            out[spec['id']] = fresh_state(spec, today, 'reset: on the configured slot ' + ' and '.join(clock_ist(to_min(d)) for d in spec['configured']))
        else:
            others = [to_min(t) for sid, due in current.items() if sid != spec['id'] for t in due]
            out[spec['id']] = step(spec, prev_all.get(spec['id']), by_group.get(spec['group'], []), today, others)
        current[spec['id']] = out[spec['id']]['active']
    return out


# ---------- reporting ----------

def summary_md(states, specs, by_group, today, skipped):
    lines = [f'## Publishing slots ({today} IST)', '']
    for spec in specs:
        st = states[spec['id']]
        active = ' and '.join(clock_ist(to_min(d)) for d in st['active'])
        conf = ' and '.join(clock_ist(to_min(d)) for d in st['configured'])
        tag = f' (configured {conf})' if st['active'] != st['configured'] else ''
        lines.append(f'- **{spec["id"]}**: {active}{tag}, {st["phase"]} since {st["since"]}. {st["summary"]}')
    lines.append('')
    for g in sorted(by_group):
        table = hour_table(recent(by_group[g], today))
        if not table:
            continue
        lines += [f'Group `{g}`, videos of the last {WATCH_DAYS} days by IST hour (at least {MIN_AGE_H} h old):', '', '| Hour | Videos | Days | Median views |', '|---|---|---|---|']
        lines += [f'| {hour_ist(h)} | {b["n"]} | {b["days"]} | {b["median"]} |' for h, b in sorted(table.items())]
        lines.append('')
    if skipped:
        lines.append(f'{skipped} video(s) had no publish time in the analytics (written before published_at existed) and were left out.')
    return '\n'.join(lines)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--analytics', required=True, help='directory with the per-channel JSON from yt_analytics.py')
    ap.add_argument('--workflows', default='.github/workflows')
    ap.add_argument('--indexes', required=True, help='checkout of the videos branch (the indexes)')
    ap.add_argument('--previous', default='', help='the slots.json of the last run (default: <indexes>/notes/slots.json)')
    ap.add_argument('--out', required=True)
    ap.add_argument('--now', default='', help='ISO-8601 instant to evaluate at instead of now (testing)')
    ap.add_argument('--reset', action='store_true', help='every workflow back on its configured slot, state forgotten (SLOT_TUNING=off)')
    a = ap.parse_args()

    now = datetime.fromisoformat(a.now).astimezone(timezone.utc) if a.now else datetime.now(timezone.utc)
    today = now.astimezone(IST).date()
    specs = load_specs(a.workflows)
    if not specs:
        print(f'::warning::no workflow in {a.workflows} has a guard with --slots; nothing to tune')
        return
    prev_path = Path(a.previous) if a.previous else Path(a.indexes) / 'notes' / 'slots.json'
    previous = {}
    if prev_path.is_file():
        try:
            previous = json.loads(prev_path.read_text(encoding='utf-8'))
        except json.JSONDecodeError:
            print(f'::warning::{prev_path} is not valid JSON; starting from the configured slots')
    by_group, skipped = load_rows(a.analytics, specs, a.indexes, now)
    states = run(specs, by_group, previous, today, reset=a.reset)

    for spec in specs:
        st = states[spec['id']]
        print(f'{spec["id"]}: {" and ".join(clock_ist(to_min(d)) for d in st["active"])} IST [{st["phase"]}] - {st["summary"]}')
    doc = {'generated': now.isoformat(timespec='seconds'), 'date': today.isoformat(), 'version': 1,
           'about': 'Publishing slots chosen from the channels\' views by pipeline/tune_slots.py (Maintain, task slots). '
                    'active = UTC due times the guard uses while this file is under 4 days old; configured = DUE_UTC of the workflow file.',
           'workflows': states}
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text(json.dumps(doc, indent=1, ensure_ascii=False) + '\n', encoding='utf-8')
    md = summary_md(states, specs, by_group, today, skipped)
    if os.environ.get('GITHUB_STEP_SUMMARY'):
        with open(os.environ['GITHUB_STEP_SUMMARY'], 'a', encoding='utf-8') as f:
            f.write(md + '\n')
    else:
        print(md)


if __name__ == '__main__':
    main()
