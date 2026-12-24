#!/usr/bin/env python3
"""Mythology short: Meta AI writes the plan and paints the art, ffmpeg animates it as a 2D cutout rig.

No video model, no GPU, no LLM API key: everything creative goes through the logged-in meta.ai browser session
(pipeline/metaai/server.py MetaChat, cookies from META_AI_DATR / META_AI_ECTO_1_SESS). Per scene Meta AI paints an
empty background plate plus every character on a flat chroma-green plate; the characters are keyed out (PIL) and
ffmpeg moves the layers (breathe, sway, bob, hop, fly, drift), pans or pushes the plate, turns light rays and burns
in subtitles that follow the narration. The look (STYLE_BG / STYLE_CUT) is a serious lineless gouache epic: tall adult
figures with grave faces, low-key light from one source, deep plum and teal shadow; check_plan sends a plan back when the
looks or poses read as a cartoon (grin, cute, chibi...). Voice = edge-tts, English by default (Christopher) with word-exact subtitles (a
multilingual or hi-* voice gives Hindi narration with English subtitles). Output 1080x1920, 45-60 s (60-69 s Shorts on this channel
kept a median 182 views, 80 s+ ones 99). --feedback is the audience-notes file the Maintain workflow writes from YouTube
analytics; it goes into the story pick and the plan prompt.

  python pipeline/mythology/make_video.py --topic "How Ganesha got his elephant head" --out work
  python pipeline/mythology/make_video.py --avoid avoid.txt --feedback feedback.md --out work   # Meta AI picks a story not in avoid.txt

Everything is cached in --out (plan.json, rig/, audio/, clips/): rerun to resume, --redo s2 or --redo s5:birds to repaint,
--fresh to replan. Outputs: final.mp4, thumb.jpg, meta.json (title / description / hashtags for upload-video.yml), plan.json.
"""
import argparse, json, os, re, shutil, subprocess, sys, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(REPO / 'pipeline' / 'metaai'))
sys.path.insert(0, str(REPO / 'pipeline'))
import server as metaai  # noqa: E402
import bells, dedupe, feedback, social, speech, thumbnail  # noqa: E402

W, H, FPS = 1080, 1920, 30
FONT = REPO / '.github' / 'skills' / 'folk-art-video' / 'fonts' / 'Poppins-Bold.ttf'
SUB_Y, SUB_ROW, SUB_PX, SUB_HI = 170, 124, 56, (255, 194, 77, 255)  # subtitle band in the free top quarter; saffron = spoken word
VOICE_DELAY = 0.3  # seconds of silence before each scene's narration
HINDI_VOICE, ENGLISH_VOICE = 'en-US-BrianMultilingualNeural', 'en-US-ChristopherNeural'  # Brian reads Devanagari as natural Hindi
VOICE_RATE = 10  # % over the voice's own pace (about 155 words/min for Brian); slower reads lost viewers
VOICE_EXTRA = {'hi-IN-MadhurNeural': 10, 'hi-IN-SwaraNeural': 6}  # the native Hindi voices start slower, so they get more
SCENE_TAIL, FIRST_TAIL = 0.55, 0.9  # seconds the picture holds after the narration (the first scene a little longer)
VOICE_STYLE = 'shaped-v1'  # cache key for the voice clips: bump when the shaping in speech.tts_shaped changes
PLATE_NAME, PLATE_HEX, PLATE_RGB = 'bright green', '#00FF00, pure chroma-key green', (0, 255, 0)
MOTIONS = ('breathe', 'bob', 'sway', 'hop', 'fly', 'drift')
STYLE_BG = ('background art of a serious 2D animated epic feature film: lineless flat cel-shaded shapes with soft gouache '
            'texture and fine speckled grain, no black outlines. Low-key cinematic lighting: most of the frame in deep '
            'plum, indigo and teal shadow, warm coral, saffron and burnt orange only where the light falls (moon, fire, '
            'torches, a low sun), grand scale with a vast sky or a far horizon. Nothing cute, pastel or decorative. '
            'Edge-to-edge composition with no frame, vertical portrait 9:16, no text, no watermark')
STYLE_CUT = ('a figure from a serious 2D animated epic feature film for adults, painted in lineless flat cel-shaded shapes '
             'with soft gouache texture and speckled grain, no black outlines. Tall adult proportions, about eight heads '
             'high, long limbs, lean athletic build; an elongated angular stylised face with narrow almond eyes, a long '
             'straight nose, a defined jaw and a grave, restrained expression; dramatic light from one side, the other '
             'side of the body in deep plum shadow. Not a cute, chibi, round-faced, big-eyed or toy-like cartoon. Warm '
             'palette of coral, saffron, burnt orange and teal. No green anywhere in the figures or their clothes')
PLATE_PROMPT = (f'isolated on a completely flat, solid, uniform {PLATE_NAME} background ({PLATE_HEX}): nothing else '
                'behind the figure, no ground, no shadow, no border, no frame, no patterns, no text. No glow, aura, halo, '
                'light beams, sparkles, smoke or particles around the figure: the flat green touches its edge directly. '
                'The whole figure, with its hair, cloth and weapons, fits inside the picture with a margin of green on '
                'every side. Vertical portrait 9:16')
NO_HALO = ('. Absolutely no glow, aura, halo, light, sparkles, smoke or particles around the figure, and no other shade '
           'of green: the figure sits on flat green only')
NO_SHADOW = ('. The figure casts no shadow and there is no darker or lighter green anywhere: one single flat shade of '
             'green everywhere around the figure')
NO_CROP = ('. Nothing is cut off by the picture edge: the whole figure, hair, cloth, tail and weapons included, fits '
           'inside the picture with a wide margin of green on every side')
# generated pictures: any new image from Meta's CDN that is at least 400 px wide (avatars and icons are far smaller);
# the srcset is kept so the largest candidate can be downloaded even when the page shows a small thumbnail
IMG_JS = ("JSON.stringify(Array.from(document.querySelectorAll('img')).map(i=>({w:i.naturalWidth||0,h:i.naturalHeight||0,"
          "s:i.currentSrc||i.src||'',set:i.srcset||''})).filter(i=>i.w>=400&&/fbcdn|fbsbx|meta\\.ai|facebook\\.com/.test(i.s)))")
COMPOSER_JS = ("Array.from(document.querySelectorAll('textarea,[role=\"textbox\"],[contenteditable=\"true\"]'))"
               ".map(e=>e.value||e.innerText||'').join(' ')")
DIAG_JS = ("JSON.stringify({url:location.href,imgs:Array.from(document.querySelectorAll('img')).map(i=>"
           "(i.currentSrc||i.src||'').replace(/^(https?:\\/\\/[^/]+).*$/,'$1')+' '+(i.naturalWidth||0)+'x'+(i.naturalHeight||0)),"
           "text:document.body.innerText.slice(-600)})")
REFUSAL = re.compile(r"(can'?t|cannot|unable|not able|isn'?t available|not available|don'?t have)", re.I)

CHANNEL = ('You write and direct a YouTube Shorts channel that retells Hindu mythology as short, emotional, cinematic 2D '
           'animated stories: 45 to 60 seconds, narrated by a deep calm male voice, respectful tone, no gore.')


def sh(*cmd, timeout=900):
    r = subprocess.run([str(c) for c in cmd], capture_output=True, text=True, timeout=timeout)
    if r.returncode != 0:
        raise RuntimeError(f'{cmd[0]} failed: {r.stderr[-800:]}')
    return r.stdout


def ffpath(p):
    return str(p).replace('\\', '/').replace(':', '\\:')


def probe_duration(path):
    return float(sh('ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', path).strip())


def load_env_file(path):
    """Local runs: read META_AI_* from a .env (never printed). On GitHub the secrets are already in the environment."""
    for line in Path(path).read_text(encoding='utf-8').splitlines():
        line = line.strip()
        if line and not line.startswith('#') and '=' in line:
            k, v = line.split('=', 1)
            if v.strip():
                os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


