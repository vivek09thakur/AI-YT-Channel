#!/usr/bin/env python3
"""make_video.py --topic "..." [--format landscape|short] [--style flat|lowpoly] [--out DIR] [--voice en-US-ChristopherNeural] [--fps 30]
              [--fresh] [--avoid avoid.txt] [--index explainer.json] [--genre auto|science|fandom|pokemon|ben10|mcu|brainrot] [--feedback feedback.md]

Kurzgesagt-style explainer video, free end to end, 60-75 s (the channel's breakout Shorts, 900-1150 views, are 60-75 s
physics "Why ..." explainers; 80 s+ ones got a median 38). Runs the phases of the vendored video-skill
(.github/skills/video-skill: script -> storyboard -> design spec -> review) through the Meta AI endpoint
(pipeline/metaai/server.py, OpenAI-compatible; META_AI_ENDPOINT, default http://127.0.0.1:8011/v1), writing the package
the skill prescribes (PROGRESS.md, script.md, storyboard.md, design-spec.md). Then it does the two things the skill leaves
out: narration with edge-tts and a render (per-scene SVG from the design phase, animated deterministically from
data-enter / data-at / data-loop attributes, screenshotted frame by frame with Playwright Chromium, muxed with ffmpeg).

--style lowpoly (Shorts only; what the workflow uses) plays the same script as a low-poly 3D scene instead, the look of a
PlayStation 1 game: after the script and the voice Meta AI writes one stage plan (who is on stage in every scene and
what they do on which spoken word, pipeline/prompt/CONTRACT_LOWPOLY.md) and the stage of .github/skills/low-poly plays
it (pipeline/explainer/lowpoly.py). When the plan or the picture is not fit to go out, the same run makes the video in
the flat style, with the same script and voice.

Without --topic Meta AI picks one. Two lanes, read from the newest entries of --index (explainer.json on the videos
branch): science (physics and everyday mechanics first) most of the time, and pop culture (Pokemon, Ben 10 or the MCU,
rotating so the same franchise is not repeated) at most one video in four, only when the three newest entries are all
science; --genre forces a lane. --genre fandom makes every pick a pop-culture one (what the workflow uses: the video
goes to its own Instagram page, see FANDOM_WEIGHT). The genre goes into meta.json for the index and the hashtags.

--genre brainrot is not an explainer at all (brainrot.py; a trial on the page since 30 Dec 2026): Meta AI invents a hero
with a nonsense catchword, writes a rhyme of seven couplets that he tells himself, and the voice is laid line by line on a
beat that beat.py synthesises for the reel, with the music in audio/voice.wav. The picture is made as for any other
video. --topic is then a story idea given by hand. When Meta AI writes no usable hero or rhyme, the run makes a fandom
video instead, so the day's video still goes out.

Outputs in --out: final.mp4, thumb.jpg, meta.json (title / description / hashtags for upload-video.yml) + the design package.
Phase outputs are cached as JSON in the output folder; --fresh redoes the LLM phases. --feedback is the audience-notes
file the Maintain workflow writes from YouTube analytics; it goes into the topic pick and the script prompt.
Needs: ffmpeg, pip install -r pipeline/requirements.txt playwright && playwright install chromium.
"""
import argparse, html, json, math, os, random, re, subprocess, sys, time, urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / 'pipeline'))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import dedupe, feedback, social, speech  # noqa: E402
from social import title_case  # noqa: E402
sys.path.insert(0, str(REPO / 'pipeline' / 'notebooklm'))
from make_meta import answer_tags, owner_comment  # noqa: E402

SKILL = REPO / '.github' / 'skills' / 'video-skill'
ENDPOINT = os.environ.get('META_AI_ENDPOINT', 'http://127.0.0.1:8011/v1').rstrip('/') + '/chat/completions'
POPPINS = REPO / '.github' / 'skills' / 'folk-art-video' / 'fonts' / 'Poppins-Bold.ttf'
SR = 48000
CTA = 'Subscribe and follow us for more.'
VOICE_RATE = '+4%'  # brisk explainer pace; -4% felt slow and viewers dropped off
# what the picture is made of: flat = one SVG drawing per scene (the video-skill's phases), lowpoly = a 3D stage (lowpoly.py).
# The script writer is told which, so that "visual_intent" describes something that style can show.
STYLES = {'flat': ('Kurzgesagt-style flat geometric visuals', 'what is on screen, one or two sentences'),
          'lowpoly': ('low-poly 3D scenes like a PlayStation 1 game, in which characters and things act out each sentence',
                      'who and what is on stage and what they do, one or two sentences')}

# the pop-culture lane: what a topic of each franchise has to be (goes into the topic prompt)
POP = {
    'pokemon': 'Pokemon (the games, the anime, the Pokedex lore): a mechanic, an origin, a design inspiration, a record or a '
               'number that fans wonder about, e.g. "Why did Ash\'s Pikachu never evolve?"',
    'ben10': 'Ben 10 (the original series, Alien Force, Ultimate Alien, Omniverse or the 2016 reboot): how the Omnitrix or one of '
             'the aliens works, a species and its home world, an origin, a rule of that world, e.g. "How does the Omnitrix pick an alien?"',
    'mcu': 'the Marvel Cinematic Universe (the films and Disney+ series): how a power, object or rule of that universe works, an '
           'origin, a timeline or production fact, e.g. "Why did Thanos need all six Infinity Stones?"',
}
POP_COMMON = ('Only what the official games, films, series or guides actually show or say: no leaks, rumours or fan theories, '
              'nothing released in the last six months, nothing that only matters as a spoiler.')
POP_EVERY = 4  # pop culture at most one video in four: only when the newest POP_EVERY - 1 index entries are all science
# The fandom lane (--genre fandom): every video a franchise one. It is the workflow's lane since the video goes to its
# own Instagram page only (20 Dec), because on Instagram that is what was watched: of the fact channel's 40 reels up to 18 Dec the 4 fandom ones had a median of
# 35 likes (Ben 10 80 and 56, Pokemon 14, MCU 1) against 2 for the 36 science ones, almost half of all likes. The weights
# follow those numbers; the franchise that went out last is left out, so no two days in a row are the same.
FANDOM_WEIGHT = {'ben10': 3, 'pokemon': 2, 'mcu': 1}

# canvas presets; the SVG prompts, the caption box and the renderer all read from FMT
FORMATS = {
    'landscape': {'w': 1920, 'h': 1080, 'label_px': 52, 'caption_px': 44, 'caption_bottom': 20, 'free_bottom': 160, 'free_top': 0, 'margin': 80,
                  'focus_min': 350, 'layout_hint': 'wide canvas: put comparisons side by side, the focus element centred or on the left third'},
    'short':     {'w': 1080, 'h': 1920, 'label_px': 64, 'caption_px': 52, 'caption_bottom': 300, 'free_bottom': 420, 'free_top': 220, 'margin': 70,
                  'focus_min': 450, 'layout_hint': 'tall phone canvas: stack things vertically (focus element in the middle band y 500 to 1300, '
                                                   'secondary things above or below it), never side by side wider than 940 px'},
}
FMT = FORMATS['landscape']
W, H = FMT['w'], FMT['h']


def set_format(name):
    global FMT, W, H
    FMT = FORMATS[name]
    W, H = FMT['w'], FMT['h']

