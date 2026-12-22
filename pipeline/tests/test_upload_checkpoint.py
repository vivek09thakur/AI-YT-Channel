"""A finished upload leaves its out file (yt.json / ig.json) whatever fails after it. upload-video.yml runs
pipeline/notebooklm/upload_youtube.py / upload_instagram.py up to 3 times and reads the file as "done, do not repeat",
so an upload that ends non-zero without it is made a second time. No network: the Google client and urlopen are mocked.

    .venv\\Scripts\\python -m unittest pipeline.tests.test_upload_checkpoint -v     (from the repository root)
"""
import contextlib, http.client, io, json, os, shutil, sys, tempfile, unittest
import urllib.error, urllib.parse
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'pipeline' / 'notebooklm'))
import upload_instagram  # noqa: E402

try:
    import upload_youtube  # noqa: E402  (needs google-api-python-client; the runner installs it)
except ImportError:
    upload_youtube = None


def run(module, argv):
    """(exit code, everything printed) of module.main() with these arguments."""
    said = io.StringIO()
    with mock.patch.object(sys, 'argv', [module.__name__] + [str(v) for v in argv]), \
            contextlib.redirect_stdout(said), contextlib.redirect_stderr(said):
        try:
            module.main()
            code = 0
        except SystemExit as e:
            code = e.code or 0
    return code, said.getvalue()


class Folder(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        (self.tmp / 'meta.json').write_text(json.dumps({'title': 'Why Ice Floats', 'comment': 'Did you know this?'}), encoding='utf-8')
        self.out = self.tmp / 'out.json'

    def saved(self):
        return json.loads(self.out.read_text(encoding='utf-8'))


@unittest.skipUnless(upload_youtube, 'google-api-python-client not installed')
class YouTube(Folder):
    UPLOADED = {'id': 'VID', 'url': 'https://youtube.com/shorts/VID', 'privacy': 'public', 'title': 'Why Ice Floats #Shorts'}

    def setUp(self):
        super().setUp()
        (self.tmp / 'reel.mp4').write_bytes(b'')
        (self.tmp / 'thumb.jpg').write_bytes(b'')
        yt = mock.MagicMock()
        self.chunk = yt.videos.return_value.insert.return_value.next_chunk
        self.thumbnail = yt.thumbnails.return_value.set.return_value.execute
        self.comment = yt.commentThreads.return_value.insert.return_value.execute
        self.chunk.return_value = (None, {'id': 'VID'})
        self.comment.return_value = {'id': 'COMMENT'}
        for patch in (mock.patch.object(upload_youtube, 'build', return_value=yt),
                      mock.patch.object(upload_youtube, 'creds_from_env'),
                      mock.patch.object(upload_youtube, 'MediaFileUpload'),
                      mock.patch.object(upload_youtube.time, 'sleep')):
            patch.start()
            self.addCleanup(patch.stop)

    def upload(self):
        return run(upload_youtube, ['--video', self.tmp / 'reel.mp4', '--meta', self.tmp / 'meta.json', '--out', self.out])

    def test_out_file_is_there_before_the_thumbnail_and_the_comment(self):
        at_thumbnail = []

        def thumbnail_fails():
            at_thumbnail.append(self.saved())
            raise ConnectionResetError('connection reset by peer')
        self.thumbnail.side_effect = thumbnail_fails
        self.comment.side_effect = TimeoutError('timed out')
        code, said = self.upload()
        self.assertEqual(code, 0, said)
        self.assertEqual(at_thumbnail, [{**self.UPLOADED, 'comment': ''}])
        self.assertEqual(self.saved(), {**self.UPLOADED, 'comment': ''})
        self.assertEqual(said.count('::warning::'), 2, said)
        self.assertEqual(self.comment.call_count, 1, 'a comment that may have arrived is not sent again')

    def test_network_errors_in_the_upload_are_retried(self):
        self.chunk.side_effect = [ConnectionResetError('connection reset by peer'), http.client.IncompleteRead(b''),
                                  upload_youtube.httplib2.ServerNotFoundError('Unable to find the server'), (None, {'id': 'VID'})]
        code, said = self.upload()
        self.assertEqual(code, 0, said)
        self.assertEqual(self.chunk.call_count, 4)
        self.assertEqual(self.saved(), {**self.UPLOADED, 'comment': 'COMMENT'})

    def test_upload_that_never_gets_through_leaves_no_out_file(self):
        self.chunk.side_effect = ConnectionResetError('connection reset by peer')
        code, said = self.upload()
        self.assertNotEqual(code, 0, said)
        self.assertEqual(self.chunk.call_count, 6)
        self.assertFalse(self.out.exists(), 'no yt.json: the workflow is right to try again')


class Reply:
    """What urlopen gives back: a context manager whose read() is the JSON body."""
    def __init__(self, body):
        self.body = json.dumps(body).encode()

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False

    def read(self):
        return self.body


class Instagram(Folder):
    def publish(self, permalink):
        """Run the uploader against a Graph API that publishes the Reel as media M1; `permalink` is the answer to the
        last call, raised when it is an exception."""
        self.requests = []

        def urlopen(req, timeout=None):
            path = urllib.parse.urlsplit(req.full_url).path.split('/', 2)[2]
            self.requests.append(path)
            if path == 'M1':
                self.at_permalink = self.saved()
                if isinstance(permalink, Exception):
                    raise permalink
                return Reply({'permalink': permalink, 'id': 'M1'})
            return Reply({'U/media': {'id': 'C1'}, 'C1': {'status_code': 'FINISHED'}, 'U/media_publish': {'id': 'M1'}}[path])

        env = {'IG_USER_ID': 'U', 'IG_ACCESS_TOKEN': 'T', 'IG_GRAPH_HOST': ''}
        with mock.patch.dict(os.environ, env), mock.patch.object(upload_instagram.urllib.request, 'urlopen', urlopen):
            return run(upload_instagram, ['--video-url', 'https://example.invalid/reel.mp4', '--meta', self.tmp / 'meta.json', '--out', self.out])

    def test_out_file_is_there_before_the_permalink(self):
        code, said = self.publish(urllib.error.URLError('timed out'))
        self.assertEqual(code, 0, said)
        self.assertEqual(self.at_permalink, {'id': 'M1', 'permalink': ''})
        self.assertEqual(self.saved(), {'id': 'M1', 'permalink': ''})
        self.assertEqual(self.requests.count('U/media_publish'), 1)
        self.assertIn('::warning::', said)
        self.assertNotIn('::error::', said, 'the Reel is up: an error line on it invites a second upload by hand')

    def test_permalink_is_added_when_it_arrives(self):
        code, said = self.publish('https://www.instagram.com/reel/abc/')
        self.assertEqual(code, 0, said)
        self.assertEqual(self.saved(), {'id': 'M1', 'permalink': 'https://www.instagram.com/reel/abc/'})


if __name__ == '__main__':
    unittest.main()