# ----------------------------------------------------------------------------- Meta AI (text + images, one browser)

class Meta(metaai.MetaChat):
    """MetaChat (text replies) plus image generation through the same browser tab."""

    def __init__(self, headed=False, debug_dir=None):
        super().__init__(headed)
        self.debug_dir = Path(debug_dir) if debug_dir else None

    def _start(self):
        from metaai_api import MetaAI
        from metaai_api.browser import BrowserBackend
        if os.environ.get('AGENT_BROWSER'):  # local runs: exact binary, nothing on PATH needed
            BrowserBackend._find_ab = lambda self: os.environ['AGENT_BROWSER']
        ai = MetaAI(cookies=metaai.cookies(), headed=self.headed)
        browser = BrowserBackend(cookies=ai.cookies, headed=ai.headed, session_name=ai.session_name, user_agent=ai.user_agent)
        native = metaai.HERE / 'node_modules' / 'agent-browser' / 'bin' / 'agent-browser-win32-x64.exe'
        if not os.environ.get('AGENT_BROWSER') and native.is_file():
            browser._ab = str(native)
        browser.setup()
        browser._switch_mode = self._before_send
        browser._wait_for_response = self._wait
        ai._browser = browser
        ai.generation_api.browser = browser
        self.ai = ai

    def browser(self):
        if self.ai is None:
            self._start()
        try:
            href = self._eval('location.href') or ''
        except Exception:
            href = ''
        if 'meta.ai' not in href:  # the tab sometimes ends on about:blank after a page crash
            print('browser lost the meta.ai page, reopening', file=sys.stderr, flush=True)
            self.ai._browser.setup()
        return self.ai._browser

    def _send(self, b, text):
        snap = b._run('snapshot', '-i', json_output=True, timeout=15)
        ref = b._find_input(snap)
        if ref:
            b._run('click', ref)
        else:
            try:
                b._run('find', 'role', 'textbox', 'click', timeout=10)
            except Exception:
                pass
        b._run('fill', '@last', text, timeout=10)
        time.sleep(0.5)
        b._run('press', 'Enter')

    def _js(self, js, default=None):
        """eval that never raises: a page mid-navigation can make agent-browser hang or fail for one call."""
        try:
            out = self._eval(js)
            return default if out is None else out
        except Exception:
            return default

    def _diagnose(self, why, tag):
        """A paint failed: log what the page showed and keep a screenshot (rig/debug, uploaded with the rig artifact)."""
        try:
            d = json.loads(self._js(DIAG_JS, '{}'))
        except Exception:
            d = {}
        imgs = d.get('imgs') or []
        print(f"    {why}; page {d.get('url', '?')}; {len(imgs)} images: {', '.join(imgs[-8:])}\n"
              f"    page text: {' '.join((d.get('text') or '').split())[-400:]}", file=sys.stderr, flush=True)
        if self.debug_dir and tag:
            self.debug_dir.mkdir(parents=True, exist_ok=True)
            try:
                self.ai._browser._run('screenshot', str(self.debug_dir / f'{tag}.png'), timeout=20)
            except Exception:
                pass

    def paint(self, prompt, timeout=240, tag=''):
        b = self.browser()
        b.new_chat()
        if self._eval(metaai.LOGGED_OUT_JS) is True:
            raise metaai.LoggedOut('Meta AI shows its logged-out page: the cookies have expired')
        before = {i['s'] for i in json.loads(self._js(IMG_JS, '[]'))}
        replies = self._replies().get('count', 0)
        text = 'Create an image: ' + prompt
        self._send(b, text)
        t0 = time.time()
        deadline, stable, last, resent, done_at = t0 + timeout, 0, None, False, None
        while time.time() < deadline:
            time.sleep(5)
            try:
                imgs = [i for i in json.loads(self._js(IMG_JS, '[]')) if i['s'] not in before]
            except Exception:
                imgs = []
            if imgs:
                best = max(imgs, key=lambda i: i['w'] * i['h'])
                stable = stable + 1 if best['s'] == last else 0
                last = best['s']
                if stable >= 1:
                    return biggest(best)
                continue
            state = self._replies()
            if not resent and time.time() - t0 > 20 and state.get('count', 0) <= replies:
                # Enter did not submit and the prompt still sits in the composer: send it once more
                if 'create an image' in str(self._js(COMPOSER_JS, '')).lower():
                    print('    prompt was not sent, sending it again', file=sys.stderr, flush=True)
                    self._send(b, text)
                    resent = True
                    continue
            if state.get('count', 0) > replies and state.get('done'):
                done_at = done_at or time.time()
                reply = ' '.join((state.get('text') or '').split())
                refused = REFUSAL.search(reply) and re.search(r'image|picture|generat', reply, re.I)
                if (refused and time.time() - done_at > 15) or time.time() - done_at > 90:
                    self._diagnose('Meta AI answered with text and no image', tag)
                    raise RuntimeError('Meta AI replied without an image: ' + reply[-200:])
        self._diagnose(f'no image within {timeout}s', tag)
        raise TimeoutError(f'no image within {timeout}s')


def biggest(img):
    """The largest srcset candidate of a page image: the page may only show a reduced copy."""
    w, s = img['w'], img['s']
    for cand in (img.get('set') or '').split(','):
        m = re.match(r'\s*(\S+)\s+(\d+)w', cand)
        if m and int(m.group(2)) > w:
            w, s = int(m.group(2)), m.group(1)
    return {'w': w, 'h': round(img['h'] * w / max(img['w'], 1)), 's': s}


def parse_json(text):
    text = re.sub(r'^```(?:json)?\s*|\s*```$', '', text.strip(), flags=re.M)
    a, b = text.find('{'), text.rfind('}')
    if a < 0 or b < 0:
        raise ValueError('no JSON object in reply')
    return json.loads(text[a:b + 1], strict=False)


def ask_json(meta, prompt, check, what):
    err = None
    for k in range(3):
        p = prompt if not err else prompt + f'\n\nYour previous answer was rejected: {err}. Return the corrected JSON object only.'
        t = time.time()
        try:
            obj = parse_json(meta.ask(p + '\n\n' + metaai.JSON_ONLY))
            print(f'    meta-ai {time.time() - t:.0f}s', flush=True)
            err = check(obj)
            if not err:
                return obj
        except metaai.LoggedOut:
            raise SystemExit('Meta AI cookies expired: refresh META_AI_DATR / META_AI_ECTO_1_SESS (python pipeline/renew_secrets.py --only meta)')
        except (ValueError, KeyError, TypeError, RuntimeError) as e:
            err = f'{type(e).__name__}: {e}'
        print(f'    {what}: retry ({err})', file=sys.stderr, flush=True)
    raise SystemExit(f'{what}: no usable answer from Meta AI ({err})')


def download(url, dest: Path):
    raw = dest.with_suffix('.bin')
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        raw.write_bytes(urllib.request.urlopen(req, timeout=120).read())
    except Exception:
        sh(shutil.which('curl') or 'curl', '-sSL', '--fail', '-o', raw, url, timeout=120)
    sh('ffmpeg', '-y', '-v', 'error', '-i', raw, dest)  # normalises avif / webp / jpg
    raw.unlink()


# ----------------------------------------------------------------------------- plan (story + shot list)