PALETTES = {
    'default': {'bg': ['#1a1a2e', '#16213e'], 'bg_light': '#0f3460', 'accent1': '#e94560', 'accent2': '#f9ed69', 'accent3': '#00b8a9'},
    'warm':    {'bg': ['#2d1b2e', '#3d2a3e'], 'bg_light': '#4d3a4e', 'accent1': '#ff6b6b', 'accent2': '#feca57', 'accent3': '#ff9ff3'},
    'ocean':   {'bg': ['#0a1628', '#132743'], 'bg_light': '#1e3a5f', 'accent1': '#00cec9', 'accent2': '#74b9ff', 'accent3': '#a29bfe'},
    'nature':  {'bg': ['#1a2e1a', '#264d26'], 'bg_light': '#3d6b3d', 'accent1': '#55efc4', 'accent2': '#81ecec', 'accent3': '#ffeaa7'},
}
NEUTRAL = {'white': '#ffffff', 'muted': '#b0b0b0', 'positive': '#00b894', 'negative': '#e17055', 'info': '#74b9ff'}


# ----------------------------------------------------------------------------- LLM (Meta AI endpoint)

def llm(system, user, json_mode=False, tries=4, timeout=300):
    body = {'model': 'meta-ai', 'messages': [{'role': 'system', 'content': system}, {'role': 'user', 'content': user}]}
    if json_mode:
        body['response_format'] = {'type': 'json_object'}
    if len(system) + len(user) > 27000:
        raise SystemExit(f'prompt too long for the endpoint ({len(system) + len(user)} chars)')
    for k in range(tries):
        t = time.time()
        try:
            req = urllib.request.Request(ENDPOINT, data=json.dumps(body).encode(), headers={'Content-Type': 'application/json'})
            r = json.load(urllib.request.urlopen(req, timeout=timeout))
            text = r['choices'][0]['message']['content']
            print(f'    meta-ai {time.time() - t:.0f}s, {len(text)} chars', flush=True)
            return text
        except Exception as e:
            detail = getattr(e, 'read', lambda: b'')().decode(errors='replace')[:200]
            print(f'    meta-ai failed (try {k + 1}): {e} {detail}', file=sys.stderr, flush=True)
            if '401' in str(e) or 'logged-out' in detail:
                raise SystemExit('Meta AI cookies expired: refresh META_AI_DATR / META_AI_ECTO_1_SESS (one run on your PC: python pipeline/renew_secrets.py --only meta)')
            time.sleep(8 * (k + 1))   # the endpoint restarts its browser after a failure; give it time
    raise SystemExit('Meta AI endpoint kept failing')


def parse_json(text):
    text = re.sub(r'^```(?:json)?\s*|\s*```$', '', text.strip(), flags=re.M)
    a, b = text.find('{'), text.rfind('}')
    if a < 0 or b < 0:
        raise ValueError('no JSON object in reply')
    return json.loads(text[a:b + 1], strict=False)


def ask_json(system, user, check, what):
    """Ask up to 3 times until the reply parses and passes check(obj) (check returns an error string or None)."""
    err = None
    for k in range(3):
        u = user if not err else user + f'\n\nYour previous answer was rejected: {err}. Return the corrected JSON object only.'
        try:
            obj = parse_json(llm(system, u, json_mode=True))
            err = check(obj)
            if not err:
                return obj
        except (ValueError, KeyError, TypeError) as e:
            err = f'{type(e).__name__}: {e}'
        print(f'    {what}: retry ({err})', file=sys.stderr, flush=True)
    raise SystemExit(f'{what}: no usable answer from Meta AI ({err})')


def excerpt(name, start, end, limit):
    """Lines [start, end) of a skill reference file, capped at `limit` chars."""
    lines = (SKILL / 'references' / name).read_text(encoding='utf-8').splitlines()
    return '\n'.join(lines[start - 1:end])[:limit]


def skill_system(phase_ref=''):
    skill_md = (SKILL / 'SKILL.md').read_text(encoding='utf-8')
    intro = skill_md[skill_md.index('# video-skill'):skill_md.index('## Prerequisites')]
    core = intro + skill_md[skill_md.index('## Phase workflow'):skill_md.index('## Reference files')]
    return ('You are running the Claude skill "video-skill" (pronovahq/video-skill). Follow its instructions below exactly. '
            'You answer a tool, not a person: never ask questions, never add commentary outside the requested format.\n\n'
            + core + ('\n\n# Reference material for this phase\n\n' + phase_ref if phase_ref else ''))


# ----------------------------------------------------------------------------- Phases

def script_note(script, key):
    """core_message or narrative_strategy as text, '' when the model left it out or sent null. They only go into script.md,
    the palette prompt and meta.json's summary, so a script that is good otherwise is not sent back (or lost) for them."""
    v = script.get(key)
    return v.strip() if isinstance(v, str) else ''


def write_script_md(script, out):
    md = [f"# Script: {script['title']}", '', '## Core Message', script_note(script, 'core_message'), '', '## Narrative Strategy',
          script_note(script, 'narrative_strategy'), '', '## Full Script', '']
    for s in script['scenes']:
        md += [f"### {s['id']} - {s['title']} ({s['part']})", '', f"> {s['narration']}", '', f"*Visual intent:* {s['visual_intent']}", '']
    (out / 'script.md').write_text('\n'.join(md), encoding='utf-8')


def phase_script(topic, out, notes='', style='flat'):
    cache = out / 'phase1_script.json'
    if cache.exists():
        script = json.loads(cache.read_text(encoding='utf-8'))
        write_script_md(script, out)
        return script
    print('Phase 1.5: script', flush=True)
    ref = excerpt('script-and-narration.md', 36, 120, 4500) + '\n\n' + excerpt('script-and-narration.md', 650, 720, 3000) \
        + '\n\n' + excerpt('script-and-narration.md', 866, 906, 2500)
    system = skill_system(ref)
    user = f"""Phase 1 requirements (already agreed with the user, do not ask again):
- Topic: {topic}
  (this is the one question the video answers; the title, hook and every scene are about it)
- Audience: general YouTube audience, curious adults and teenagers, no prior knowledge
- Target duration: 60 to 75 seconds of narration (150 to 185 words at a measured pace; this channel's best Shorts are that long, 80 s+ ones lose the audience)
- Tone: curious explorer; narration tone friendly and confident
- Output format: {W}x{H} at 30 fps, {STYLES[style][0]}
- Key learning points: the 2 or 3 ideas a beginner needs to really understand the answer
{notes}
Phase 1.5: write the full word-for-word narration script as a JSON object with this exact shape:
{{
  "title": "catchy title phrased as a Why or How question, max 60 characters, Title Case (capitalise every word except short joining words like a, of, on, the), e.g. Why Does Ice Float on Water?",
  "one_liner": "the caption under the post: 5 to 6 words that tease the answer, no hashtags, no emoji",
  "hashtags": ["10 to 12 hashtags specific to this topic, lowercase, no spaces"],
  "comment": "one question to the viewers about this topic that invites a guess or an opinion, under 140 characters, no hashtags, no emoji",
  "core_message": "one sentence",
  "narrative_strategy": "one or two sentences",
  "scenes": [
    {{"id": "s1", "part": "hook", "title": "short scene title", "narration": "exact spoken words", "visual_intent": "{STYLES[style][1]}"}}
  ]
}}
Rules: 6 to 8 scenes in order hook, intro, content (2 to 4 scenes, one idea each), summary, outro. The hook is a single
intriguing question. Each scene's narration is 1 to 3 sentences, 15 to 30 words. Active voice, concrete comparisons,
no jargon without an immediate plain-words explanation. The outro narration ends with this exact sentence: "{CTA}"
Return only the JSON object."""

    def check(o):
        sc = o.get('scenes') or []
        if not 5 <= len(sc) <= 9:
            return f'{len(sc)} scenes, need 6 to 8'
        drift = feedback.off_topic(topic, ' '.join([str(o.get('title', '')), str(o.get('core_message', ''))]
                                                  + [str(s.get('narration', '')) for s in sc if isinstance(s, dict)]))
        if drift:
            return drift
        words = sum(len(s.get('narration', '').split()) for s in sc)
        if not 135 <= words <= 200:
            return f'{words} words of narration, need 150 to 185'
        if not title_case(str(o.get('title') or '')):
            return 'title must be in Title Case: capitalise every word except short joining words like a, of, on, the'
        if sc[0].get('part') != 'hook' or not sc[0].get('narration', '').strip().endswith('?'):
            return 'first scene must be the hook, a question'
        if CTA.lower() not in sc[-1].get('narration', '').lower():
            return f'outro must end with "{CTA}"'
        for s in sc:
            if not all(s.get(k) for k in ('id', 'part', 'title', 'narration', 'visual_intent')):
                return f'scene {s.get("id")} is missing fields'
        return None

    script = ask_json(system, user, check, 'script')
    for i, s in enumerate(script['scenes']):
        s['id'] = f's{i + 1}'
    cache.write_text(json.dumps(script, indent=1, ensure_ascii=False), encoding='utf-8')
    write_script_md(script, out)
    return script


