"""The story channel's rules: the opening claim, length and title of a picked story, never retelling what is on the
channel (pipeline/folk/pick_story.py, pipeline/dedupe.py, pipeline/told.py), the guard's reading of notes/slots.json
after a schedule change (pipeline/published_today.py), the steady camera, the portrait fill and the close-ups of the
folk-art engine (folk2d/fit.py), the words the renderer writes on a Short (folk2d/overlay.py), the opening rules of a story
(pipeline/folk/_probe.py, check_story.py, generate_folk.py), and the narrator's fallback and pace (pipeline/tts.py).

    .venv\\Scripts\\python -m unittest pipeline.tests.test_story_channel -v     (from the repository root)
"""
import contextlib, io, json, os, sys, tempfile, unittest
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'pipeline'))
sys.path.insert(0, str(ROOT / 'pipeline' / 'folk'))
sys.path.insert(0, str(ROOT / '.github' / 'skills' / 'folk-art-video' / 'engine'))
import check_story  # noqa: E402
import dedupe  # noqa: E402
import feedback  # noqa: E402
import generate_folk as gf  # noqa: E402
import learn_feedback as lf  # noqa: E402
import pick_story as ps  # noqa: E402
import published_today as pt  # noqa: E402
import told  # noqa: E402
import tts  # noqa: E402
from folk2d import draw as D, fit, overlay  # noqa: E402
from PIL import Image  # noqa: E402

CLAIM = 'How did Hanuman, who never married, come to have a son who blocked his way?'
BODY = ('A Bengali telling of the Ramayana sets it in the underworld. Ahiravana has carried Rama and Lakshmana away '
        'in their sleep, and Hanuman goes down after them.\n\n'
        'At the gate stands a young guard, half monkey, half fish. He will not step aside.\n\n'
        'They fight, and the guard matches him blow for blow. Hanuman stops and asks who his father is.\n\n'
        'The guard answers: Hanuman. A drop of his sweat fell into the sea when he burned Lanka, and a fish swallowed it.\n\n'
        'Hanuman has never seen him. He cannot kill him and he cannot turn back.\n\n'
        'So he ties his own son to the gate and walks past. Duty comes first, even before the child he did not know he had.')


def answer(claim, topic='Hanuman Had a Son He Never Knew', body=BODY):
    return {'topic': topic, 'source': 'Krittivasi Ramayana', 'script': f'{claim}\n\n{body}'}


class Claim(unittest.TestCase):
    """A picked story opens with one question to the viewer and has room to answer it."""

    def test_question_and_budget_pass(self):
        self.assertEqual(ps.check(answer(CLAIM)), [])

    def test_statement_teaser_or_long_question_is_sent_back(self):
        for claim, needle in (('Hanuman never married, yet one day his own son stood at a gate and would not let him pass.', 'one question to the viewer'),
                              ('Why Hanuman?', 'one question to the viewer'),
                              ('Why did Hanuman... fight his own son at the gate of the underworld?', 'one question to the viewer'),
                              ('How did Hanuman, who never married and never looked at a woman in all his long life, come to find his own son standing guard at a gate?', 'one question to the viewer'),
                              ('In the underworld, why does a young guard stop Hanuman at a gate?', 'sets a scene')):
            problems = ps.check(answer(claim))
            self.assertTrue(any(needle in p for p in problems), (claim, problems))

    def test_old_length_and_missing_source_are_sent_back(self):
        short = ps.check(answer(CLAIM, body='\n\n'.join(BODY.split('\n\n')[:3])))
        self.assertTrue(any(f'need {ps.WORDS[0]}-{ps.WORDS[1]}' in p for p in short), short)
        self.assertTrue(any('"source"' in p for p in ps.check({**answer(CLAIM), 'source': ''})))

    def test_third_title_with_the_same_first_word_is_sent_back(self):
        used = [{'title': 'Why Bhishma Refused to Die', 'date': '2026-12-21'}, {'title': 'Why Krishna Kept His Eyes Closed', 'date': '2026-12-21'},
                {'title': 'The Demon Shiva Could Not Refuse', 'date': '2026-12-20'}]
        worn = ps.check(answer(CLAIM, 'Why Hanuman Fought His Own Son'), used)
        self.assertTrue(any('also start with "Why"' in p for p in worn), worn)
        self.assertEqual(ps.check(answer(CLAIM), used), [])
        self.assertEqual(ps.check(answer(CLAIM, 'Why Hanuman Fought His Own Son'), used[1:]), [])

    def test_one_long_sentence_a_scene_is_sent_back(self):
        long = ('Andhaka, born blind and abandoned at birth, grew to rule the dark worlds with terrifying strength and armies of shadow.\n\n'
                'When he marched upon Mount Kailash to claim Goddess Parvati, Shiva stepped forward with his trident to strike him down.\n\n'
                'Every drop of blood that fell from his wounds touched the earth and immediately spawned a thousand new demons just like him.\n\n'
                'Seeing the endless army, Shiva unleashed the mother goddess Kali to drink every single drop of falling blood before it hit the ground.\n\n'
                'Defeated and humbled by the divine grace, Andhaka suddenly saw the truth and begged Shiva for forgiveness and eternal closeness.\n\n'
                'Shiva granted him passage into his own divine family, making the repentant demon a permanent part of his heavenly household forever.')
        problems = ps.check(answer('Why did Andhaka, whose every drop of blood became a demon, end as the servant of Shiva?', body=long))
        self.assertEqual(len(problems), 1, problems)
        self.assertIn('sentences average', problems[0])

    def test_reader_of_the_source_objects_only_with_a_list(self):
        real = ps.call_with_fallback
        self.addCleanup(lambda: setattr(ps, 'call_with_fallback', real))
        ps.call_with_fallback = lambda *a, **k: ('{"faithful": false, "wrong": ["\\"demanded to fuse his body with Shiva\\": the Purana has him impaled and forgiven"]}', {}, 'p', 'm')
        self.assertEqual(ps.unfounded(answer(CLAIM), 'p', 'm'), ['"demanded to fuse his body with Shiva": the Purana has him impaled and forgiven'])
        ps.call_with_fallback = lambda *a, **k: ('{"faithful": true, "wrong": []}', {}, 'p', 'm')
        self.assertEqual(ps.unfounded(answer(CLAIM), 'p', 'm'), [])
        ps.call_with_fallback = lambda *a, **k: ('not json', {}, 'p', 'm')
        self.assertEqual(ps.unfounded(answer(CLAIM), 'p', 'm'), [])

        def down(*a, **k):
            raise SystemExit('no LLM could answer')
        ps.call_with_fallback = down
        self.assertEqual(ps.unfounded(answer(CLAIM), 'p', 'm'), [])