def pick_topic(meta, avoid, notes=''):
    """Meta AI proposes an episode; `avoid` = earlier topics / titles on the channel, newest first. A pick that nearly
    repeats one by word overlap, or that Meta AI itself confirms is the same episode in other words, is sent back."""
    print('picking a story', flush=True)
    recent = '; '.join(avoid[:6])
    prompt = (CHANNEL + '\nPropose ONE episode from Hindu mythology (Ramayana, Mahabharata, Puranas, stories of Shiva, Vishnu, '
              'Devi, Ganesha, Krishna, Hanuman, Kartikeya, the rishis) that has a strong emotional core or a surprising turn and '
              'can be told in five shots. Not already covered (newest first): ' + ('; '.join(avoid[:80]) if avoid else 'nothing yet') + '. '
              'Never the same episode as one of those under different words. '
              + (f'The newest stories ({recent}) just ran: choose a different main character than theirs, and spread the '
                 'picks over the whole mythology instead of one hero. ' if recent else '')
              + (notes + ' ' if notes else '')
              + 'Return {"topic": "the episode as a short phrase of 25 to 80 characters, e.g. How Ganesha got his elephant head", '
              '"why": "one sentence on why it grips viewers"}.')

    def check(o):
        t = str(o.get('topic') or '').strip()
        if not 15 <= len(t) <= 90:
            return 'topic must be 15 to 90 characters'
        dup = dedupe.closest(t, avoid)
        if not dup and avoid:
            try:
                dup = dedupe.confirmed_match(parse_json(meta.ask(dedupe.same_episode_prompt(t, avoid[:120]) + '\n\n' + metaai.JSON_ONLY)), avoid)
            except (ValueError, KeyError, TypeError, RuntimeError) as e:
                print(f'    same-episode check skipped ({e})', file=sys.stderr, flush=True)
        if dup:
            return f'"{t}" is the story already told as "{dup}"; choose a different episode'
        return None

    o = ask_json(meta, prompt, check, 'topic')
    print(f"  story: {o['topic']}  ({o.get('why', '')})", flush=True)
    return o['topic'].strip()


PLAN_PROMPT = CHANNEL + '''
Story to tell: {topic}
{feedback}
Write the complete plan for this short as one JSON object with exactly this shape:
{{
 "title": "YouTube title, max 60 characters, a curiosity hook, sentence case",
 "hook": "thumbnail text: 2 to 4 words, max 20 characters, the emotional core of the story, Title Case, no punctuation",
 "one_liner": "the caption under the post: 5 to 6 words that tease the story, no hashtags, no emoji",
 "hashtags": ["10 to 12 hashtags specific to this story: its characters, places, the epic or purana it comes from, its theme; lowercase, no spaces"],
 "summary": "two sentences for the video description",
 "cast": {{"Name": "fixed look in 20 to 30 words: skin colour, hair, crown or headgear, clothes and their colours, one signature object"}},
 "scenes": [
  {{"id": "s1", "caption": "2 to 5 word on-screen caption",
   "narration": "18 to 28 words of English. Present tense, short sentences, ... for pauses",{hi_field}
   "tone": "calm | wonder | tense | sorrow | triumph",
   "bg": "the EMPTY background of this shot in 25 to 45 words with NO people and NO animals: place, time of day, light, weather, props",
   "cam": "push | pan_left | pan_right",
   "glow": false,
   "rays": null,
   "layers": [
    {{"id": "snake_case", "cast": ["Name"],
     "prompt": "what this cutout shows in 15 to 35 words: ONE full-body figure, or ONE tight group as a single unit; pose, expression, props; no background",
     "w": 0.5, "x": 0.5, "y": 0.62, "motion": "breathe", "from": null, "to": null, "enter": 0}}
   ]}}
 ]
}}
Rules:
- exactly 5 scenes, total narration 100 to 130 words (the whole short must stay under 60 seconds: viewers leave longer ones); scene 5 ends with the takeaway in one line.
- the very first sentence of scene 1 is a question to the viewer, 6 to 12 words, ending with a question mark: it names the surprising thing in this story and makes them need the answer (e.g. "Why would a son stop his own father at the door?"). No greeting, no "Did you know", no "Have you ever wondered". The rest of the video answers it.
- tone = how the narrator reads that scene: wonder for mystery and awe, tense for danger or a confrontation, sorrow for loss, triumph for the resolution, calm for the rest. Use at least three different tones across the five scenes; scene 1 is usually wonder.
- cast: every character that appears in any layer, 2 to 5 entries; use the same name spelling everywhere. If a character looks different in different scenes (a boy before and a god after a transformation, a disguise, an animal form), make a separate cast entry for each look, e.g. "Ganesha (boy)" and "Ganesha", and reference the right one in each layer. Blue skin for Vishnu, Rama and Krishna, ash-grey or pale blue for Shiva, warm skin for humans; crowns and clothes in saffron, coral, orange, cream, gold or plum - never green.
- layers: 1 to 3 per scene, listed back to front. w = width as a fraction of the frame (0.25 to 0.45 for wide shots, 0.5 to 0.8 for close emotional moments). x, y = centre of the cutout as fractions of the frame; keep y between 0.42 and 0.9 so the top quarter stays free for the caption; figures standing on the ground have y 0.6 to 0.85.
- motion: breathe = standing still; sway = standing and rocking (y is then the feet); bob = hovering or flying in place; hop = a dancing or celebrating group; fly = one long path across the frame; drift = slow straight path (birds, clouds, boats). fly and drift need "from" and "to" = [x, y] start and end centres, which may lie outside 0 to 1 so the figure enters or leaves the frame. enter = 0, or 200 to 300 to slide in from the right at the start.
- cast looks and layer prompts describe the body, pose, expression, clothes and props only; never a glow, aura, halo, light beams, fire around the figure or particles (the renderer adds divine light with glow and rays).
- the look is a serious animated epic, not a children's cartoon: expressions are grave and restrained (calm, resolute, grieving, cold, awed, fierce, weary); never grinning, laughing, winking, pouting, cute, adorable or cartoonish. Poses carry weight and intent (striding, leaning, kneeling, reaching, drawing a bow, turning away), not a figure standing straight and facing the camera. Backgrounds are grand and lit by one light source (moon, fire, torches, a low sun) with deep shadow; no pastel gardens, petals or decorations unless the story needs them.
- cam: push = slow zoom, pan_left / pan_right = the background slides. glow = true only for fire, divine light or glowing things. rays = [x, y] of a sun or divine light source (light beams will turn around it), else null.
- the background of a scene must not contain any character that appears as a layer; it is painted separately and must read as an empty set.
- vary the shots: at least one wide shot, one close emotional shot and one fly or drift movement across the five scenes.
{lang_rule}'''

HI_FIELD = '''
   "narration_hi": "the same narration in Hindi, written in Devanagari: one Hindi sentence for each English sentence, in the same order, with ... at the same pauses",'''
LANG_RULE = {
    'en': '- English only, no Sanskrit verses, nothing graphic.',
    'hi': ('- narration_hi is what the Hindi voice speaks and narration is the English subtitle shown for the same words, so the two '
           'must say the same thing sentence by sentence, with the same number of sentences; the opening question is a question in both. Write narration_hi the way a warm '
           'storyteller speaks Hindi aloud: simple everyday words, natural rhythm, not a stiff word-for-word translation. '
           'Devanagari script only in narration_hi (names of gods and places too), numbers written as Hindi words, each sentence '
           'ending with a danda or a question mark. Keep it tight: Hindi runs longer when spoken, so no more than 25 Hindi words per scene.\n'
           '- Everything else stays in English. No Sanskrit verses, nothing graphic.'),
}


def plan_prompt(topic, lang, notes=''):
    return PLAN_PROMPT.format(topic=topic, feedback=notes, hi_field=HI_FIELD if lang == 'hi' else '', lang_rule=LANG_RULE[lang])


FIRST_STOP = re.compile(r'\?|!|\u0964|(?<!\.)\.(?!\.)')


def opens_with_question(text):
    """True when the first sentence ends with a question mark (an ellipsis inside it is only a pause)."""
    m = FIRST_STOP.search(str(text).replace('\u2026', '...'))
    return bool(m) and m.group() == '?'


def as_text(v):
    """A plan field as text, '' when it is not a string: str(None) is 'None', one word that passed the word counts."""
    return v if isinstance(v, str) else ''


