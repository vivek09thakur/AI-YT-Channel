"""A finished upload leaves its out file (yt.json / ig.json) whatever fails after it. upload-video.yml runs
pipeline/notebooklm/upload_youtube.py / upload_instagram.py up to 3 times and reads the file as "done, do not repeat",
so an upload that ends non-zero without it is made a second time. Also: the thumbnail of a Short is set a second time
once YouTube has processed the video (the first one "might not be applied"). No network: the Google client and urlopen
are mocked.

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
        self.processing = yt.videos.return_value.list.return_value.execute
        self.chunk.return_value = (None, {'id': 'VID'})
        self.comment.return_value = {'id': 'COMMENT'}
        self.processing.return_value = self.state('succeeded')
        self.sleep = mock.patch.object(upload_youtube.time, 'sleep').start()
        for patch in (mock.patch.object(upload_youtube, 'build', return_value=yt),
                      mock.patch.object(upload_youtube, 'creds_from_env'),
                      mock.patch.object(upload_youtube, 'MediaFileUpload')):
            patch.start()
        self.addCleanup(mock.patch.stopall)

    @staticmethod
    def state(processing):
        return {'items': [{'processingDetails': {'processingStatus': processing}, 'status': {'uploadStatus': 'uploaded'}}]}

    def upload(self, *more):
        return run(upload_youtube, ['--video', self.tmp / 'reel.mp4', '--meta', self.tmp / 'meta.json', '--out', self.out, *more])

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

    def test_a_short_gets_its_thumbnail_again_once_youtube_has_processed_it(self):
        seen = []
        self.thumbnail.side_effect = lambda: seen.append(('thumbnail', self.processing.call_count, self.saved()['comment']))
        self.processing.side_effect = [self.state('processing'), self.state('processing'), self.state('succeeded')]
        code, said = self.upload()
        self.assertEqual(code, 0, said)
        # once straight away, once after the third look; the comment and the out file do not wait for the second
        self.assertEqual(seen, [('thumbnail', 0, ''), ('thumbnail', 3, 'COMMENT')])
        self.assertEqual(self.sleep.call_count, 2)
        self.assertIn('thumbnail set again after processing', said)
        self.assertNotIn('::warning::', said)

    def test_processing_that_does_not_end_is_not_waited_for_forever(self):
        self.processing.return_value = self.state('processing')
        code, said = self.upload()
        self.assertEqual(code, 0, said)
        self.assertEqual(self.processing.call_count, upload_youtube.PROCESS_POLLS)
        self.assertEqual(self.thumbnail.call_count, 2, 'set again all the same')
        self.assertIn('had not finished processing the Short (timeout)', said)

    def test_a_channel_that_may_not_set_thumbnails_is_told_why_and_not_waited_for(self):
        body = json.dumps({'error': {'code': 403, 'message': 'no', 'errors': [
            {'reason': 'forbidden', 'message': "The authenticated user doesn't have permissions to upload and set custom video thumbnails."}]}})
        self.thumbnail.side_effect = upload_youtube.HttpError(upload_youtube.httplib2.Response({'status': 403}), body.encode())
        code, said = self.upload()
        self.assertEqual(code, 0, said)
        self.assertEqual(self.thumbnail.call_count, 1)
        self.processing.assert_not_called()
        self.assertIn("thumbnail not set (403 forbidden: The authenticated user doesn't have permissions", said)
        self.assertIn('https://www.youtube.com/verify', said)
        self.assertEqual(self.saved(), {**self.UPLOADED, 'comment': 'COMMENT'})

    def test_a_long_video_takes_its_thumbnail_at_once(self):
        code, said = self.upload('--kind', 'video')
        self.assertEqual(code, 0, said)
        self.assertEqual(self.thumbnail.call_count, 1)
        self.processing.assert_not_called()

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