def phase_storyboard(script, out):
    cache = out / 'phase2_storyboard.json'
    if cache.exists():
        return json.loads(cache.read_text(encoding='utf-8'))
    print('Phase 2: storyboard', flush=True)
    ref = excerpt('storyboard-template.md', 90, 140, 2500) + '\n\n' + excerpt('visual-principles.md', 198, 265, 3500) \
        + '\n\n' + excerpt('style-guide.md', 356, 389, 1800)
    system = skill_system(ref)
    user = f"""The approved script (Phase 1.5) is:
{json.dumps(script, ensure_ascii=False)}

Phase 2: convert it into a frame-level storyboard as a JSON object:
{{
  "scenes": [
    {{
      "id": "s1",
      "layout": "center | split | row | diagram | title",
      "elements": [
        {{"name": "short name", "draw": "what to draw with flat geometric shapes, where on a {W}x{H} canvas ({FMT['layout_hint']}; keep the top {FMT['free_top']} px and the bottom {FMT['free_bottom']} px free), approximate size",
          "color_role": "accent1 | accent2 | accent3 | white | muted | positive | negative | info",
          "enter": "fade | rise | pop | draw", "at": 0.0, "loop": "none | float | pulse | spin"}}
      ],
      "labels": [{{"text": "max 3 words", "at": 0.0}}],
      "transition": "fade | cut"
    }}
  ]
}}
Rules: one scene per script scene, same ids. 2 to 5 elements per scene, one focus element. "at" is the fraction of the
scene (0 to 0.75) when the element appears, timed to the narration. Elements that explain motion get a loop; at most 2
loops per scene. Labels at most 2 per scene, only words that matter. Max 3 accent roles per scene; the same thing keeps the
same colour in every scene. Return only the JSON object."""

    ids = [s['id'] for s in script['scenes']]

    def check(o):
        sc = o.get('scenes') or []
        got = [s.get('id') for s in sc]
        if got != ids:
            return f'scene ids must be exactly {ids}, got {got}'
        for s in sc:
            els = s.get('elements') or []
            if not 1 <= len(els) <= 6:
                return f'scene {s["id"]} has {len(els)} elements, need 2 to 5'
            for e in els:
                if not e.get('draw') or not e.get('name'):
                    return f'scene {s["id"]}: every element needs name and draw'
        return None

    sb = ask_json(system, user, check, 'storyboard')
    for s in sb['scenes']:
        for e in s['elements']:
            e['enter'] = e.get('enter') if e.get('enter') in ('fade', 'rise', 'pop', 'draw') else 'fade'
            e['loop'] = e.get('loop') if e.get('loop') in ('float', 'pulse', 'spin') else 'none'
            try:
                e['at'] = min(0.75, max(0.0, float(e.get('at', 0))))
            except (TypeError, ValueError):
                e['at'] = 0.0
        s['labels'] = [l for l in (s.get('labels') or []) if isinstance(l, dict) and l.get('text')][:2]
    cache.write_text(json.dumps(sb, indent=1, ensure_ascii=False), encoding='utf-8')
    md = [f"# Storyboard: {script['title']}", '', '1920x1080 @ 30 fps. Timing is finalised from the recorded narration (see design-spec.md).', '']
    for s, sc in zip(sb['scenes'], script['scenes']):
        md += [f"## {s['id']}: {sc['title']}", '', f"**Layout**: {s.get('layout', '')}", '', '### Narration', f"> {sc['narration']}", '', '### Visual']
        md += [f"- **{e['name']}** ({e.get('color_role', 'white')}): {e['draw']}" for e in s['elements']]
        md += ['', '### Animation']
        md += [f"- at {e['at']:.0%}: {e['name']} {e['enter']}s in" + (f", then {e['loop']}s" if e['loop'] != 'none' else '') for e in s['elements']]
        md += [f"- label \"{l['text']}\" at {float(l.get('at', 0) or 0):.0%}" for l in s['labels']]
        md += ['', f"### Transition\n{s.get('transition', 'fade')}", '']
    (out / 'storyboard.md').write_text('\n'.join(md), encoding='utf-8')
    return sb


def svg_rules():
    return f"""SVG rules (the renderer depends on them):
- Root: <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">. No <script>, <style>,
  <image>, <foreignObject>, <animate*>, no xlink:href, no CSS classes; attributes only.
- First child: the background, a full-size <rect> filled with a <linearGradient> from the two bg colours (define it in <defs>).
- Then exactly one <g> per storyboard element, in storyboard order, directly under the root, with attributes
  id="el-1", id="el-2"... and data-enter="fade|rise|pop|draw" data-at="0.00" data-loop="none|float|pulse|spin" copied from the storyboard.
  Draw each element inside its <g> with circles, rects (rx 8 to 24), ellipses, polygons, lines and paths; build real illustrations
  from 5 to 10 layered shapes (an object, a character, a diagram), never just a box with a word in it. Flat fills or simple
  linearGradient/radialGradient fills (defined in <defs>, light-to-dark of one hue); no filters, no drop shadows; strokes 4 to 8 px
  with stroke-linecap="round" and stroke-linejoin="round". Simple geometric characters are fine (circle head, dot eyes).
- Then one <g id="label-N" data-enter="fade" data-at="..."> per label with a single <text font-family="Poppins, Segoe UI, sans-serif"
  font-weight="700" font-size="{FMT['label_px']}" fill="#ffffff" text-anchor="middle">. No other text anywhere.
- Layout: {FMT['layout_hint']}. Keep the top {FMT['free_top']} px (y < {FMT['free_top']}) and the bottom {FMT['free_bottom']} px
  (y > {H - FMT['free_bottom']}) empty for captions and app buttons; keep {FMT['margin']} px margins on the sides. Big shapes: the focus
  element at least {FMT['focus_min']} px tall. Palette accents are for arrows, highlights, labels and abstract shapes only; recognisable real things keep
  their real colours (Earth: blue oceans #4facfe with green land #38ef7d, Moon: light grey, Sun: yellow, sky: the bg colours,
  plants: green, fire: orange). The same object looks the same in every scene. Return the SVG only, no markdown fences, no explanation."""