def is_xy(v):
    """True for [x, y]: exactly two values normalise can read as numbers (it takes "0.2" as well as 0.2). It and the
    renderer index both."""
    if not (isinstance(v, list) and len(v) == 2) or any(isinstance(c, bool) for c in v):
        return False
    try:
        return all(float(c) == float(c) for c in v)   # not NaN
    except (TypeError, ValueError):
        return False


def check_plan(o, lang='en', topic=''):
    sc = o.get('scenes')
    if not isinstance(sc, list) or not 4 <= len(sc) <= 6:
        return 'need exactly 5 scenes'
    cast = o.get('cast')
    if not isinstance(cast, dict) or not cast:
        return 'cast must be an object with at least one character'
    for name, look in cast.items():
        if not as_text(look).strip():
            return f'cast entry {name} needs its look as one line of text'
    if not as_text(o.get('title')).strip():
        return 'title missing'
    drift = feedback.off_topic(topic, ' '.join([str(o.get('title', '')), str(o.get('summary', ''))]
                                              + [str(s.get('narration', '')) for s in sc if isinstance(s, dict)]))
    if drift:
        return drift
    words = 0
    for i, s in enumerate(sc):
        s['id'] = f's{i + 1}'
        n = len(as_text(s.get('narration')).split())
        words += n
        if not 12 <= n <= 34:
            return f"scene {s['id']} narration must be 18 to 28 words (has {n})"
        if lang == 'hi':
            hi = as_text(s.get('narration_hi'))
            if not speech.is_hindi(hi):
                return f"scene {s['id']} needs narration_hi: the same narration in Hindi, written in Devanagari"
            if not 10 <= len(hi.split()) <= 48:
                return f"scene {s['id']} narration_hi must say the same as narration, in about the same length (has {len(hi.split())} words)"
        if not 1 <= len(as_text(s.get('caption')).split()) <= 7:
            return f"scene {s['id']} caption must be 2 to 5 words"
        if len(as_text(s.get('bg')).split()) < 10:
            return f"scene {s['id']} bg too short"
        ls = s.get('layers')
        if not isinstance(ls, list) or not 1 <= len(ls) <= 3 or not all(isinstance(l, dict) for l in ls):
            return f"scene {s['id']} needs 1 to 3 layers"
        for l in ls:
            if l.get('motion') not in MOTIONS:
                return f"scene {s['id']} layer motion must be one of {', '.join(MOTIONS)}"
            if l['motion'] in ('fly', 'drift') and not (is_xy(l.get('from')) and is_xy(l.get('to'))):
                return f"scene {s['id']} layer {l.get('id')} with motion {l['motion']} needs from and to, each [x, y] with exactly two numbers"
            if len(as_text(l.get('prompt')).split()) < 6:
                return f"scene {s['id']} layer {l.get('id')} prompt too short"
            for name in l.get('cast') or []:
                if name not in cast:
                    return f'character {name} is used in a layer but missing from cast'
    if not opens_with_question(sc[0].get('narration')):
        return 'scene s1 narration must begin with a question to the viewer: its first sentence ends with a question mark'
    if lang == 'hi' and not opens_with_question(sc[0].get('narration_hi')):
        return 'scene s1 narration_hi must begin with the same question, ending with a question mark'
    if not 80 <= words <= 150:
        return f'total narration must be 100 to 130 words (has {words})'
    cute = cute_words(' '.join([*cast.values()] + [str(l.get('prompt', '')) for s in sc for l in (s.get('layers') or []) if isinstance(l, dict)]))
    if cute:
        return (f'the cast looks and layer prompts use {", ".join(cute)}: this is a serious epic, not a cartoon. Rewrite them with '
                'grave, restrained expressions (calm, resolute, grieving, cold, awed, fierce) and weighty poses')
    return None


CUTE_WORD = re.compile(r'\b(cute|adorable|chibi|cartoon\w*|goofy|silly|playful\w*|grin\w*|giggl\w*|laugh\w*|wink\w*|pout\w*|'
                       r'cheeky|cheerful\w*|bubbly|kawaii|big (?:round )?eyes)\b', re.I)


def cute_words(text):
    """The cartoon words in a plan's looks and poses (check_plan sends the plan back when there are any)."""
    return sorted({m.group(0).lower() for m in CUTE_WORD.finditer(str(text))})


GLOW_PHRASE = re.compile(r'\s*(?:(?:surrounded|wreathed|bathed|framed|wrapped) (?:by|in) (?:\w+ )?(?:light|glow\w*|fire|flames|rays|'
                         r'sparkles|aura|smoke|mist)|from (?:the |a )?(?:pillar of |burst of |column of )?(?:light|glow|fire|flames|rays|smoke|mist))\b', re.I)
GLOW_WORD = re.compile(r'\b(glow\w*|aura|halo\w*|radian\w*|shining|sparkl\w*|light beams?|rays? of light|divine light|particles)\b', re.I)


def no_glow(text):
    """Strip the light-around-the-figure wording from a look or pose: painted on the green plate it keys as a halo."""
    text = GLOW_PHRASE.sub('', str(text))
    if not GLOW_WORD.search(text):
        return text
    parts = [p.strip() for p in re.split(r',|\band\b|;', text)]
    kept = [p for p in parts if p and not GLOW_WORD.search(p)]
    return ', '.join(kept) if kept else GLOW_WORD.sub('', text)


def normalise(plan):
    """Clamp numbers and fill defaults so the renderer never sees a bad value."""
    def num(v, lo, hi, d):
        try:
            return min(max(float(v), lo), hi)
        except (TypeError, ValueError):
            return d
    plan['cast'] = {n: no_glow(look) for n, look in plan['cast'].items()}
    plan['hook'] = ' '.join(str(plan.get('hook') or '').split()).strip(' .!?,')[:28]
    plan['summary'] = as_text(plan.get('summary')).strip()  # optional: null or a list is no summary, as when the key is missing
    plan['one_liner'] = social.one_liner(plan.get('one_liner'))
    tags = plan.get('hashtags')  # only a string or a list counts: 12 or true is valid JSON too, and social.tags() cannot iterate it
    plan['hashtags'] = social.tags(tags if isinstance(tags, (str, list)) else [])[:12]
    for i, s in enumerate(plan['scenes']):
        s['caption'] = ' '.join(str(s['caption']).split())[:40]
        s['narration'] = ' '.join(str(s['narration']).split())
        if s.get('narration_hi'):
            s['narration_hi'] = ' '.join(str(s['narration_hi']).split())
        tone = str(s.get('tone') or '').strip().lower()
        s['tone'] = tone if tone in speech.TONES else ('wonder' if i == 0 else 'calm')  # plans from before the field
        s['cam'] = s.get('cam') if s.get('cam') in ('push', 'pan_left', 'pan_right') else 'push'
        s['glow'] = bool(s.get('glow'))
        r = s.get('rays')
        s['rays'] = [num(r[0], -0.2, 1.2, 0.5), num(r[1], -0.2, 1.0, 0.15)] if isinstance(r, list) and len(r) == 2 else None
        seen = set()
        for k, l in enumerate(s['layers']):
            lid = re.sub(r'[^a-z0-9]+', '_', str(l.get('id') or f'layer{k + 1}').lower()).strip('_') or f'layer{k + 1}'
            while lid in seen:
                lid += '2'
            seen.add(lid)
            l['id'] = lid
            l['prompt'] = no_glow(l.get('prompt') or '')
            l['cast'] = [n for n in (l.get('cast') or []) if n in plan['cast']]
            l['w'] = num(l.get('w'), 0.18, 1.0, 0.5)
            l['x'] = num(l.get('x'), 0.05, 0.95, 0.5)
            l['y'] = num(l.get('y'), 0.4, 0.95, 0.65)
            l['enter'] = int(num(l.get('enter'), 0, 400, 0))
            l['tilt'] = num(l.get('tilt'), -15, 15, 0)
            if l['motion'] in ('fly', 'drift'):
                l['from'] = [num(l['from'][0], -0.6, 1.6, -0.3), num(l['from'][1], -0.3, 1.2, 0.7)]
                l['to'] = [num(l['to'][0], -0.6, 1.6, 1.3), num(l['to'][1], -0.3, 1.2, 0.3)]
                if abs(l['to'][0] - l['from'][0]) + abs(l['to'][1] - l['from'][1]) < 0.3:
                    l['motion'] = 'bob'
                    l['x'], l['y'] = l['from']
    return plan