class NeverTwice(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        (self.tmp / 'told.txt').write_text('Why Garuda Stole the Amrita from the Gods\nWhy Hanuman Forgot His Divine Powers\n', encoding='utf-8')
        self.used = ps.load_used([], [self.tmp / 'told.txt'])

    def test_channel_titles_count_as_published(self):
        problems = ps.check(answer('Hanuman forgets he can fly.', 'Why Hanuman Forgot His Own Divine Powers'), self.used)
        self.assertTrue(any('already on the channel' in p for p in problems), problems)
        self.assertEqual(ps.history_lines(self.used), ['- Why Garuda Stole the Amrita from the Gods', '- Why Hanuman Forgot His Divine Powers'])

    def test_retelling_in_other_words_needs_the_llm_and_a_real_line(self):
        topic = 'Why Garuda Stole the Nectar of Immortality'
        self.assertEqual(dedupe.find_duplicate(self.used, '', topic), '', 'word overlap alone misses it')
        real = ps.call_with_fallback
        try:
            ps.call_with_fallback = lambda *a, **k: ('{"same_as": "Why Garuda Stole the Amrita from the Gods"}', {}, 'p', 'm')
            self.assertEqual(ps.retold(topic, self.used, 'p', 'm'), 'Why Garuda Stole the Amrita from the Gods')
            ps.call_with_fallback = lambda *a, **k: ('{"same_as": "Why Garuda Fought Indra"}', {}, 'p', 'm')
            self.assertEqual(ps.retold(topic, self.used, 'p', 'm'), '', 'a line that is not on the list is no match')

            def down(*a, **k):
                raise SystemExit('no LLM could answer')
            ps.call_with_fallback = down
            self.assertEqual(ps.retold(topic, self.used, 'p', 'm'), '')
        finally:
            ps.call_with_fallback = real

    def test_upload_titles_become_story_titles(self):
        titles = ['Why Shiva Trapped Ganga in His Hair | Indian Folk Tales #Shorts', 'Why Yama Rides a Buffalo | Indian Folk Tales #Shorts',
                  'Why Indra Hid in a Lotus | Indian Folk Tales #Shorts', 'How a Dwarf Conquered the Three Worlds | Vamana and Bali',
                  '#thesanatanilegend #history', 'Why Shiva Trapped Ganga in His Hair #Shorts']
        self.assertEqual(told.story_titles(titles), ['Why Shiva Trapped Ganga in His Hair', 'Why Yama Rides a Buffalo', 'Why Indra Hid in a Lotus',
                                                     'How a Dwarf Conquered the Three Worlds | Vamana and Bali'])


class Ideas(unittest.TestCase):
    """The 'Try next' ideas of the audience notes may not ask for a story the channel has told."""
    NOTES = ('Audience notes for X, written 2026-12-24 from 57 videos.\nWorks:\n- Why titles at 50 to 68 seconds\n'
             'Try next:\n- Why Garuda stole the amrita from the gods\n- Why Indra cut off the wings of flying mountains\nLength: Aim 50-68 seconds\n')
    TOLD = ['Why Garuda Stole the Amrita from the Gods', 'Why Hanuman Forgot His Divine Powers']

    def test_an_idea_that_is_on_the_channel_does_not_reach_the_prompt(self):
        notes = Path(tempfile.mkdtemp()) / 'story.md'
        notes.write_text(self.NOTES, encoding='utf-8')
        with contextlib.redirect_stderr(io.StringIO()):
            text, alone = feedback.block(notes, told=self.TOLD), feedback.block(notes)
        self.assertNotIn('Garuda', text)
        self.assertIn('- Why Indra cut off the wings of flying mountains', text)
        self.assertIn('- Why titles at 50 to 68 seconds', text)   # only the ideas are compared
        self.assertIn('Garuda', alone)

    def test_a_section_left_without_ideas_goes(self):
        with contextlib.redirect_stderr(io.StringIO()):
            text = feedback.drop_told('Works:\n- a\nTry next:\n- Why Hanuman forgot his divine powers\nLength: 60 s', self.TOLD)
        self.assertEqual(text, 'Works:\n- a\nLength: 60 s')

    def test_three_words_in_common_are_enough_to_drop_an_idea_and_not_a_pick(self):
        idea, on_channel = 'Why Shiva drank poison and kept it in his throat', ['Why Shiva Drank Poison to Save the Cosmos']
        self.assertEqual(dedupe.closest(idea, on_channel), '')
        self.assertEqual(dedupe.closest(idea, on_channel, dedupe.IDEA_WORDS), on_channel[0])
        self.assertEqual(dedupe.closest('Why Indra cut off the wings of flying mountains', ["Why Shiva Cut Off Brahma's Fifth Head"], dedupe.IDEA_WORDS), '')

    def test_the_notes_are_written_without_them(self):
        with contextlib.redirect_stdout(io.StringIO()):
            fresh = lf.fresh_topics(['Why Garuda stole the amrita from the gods', 'Why Indra cut off the wings of flying mountains'], self.TOLD)
        self.assertEqual(fresh, ['Why Indra cut off the wings of flying mountains'])
        infos = [{'account': 'user1', 'groups': ['story'], 'videos': [], 'titles': ['Why Yama Rides a Buffalo #Shorts', 'Why Yama Rides a Buffalo']}]
        self.assertEqual(lf.channel_titles('story', infos), ['Why Yama Rides a Buffalo'])


class Guard(unittest.TestCase):
    def test_slots_file_written_for_other_due_times_is_ignored(self):
        now = datetime(2026, 12, 20, 3, 0, tzinfo=timezone.utc)
        doc = {'generated': '2026-12-19T22:53:00+00:00', 'workflows': {'story': {'active': ['02:00', '10:00'], 'phase': 'watch'}}}
        real = pt.api
        try:
            pt.api = lambda *a, **k: doc
            due, why = pt.tuned_due('o/r', 'videos', 'story', '', ['10:00'], now)
            self.assertEqual(due, ['10:00'], why)
            doc['workflows']['story']['active'] = ['07:30']
            self.assertEqual(pt.tuned_due('o/r', 'videos', 'story', '', ['10:00'], now)[0], ['07:30'])
            # same number of slots, but the file's tuning started from 3:30 pm and the workflow now says 3:00 pm
            doc['workflows']['story'] = {'configured': ['02:00', '10:00'], 'active': ['02:00', '10:00'], 'phase': 'watch'}
            self.assertEqual(pt.tuned_due('o/r', 'videos', 'story', '', ['02:00', '09:30'], now)[0], ['02:00', '09:30'])
            doc['workflows']['story'] = {'configured': ['02:00', '09:30'], 'active': ['02:00', '07:30'], 'phase': 'trial'}
            self.assertEqual(pt.tuned_due('o/r', 'videos', 'story', '', ['02:00', '09:30'], now)[0], ['02:00', '07:30'])
        finally:
            pt.api = real


class Delivered(unittest.TestCase):
    """The guard counts a run of today as a video only while it is still going or once an upload put it on a channel."""

    def runs(self, *runs):
        real = pt.api
        self.addCleanup(lambda: setattr(pt, 'api', real))
        listing = {'workflow_runs': [{'id': i, 'run_number': i, 'created_at': '2026-12-22T02:05:00Z', 'status': status} for i, (status, _) in enumerate(runs, 1)]}
        jobs = {i: {'jobs': [{'name': n, 'status': s, 'conclusion': c} for n, s, c in js]} for i, (_, js) in enumerate(runs, 1)}
        pt.api = lambda url, token, raw=False: jobs[int(url.split('/runs/')[1].split('/')[0])] if '/jobs' in url else listing
        return pt.runs_today('o/r', 'generate-story-video.yml', pt.MADE_JOBS, '', '2026-12-22', 99)

    def test_render_or_upload_failure_frees_the_slot(self):
        author = ('Voice + scene code', 'completed', 'success')
        done, running, lost = self.runs(
            ('completed', [author, ('Render shorts', 'completed', 'failure')]),
            ('completed', [author, ('Render shorts', 'completed', 'success'), ('Upload shorts / Upload youtube/user1', 'completed', 'failure')]),
            ('completed', [author, ('Upload shorts / Upload youtube/user1', 'completed', 'failure'), ('Upload shorts / Upload instagram/user2', 'completed', 'success')]),
            ('in_progress', [author, ('Render shorts', 'in_progress', None)]),
            ('in_progress', [('Voice + scene code', 'in_progress', None)]),
            ('completed', [('Voice + scene code', 'completed', 'failure')]))
        self.assertEqual((done, running, lost), (['#3'], ['#4', '#5'], ['#1', '#2']))

    def decide(self, uploads):
        """The guard's verdict for a target of 1 when run 7 wrote its video into the index and its uploads ended as given."""
        keep = pt.api, sys.argv
        self.addCleanup(lambda: (setattr(pt, 'api', keep[0]), setattr(sys, 'argv', keep[1])))
        jobs = [{'name': 'Voice + scene code', 'status': 'completed', 'conclusion': 'success'}] + [
            {'name': f'Upload shorts / Upload {n}', 'status': 'completed', 'conclusion': c} for n, c in uploads]

        def api(url, token, raw=False):
            if raw: return [{'date': '2026-12-22', 'run': '7', 'title': 'T'}]
            return {'jobs': jobs} if '/jobs' in url else {'workflow_runs': [{'id': 7, 'run_number': 7, 'created_at': '2026-12-22T02:05:00Z', 'status': 'completed'}]}
        pt.api = api
        sys.argv = ['published_today.py', '--repo', 'o/r', '--index', 'videos.json', '--max', '1', '--workflow', 'generate-story-video.yml', '--today', '2026-12-22']
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            pt.main()
        return out.getvalue().strip().splitlines()[-1]

    def test_published_video_whose_uploads_all_failed_does_not_hold_the_slot(self):
        self.assertEqual(self.decide([('youtube/user1', 'failure'), ('instagram/user2', 'failure')]), '0/1 -> go')
        self.assertEqual(self.decide([('youtube/user1', 'success'), ('instagram/user2', 'failure')]), '1/1 -> daily target reached - skip')


class Fill(unittest.TestCase):
    def test_small_cast_is_zoomed_and_stays_in_frame(self):
        k, tx, ty = fit.fit_for([(380, 800, 700, 1480, 830)], kmax=1.5)
        self.assertEqual(k, 1.5)
        x0, x1 = 540 + (370 - 540) * k + tx, 540 + (710 - 540) * k + tx
        head, feet = 960 + (820 - 960) * k + ty, 960 + (1490 - 960) * k + ty
        self.assertTrue(0 <= x0 and x1 <= 1080 and fit.HEAD_TOP <= head and feet <= fit.FEET, (x0, x1, head, feet))
        self.assertLessEqual(abs(tx), (k - 1) * 540)
        self.assertLessEqual(abs(ty), (k - 1) * 960)

    def test_cast_across_the_frame_is_left_alone(self):
        self.assertIsNone(fit.fit_for([(40, 760, 380, 1480, 800), (700, 760, 1050, 1480, 800)]))

    def test_figure_walking_in_does_not_hold_the_zoom_back(self):
        walking_in = (-300, 800, 20, 1480, 830)
        self.assertEqual(fit.fit_for([(380, 800, 700, 1480, 830), walking_in], kmax=1.5), fit.fit_for([(380, 800, 700, 1480, 830)], kmax=1.5))


def figure(x0, top, x1, feet, head_h=400):
    """One measured figure as draw.Canvas.fig_end records it: its box, the top of its head box, the head box, its peak."""
    mid = (x0 + x1) / 2
    return (x0, top, x1, feet, top, mid - 60, top, mid + 60, top + head_h, top + 20)


class CloseUp(unittest.TestCase):
    """With the fill switched on (FOLK_FILL=1.5; off by default since 26 Dec 2026): a lone figure that stays in place in an
    opening shot is framed on its head; anything else keeps the full figure."""

    def setUp(self):
        keep = fit.FILL_MAX
        self.addCleanup(lambda: setattr(fit, 'FILL_MAX', keep))
        fit.FILL_MAX = 1.5

    def test_lone_still_figure_gets_its_head_at_45_percent_of_the_frame(self):
        k, tx, ty = fit.close_for([[figure(380, 800, 700, 1480)]] * 5)
        self.assertGreaterEqual(k, fit.CLOSE_MIN)
        self.assertAlmostEqual(400 * k, fit.HEAD_SHARE * 1920, delta=2)
        peak = 960 + (820 - 960) * k + ty
        self.assertAlmostEqual(peak, fit.HEAD_TOP + 20, delta=2)                  # the top of the figure sits just under the card
        self.assertLessEqual(abs(tx), (k - 1) * 540)
        self.assertLessEqual(abs(ty), (k - 1) * 960)

    def test_two_figures_or_a_travelling_head_are_not_close_ups(self):
        self.assertIsNone(fit.close_for([[figure(200, 800, 500, 1480), figure(600, 800, 900, 1480)]]))
        self.assertIsNone(fit.close_for([[figure(100 + 60 * i, 800, 420 + 60 * i, 1480)] for i in range(8)]))   # walks across the frame
        self.assertIsNone(fit.close_for([[(380, 800, 700, 1480, 800)]]))                                         # an animal: no head box
        self.assertIsNone(fit.close_for([[figure(380, 300, 700, 1480, head_h=700)]]))                            # already that large
        self.assertEqual(fit.close_for([[figure(380, 800, 700, 1480, head_h=150)]])[0], fit.CLOSE_MAX)           # a small figure: the zoom stops at CLOSE_MAX

    def test_opening_alternates_close_and_full_and_stops_after_ten_seconds(self):
        shots = [('a', 0, 90), ('b', 90, 180), ('c', 180, 270), ('d', 330, 420)]
        r = fit.Renderer(type('S', (), {'SHOTS': shots})); r.on = True
        real = fit.measure
        self.addCleanup(lambda: setattr(fit, 'measure', real))
        fit.measure = lambda S, a, b, hold=None: [[figure(380, 800, 700, 1480)]]
        for i in range(len(shots)): r.shot_fit(i)
        self.assertEqual([r.close[i] for i in range(len(shots))], [True, False, True, False])
        self.assertEqual(r.fits[1], fit.fit_for([figure(380, 800, 700, 1480)]))
        self.assertEqual(r.cuts(), [])                                            # no shot is longer than 3 s: nothing to cut

    def test_long_opening_shot_is_cut_into_two_framings(self):
        self.assertEqual(fit.parts(0, 90), [0])
        self.assertEqual(fit.parts(0, 160), [0, 80])
        self.assertEqual(fit.parts(100, 370), [100, 168, 235, 302])
        self.assertEqual(fit.parts(330, 600), [330])                              # starts after the opening
        shots = [('a', 0, 160), ('b', 160, 300), ('c', 300, 600)]
        r = fit.Renderer(type('S', (), {'SHOTS': shots})); r.on = True
        real = fit.measure
        self.addCleanup(lambda: setattr(fit, 'measure', real))
        lone, pair = [[figure(380, 800, 700, 1480)]], [[figure(200, 800, 500, 1480), figure(600, 800, 900, 1480)]]
        fit.measure = lambda S, a, b, hold=None: lone if a == 0 else pair
        self.assertEqual(r.cuts(), [80, 230])
        close, full = fit.close_for(lone), fit.fit_for(lone[0])
        self.assertEqual((r.fit(0), r.fit(79), r.fit(80), r.fit(159)), (close, close, full, full))   # one figure: close-up, then the full figure
        wide, tight = r.fit(160), r.fit(230)                                      # two figures: as fitted, then a step closer on the heads
        self.assertEqual(wide, fit.fit_for(pair[0]))
        self.assertGreaterEqual(fit.zoom(tight) / fit.zoom(wide), fit.DISTINCT)
        self.assertLessEqual(abs(tight[1]), (tight[0] - 1) * 540)                 # still inside the frame the story composed
        self.assertLessEqual(abs(tight[2]), (tight[0] - 1) * 960)
        self.assertEqual(r.fit(300), r.fit(599))                                  # after the opening a shot keeps one framing

    def test_second_framing_never_cuts_a_face_it_can_keep(self):
        """22 Dec: the step closer zoomed on the middle of the cast and left the faces half outside the frame, or under
        the spoken words when one figure sat (the Karna story, second 10)."""
        low = 1920 * fit.overlay.WORDS_Y - fit.WORDS_CLEAR
        def shown(framing, head):
            k, tx, ty = framing
            return [540 + (head[0] - 540) * k + tx, 960 + (head[1] - 960) * k + ty, 540 + (head[2] - 540) * k + tx, 960 + (head[3] - 960) * k + ty]
        # one sits, one stands: the old step closer put the seated face under the words, the new one keeps both above them
        seated, standing = (394, 542, 791, 1501, 869, 394, 869, 671, 1246, 542), (666, 714, 942, 1486, 714, 718, 714, 937, 1014, 766)
        frames = [[seated, standing]] * 4; first = fit.fit_for(frames[0]); heads = fit.faces(frames)
        self.assertFalse(fit.whole(fit.crop_for(frames, first), heads))
        closer = fit.second_for(frames, first)
        self.assertTrue(fit.whole(closer, heads))
        self.assertGreaterEqual(fit.zoom(closer) / fit.zoom(first), fit.DISTINCT)
        self.assertLessEqual(max(shown(closer, h)[3] for h in heads), low + 1)
        # two figures at the edges of the frame, as composed: no zoom on the middle keeps both faces, so it is a close-up of one
        left, right = figure(0, 700, 260, 1480, 300), figure(820, 700, 1080, 1480, 300)
        frames = [[left, right]] * 4
        self.assertIsNone(fit.fit_for(frames[0])); self.assertIsNone(fit.punch_for(frames, None))
        single = fit.second_for(frames, None)
        self.assertGreaterEqual(fit.zoom(single), fit.CLOSE_MIN)
        own, other = shown(single, left[5:9]), shown(single, right[5:9])
        self.assertTrue(0 <= own[0] and own[2] <= 1080 and fit.HEAD_TOP <= own[1] and own[3] <= low, own)
        self.assertGreaterEqual(other[0], 1080)                                   # the other face is not in the picture at all
        # a figure that pops in halfway cannot be followed: the old step closer is all that is left
        frames = [[left, right], [left, right], [left], [left]]
        self.assertEqual(fit.second_for(frames, None), fit.crop_for(frames, None))
        # a shot fitted on a small cast whose heads move too far apart for a closer framing cuts to a step wider
        a, b = figure(200, 800, 500, 1480), figure(600, 800, 900, 1480)
        frames = [[a, b], [figure(60, 800, 360, 1480), figure(740, 800, 1040, 1480)]]; first = fit.fit_for(frames[0])
        wider = fit.second_for(frames, first)
        self.assertGreaterEqual(fit.zoom(first) / fit.zoom(wider), fit.DISTINCT)
        self.assertTrue(all(0 <= shown(wider or (1, 0, 0), h)[0] and shown(wider or (1, 0, 0), h)[2] <= 1080 for h in fit.faces(frames)))


class NoZoom(unittest.TestCase):
    """26 Dec 2026: a Short does not zoom. The camera keeps one zoom a shot and the renderer adds none of its own."""

    def story(self):
        used = []

        def render_frame(f):
            c = D.Canvas()
            c.set_cam(zoom=1.0 + 0.004 * f if f < 60 else 1.5 - 0.004 * (f - 60))   # shot a zooms in, shot b zooms out
            if not D.MEASURE: used.append(round(c.cam['zoom'], 4))
        return type('S', (), {'SHOTS': [('a', 0, 60), ('b', 60, 120)], 'render_frame': staticmethod(render_frame)}), used

    def test_camera_keeps_the_widest_zoom_of_its_shot(self):
        S, used = self.story()
        r = fit.Renderer(S)
        for f in (0, 30, 59, 60, 90, 119): r(f)
        self.assertEqual(used, [1.0] * 3 + [1.264] * 3)                           # zooming in: the first framing; zooming out: the last
        self.assertIsNone(D.HOLD)
        r.steady = False; del used[:]                                             # FOLK_STEADY=0: the story's own moving zoom
        r(0); r(59)
        self.assertEqual(used, [1.0, 1.236])

    def test_renderer_adds_no_zoom_of_its_own(self):
        S, _ = self.story()
        r = fit.Renderer(S)
        self.assertFalse(r.on)                                                    # no fill, so no close-up and no cut inside a shot
        self.assertEqual((r.fit(0), r.fit(90), r.cuts()), (None, None, []))


class Cues(unittest.TestCase):
    def test_every_cue_takes_its_gain_and_can_be_heard(self):
        """Until 22 Dec a ("bell", 0.8) cue rang at 0.8 Hz and a rumble or swell took its gain for its length."""
        import numpy as np
        sys.path.insert(0, str(ROOT / '.github' / 'skills' / 'folk-art-video' / 'engine' / 'audio'))
        import instruments as I
        for name, make in I.LIB.items():
            loud, soft = make(1.0), make(0.5)
            self.assertEqual(len(loud), len(soft), name)                                             # the gain is not the length
            self.assertAlmostEqual(np.abs(soft).max() / np.abs(loud).max(), 0.5, delta=0.01, msg=name)
            spec = np.abs(np.fft.rfft(loud)) ** 2; hz = np.fft.rfftfreq(len(loud), 1 / I.SR)
            self.assertGreater(spec[hz >= 20].sum() / spec.sum(), 0.5, name)                         # ... nor the pitch
        self.assertAlmostEqual(len(I.LIB['rumble'](0.8)) / I.SR, 1.6, delta=0.01)
        self.assertAlmostEqual(len(I.LIB['swell'](0.8)) / I.SR, 2.4, delta=0.01)
        self.assertAlmostEqual(len(I.LIB['bell'](0.8)) / I.SR, 3.0, delta=0.01)


class Words(unittest.TestCase):
    """A Short has one text, written by the renderer: the spoken words low in the frame."""

    def test_groups_end_at_a_pause_and_are_shared_out_evenly(self):
        self.assertEqual(overlay.groups('Krishna watched the war with closed eyes.'.split()), [(0, 3), (3, 5), (5, 7)])
        self.assertEqual(overlay.groups('Sure, they look alike.'.split()), [(0, 1), (1, 4)])
        self.assertEqual(overlay.groups('Hiranyakashipu commanded everything'.split()), [(0, 1), (1, 3)])   # too many letters for one line

    def test_first_group_is_up_before_the_voice_and_the_spoken_word_moves(self):
        T = type('T', (), {'total': 300, 'ph': [{'text': 'Hanuman never married,', 'f0': 4, 'f1': 50, 'words': [{'w': 'Hanuman', 'f': 4}, {'w': 'never', 'f': 22}, {'w': 'married,', 'f': 34}]},
                                                {'text': 'yet his own son stood there.', 'f0': 80, 'f1': 150}]})()
        self.assertEqual(overlay.spoken(T, 0)[1:4], (0, 3, 0))
        self.assertEqual(overlay.spoken(T, 30)[1:4], (0, 3, 1))
        self.assertIsNone(overlay.spoken(T, 70))                                  # the pause between the phrases
        self.assertEqual(overlay.spoken(T, 82)[:3], ('yet his own son stood there.'.split(), 0, 3))
        self.assertEqual(overlay.spoken(T, 140)[1:4], (3, 6, 5))                  # no word times in the file: shared out over the phrase

    def test_renderer_writes_the_words_and_drops_every_other_text(self):
        seen = []
        T = type('T', (), {'total': 300, 'ph': [{'text': 'Hanuman never married,', 'f0': 4, 'f1': 50}]})()

        def render_frame(f):
            seen.append((D.NO_PLATE, D.NO_TITLES))
            c = D.Canvas()
            c.text('HANUMAN', 540, 700, 110)                                      # a keyword, or the name over the last shot
            c.text('Follow', 540, 1700, 62, label=True)                           # the wording of the Follow button
            return c.finish()
        r = fit.Renderer(type('S', (), {'SHOTS': [('a', 0, 150), ('b', 150, 300)], 'T': T, 'render_frame': staticmethod(render_frame)}))
        r.on = r.steady = False
        grade = D.GRADE
        self.addCleanup(lambda: setattr(D, 'GRADE', grade))
        D.GRADE = 'none'                                                          # no grain: an empty canvas is one colour
        flat = lambda im, y0, y1: all(lo == hi for lo, hi in im.crop((0, y0, D.OW, y1)).getextrema())
        first, later, last = r(0), r(120), r(200)
        self.assertFalse(flat(first, 1300, 1450))                                 # the first words, before the voice starts
        self.assertTrue(flat(first, 0, 1200))                                     # no headline at the top, nothing across the figure
        self.assertTrue(flat(later, 0, 1600))                                     # a pause: no words at all
        self.assertTrue(flat(last, 0, 1600))                                      # the last shot has no name either
        self.assertFalse(flat(last, 1640, 1760))                                  # its Follow button keeps its label
        self.assertEqual(seen, [(True, True)] * 3)
        self.assertEqual((D.NO_PLATE, D.NO_TITLES), (False, False))


STORY = '''import math
from folk2d import *
from folk2d.timeline import Timeline
T = Timeline(); GY = 1560
SHOT_DEFS = %(shots)r
_starts = [0] + [T.start(s) for _, s in SHOT_DEFS[1:]]
SHOTS = [(n, _starts[i], _starts[i + 1] if i + 1 < len(_starts) else T.total) for i, (n, _) in enumerate(SHOT_DEFS)]
POSES = ["raise", "point", "bless", "namaste", "hips"]
def shot(c, f, i):
    sky(c, ["dawn", "day", "dusk", "fire", "heaven"][i]); ground(c, GY, (150, 110, 70))
    draw_char(c, 540, GY, 1.6, "rama", act(f, POSES[i] if %(lively)r else "stand", 1, hold="bow"))
FN = {n: (lambda c, f, lf, n_, i=i: shot(c, f, i)) for i, (n, _) in enumerate(SHOT_DEFS)}
def render_frame(f):
    c = Canvas(); i = max(k for k, (n, a, b) in enumerate(SHOTS) if a <= f)
    FN[SHOTS[i][0]](c, f, f - SHOTS[i][1], 1)
    s, t = T.sub(f)
    if s: c.subtitle(s, t)
    return c.finish()
CUES = [(0, "pop", 0.8), (60, "chime", 0.8), (120, "bell", 0.8), (200, "pop", 0.8)]
MUSIC = dict(style="bells")
'''
PHRASES = ['Rama lifts the bow nobody could.', 'Kings laugh behind their sleeves.', 'He bends it with one hand.',
           'It snaps like a dry reed.', 'Sita smiles at the stranger.']


class Opening(unittest.TestCase):
    """The first 10 seconds of a story: four shots, the figures never still for 3 seconds."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = Path(tempfile.mkdtemp())
        starts = [4, 80, 160, 240, 300]
        ph = [{'i': i, 'text': t, 'f0': f0, 'f1': f0 + 60} for i, (t, f0) in enumerate(zip(PHRASES, starts))]
        (cls.tmp / 'phrases.json').write_text(json.dumps({'fps': 30, 'total_frames': 400, 'duration': 13.3, 'phrases': ph}), encoding='utf-8')
        cls.kit = ROOT / '.github' / 'skills' / 'folk-art-video'

    def check(self, name, shots, lively, **kw):
        p = self.tmp / f'{name}.py'
        p.write_text(STORY % {'shots': shots, 'lively': lively}, encoding='utf-8')
        return check_story.check(p, self.tmp / 'phrases.json', self.kit, 60, None, ('shorts',), 'Why Rama Lifted the Bow', **kw)

    def test_held_pose_and_two_shots_are_reported_now_that_the_renderer_does_not_cut(self):
        res = self.check('still', [('a', PHRASES[0]), ('b', PHRASES[2]), ('c', PHRASES[4])], False)
        self.assertEqual(len(res['pacing']), 2, res)
        self.assertEqual(res['problems'], res['pacing'])
        for needle in ('only 2 shot(s) start', 'hold still'):
            self.assertTrue(any(needle in p for p in res['pacing']), (needle, res['pacing']))

    def test_with_the_fill_switched_on_the_renderer_cuts_a_held_opening(self):
        keep = os.environ.get('FOLK_FILL')
        self.addCleanup(lambda: os.environ.pop('FOLK_FILL', None) if keep is None else os.environ.__setitem__('FOLK_FILL', keep))
        os.environ['FOLK_FILL'] = '1.5'
        res = self.check('still', [('a', PHRASES[0]), ('b', PHRASES[2]), ('c', PHRASES[4])], False)
        self.assertEqual((res['problems'], res['pacing']), ([], []), res)

    def test_cut_or_pose_change_every_three_seconds_passes(self):
        res = self.check('lively', [(n, t) for n, t in zip('abcde', PHRASES)], True)
        self.assertEqual((res['problems'], res['pacing']), ([], []), res)

    def test_soft_pacing_only_warns(self):
        real = check_story.dynamic_check
        self.addCleanup(lambda: setattr(check_story, 'dynamic_check', real))
        check_story.dynamic_check = lambda *a, **k: {'problems': [], 'warnings': [], 'pacing': ['[shorts] hold still'], 'frames': 9}
        story = self.tmp / 'any.py'
        story.write_text(STORY % {'shots': [('a', PHRASES[0])], 'lively': True}, encoding='utf-8')
        hard = check_story.check(story, self.tmp / 'phrases.json', self.kit, aspects=('shorts',))
        soft = check_story.check(story, self.tmp / 'phrases.json', self.kit, aspects=('shorts',), soft_pacing=True)
        self.assertEqual(hard['problems'], ['[shorts] hold still'])
        self.assertEqual((soft['problems'], soft['warnings']), ([], ['[shorts] hold still']))


class OpeningNeverCostsTheVideo(unittest.TestCase):
    """generate_folk.py: a story that only misses the opening rules goes out: as written by default, and with
    --opening ask when the model cannot do better."""

    def run_generator(self, results, opening='ask'):
        tmp = Path(tempfile.mkdtemp())
        kit = tmp / 'kit'; (kit / 'example').mkdir(parents=True)
        (kit / 'example' / 'story_ramayan.py').write_text('# example\n', encoding='utf-8')
        (tmp / 'narration.json').write_text(json.dumps({'voice': 'v', 'duration': 11.0}), encoding='utf-8')
        (tmp / 'phrases.json').write_text(json.dumps({'total_frames': 330, 'duration': 11.0, 'phrases': [{'i': 0, 'f0': 4, 'f1': 60, 'text': 'x'}]}), encoding='utf-8')
        replies = iter(range(1, 10)); checks = iter(results); self.asked = []
        keep = gf.call_with_fallback, gf.check_story.check, sys.argv
        self.addCleanup(lambda: (setattr(gf, 'call_with_fallback', keep[0]), setattr(gf.check_story, 'check', keep[1]), setattr(sys, 'argv', keep[2])))

        def llm(provider, model, system, messages, max_tokens):
            self.asked.append(messages[-1]['content'])
            return '=== FILE: meta.json ===\n{"title": "T", "description": "D"}\n=== FILE: story.py ===\n# attempt %d\n' % next(replies), {}, 'p', 'm'
        gf.call_with_fallback = llm
        gf.check_story.check = lambda *a, **k: next(checks)
        sys.argv = ['generate_folk.py', '--topic', 'T', '--narration', str(tmp / 'narration.json'), '--phrases', str(tmp / 'phrases.json'),
                    '--kit', str(kit), '--slug', 's', '--attempts', '3'] + (['--opening', opening] if opening else [])   # the workflow's default is 4
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            gf.main()
        self.out = out.getvalue()
        return (kit / 'stories' / 's' / 'story.py').read_text(encoding='utf-8'), json.loads((kit / 'stories' / 's' / 'meta.json').read_text(encoding='utf-8'))

    def test_by_default_a_slow_opening_is_noted_and_the_story_goes_out_as_written(self):
        slow = {'problems': ['[shorts] hold still'], 'warnings': [], 'pacing': ['[shorts] hold still'], 'frames': 9}
        story, _ = self.run_generator([slow], opening=None)
        self.assertEqual(story, '# attempt 1\n')
        self.assertEqual(len(self.asked), 1)                           # no second scene code is spent on it
        self.assertIn('::notice title=Story opening::[shorts] hold still', self.out)

    def test_earlier_attempt_is_used_when_later_ones_break(self):
        slow = {'problems': ['[shorts] hold still'], 'warnings': [], 'pacing': ['[shorts] hold still'], 'frames': 9}
        broken = {'problems': ['render_frame raised'], 'warnings': [], 'pacing': [], 'frames': 9}
        ok = {'problems': [], 'warnings': ['[shorts] hold still'], 'pacing': ['[shorts] hold still'], 'frames': 9}
        story, meta = self.run_generator([slow, broken, broken, ok])
        self.assertEqual(story, '# attempt 1\n')
        self.assertEqual(meta['title'], 'T')

    def test_opening_is_only_raised_once_the_story_renders(self):
        both = {'problems': ["unknown outfit 'shani'", '[shorts] hold still'], 'warnings': [], 'pacing': ['[shorts] hold still'], 'frames': 9}
        slow = {'problems': ['[shorts] hold still'], 'warnings': [], 'pacing': ['[shorts] hold still'], 'frames': 9}
        fine = {'problems': [], 'warnings': [], 'pacing': [], 'frames': 9}
        story, _ = self.run_generator([both, slow, fine])
        self.assertEqual(story, '# attempt 3\n')
        self.assertIn("unknown outfit 'shani'", self.asked[1])
        self.assertNotIn('hold still', self.asked[1])                 # a broken story hears about what broke it, nothing else
        self.assertIn('hold still', self.asked[2])
        self.assertIn('keep every other shot', self.asked[2])

    def test_a_broken_story_still_stops_the_run(self):
        broken = {'problems': ['render_frame raised'], 'warnings': [], 'pacing': [], 'frames': 9}
        with self.assertRaises(SystemExit):
            self.run_generator([broken, broken, broken])


class Narrator(unittest.TestCase):
    """The story is read by an Indian English voice: a fallback keeps the accent, and --rate is one pace for every voice."""

    def test_an_indian_narrator_falls_back_to_the_other_indian_voice_first(self):
        chain = tts.voice_chain('en-IN-PrabhatNeural')
        self.assertEqual(chain[:2], ['en-IN-PrabhatNeural', 'en-IN-NeerjaNeural'])
        self.assertIn('en-US-ChristopherNeural', chain[2:])
        self.assertEqual(len(chain), len(set(chain)))
        self.assertEqual(tts.voice_chain('en-US-ChristopherNeural')[:2], ['en-US-ChristopherNeural', 'en-US-EricNeural'])
        self.assertEqual(tts.voice_chain('hi-IN-SwaraNeural'), ['hi-IN-SwaraNeural', 'hi-IN-MadhurNeural'])

    def test_a_slower_voice_is_asked_for_more_to_keep_the_pace(self):
        self.assertEqual(tts.paced('+10%', 'en-IN-PrabhatNeural'), '+28%')
        self.assertEqual(tts.paced('-6%', 'en-IN-PrabhatNeural'), '+9%')
        self.assertEqual(tts.paced('+10%', 'en-US-ChristopherNeural'), '+10%')
        self.assertEqual(tts.paced('fast', 'en-IN-PrabhatNeural'), 'fast')


if __name__ == '__main__':
    unittest.main()