def phase_design(script, sb, out):
    cache = out / 'phase3_design.json'
    design = json.loads(cache.read_text(encoding='utf-8')) if cache.exists() else {}
    (out / 'scenes').mkdir(exist_ok=True)
    if 'palette' not in design:
        print('Phase 3: palette', flush=True)
        system = skill_system(excerpt('style-guide.md', 25, 76, 2500))
        core = script_note(script, 'core_message')
        user = (f"The video is \"{script['title']}\"" + (f' ({core})' if core else '') + ". Pick the palette: default (deep space blue; general, "
                "space, tech), warm (energy, heat, the human body), ocean (water, marine life, environment) or nature (plants, ecology, "
                "biology). Return a JSON object {\"palette\": \"default|warm|ocean|nature\", \"reason\": \"one sentence\"}.")
        design.update(ask_json(system, user, lambda o: None if o.get('palette') in PALETTES else 'palette must be one of default, warm, ocean, nature', 'palette'))
        cache.write_text(json.dumps(design, indent=1, ensure_ascii=False), encoding='utf-8')
    pal = PALETTES[design['palette']]
    colours = ', '.join(f'{k}={v}' for k, v in {**{'bg_dark': pal['bg'][0], 'bg_medium': pal['bg'][1], 'bg_light': pal['bg_light']},
                                                **{k: pal[k] for k in ('accent1', 'accent2', 'accent3')}, **NEUTRAL}.items())
    system = skill_system(excerpt('style-guide.md', 148, 218, 2600) + '\n\n' + excerpt('svg-components.md', 870, 884, 1800))
    for s, sc in zip(sb['scenes'], script['scenes']):
        svg_path = out / 'scenes' / f"{s['id']}.svg"
        if svg_path.exists():
            continue
        print(f"Phase 3: SVG for {s['id']} ({sc['title']})", flush=True)
        user = (f"Palette ({design['palette']}): {colours}\n\nScene {s['id']} \"{sc['title']}\". Narration: \"{sc['narration']}\"\n"
                f"Storyboard for this scene:\n{json.dumps(s, ensure_ascii=False)}\n\n" + svg_rules())
        err = None
        for k in range(3):
            text = llm(system, user if not err else user + f'\n\nYour previous SVG was rejected: {err}. Return the corrected SVG only.')
            svg, err = clean_svg(text, len(s['elements']), s)
            if not err:
                break
            print(f'    {s["id"]}: retry ({err})', file=sys.stderr, flush=True)
        if err:
            print(f'    {s["id"]}: Meta AI could not produce a valid SVG, using a fallback card', file=sys.stderr, flush=True)
            svg = fallback_svg(pal, sc['title'], s)
        svg_path.write_text(svg, encoding='utf-8')
    md = [f"# Design spec: {script['title']}", '', f"**Palette**: {design['palette']} ({design.get('reason', '')})", '',
          'Colours: ' + colours, '', f"Canvas: {W}x{H}. Typography: Poppins Bold for labels ({FMT['label_px']} px), Segoe UI for captions ({FMT['caption_px']} px, white on rgba(0,0,0,.7) box, {FMT['caption_bottom']} px from the bottom).", '',
          'Scene artwork: `scenes/<id>.svg`, one `<g data-enter data-at data-loop>` per storyboard element; the renderer applies enter animations '
          '(0.6 s, ease-out) at `data-at` x scene length and loops after that.', '']
    (out / 'design-spec.md').write_text('\n'.join(md), encoding='utf-8')
    return design


def clean_svg(text, n_elements, scene):
    """Strip fences / chatter, validate, sanitise. Returns (svg_text, error_or_None)."""
    text = re.sub(r'^```(?:svg|xml|html)?\s*|\s*```$', '', text.strip(), flags=re.M)
    a, b = text.find('<svg'), text.rfind('</svg>')
    if a < 0 or b < 0:
        return None, 'no <svg> ... </svg> in the reply'
    text = text[a:b + 6]
    text = re.sub(r'\sxlink:href="[^"]*"', '', text)
    try:
        root = ET.fromstring(text)
    except ET.ParseError as e:
        return None, f'not well-formed XML ({e})'
    ns = '{http://www.w3.org/2000/svg}'
    if root.tag not in ('svg', ns + 'svg'):
        return None, 'root element is not <svg>'
    bad = {'script', 'style', 'image', 'foreignObject', 'animate', 'animateTransform', 'animateMotion', 'set'}
    parents = {c: p for p in root.iter() for c in p}
    for el, p in parents.items():
        if el.tag.replace(ns, '') in bad:
            p.remove(el)
    groups = [g for g in list(root) if g.tag in ('g', ns + 'g') and g.get('data-enter')]
    if not groups:
        return None, 'no <g data-enter=...> groups directly under the root'
    # make the attributes the renderer reads consistent, filling from the storyboard where the model left them out
    els = [g for g in groups if not (g.get('id') or '').startswith('label')]
    for i, g in enumerate(els):
        src = scene['elements'][i] if i < len(scene['elements']) else {}
        g.set('id', f'el-{i + 1}')
        if g.get('data-enter') not in ('fade', 'rise', 'pop', 'draw'):
            g.set('data-enter', src.get('enter', 'fade'))
        try:
            g.set('data-at', f"{min(0.8, max(0.0, float(g.get('data-at') or src.get('at', 0)))):.2f}")
        except ValueError:
            g.set('data-at', f"{src.get('at', 0):.2f}")
        if g.get('data-loop') not in ('none', 'float', 'pulse', 'spin'):
            g.set('data-loop', src.get('loop', 'none'))
    for g in [g for g in groups if g not in els]:
        g.set('data-enter', 'fade'); g.set('data-loop', 'none')
        try:
            g.set('data-at', f"{min(0.8, max(0.0, float(g.get('data-at') or 0))):.2f}")
        except ValueError:
            g.set('data-at', '0.10')
    root.set('width', str(W)); root.set('height', str(H)); root.set('viewBox', f'0 0 {W} {H}')
    if len(els) < max(1, n_elements - 2):
        return None, f'only {len(els)} element groups for {n_elements} storyboard elements'
    ET.register_namespace('', 'http://www.w3.org/2000/svg')
    return ET.tostring(root, encoding='unicode'), None


def fallback_svg(pal, title, scene):
    label = re.sub(r'[<>&]', '', title)[:40]
    cx, cy, ly = W // 2, int(H * 0.43), int(H * 0.72)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}"><defs><linearGradient id="bg" x1="0" y1="0" x2="0" y2="1">'
            f'<stop offset="0" stop-color="{pal["bg"][0]}"/><stop offset="1" stop-color="{pal["bg"][1]}"/></linearGradient></defs>'
            f'<rect width="{W}" height="{H}" fill="url(#bg)"/>'
            f'<g id="el-1" data-enter="pop" data-at="0.05" data-loop="pulse"><circle cx="{cx}" cy="{cy}" r="220" fill="{pal["accent1"]}"/></g>'
            f'<g id="label-1" data-enter="fade" data-at="0.25" data-loop="none"><text x="{cx}" y="{ly}" font-family="Poppins, Segoe UI, sans-serif" font-weight="700" '
            f'font-size="{FMT["label_px"]}" fill="#ffffff" text-anchor="middle">{label}</text></g></svg>')