def make_plan(meta, topic, out: Path, lang='en', notes=''):
    p = out / 'plan.json'
    if p.is_file():
        return normalise(json.loads(p.read_text(encoding='utf-8')))
    print('writing the plan', flush=True)
    plan = normalise(ask_json(meta, plan_prompt(topic, lang, notes), lambda o: check_plan(o, lang, topic), 'plan'))
    plan['topic'] = topic
    p.write_text(json.dumps(plan, indent=1, ensure_ascii=False), encoding='utf-8')
    return plan


# ----------------------------------------------------------------------------- plates -> cutouts

def plate_color(src: Path):
    rgb = np.asarray(Image.open(src).convert('RGB')).astype(np.float32)
    edge = np.concatenate([rgb[:12].reshape(-1, 3), rgb[-12:].reshape(-1, 3), rgb[:, :12].reshape(-1, 3), rgb[:, -12:].reshape(-1, 3)])
    return np.median(edge, axis=0)


def off_plate(src: Path):
    return float(np.sqrt(((plate_color(src) - np.array(PLATE_RGB)) ** 2).sum()))


def _spill(rgb):
    """How much greener a pixel is than its other channels; the plate and any green-tinted aura score high, real figure colours do not."""
    return rgb[..., 1] - np.maximum(rgb[..., 0], rgb[..., 2])


def halo_ratio(src: Path):
    """Share of the figure that is a green-tinted glow Meta painted around it (chroma key would keep it as a lime halo)."""
    rgb = np.asarray(Image.open(src).convert('RGB')).astype(np.float32)
    d = np.sqrt(((rgb - plate_color(src)) ** 2).sum(axis=-1))
    fig = d > 130
    return float(((_spill(rgb) > 40) & fig).sum() / max(int(fig.sum()), 1))


def plate_problems(src: Path):
    out = []
    drift = off_plate(src)
    if drift > 60:
        out.append(f'plate off by {drift:.0f}')
    halo = halo_ratio(src)
    if halo > 0.026:  # clean plates measure 0.4-1.8 %, plates with a painted aura 3.5 % and up
        out.append(f'green halo {halo:.0%}')
    rgb = np.asarray(Image.open(src).convert('RGB')).astype(np.float32)
    fig = np.sqrt(((rgb - plate_color(src)) ** 2).sum(axis=-1)) > 130
    # a darker green Meta paints as the figure's cast shadow is far from the plate colour yet still green: it would
    # survive the key as a teal sliver beside the figure (clean plates: under 1.5 % of the figure)
    shadow = float(((_spill(rgb) > 8) & fig).sum() / max(int(fig.sum()), 1))
    if shadow > 0.03:
        out.append(f'green shadow {shadow:.0%}')
    # a figure painted against the picture edge gets a flat cut there, and its drop shadow draws that straight line
    # on the background
    sides = {'top': fig[:4].mean(), 'bottom': fig[-4:].mean(), 'left': fig[:, :4].mean(), 'right': fig[:, -4:].mean()}
    cut = [k for k, v in sides.items() if v > 0.05]
    if cut:
        out.append(f"cut by the {'/'.join(cut)} edge")
    return out


def key_cut(src: Path, dst: Path):
    """Plate -> trimmed RGBA cutout. The plate colour is sampled from the border (Meta's plate drifts a little),
    alpha is the colour distance to it times a green-difference key (so a green-tinted glow or shadow fades out instead
    of staying as a halo: the figures never contain green), eroded so no tinted fringe survives; leftover green spill is
    clamped to the other channels."""
    rgb = np.asarray(Image.open(src).convert('RGB')).astype(np.float32)
    plate = plate_color(src)
    d = np.sqrt(((rgb - plate) ** 2).sum(axis=-1))
    a = np.clip((d - 70) / 60, 0, 1) * np.clip(1 - (_spill(rgb) - 8) / 16, 0, 1)
    a = Image.fromarray((a * 255).astype(np.uint8))
    a = a.filter(ImageFilter.MinFilter(5)).filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(0.6))
    a = np.asarray(a).astype(np.float32) / 255
    rgb[..., 1] = np.minimum(rgb[..., 1], np.maximum(rgb[..., 0], rgb[..., 2]) + 12)
    rgb = np.where((d < 140)[..., None], rgb * 0.3, rgb)
    ys, xs = np.where(a > 0.05)
    if len(ys) == 0:
        raise RuntimeError(f'{src.name}: nothing left after keying')
    y0, y1 = max(ys.min() - 6, 0), min(ys.max() + 7, a.shape[0])
    x0, x1 = max(xs.min() - 6, 0), min(xs.max() + 7, a.shape[1])
    cut = np.dstack([rgb, a[..., None] * 255]).astype(np.uint8)[y0:y1, x0:x1]
    Image.fromarray(cut, 'RGBA').save(dst)
    return cut.shape[1], cut.shape[0]


def make_shadow(cut: Path, dst: Path):
    a = Image.open(cut).getchannel('A').filter(ImageFilter.GaussianBlur(16))
    im = Image.new('RGBA', a.size, (0, 0, 0, 0))
    im.putalpha(a.point(lambda v: int(v * 0.55)))
    im.save(dst)


def make_rays(path: Path, size=1200, n=14):
    yy, xx = np.mgrid[0:size, 0:size].astype(np.float32)
    dx, dy = xx - size / 2, yy - size / 2
    r = np.sqrt(dx ** 2 + dy ** 2) / (size / 2)
    rays = np.clip(np.cos(np.arctan2(dy, dx) * n), 0, 1) ** 4
    alpha = rays * np.clip(1 - r, 0, 1) ** 1.6 * np.clip(r * 6, 0, 1) * 0.30
    img = np.zeros((size, size, 4), np.uint8)
    img[..., :3] = (255, 236, 170)
    img[..., 3] = (alpha * 255).astype(np.uint8)
    Image.fromarray(img, 'RGBA').save(path)


def layer_prompt(plan, l):
    look = ' '.join(f"{n}: {plan['cast'][n].rstrip('.')}." for n in l['cast'])
    count = 'Exactly one figure in the picture' if len(l['cast']) <= 1 else f"Exactly {len(l['cast'])} figures in the picture, as one group"
    return f"{l['prompt'].rstrip('.')}. {look} {count}, nobody else. {STYLE_CUT}, {PLATE_PROMPT}"


