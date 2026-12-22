"""What starts a run of the Maintain workflow decides which of its jobs run (.github/workflows/maintain.yml).

The workflow holds what used to be five workflows. A job's `if`, the run's name and its concurrency group are GitHub
expressions, and the scheduled paths cannot be started by hand to see what they do, so they are evaluated here."""
import re, unittest
from pathlib import Path

TEXT = (Path(__file__).resolve().parents[2] / '.github' / 'workflows' / 'maintain.yml').read_text(encoding='utf-8')
TOKEN = re.compile(r"\s*(?:(?P<str>'(?:[^']|'')*')|(?P<op>&&|\|\||==|!=|[!(),])|(?P<name>[A-Za-z_][\w.]*))")


def truthy(v):
    return v not in (None, False, '', 0)


def number(v):
    if v is None or v == '':
        return 0.0
    try:
        return float(v)
    except (TypeError, ValueError):
        return float('nan')


def same(a, b):
    """GitHub's ==: strings ignore case; values of different types are compared as numbers (null is 0, a word is NaN)."""
    if isinstance(a, str) and isinstance(b, str):
        return a.lower() == b.lower()
    return a == b if type(a) is type(b) else number(a) == number(b)


def evaluate(expr, ctx):
    """The value of a GitHub expression: context lookups, strings, ! == != && ||, startsWith, format, cancelled."""
    expr = expr.strip()
    expr = expr[3:-2].strip() if expr.startswith('${{') else expr
    toks, pos = [], 0
    while pos < len(expr):
        m = TOKEN.match(expr, pos)
        assert m, f'cannot read {expr[pos:pos + 30]!r}'
        toks.append((m.lastgroup, m.group(m.lastgroup)))
        pos = m.end()
    i = 0

    def peek():
        return toks[i][1] if i < len(toks) else None

    def take(want=None):
        nonlocal i
        kind, val = toks[i]
        assert want is None or val == want, f'{val!r} where {want!r} was expected'
        i += 1
        return kind, val

    def lookup(path):
        cur = ctx
        for part in path.split('.'):
            cur = cur.get(part) if isinstance(cur, dict) else None
        return cur

    def call(name, args):
        if name == 'startsWith':
            return str('' if args[0] is None else args[0]).lower().startswith(str(args[1]).lower())
        if name == 'format':
            return re.sub(r'\{(\d+)\}', lambda m: str(args[1 + int(m.group(1))]), args[0])
        if name == 'cancelled':
            return False
        raise AssertionError(f'function {name} is not known here')

    def primary():
        kind, val = take()
        if kind == 'op':
            assert val == '(', val
            v = either()
            take(')')
            return v
        if kind == 'str':
            return val[1:-1].replace("''", "'")
        if peek() == '(':
            take('(')
            args = []
            while peek() != ')':
                args.append(either())
                if peek() == ',':
                    take(',')
            take(')')
            return call(val, args)
        return {'true': True, 'false': False, 'null': None}[val] if val in ('true', 'false', 'null') else lookup(val)

    def unary():
        if peek() == '!':
            take('!')
            return not truthy(unary())
        return primary()

    def equal():
        v = unary()
        while peek() in ('==', '!='):
            op = take()[1]
            w = unary()
            v = same(v, w) if op == '==' else not same(v, w)
        return v

    def both():
        v = equal()
        while peek() == '&&':
            take('&&')
            w = equal()
            v = w if truthy(v) else v
        return v

    def either():
        v = both()
        while peek() == '||':
            take('||')
            w = both()
            v = v if truthy(v) else w
        return v

    out = either()
    assert i == len(toks), f'{expr!r} was not read to its end'
    return out


def line(key, indent=''):
    return re.search(rf'^{indent}{re.escape(key)}: (.+)$', TEXT, re.M).group(1)


RUN_NAME, GROUP, CANCEL = line('run-name'), line('group', '  '), line('cancel-in-progress', '  ')
CRONS = re.findall(r"^    - cron: '([^']+)'", TEXT, re.M)
TASKS = re.search(r'^        options: \[(.+)\]$', TEXT, re.M).group(1).split(', ')
JOB_IDS = re.findall(r'^  (\w+):$', TEXT.split('\njobs:\n', 1)[1], re.M)
JOBS = dict(re.findall(r'^  (\w+):\n    name: .*\n(?:    (?:needs:|#).*\n)*    if: (.+)$', TEXT, re.M))
PARTS = {k: line(k, '  ') for k in ('NOTES', 'USE_META', 'SLOTS')}   # what the notes job does in this run
DEFAULTS = dict(task='notes', days=28, videos=60, use_meta=True, reset_slots=False, keep_days=14, dry_run=False, warn_days=14,
                seed='', run_id='', attempt='')