def phase_review(script, sb, design, out):
    cache = out / 'phase4_review.json'
    if cache.exists():
        return json.loads(cache.read_text(encoding='utf-8'))
    print('Phase 4: design review', flush=True)
    system = skill_system(excerpt('quality-checklist.md', 20, 108, 5000))
    user = (f"Review this design package.\nScript: {json.dumps(script, ensure_ascii=False)}\nStoryboard: {json.dumps(sb, ensure_ascii=False)[:9000]}\n"
            f"Palette: {design['palette']}.\nReturn a JSON object {{\"pass\": true|false, \"issues\": [\"...\"], \"strengths\": [\"...\"]}} with at most 6 issues, "
            "each one concrete and about the content (clarity, pacing, one focus per scene, colour consistency).")
    try:
        rev = ask_json(system, user, lambda o: None if isinstance(o.get('issues'), list) else 'issues must be a list', 'review')
    except SystemExit as e:   # the review only goes into PROGRESS.md; a refused or malformed answer must not stop the video
        print(f'::warning::design review skipped: {e}', flush=True)
        rev = {'pass': None, 'issues': [], 'strengths': [], 'skipped': str(e)}
    cache.write_text(json.dumps(rev, indent=1, ensure_ascii=False), encoding='utf-8')
    return rev


def phase_stage(script, timing, topic, out):
    """The low-poly stage plan (pipeline/prompt/CONTRACT_LOWPOLY.md): who is on stage in every scene and what they do on
    which spoken word. Returns the reel the stage plays; raises when Meta AI wrote no plan worth playing."""
    import lowpoly
    cache = out / 'phase2_stage.json'
    if cache.exists():
        reel, notes = lowpoly.make_reel(json.loads(cache.read_text(encoding='utf-8')), script, timing)
    else:
        print('Phase 2: stage plan (low-poly)', flush=True)
        import brainrot
        plan, reel, notes = lowpoly.write_plan(script, timing, topic, lambda system, user: parse_json(llm(system, user, json_mode=True)),
                                               note=brainrot.stage_note(script))
        cache.write_text(json.dumps(plan, indent=1, ensure_ascii=False), encoding='utf-8')
    for level, text in notes:
        print(f'    plan {level}: {text}', flush=True)
    return reel


def write_progress(out, topic, script, design, rev, timing):
    tpl = (SKILL / 'assets' / 'progress-template.md').read_text(encoding='utf-8')
    done = re.sub(r'- \[ \]', '- [x]', tpl)
    extra = ['', '## Run log (automated, Meta AI via local endpoint)', '', f'- Topic: {topic}', f"- Title: {script['title']}",
             f"- Palette: {design['palette']}", f"- Scenes: {len(script['scenes'])}, narration {sum(len(s['narration'].split()) for s in script['scenes'])} words",
             f"- Timing: {timing['total']:.1f} s total; " + ', '.join(f"{t['id']} {t['dur']:.1f}s" for t in timing['scenes']),
             f"- Review: {'skipped (' + rev['skipped'] + ')' if rev.get('skipped') else 'pass' if rev.get('pass') else 'issues noted'}"] + [f'  - {i}' for i in rev.get('issues', [])]
    (out / 'PROGRESS.md').write_text(done + '\n'.join(extra) + '\n', encoding='utf-8')


# ----------------------------------------------------------------------------- Voice

def ffprobe_dur(p):
    return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(p)], capture_output=True, text=True, check=True).stdout)


def to_pcm(p):
    return subprocess.run(['ffmpeg', '-v', 'error', '-i', str(p), '-f', 's16le', '-ar', str(SR), '-ac', '1', '-'], capture_output=True, check=True).stdout


def trim_silence(pcm, thr=400):
    """Cut leading / trailing silence; returns (pcm, seconds cut from the front) so the word timings can follow."""
    import array
    a = array.array('h'); a.frombytes(pcm)
    i, j = 0, len(a)
    while i < j and abs(a[i]) < thr: i += 1
    while j > i and abs(a[j - 1]) < thr: j -= 1
    i = max(0, i - SR // 20); j = min(len(a), j + SR // 10)
    return a[i:j].tobytes(), i / SR


def make_voice(script, voice, out):
    """One edge-tts clip per scene; the scene timing follows the voice and the captions follow its word timings.
    Returns timing dict with, per scene, words [{w, s, e}] in seconds of the final audio."""
    adir = out / 'audio'; adir.mkdir(exist_ok=True)

    def decode(mp3):
        try:
            return to_pcm(mp3) if mp3.stat().st_size > 1000 else None
        except subprocess.CalledProcessError:
            return None

    parts, scenes, t = [], [], 0.0
    lead = 0.5
    parts.append(b'\x00\x00' * int(lead * SR)); t += lead
    for i, s in enumerate(script['scenes']):
        mp3 = adir / f"{s['id']}.mp3"
        pcm = decode(mp3) if mp3.exists() else None
        words = speech.load_words(mp3) if pcm is not None else None
        if pcm is None or words is None:
            # missing, empty, undecodable (a clip left behind by an interrupted run) or without word timings -> again
            mp3.unlink(missing_ok=True)
            print(f"  voice {s['id']}", flush=True)
            words = speech.tts(s['narration'], voice, mp3, rate=VOICE_RATE)
            pcm = to_pcm(mp3)
        pcm, cut = trim_silence(pcm)
        vdur = len(pcm) / 2 / SR
        pad = 1.4 if i == len(script['scenes']) - 1 else (0.7 if s['part'] == 'hook' else 0.55)
        timed = [{'w': w['w'], 's': round(t + max(0.0, w['s'] - cut), 3), 'e': round(t + min(vdur, max(0.0, w['e'] - cut)), 3)} for w in words]
        scenes.append({'id': s['id'], 'start': round(t - (lead if i == 0 else 0.35), 3), 'voice_start': round(t, 3), 'voice_dur': round(vdur, 3),
                       'words': timed})
        parts.append(pcm); t += vdur
        parts.append(b'\x00\x00' * int(pad * SR)); t += pad
    total = t
    for i, sc in enumerate(scenes):
        sc['end'] = round(scenes[i + 1]['start'] if i + 1 < len(scenes) else total, 3)
        sc['dur'] = round(sc['end'] - sc['start'], 3)
    raw = adir / 'voice.pcm'; raw.write_bytes(b''.join(parts))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 's16le', '-ar', str(SR), '-ac', '1', '-i', str(raw), '-af', 'loudnorm=I=-16:TP=-1.5:LRA=11', str(adir / 'voice.wav')], check=True)
    raw.unlink()
    timing = {'total': round(total, 3), 'scenes': scenes, 'voice': voice}
    (out / 'timing.json').write_text(json.dumps(timing, indent=1), encoding='utf-8')
    return timing


def voice_of(script, voice, out):
    """The voice of a video: a brainrot rhyme (a script with a hero) is spoken line by line on its beat, with the music
    in the same file; anything else is read scene by scene."""
    if isinstance(script.get('hero'), dict):
        import brainrot
        timing = brainrot.make_voice(script, voice, out)
        m = timing['music']
        print(f"  voice: {timing['total']:.1f}s, {voice}, on a beat of {m['bpm']} bpm ({m['groove']}), {len(m['hits'])} catchword hits")
    else:
        timing = make_voice(script, voice, out)
        print(f"  voice: {timing['total']:.1f}s, {voice}")
    return timing


# ----------------------------------------------------------------------------- Render