def make_assets(meta, plan, out: Path, redo):
    rig, raw, cut = out / 'rig', out / 'rig' / 'raw', out / 'rig' / 'cut'
    for p in (raw, cut):
        p.mkdir(parents=True, exist_ok=True)
    for key in redo or []:
        sid, _, lid = key.partition(':')
        for p in list(raw.glob(f"{sid}_{lid or '*'}.png")) + list(cut.glob(f"{sid}_{lid or '*'}*.png")) + \
                ([rig / f'{sid}_bg.png'] if not lid or lid == 'bg' else []):
            p.unlink(missing_ok=True)
    jobs = []  # (dest, prompt, is_cut)
    for s in plan['scenes']:
        sid = s['id']
        if not (rig / f'{sid}_bg.png').is_file():
            jobs.append((rig / f'{sid}_bg.png', f"{s['bg'].rstrip('.')}, with no people and no animals. {STYLE_BG}", False))
        for l in s['layers']:
            if not (cut / f"{sid}_{l['id']}.png").is_file():
                jobs.append((raw / f"{sid}_{l['id']}.png", layer_prompt(plan, l), True))
    todo = [j for j in jobs if not j[0].is_file() or (j[2] and plate_problems(j[0]))]
    if todo:
        print(f'painting {len(todo)} plates', flush=True)
        for dest, prompt, is_cut in todo:
            fix = ''
            for attempt in (1, 2, 3):
                t = time.time()
                try:
                    img = meta.paint(prompt + fix, tag=f'{dest.stem}_{attempt}')
                    download(img['s'], dest)
                    problems = plate_problems(dest) if is_cut else []
                    print(f"  {dest.stem}: {img['w']}x{img['h']} in {time.time() - t:.0f}s" +
                          (f" ({', '.join(problems)})" if problems else ''), flush=True)
                    if not problems or attempt == 3:
                        break
                    fix = f'. The background must be exactly {PLATE_NAME} ({PLATE_HEX}), no other shade'
                    if any(p.startswith('green halo') for p in problems):
                        fix += NO_HALO
                    if any(p.startswith('green shadow') for p in problems):
                        fix += NO_SHADOW
                    if any(p.startswith('cut by') for p in problems):
                        fix += NO_CROP
                except metaai.LoggedOut:
                    raise SystemExit('Meta AI cookies expired: refresh META_AI_DATR / META_AI_ECTO_1_SESS (python pipeline/renew_secrets.py --only meta)')
                except Exception as e:
                    print(f'  {dest.stem} attempt {attempt} failed: {e}', file=sys.stderr, flush=True)
                    if attempt == 3:
                        raise
    for dest, _, is_cut in jobs:
        if is_cut:
            w, h = key_cut(dest, cut / dest.name)
            (cut / f'{dest.stem}_sh.png').unlink(missing_ok=True)
            print(f'  cut {dest.stem}: {w}x{h}', flush=True)
    for c in cut.glob('*.png'):
        if not c.stem.endswith('_sh') and not (cut / f'{c.stem}_sh.png').is_file():
            make_shadow(c, cut / f'{c.stem}_sh.png')
    if not (rig / 'rays.png').is_file():
        make_rays(rig / 'rays.png')


# ----------------------------------------------------------------------------- voice

def speaks_hindi(voice):
    """hi-* voices and the multilingual ones (which read Devanagari as Hindi) narrate in Hindi; other voices in English."""
    return voice.startswith('hi-') or 'Multilingual' in voice


def voice_style(voice):
    """(rate, pitch) base for a voice: the brisk pace for all, the native Hindi voices a little more, a slightly deeper
    read for the plain English voices (the multilingual and hi-IN ones sound most natural at their own pitch)."""
    rate = f'+{VOICE_RATE + VOICE_EXTRA.get(voice, 0)}%'
    return (rate, '+0Hz') if speaks_hindi(voice) else (rate, '-2Hz')


def spoken_lang(plan, voice):
    """'hi' when the voice is Hindi and every scene has its Hindi narration, else 'en'."""
    return 'hi' if speaks_hindi(voice) and all(speech.is_hindi(s.get('narration_hi', '')) for s in plan['scenes']) else 'en'


def make_voice(plan, voice, out: Path):
    """One clip per scene plus its word timings (<id>.words.json), which the subtitles follow. A Hindi voice speaks
    narration_hi. Each scene is read sentence by sentence in the scene's tone (speech.tts_shaped) and the clip remembers
    its text, voice and style (<id>.txt) so a change of any of them is spoken again."""
    (out / 'audio').mkdir(exist_ok=True)
    lang = spoken_lang(plan, voice)
    scenes = plan['scenes']
    for i, s in enumerate(scenes):
        text = s['narration_hi'] if lang == 'hi' else s['narration']
        p = out / 'audio' / f"{s['id']}.mp3"
        note = p.with_suffix('.txt')
        rate, pitch = voice_style(voice)
        tone = s.get('tone', 'calm')
        key = f'{voice}\n{text}\n{VOICE_STYLE} {rate} {pitch} {tone}'
        ready = p.is_file() and p.stat().st_size > 1000 and speech.load_words(p)
        if ready and note.is_file() and note.read_text(encoding='utf-8') == key:
            continue
        speech.tts_shaped(text, voice, p, rate=rate, pitch=pitch, tone=tone, takeaway=i == len(scenes) - 1)
        note.write_text(key, encoding='utf-8')
        print(f"  voice {s['id']} ({lang}, {tone}): {probe_duration(p):.1f}s", flush=True)


# ----------------------------------------------------------------------------- render