# cron line -> the jobs that run, the run's name, its concurrency group
CRON = {'23 22 */2 * *': ({'notes'}, 'notes', 'maintain'), '53 22 * * *': ({'notes'}, 'slots', 'maintain'),
        '30 20 * * 0': ({'cleanup'}, 'cleanup', 'maintain'), '35 0 * * *': ({'extend', 'watch'}, 'secrets', 'secrets'),
        '32 6-12 * * *': ({'reupload'}, 'reupload', 'reupload')}
# task by hand -> the jobs that run, the run's concurrency group
TASK = {'notes': ({'notes'}, 'maintain'), 'report': ({'notes'}, 'maintain'), 'slots': ({'notes'}, 'maintain'),
        'cleanup': ({'cleanup'}, 'maintain'), 'secrets': ({'extend', 'watch'}, 'secrets'),
        'secrets-extend': ({'extend'}, 'secrets'), 'secrets-watch': ({'watch'}, 'secrets'),
        'check': ({'quotas', 'metaai'}, 'check-99'), 'check-quotas': ({'quotas'}, 'check-99'), 'check-metaai': ({'metaai'}, 'check-99'),
        'resume': ({'resume'}, 'resume-uploads-555'), 'deploy': ({'deploy'}, 'deploy-dashboard'), 'reupload': ({'reupload'}, 'reupload')}


def started(event, schedule=None, **inputs):
    return {'github': {'event_name': event, 'event': {'schedule': schedule}, 'run_id': 99},
            'inputs': dict(DEFAULTS, **inputs) if event == 'workflow_dispatch' else {}}


def running(ctx):
    return {job for job, cond in JOBS.items() if truthy(evaluate(cond, ctx))}


def parts(ctx):
    return {k for k, expr in PARTS.items() if truthy(evaluate(expr, ctx))}


class Triggers(unittest.TestCase):
    def test_no_job_runs_on_every_trigger(self):
        self.assertEqual(sorted(JOBS), sorted(JOB_IDS))                    # a job without an `if` would run with every task

    def test_a_cron_line_runs_its_own_jobs(self):
        self.assertEqual(sorted(CRONS), sorted(CRON))                      # a cron line that no job answers to runs nothing
        for cron, (jobs, name, group) in CRON.items():
            ctx = started('schedule', cron)
            self.assertEqual(running(ctx), jobs, cron)
            self.assertEqual((evaluate(RUN_NAME, ctx), evaluate(GROUP, ctx), truthy(evaluate(CANCEL, ctx))), (name, group, False), cron)

    def test_a_task_by_hand_runs_its_own_jobs(self):
        self.assertEqual(sorted(TASKS), sorted(TASK))
        for task, (jobs, group) in TASK.items():
            ctx = started('workflow_dispatch', task=task, run_id='555')
            self.assertEqual(running(ctx), jobs, task)
            self.assertEqual(evaluate(RUN_NAME, ctx), 'resume 555' if task == 'resume' else task)
            self.assertEqual((evaluate(GROUP, ctx), truthy(evaluate(CANCEL, ctx))), (group, task == 'deploy'), task)

    def test_a_push_to_the_dashboard_only_deploys(self):
        ctx = started('push')
        self.assertEqual(running(ctx), {'deploy'})
        self.assertEqual((evaluate(RUN_NAME, ctx), evaluate(GROUP, ctx), truthy(evaluate(CANCEL, ctx))), ('deploy', 'deploy-dashboard', True))

    def test_the_notes_job_does_the_part_that_was_asked_for(self):
        self.assertEqual(parts(started('schedule', '23 22 */2 * *')), {'NOTES', 'USE_META'})
        self.assertEqual(parts(started('schedule', '53 22 * * *')), {'SLOTS'})
        self.assertEqual(parts(started('workflow_dispatch', task='notes', use_meta=False)), {'NOTES'})
        self.assertEqual(parts(started('workflow_dispatch', task='report')), set())


if __name__ == '__main__':
    unittest.main()