PAGE = """<!doctype html><html><head><meta charset="utf-8"><style>
@font-face {{ font-family: Poppins; src: url("file:///{poppins}"); font-weight: 700; }}
html, body {{ margin: 0; width: {w}px; height: {h}px; overflow: hidden; background: {bg}; }}
#stage {{ position: absolute; inset: 0; transform-origin: 50% 50%; will-change: transform; }}
#stage svg {{ width: {w}px; height: {h}px; display: block; }}
#stage svg > g[data-enter] {{ transform-box: fill-box; transform-origin: center; will-change: transform, opacity; }}
#cap {{ position: absolute; left: 0; right: 0; bottom: {cap_bottom}px; display: flex; justify-content: center; padding: 0 60px; pointer-events: none; }}
#cap span {{ font: 700 {cap_px}px/1.3 Poppins, "Segoe UI", "Liberation Sans", "DejaVu Sans", Arial, sans-serif; color: #fff; text-align: center; background: rgba(0,0,0,.7);
            padding: 14px 30px; border-radius: 12px; max-width: {cap_max}; text-shadow: 2px 2px 4px rgba(0,0,0,.5); }}
#cap span:empty {{ display: none; }}
#cap b {{ font-weight: inherit; color: {hi}; }}
#veil {{ position: absolute; inset: 0; background: {bg}; pointer-events: none; }}
</style></head><body><div id="stage"></div><div id="cap"><span id="capt"></span></div><div id="veil"></div>
<script>
function setScene(svg) {{ document.getElementById('stage').innerHTML = svg; }}
function apply(state) {{
  const svg = document.querySelector('#stage svg');
  for (const [id, st] of Object.entries(state.groups)) {{
    const g = svg.querySelector('#' + id); if (!g) continue;
    g.style.opacity = st.o; g.style.transform = st.t;
  }}
  document.getElementById('stage').style.transform = state.stage || 'none';
  document.getElementById('capt').innerHTML = state.caption;
  document.getElementById('veil').style.opacity = state.veil;
}}
</script></body></html>"""


def ease_out(p):
    return 1 - (1 - p) ** 3


def ease_back(p):
    c1, c3 = 1.70158, 2.70158
    return 1 + c3 * (p - 1) ** 3 + c1 * (p - 1) ** 2


def group_states(groups, t_local, dur):
    """opacity + transform for every animated group at local time t (seconds into the scene)."""
    st = {}
    for gid, enter, at, loop in groups:
        t0 = at * max(dur - 1.0, 0.1)
        p = min(1.0, max(0.0, (t_local - t0) / 0.6))
        o, tf = 1.0, ''
        if p < 1.0:
            if enter == 'fade':
                o = ease_out(p)
            elif enter == 'rise':
                o = ease_out(p); tf = f'translateY({(1 - ease_out(p)) * 70:.1f}px)'
            elif enter == 'pop':
                o = min(1.0, p * 2.5); tf = f'scale({max(0.001, ease_back(p)):.3f})'
            else:  # draw
                o = min(1.0, p * 2); tf = f'scaleX({max(0.001, ease_out(p)):.3f})'
        else:
            tl = t_local - t0 - 0.6
            if loop == 'float':
                tf = f'translateY({6 * math.sin(2 * math.pi * tl / 3.2):.2f}px)'
            elif loop == 'pulse':
                tf = f'scale({1 + 0.035 * math.sin(2 * math.pi * tl / 1.6):.4f})'
            elif loop == 'spin':
                tf = f'rotate({(360 * tl / 9) % 360:.2f}deg)'
        st[gid] = {'o': f'{o:.3f}', 't': tf or 'none'}
    return st


def caption_html(phrases_, t):
    """The caption for local time t: the phrase being spoken with the current word highlighted, '' between phrases."""
    p, k = speech.current(phrases_, t)
    if not p:
        return ''
    return ' '.join(f'<b>{html.escape(w["w"])}</b>' if j == k else html.escape(w['w']) for j, w in enumerate(p['words']))


def make_thumb(browser, scene, title, palette, out):
    """Poster thumbnail: the hook drawing fully entered, without its labels or caption, shot at 2x on a second page and
    re-fitted under the question by pipeline/thumbnail.py. Falls back to the plain screenshot if that fails."""
    page = browser.new_page(viewport={'width': W, 'height': H}, device_scale_factor=2)
    try:
        page.goto((out / 'stage.html').resolve().as_uri())
        page.evaluate("() => document.fonts.load('700 52px Poppins').then(() => document.fonts.ready)")
        page.evaluate('setScene', scene['svg'])
        groups = {gid: {'o': 0 if gid.startswith('label') else 1, 't': ''} for gid, *_ in scene['groups']}
        page.evaluate('apply', {'groups': groups, 'caption': '', 'veil': '0'})
        page.wait_for_timeout(150)
        png = page.screenshot(type='png')
    finally:
        page.close()
    try:
        import io
        sys.path.insert(0, str(REPO / 'pipeline'))
        import thumbnail
        from PIL import Image
        thumbnail.facts_poster(Image.open(io.BytesIO(png)), title, out / 'thumb.jpg', palette, W, H)
    except Exception as e:  # a thumbnail must never fail the run
        print(f'::warning::poster thumbnail failed ({e}); using the hook frame', flush=True)
        (out / 'thumb.png').write_bytes(png)
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(out / 'thumb.png'), '-vf', f'scale={W}:{H}', '-q:v', '2', str(out / 'thumb.jpg')], check=True)
        (out / 'thumb.png').unlink(missing_ok=True)


