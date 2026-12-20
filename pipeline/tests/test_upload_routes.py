"""Where each video is uploaded: the opt-in groups of pipeline/notebooklm/upload_accounts.py (mythology = the Meta AI
mythology video's own YouTube channel, fact = the Meta AI fact video's own Instagram page) and the upload jobs of the
two workflows that use them.

    .venv\\Scripts\\python -m unittest pipeline.tests.test_upload_routes -v     (from the repository root)
"""
import argparse, contextlib, io, json, os, re, sys, unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'pipeline'))
sys.path.insert(0, str(ROOT / 'pipeline' / 'notebooklm'))
import learn_feedback  # noqa: E402
import upload_accounts as ua  # noqa: E402

# the accounts of 20 Dec: one YouTube channel and one Instagram page per channel, each tagged
TODAY = {'YT_CLIENT_ID': 'id', 'YT_CLIENT_SECRET': 'secret',
         'YT_USER1_REFRESH_TOKEN': 'r1', 'YT_USER1_FOR': 'story', 'YT_USER2_REFRESH_TOKEN': 'r2', 'YT_USER2_FOR': 'nlm',
         'IG_USER1_ID': '1', 'IG_USER1_TOKEN': 't1', 'IG_USER1_FOR': 'nlm', 'IG_USER2_ID': '2', 'IG_USER2_TOKEN': 't2', 'IG_USER2_FOR': 'story'}
NEW = {'YT_USER3_REFRESH_TOKEN': 'r3', 'YT_USER3_FOR': 'mythology', 'IG_USER3_ID': '3', 'IG_USER3_TOKEN': 't3', 'IG_USER3_FOR': 'fact'}


def secrets(*sets, drop=()):
    env = {k: v for k, v in os.environ.items() if not k.startswith(('YT_', 'IG_', 'GITHUB_'))}
    for s in sets:
        env.update(s)
    for k in drop:
        env.pop(k, None)
    return mock.patch.dict(os.environ, env, clear=True)


def listed(group, platforms='youtube,instagram'):
    out = io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(io.StringIO()):
        ua.cmd_list(argparse.Namespace(upload='auto', group=group, platforms=platforms))
    return json.loads(out.getvalue())['summary']


def required(group, platforms, also=()):
    """True when `require` lets the run go on."""
    args = argparse.Namespace(group=group, platforms=platforms, also=list(also), no_probe=True)
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        try:
            ua.cmd_require(args)
        except SystemExit as e:
            return not e.code
    return True


class Accounts(unittest.TestCase):
    def test_nothing_changes_without_the_new_accounts(self):
        with secrets(TODAY):
            self.assertEqual(listed('story'), ['youtube/user1', 'instagram/user2'])
            self.assertEqual(listed('nlm'), ['youtube/user2', 'instagram/user1'])
            self.assertEqual(listed('mythology', 'youtube'), [])
            self.assertEqual(listed('fact', 'instagram'), [])
            self.assertTrue(required('story', 'instagram', ['mythology:youtube']), 'the mythology video still has its Instagram account')
            self.assertFalse(required('fact', 'instagram'), 'the fact video has no page yet: its runs stop before making anything')

    def test_new_accounts_take_only_their_own_video(self):
        with secrets(TODAY, NEW):
            self.assertEqual(listed('mythology', 'youtube'), ['youtube/user3'])
            self.assertEqual(listed('fact', 'instagram'), ['instagram/user3'])
            self.assertEqual(listed('story'), ['youtube/user1', 'instagram/user2'])
            self.assertEqual(listed('nlm'), ['youtube/user2', 'instagram/user1'])
            self.assertTrue(required('fact', 'instagram'))

    def test_account_without_for_does_not_take_an_opt_in_group(self):
        with secrets(TODAY, NEW, drop=('YT_USER3_FOR', 'IG_USER3_FOR')):
            self.assertEqual(listed('mythology', 'youtube'), [])
            self.assertEqual(listed('fact', 'instagram'), [])
            self.assertIn('youtube/user3', listed('story'), 'unset still means every other workflow')
        with secrets(TODAY, NEW, {'YT_USER3_FOR': 'all'}):
            self.assertEqual(listed('mythology', 'youtube'), [])

    def test_either_place_is_enough_for_the_mythology_run(self):
        with secrets(TODAY, NEW, drop=('IG_USER2_ID', 'IG_USER2_TOKEN')):
            self.assertTrue(required('story', 'instagram', ['mythology:youtube']))
        with secrets(TODAY, drop=('IG_USER2_ID', 'IG_USER2_TOKEN')):
            self.assertFalse(required('story', 'instagram', ['mythology:youtube']), 'the story YouTube channel does not count')

    def test_notes_follow_the_same_rule(self):
        tagged = {'account': 'user3', 'groups': ['mythology'], 'videos': [], 'titles': []}
        untagged = {'account': 'user4', 'groups': [], 'videos': [], 'titles': []}
        groups = learn_feedback.discover_groups([tagged, untagged], ROOT)
        self.assertIn('mythology', groups)
        self.assertIn('story', groups)
        self.assertNotIn('fact', groups, 'no channel names it, and the untagged one does not take it')
        self.assertEqual(learn_feedback.accounts_for('mythology', [tagged, untagged]), [tagged])
        self.assertEqual(learn_feedback.accounts_for('story', [tagged, untagged]), [untagged])