def sub_strip(path: Path, phrases):
    """Subtitles as one PNG strip: row r shows the phrase whose r-th word is being spoken, that word in saffron, row 0 is
    blank. ffmpeg crops the row for the current time (sub_rows), so a scene costs one still input and one overlay."""
    rows = [(p, k) for p in phrases for k in range(len(p['words']))]
    im = Image.new('RGBA', (W, SUB_ROW * (len(rows) + 1)), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    for r, (p, k) in enumerate(rows, start=1):
        words = [w['w'] for w in p['words']]
        px = SUB_PX
        font = ImageFont.truetype(str(FONT), px)
        while font.getlength(' '.join(words)) > W - 170 and px > 34:
            px -= 2
            font = ImageFont.truetype(str(FONT), px)
        widths = [font.getlength(w) for w in words]
        space = font.getlength(' ')
        total = sum(widths) + space * (len(words) - 1)
        top, x = r * SUB_ROW, (W - total) / 2
        dr.rounded_rectangle((int(x) - 26, top + 12, int(x + total) + 26, top + SUB_ROW - 12), radius=16, fill=(26, 10, 46, 150))
        for j, (w, wd) in enumerate(zip(words, widths)):
            dr.text((x, top + SUB_ROW / 2), w, font=font, fill=SUB_HI if j == k else (255, 255, 255, 255), anchor='lm',
                    stroke_width=3, stroke_fill=(0, 0, 0, 200))
            x += wd + space
    im.save(path)
    return rows


def sub_rows(rows, shift):
    """ffmpeg expression for the strip row to show at time t: word j of a phrase from its start to the next word's start."""
    terms = []
    for r, (p, k) in enumerate(rows, start=1):
        a = p['words'][k]['s'] + shift
        b = (p['words'][k + 1]['s'] if k + 1 < len(p['words']) else p['e']) + shift
        terms.append(f'{r}*gte(t\\,{a:.3f})*lt(t\\,{b:.3f})')
    return '+'.join(terms) or '0'


def prescaled(src: Path, w, h=None):
    """ffmpeg re-runs scale on every frame of a looped still; resize once with PIL instead (cached next to the rig)."""
    pre = src.parent / 'pre'
    pre.mkdir(exist_ok=True)
    im = Image.open(src)
    if h is None:
        h = max(2, int(round(im.height * w / im.width / 2)) * 2)
    dst = pre / f'{src.stem}_{w}x{h}.png'
    if not dst.is_file() or dst.stat().st_mtime < src.stat().st_mtime:
        im.convert('RGBA' if im.mode in ('RGBA', 'LA', 'P') else 'RGB').resize((w, h), Image.LANCZOS).save(dst)
    return dst


def centre(l, d, tv):
    """Centre of a layer in pixels as ffmpeg expressions of the time variable tv ('t' in overlay, a frame counter elsewhere)."""
    m = l['motion']
    if m in ('fly', 'drift'):
        (x0, y0), (x1, y1) = l['from'], l['to']
        p = f'((1-cos(PI*{tv}/{d:.3f}))/2)' if m == 'fly' else f'({tv}/{d:.3f})'
        bob = f'22*sin(2*PI*{tv}/1.6)' if m == 'fly' else f'14*sin(2*PI*{tv}/1.3)'
        return f'(({x0}+({x1 - x0})*{p})*{W})', f'(({y0}+({y1 - y0})*{p})*{H}+{bob})'
    x, y = f'{l["x"] * W:.1f}', f'{l["y"] * H:.1f}'
    if l.get('enter'):
        x += f"+{l['enter']}*pow(max(0\\,1-{tv}/1.6)\\,2)"
    if m == 'bob':
        y += f'+7*sin(2*PI*{tv}/2.6)'
    elif m == 'breathe':
        y += f'+4*sin(2*PI*{tv}/4.3)'
    elif m == 'hop':
        y += f'-30*abs(sin(2*PI*{tv}/0.75))'
    return f'({x})', f'({y})'


def subpixel(fx, fy):
    """perspective that shifts a frame by the fractions (fx, fy) of a pixel: overlay and crop only move in whole pixels,
    so a layer bobbing at half a pixel per frame jumped every other frame and the video looked like it was stuttering."""
    return (f"perspective=x0='{fx}':y0='{fy}':x1='W+{fx}':y1='{fy}':x2='{fx}':y2='H+{fy}':x3='W+{fx}':y3='H+{fy}':"
            'interpolation=linear:eval=frame')


def frac(e):
    return f'({e}-floor({e}))'


FRAME_T = f'((in-1)/{FPS})'  # perspective knows the frame counter, not t


def layer_chain(k, l, d):
    f = f'[{k}:v]format=rgba'
    m = l['motion']
    if m == 'sway':
        f += ',pad=iw:2*ih:0:0:color=black@0'  # pivot at the feet
    rot = {'sway': '2.2*PI/180*sin(2*PI*t/3.1)', 'breathe': '0.7*PI/180*sin(2*PI*t/4.3)',
           'fly': f"({l.get('tilt', 0)}+2.5*sin(2*PI*t/1.9))*PI/180", 'drift': '3*PI/180*sin(2*PI*t/1.3)'}.get(m)
    if rot:
        f += f",rotate=a='{rot}':c=black@0:ow=iw*1.12:oh=ih*1.12"
    cx, cy = centre(l, d, FRAME_T)
    # the whole-pixel part of the position is the overlay's job (layer_pos); the fraction is a sub-pixel shift of the
    # layer itself, drawn into a 1 px transparent margin
    f += ',pad=iw+2:ih+2:1:1:color=black@0,format=gbrap,' + subpixel(f'(0-{frac(cx)})', f'(0-{frac(cy)})')
    return f + f'[l{k}]'


def layer_pos(l, d):
    cx, cy = centre(l, d, 't')
    return f'floor({cx})-overlay_w/2', f'floor({cy})-overlay_h/2'


def render_scene(out: Path, i, s):
    sid = s['id']
    rig, clips = out / 'rig', out / 'clips'
    clips.mkdir(exist_ok=True)
    mp3 = out / 'audio' / f'{sid}.mp3'
    d = probe_duration(mp3) + (FIRST_TAIL if i == 0 else SCENE_TAIL)
    ins, fc, n = [], [], 0

    def src(path, fps=FPS):
        nonlocal n
        ins.extend(['-loop', '1', '-framerate', str(fps), '-t', f'{d:.3f}', '-i', str(path)])
        n += 1
        return n - 1

    if s['cam'].startswith('pan'):
        p_t, p_in = (f't/{d:.3f}', f'{FRAME_T}/{d:.3f}') if s['cam'] == 'pan_left' else (f'(1-t/{d:.3f})', f'(1-{FRAME_T}/{d:.3f})')
        k = src(prescaled(rig / f'{sid}_bg.png', 1296, 2304))
        # whole pixels by crop, the remaining fraction as a sub-pixel shift, else a 15 s pan steps every other frame
        bg = f"[{k}:v]crop={W}:{H}:x='floor(216*{p_t})':y='(ih-oh)/2'"
        if s.get('glow'):
            bg += ",eq=brightness='0.07*sin(2*PI*t/1.7)':eval=frame"
        bg += ',format=gbrp,' + subpixel(frac(f'(216*{p_in})'), '0')
    else:
        k = src(prescaled(rig / f'{sid}_bg.png', W, H))
        bg = f'[{k}:v]null'
        if s.get('glow'):
            bg += ",eq=brightness='0.07*sin(2*PI*t/1.7)':eval=frame"
    fc.append(bg + '[v0]')
    cur = 'v0'
    if s.get('rays'):
        # the rays are soft, so a half-size texture turned every frame and blown up 2x looks the same as the full one
        # and costs a third of the time (rotating 2400 px per frame was the slowest filter of the scene)
        k = src(rig / 'rays.png')
        fc.append(f"[{k}:v]format=rgba,rotate=a='0.09*t':c=black@0,scale=2400:2400:flags=bilinear[rays]")
        rx, ry = s['rays'][0] * W - 1200, s['rays'][1] * H - 1200
        fc.append(f'[{cur}][rays]overlay=x={rx:.0f}:y={ry:.0f}:format=auto[vr]')
        cur = 'vr'
    for l in s['layers']:
        wpx = int(round(l['w'] * W / 2)) * 2
        k = src(prescaled(rig / 'cut' / f"{sid}_{l['id']}.png", wpx))
        ks = src(prescaled(rig / 'cut' / f"{sid}_{l['id']}_sh.png", wpx))
        fc.append(layer_chain(k, l, d))
        fc.append(f'[{ks}:v]format=rgba' + (',pad=iw:2*ih:0:0:color=black@0' if l['motion'] == 'sway' else '') + f'[h{k}]')
        x, y = layer_pos(l, d)
        fc.append(f"[{cur}][h{k}]overlay=x='{x}+8':y='{y}+14':format=auto[vh{k}]")  # the soft shadow may step
        fc.append(f"[vh{k}][l{k}]overlay=x='{x}':y='{y}':format=auto[v{k}]")
        cur = f'v{k}'
    # subtitles: the narration's words, timed by edge-tts, three or four at a time with the spoken one in saffron
    words = speech.load_words(mp3) or speech.spread(s['narration'], probe_duration(mp3))
    if speech.is_hindi(' '.join(w['w'] for w in words)):  # Hindi voice: the English subtitle keeps step with it sentence by sentence
        words = speech.retime(s['narration'], words) or speech.spread(s['narration'], probe_duration(mp3))
    rows = sub_strip(clips / f'{sid}_sub.png', speech.phrases(words))
    ksub = src(clips / f'{sid}_sub.png')
    fc.append(f"[{ksub}:v]format=rgba,crop={W}:{SUB_ROW}:0:'{SUB_ROW}*({sub_rows(rows, VOICE_DELAY)})'[sub]")
    # camera zoom as a sub-pixel perspective warp: scale=eval=frame can only grow in whole even pixels, so a 3-8 % zoom
    # over 15 s jumped 2 px every 10-28 frames and the video looked like it was stuttering
    z = f"(1+{0.08 if s['cam'] == 'push' else 0.03}*(in-1)/{FPS * d:.3f})"
    mx, my = f'(W-W/{z})/2', f'(H-H/{z})/2'
    fc.append(f"[{cur}]format=gbrp,perspective=x0='{mx}':y0='{my}':x1='W-{mx}':y1='{my}':x2='{mx}':y2='H-{my}':"
              f"x3='W-{mx}':y3='H-{my}':interpolation=linear:eval=frame,"
              f'fade=t=in:d=0.6,fade=t=out:st={d - 0.6:.3f}:d=0.6[vz]')
    fc.append(f'[vz][sub]overlay=x=0:y={SUB_Y}:format=auto,format=yuv420p[v]')
    fc.append(f'[{n}:a]adelay={int(VOICE_DELAY * 1000)}|{int(VOICE_DELAY * 1000)},apad=whole_dur={d:.3f},afade=t=out:st={d - 0.5:.3f}:d=0.5[a]')
    clip = clips / f'{sid}.mp4'
    t = time.time()
    sh('ffmpeg', '-y', '-v', 'error', *ins, '-i', mp3, '-filter_complex', ';'.join(fc), '-map', '[v]', '-map', '[a]',
       '-t', f'{d:.3f}', '-c:v', 'libx264', '-preset', 'fast', '-crf', '21', '-r', str(FPS),
       '-c:a', 'aac', '-b:a', '160k', '-ar', '44100', clip, timeout=1800)
    print(f'  clip {sid}: {d:.1f}s rendered in {time.time() - t:.0f}s', flush=True)
    return clip


def title_words(text):
    return ' '.join(w[:1].upper() + w[1:] for w in text.split())


def make_thumb(plan, out: Path, clips):
    """Poster thumbnail from the rig: the protagonist's biggest cutout on its scene's plate with the divine rays and the
    plan's hook (or that scene's caption). Falls back to a frame grab if anything about the rig is missing."""
    rig = out / 'rig'
    hero = next(iter(plan['cast']), None)
    best, best_s = None, -1
    for s in plan['scenes']:
        for l in s['layers']:
            cut = rig / 'cut' / f"{s['id']}_{l['id']}.png"
            if not cut.is_file() or not (rig / f"{s['id']}_bg.png").is_file():
                continue
            score = l['w'] + (0.2 if hero in (l.get('cast') or []) else 0) + (0.1 if s.get('rays') else 0)
            if score > best_s:
                best, best_s = (s, cut), score
    try:
        if not best:
            raise FileNotFoundError('no cutout with its background plate in the rig')
        s, cut = best
        rays = rig / 'rays.png'
        thumbnail.story_poster(rig / f"{s['id']}_bg.png", cut, title_words(plan.get('hook') or s['caption']), out / 'thumb.jpg',
                               rays=rays if rays.is_file() else None, light=tuple(s['rays']) if s.get('rays') else None)
        print(f"  thumbnail: {cut.stem} / \"{plan.get('hook') or s['caption']}\"", flush=True)
    except Exception as e:  # a thumbnail must never fail the run
        print(f'::warning::poster thumbnail failed ({e}); using a frame grab', flush=True)
        pick = next((i for i, s in enumerate(plan['scenes']) if s.get('rays')), len(clips) // 2)
        sh('ffmpeg', '-y', '-v', 'error', '-ss', '4', '-i', clips[pick], '-frames:v', '1', '-q:v', '3', out / 'thumb.jpg')


def assemble(plan, out: Path, clips, voice):
    lst = out / 'clips' / 'list.txt'
    # absolute paths: ffmpeg resolves list entries relative to the list file, so "work/clips/s1.mp4" would double up
    lst.write_text(''.join(f"file '{c.resolve().as_posix()}'\n" for c in clips), encoding='utf-8')
    final, dry = out / 'final.mp4', out / 'clips' / 'joined.mp4'
    sh('ffmpeg', '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', '-movflags', '+faststart', dry)
    try:  # temple bells in the pauses, as in the folk-art shorts; the video is complete without them
        print(f'  bells: {bells.add(dry, final)} rings', flush=True)
    except Exception as e:
        print(f'::warning::bells skipped ({e})', flush=True)
        shutil.copyfile(dry, final)
    make_thumb(plan, out, clips)
    dur = probe_duration(final)
    title = plan['title'][:100]
    line = social.one_liner(plan.get('one_liner'), title if len(title.split()) <= 8 else (plan.get('hook') or title))
    names = [n for n in plan['cast'] if len(social.tag(n)) > 3][:5]
    meta = {'title': title, 'topic': plan['topic'], **social.captions(line, list(plan.get('hashtags') or []) + names, 'mythology'),
            'summary': plan.get('summary', '').strip(), 'category': 'entertainment', 'format': 'short', 'duration': round(dur, 2), 'voice': voice,
            'generator': 'mythology (Meta AI plan + paintings, ffmpeg cutout rig)',
            'language': spoken_lang(plan, voice), 'subtitles': 'en',
            'cast': plan['cast'], 'scenes': [{k: s[k] for k in ('id', 'caption', 'narration', 'narration_hi', 'tone') if k in s} for s in plan['scenes']]}
    (out / 'meta.json').write_text(json.dumps(meta, indent=1, ensure_ascii=False), encoding='utf-8')
    print(f'final: {final}  {dur:.1f}s', flush=True)
    return meta, dur


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--topic', default='', help='the episode to tell; empty = Meta AI picks one (see --avoid)')
    ap.add_argument('--avoid', default=None, help='text file, one earlier title/topic per line, not to be picked again')
    ap.add_argument('--feedback', default='', help='audience-notes file from the Maintain workflow (notes/story.md)')
    ap.add_argument('--out', required=True)
    ap.add_argument('--voice', default=ENGLISH_VOICE, help='any plain en-* voice narrates in English (default); a hi-* or *Multilingual* voice narrates in Hindi with English subtitles')
    ap.add_argument('--env', default=None, help='local runs: .env with META_AI_DATR / META_AI_ECTO_1_SESS')
    ap.add_argument('--redo', nargs='*', help='repaint: s2 (whole scene) or s5:birds / s5:bg (one plate)')
    ap.add_argument('--scenes', nargs='*', help='render only these scenes')
    ap.add_argument('--fresh', action='store_true', help='throw away plan.json and every painted plate')
    ap.add_argument('--jobs', type=int, default=max(1, min(3, (os.cpu_count() or 2) // 2)), help='scenes rendered in parallel')
    ap.add_argument('--no-render', action='store_true')
    a = ap.parse_args()
    if a.env:
        load_env_file(a.env)
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    if a.fresh:
        for p in [out / 'plan.json'] + list((out / 'rig').rglob('*.png')) + list((out / 'audio').glob('*.mp3')):
            p.unlink(missing_ok=True)
    meta = Meta(debug_dir=out / 'rig' / 'debug')
    notes = feedback.block(a.feedback, 'choosing the story, its length and its opening', told=dedupe.read_lines(a.avoid))
    t0 = time.time()
    try:
        plan_p = out / 'plan.json'
        topic = a.topic.strip() or (json.loads(plan_p.read_text(encoding='utf-8'))['topic'] if plan_p.is_file() else '')
        if not topic:
            topic = pick_topic(meta, dedupe.read_lines(a.avoid), notes)
        plan = make_plan(meta, topic, out, 'hi' if speaks_hindi(a.voice) else 'en',
                         feedback.block(a.feedback, 'writing the opening, the pace and the length', topic_fixed=True))
        if speaks_hindi(a.voice) and spoken_lang(plan, a.voice) != 'hi':
            print(f'::warning::this plan has no Hindi narration (made before the Hindi voice); narrating in English with {ENGLISH_VOICE}. '
                  'Use --fresh to write it again in Hindi.', flush=True)
            a.voice = ENGLISH_VOICE
        print(f"  title: {plan['title']}  ({len(plan['scenes'])} scenes, "
              f"{sum(len(s['narration'].split()) for s in plan['scenes'])} words, cast: {', '.join(plan['cast'])})", flush=True)
        make_assets(meta, plan, out, a.redo)
    finally:
        meta.stop()
    print(f'  Meta AI work done in {time.time() - t0:.0f}s', flush=True)
    make_voice(plan, a.voice, out)
    if a.no_render:
        return
    todo = [(i, s) for i, s in enumerate(plan['scenes']) if not a.scenes or s['id'] in a.scenes]
    t1 = time.time()
    with ThreadPoolExecutor(max_workers=max(1, min(a.jobs, len(todo) or 1))) as ex:
        for f in [ex.submit(render_scene, out, i, s) for i, s in todo]:
            f.result()
    print(f'  rendered {len(todo)} scenes in {time.time() - t1:.0f}s', flush=True)
    clips = [out / 'clips' / f"{s['id']}.mp4" for s in plan['scenes']]
    if not all(c.is_file() for c in clips):
        return
    _, dur = assemble(plan, out, clips, a.voice)
    slug = re.sub(r'[^a-z0-9]+', '-', plan['topic'].lower()).strip('-')[:50]
    if gh := os.environ.get('GITHUB_OUTPUT'):
        with open(gh, 'a', encoding='utf-8') as f:
            f.write(f"slug={slug}\ntitle={plan['title']}\ntopic={plan['topic']}\nduration={dur:.1f}\n")


if __name__ == '__main__':
    main()