def render(script, sb, timing, out, fps):
    from playwright.sync_api import sync_playwright
    design = json.loads((out / 'phase3_design.json').read_text(encoding='utf-8'))
    pal = PALETTES[design['palette']]
    html_ = PAGE.format(poppins=str(POPPINS).replace('\\', '/'), w=W, h=H, bg=pal['bg'][0], hi=pal['accent2'], cap_bottom=FMT['caption_bottom'],
                        cap_px=FMT['caption_px'], cap_max='80%' if W > H else '92%')
    (out / 'stage.html').write_text(html_, encoding='utf-8')
    ns = '{http://www.w3.org/2000/svg}'
    scenes = []
    for s, sc, tm in zip(sb['scenes'], script['scenes'], timing['scenes']):
        svg = (out / 'scenes' / f"{s['id']}.svg").read_text(encoding='utf-8')
        root = ET.fromstring(svg)
        groups = [(g.get('id'), g.get('data-enter'), float(g.get('data-at') or 0), g.get('data-loop') or 'none')
                  for g in list(root) if g.tag in ('g', ns + 'g') and g.get('data-enter') and g.get('id')]
        words = tm.get('words') or speech.spread(sc['narration'], tm['voice_dur'], lead=0.0)
        if not tm.get('words'):
            words = [{**w, 's': w['s'] + tm['voice_start'], 'e': w['e'] + tm['voice_start']} for w in words]
        local = [{**w, 's': round(w['s'] - tm['start'], 3), 'e': round(w['e'] - tm['start'], 3)} for w in words]
        scenes.append({'svg': svg, 'groups': groups, 'caps': speech.phrases(local, max_chars=30 if W > H else 26), **tm})
    total_frames = int(math.ceil(timing['total'] * fps))
    frames_mp4 = out / 'frames.mp4'
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'image2pipe', '-framerate', str(fps), '-c:v', 'mjpeg', '-i', '-',
                           '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', '-r', str(fps), str(frames_mp4)], stdin=subprocess.PIPE)
    t_start = time.time()
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        page = browser.new_page(viewport={'width': W, 'height': H}, device_scale_factor=1)
        page.goto((out / 'stage.html').resolve().as_uri())
        page.evaluate("() => document.fonts.load('700 52px Poppins').then(() => document.fonts.ready)")
        page.wait_for_timeout(300)
        cur = -1
        thumb_done = False
        for f in range(total_frames):
            t = f / fps
            si = max(i for i, s in enumerate(scenes) if t >= s['start'] - 1e-6) if t >= scenes[0]['start'] else 0
            s = scenes[si]
            if si != cur:
                page.evaluate('setScene', s['svg']); cur = si
                if f == 0:
                    page.wait_for_timeout(200)       # font load on the first scene
            tl = t - s['start']
            fade_in = min(1.0, tl / 0.35) if si > 0 else min(1.0, tl / 0.6)
            fade_out = min(1.0, (s['end'] - t) / 0.35) if si < len(scenes) - 1 else min(1.0, (s['end'] - t) / 1.0)
            veil = 1.0 - min(fade_in, fade_out)
            # a slow push-in keeps a held drawing alive: nothing on screen is ever frozen for seconds
            stage = f'scale({1 + 0.03 * min(1.0, max(0.0, tl / max(s["dur"], 0.1))):.4f})'
            page.evaluate('apply', {'groups': group_states(s['groups'], tl, s['dur']), 'caption': caption_html(s['caps'], tl),
                                    'veil': f'{max(0.0, veil):.3f}', 'stage': stage})
            jpg = page.screenshot(type='jpeg', quality=92)
            ff.stdin.write(jpg)
            if not thumb_done and si == 0 and tl >= min(s['dur'] - 0.5, 0.75 * s['dur'] + 0.6):
                make_thumb(browser, s, script['title'], design['palette'], out); thumb_done = True
            if f % (fps * 5) == 0:
                print(f'  frame {f}/{total_frames} ({t:.0f}s) scene {s["id"]}  {time.time() - t_start:.0f}s elapsed', flush=True)
        browser.close()
    ff.stdin.close(); ff.wait()
    if ff.returncode:
        raise SystemExit('ffmpeg frame encode failed')
    final = out / 'final.mp4'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(frames_mp4), '-i', str(out / 'audio' / 'voice.wav'), '-c:v', 'copy', '-c:a', 'aac', '-b:a', '160k',
                    '-shortest', '-movflags', '+faststart', str(final)], check=True)
    print(f'video: {final} ({ffprobe_dur(final):.1f}s, render {time.time() - t_start:.0f}s)')
    return final


# ----------------------------------------------------------------------------- Main

def write_meta(out, topic, script, timing, fmt, voice, genre='science', style='flat'):
    """meta.json in the shape pipeline/notebooklm/upload_youtube.py / upload_instagram.py read: one short line + hashtags."""
    line = social.one_liner(script.get('one_liner'), script['title'])
    topic_tags = answer_tags(script, topic)
    rot = script.get('hero') if isinstance(script.get('hero'), dict) else None      # a brainrot rhyme: the page is not asked what to explain
    meta = {'title': script['title'][:100], 'topic': topic, 'genre': genre, **social.captions(line, topic_tags, social.niche_of(genre), kind=fmt), 'summary': script_note(script, 'core_message'),
            'comment': owner_comment(script.get('comment'), CTA, f"Say {rot['catchword']} three times in the comments." if rot else 'What should we explain next? Tell us below.'),
            'category': 'entertainment' if rot else 'education', 'format': fmt, 'duration': timing['total'], 'voice': voice, 'style': style,
            'generator': 'explainer (low-poly stage + Meta AI)' if style == 'lowpoly' else 'explainer (video-skill + Meta AI)',
            'scenes': [{'id': s['id'], 'title': s['title'], 'narration': s['narration']} for s in script['scenes']]}
    (out / 'meta.json').write_text(json.dumps(meta, indent=1, ensure_ascii=False), encoding='utf-8')
    return meta


def next_genre(entries, rnd=random):
    """The lane rule for an automatic pick, from the index (newest first): pop culture only when none of the newest
    POP_EVERY - 1 entries is pop (so at most one video in POP_EVERY), rotating the franchise so the one that went out last
    is not repeated; otherwise science. First video ever: science."""
    genres = [str(e.get('genre', '')).lower() for e in entries if isinstance(e, dict)]
    if not genres or any(g in POP for g in genres[:POP_EVERY - 1]):
        return 'science'
    last_pop = next((g for g in genres if g in POP), None)
    return rnd.choice([g for g in POP if g != last_pop])


def next_fandom(entries, rnd=random):
    """The franchise of the next video in the fandom lane: any but the one that went out last, by FANDOM_WEIGHT."""
    last_pop = next((g for g in (str(e.get('genre', '')).lower() for e in entries if isinstance(e, dict)) if g in POP), None)
    pool = [g for g in POP if g != last_pop]
    return rnd.choices(pool, weights=[FANDOM_WEIGHT.get(g, 1) for g in pool])[0]


def pick_topic(avoid, notes='', genre='science'):
    """Ask Meta AI for a fresh curiosity question when no --topic was given. `avoid` = titles/topics already made."""
    print(f'Phase 1: picking a topic ({genre})', flush=True)
    system = skill_system()
    if genre in POP:
        what = (f'Propose ONE new topic: a "why" or "how" question about {POP[genre]} The question must be one fans actually '
                'ask, have a clear answer with something visible to show (a power in action, a device, a transformation, a '
                f'comparison of sizes or numbers), and be fully explained in 170 words with simple diagrams. {POP_COMMON} ')
    else:
        what = ('Propose ONE new topic: a "Why ..." question (or "How ..." when a why does not fit) about physics or the mechanics '
                'of an everyday thing first of all (this channel\'s best videos: why a spacecraft glows on re-entry, how lightning '
                'picks its path, how bike gears trade speed for force), else space, nature or the human body; something a curious '
                'person actually wonders about, with a clear surprising answer and something visible happening (a thing moving, '
                'breaking, glowing, falling), fully explainable in 170 words with simple diagrams. Not software, apps, AI or gadget '
                'features: those got a fraction of the views on this channel. ')
    user = ('Phase 1 requirements: the channel posts 60 to 75 second Kurzgesagt-style explainers for a general YouTube audience. '
            + what
            + 'Not already covered (newest first): ' + ('; '.join(avoid[:60]) if avoid else 'nothing yet') + '. '
            'Never one of those questions asked in different words, and not another question whose answer is the same fact. '
            + (notes + ' ' if notes else '')
            + 'Return a JSON object {"topic": "the question in Title Case, max 70 characters", "why": "one sentence on why it hooks viewers"}.')

    def check(o):
        t = str(o.get('topic') or '').strip()
        if not 10 <= len(t) <= 90 or not t.endswith('?'):
            return 'topic must be a question of 10 to 90 characters ending with ?'
        dup = dedupe.closest(t, avoid)
        if not dup and avoid:
            try:
                dup = dedupe.confirmed_match(parse_json(llm(system, dedupe.same_episode_prompt(t, avoid[:120], 'topic'), json_mode=True)), avoid)
            except (ValueError, KeyError, TypeError) as e:
                print(f'    same-topic check skipped ({e})', file=sys.stderr, flush=True)
        if dup:
            return f'"{t}" is the topic already made as "{dup}"; choose a different one'
        return None

    o = ask_json(system, user, check, 'topic')
    print(f"  topic: {o['topic']}  ({o.get('why', '')})", flush=True)
    return o['topic'].strip()