def upload_jobs(name):
    """{job id: {'if', 'group', 'platforms'}} of the upload-video.yml calls in a workflow file, in file order."""
    text = (ROOT / '.github' / 'workflows' / name).read_text(encoding='utf-8').replace('\r\n', '\n')
    jobs = {}
    for m in re.finditer(r'^  (\w+):\n((?:    .*\n|\n)+)', text, re.M):
        body = m.group(2)
        if 'uses: ./.github/workflows/upload-video.yml' not in body:
            continue
        field = lambda key: (re.search(rf'^\s+{key}:\s*(.+)$', body, re.M) or [None, ''])[1].strip()  # noqa: E731
        jobs[m.group(1)] = {'if': field('if'), 'group': field('group'), 'platforms': field('platforms')}
    return jobs


class Workflows(unittest.TestCase):
    def test_mythology_video(self):
        jobs = upload_jobs('generate-mythology-video.yml')
        self.assertEqual([(j['group'], j['platforms']) for j in jobs.values()], [('mythology', 'youtube'), ('story', 'instagram')],
                         'own YouTube channel first (the slot tuning reads the first group), never the story channel on YouTube')

    def test_fact_video(self):
        jobs = upload_jobs('generate-fact-video.yml')
        self.assertEqual([(j['group'], j['platforms']) for j in jobs.values()], [('fact', 'instagram')],
                         'its own Instagram page and nowhere else: not the fact channel, not YouTube')
        text = (ROOT / '.github' / 'workflows' / 'generate-fact-video.yml').read_text(encoding='utf-8')
        self.assertIn('upload_accounts.py require --group fact --platforms instagram', text)
        self.assertNotIn('--group nlm', text)
        # a scheduled slot makes nothing while no page is tagged: the guard asks before the daily-target check
        guard = text[text.index('  guard:'):text.index('  precheck:')]
        self.assertLess(guard.index('upload_accounts.py list --group fact --platforms instagram'), guard.index('published_today.py'))
        self.assertIn('echo "go=false" >> "$GITHUB_OUTPUT"', guard)

    def test_every_generator_is_reported(self):
        for name in ('generate-mythology-video.yml', 'generate-fact-video.yml'):
            text = (ROOT / '.github' / 'workflows' / name).read_text(encoding='utf-8')
            needs = re.search(r'report:\s*\n\s+name: Report\s*\n\s+needs: \[([^\]]+)\]', text).group(1)
            for job in upload_jobs(name):
                self.assertIn(job, [n.strip() for n in needs.split(',')], f'{name}: a failed {job} must raise the failure issue')


if __name__ == '__main__':
    unittest.main()