def choose(a, asked, lane, entries, notes):
    """(topic, genre, hero): what the video is about. `asked` is the topic given by hand ('' = Meta AI picks), `lane` the
    --genre. hero is the made-up hero of a brainrot rhyme (brainrot.premise), None for an explainer."""
    if lane == 'brainrot':
        import brainrot
        cache = Path(a.out) / 'phase1_script.json' if a.out else None
        if cache and cache.exists() and not a.fresh:           # a rerun on the same folder keeps its hero
            rot = json.loads(cache.read_text(encoding='utf-8')).get('hero')
            if isinstance(rot, dict) and rot.get('topic'):
                return rot['topic'], 'brainrot', rot
        rot = brainrot.premise(asked, dedupe.read_lines(a.avoid), entries, ask_json)
        return rot['topic'], 'brainrot', rot
    if asked.strip():
        return asked, 'custom' if lane in ('auto', 'fandom') else lane, None
    genre = lane
    if lane in ('auto', 'fandom'):
        genre = next_fandom(entries) if lane == 'fandom' else next_genre(entries)
        newest = next((e.get('genre') or 'science' for e in entries if isinstance(e, dict)), 'none')
        print(f'  lane: {genre} ({lane}; newest published: {newest})', flush=True)
    return pick_topic(dedupe.read_lines(a.avoid), notes, genre), genre, None


def flat_video(a, script, out, genre):
    """The video as flat drawings: storyboard, palette and one SVG per scene, review, voice, render."""
    t0 = time.time()
    sb = phase_storyboard(script, out)
    design = phase_design(script, sb, out)
    rev = phase_review(script, sb, design, out)
    print(f"  review: {'pass' if rev.get('pass') else 'issues'}; " + '; '.join(rev.get('issues', [])[:3]))
    print(f"  design phases done in {time.time() - t0:.0f}s", flush=True)
    timing = voice_of(script, a.voice, out)
    write_progress(out, a.topic, script, design, rev, timing)
    write_meta(out, a.topic, script, timing, a.format, a.voice, genre)
    if not a.no_render:
        render(script, sb, timing, out, a.fps)
    return timing


def lowpoly_video(a, script, out, genre):
    """The video as a low-poly 3D stage. The voice comes first: the plan ties what happens on stage to the words as they
    are spoken. Raises when the plan or the picture is not fit to go out (main() then makes the flat video)."""
    import lowpoly
    timing = voice_of(script, a.voice, out)
    reel = phase_stage(script, timing, a.topic, out)
    lowpoly.stage(reel, script, timing, script['title'], out, voice=out / 'audio' / 'voice.wav', draw=not a.no_render)   # at its own 24 fps
    write_meta(out, a.topic, script, timing, a.format, a.voice, genre, style='lowpoly')
    return timing


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--topic', default='', help='the question to explain (--genre brainrot: a story idea); empty = Meta AI picks one (see --avoid, --genre)')
    ap.add_argument('--avoid', default=None, help='text file, one earlier title/topic per line, not to be picked again')
    ap.add_argument('--index', default=None, help='explainer.json from the videos branch (newest first); decides the lane when --genre is auto')
    ap.add_argument('--genre', choices=['auto', 'science', 'fandom', *POP, 'brainrot'], default='auto',
                    help='lane for the automatic pick: auto = alternate science and pop culture by the index (default), '
                         'fandom = a franchise every time (Ben 10, Pokemon, MCU by what did best on Instagram), '
                         'brainrot = no explainer: a made-up hero, a rhyme with a catchword and a beat (brainrot.py)')
    ap.add_argument('--feedback', default='', help='audience-notes file from the Maintain workflow (notes/nlm.md)')
    ap.add_argument('--out', default=None)
    ap.add_argument('--voice', default='en-US-ChristopherNeural')
    ap.add_argument('--fps', type=int, default=30)
    ap.add_argument('--format', choices=sorted(FORMATS), default='landscape', help='landscape = 1920x1080, short = 1080x1920 (Shorts/Reels)')
    ap.add_argument('--style', choices=sorted(STYLES), default=os.environ.get('FACT_STYLE') if os.environ.get('FACT_STYLE') in STYLES else 'flat',
                    help='flat = SVG drawings (default), lowpoly = a low-poly 3D stage (--format short only; falls back to flat when it fails)')
    ap.add_argument('--fresh', action='store_true', help='redo the LLM phases even when cached')
    ap.add_argument('--no-render', action='store_true')
    a = ap.parse_args()
    set_format(a.format)
    style = a.style
    if style == 'lowpoly' and a.format != 'short':
        print('  the low-poly stage is 1080x1920 only: this landscape video is made in the flat style', flush=True)
        style = 'flat'
    notes = feedback.block(a.feedback, 'choosing the topic, its length and its hook', told=dedupe.read_lines(a.avoid))
    entries = []
    if a.index and Path(a.index).is_file():
        try:
            entries = json.loads(Path(a.index).read_text(encoding='utf-8'))
        except ValueError:
            pass
    entries = entries if isinstance(entries, list) else []
    asked = a.topic
    # a brainrot rhyme that Meta AI did not get right in its tries is not the end of the day's video: a fandom one is made
    for lane in dict.fromkeys([a.genre, 'fandom'] if a.genre == 'brainrot' and not asked.strip() else [a.genre]):
        try:
            a.topic, genre, rot = choose(a, asked, lane, entries, notes)
            slug = re.sub(r'[^a-z0-9]+', '-', a.topic.lower()).strip('-')[:50] + ('-short' if a.format == 'short' else '')
            out = Path(a.out) if a.out else Path('explainer-out') / slug
            out.mkdir(parents=True, exist_ok=True)
            if a.fresh:
                for p in list(out.glob('phase*.json')) + (list((out / 'scenes').glob('*.svg')) if (out / 'scenes').exists() else []):
                    p.unlink()
            if rot:
                import brainrot
                script = brainrot.phase_script(rot, out, ask_json)
                write_script_md(script, out)
            else:
                script = phase_script(a.topic, out, feedback.block(a.feedback, 'writing the hook, the pace and the length', topic_fixed=True), style)
            break
        except SystemExit as e:
            if lane != 'brainrot' or 'cookies' in str(e) or 'endpoint' in str(e):      # those would stop a fandom video too
                raise
            print(f'::warning::no brainrot rhyme today ({e}); this video is a fandom one', flush=True)
    print(f"  title: {script['title']}  ({len(script['scenes'])} scenes, {sum(len(s['narration'].split()) for s in script['scenes'])} words)")
    print(f'  style: {style}', flush=True)
    if style == 'lowpoly':
        try:
            timing = lowpoly_video(a, script, out, genre)
        except (Exception, SystemExit) as e:   # a video goes out every day: what the stage cannot show is drawn flat
            print(f'::warning::low-poly picture failed ({type(e).__name__}: {e}); this video is made in the flat style', flush=True)
            style = 'flat'
    if style == 'flat':
        timing = flat_video(a, script, out, genre)
    if gh := os.environ.get('GITHUB_OUTPUT'):
        with open(gh, 'a', encoding='utf-8') as f:
            f.write(f"slug={slug}\ntitle={script['title']}\ntopic={a.topic}\ngenre={genre}\nduration={timing['total']:.1f}\nstyle={style}\n")


if __name__ == '__main__':
    main()
