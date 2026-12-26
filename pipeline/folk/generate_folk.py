#!/usr/bin/env python3
"""generate_folk.py --topic T --narration work/narration.json --phrases work/phrases.json --kit .github/skills/folk-art-video --slug x
                    [--provider gemini --model ... --notes ... --attempts 3 --keep-title --opening report|ask]

Asks the LLM for story.py (+ meta.json) following prompt/CONTRACT_FOLK.md, validates it with folk/check_story.py and feeds the
problems back until it passes. --keep-title publishes under the topic instead of the title the scene writer puts in
meta.json: the picker chose that title against the ones already on the channel, and the scene writer reworded a third
of them. The opening rules (check_story's "pacing": four shots and no frozen
figures in the first 10 s) never cost the video. --opening report (the default) publishes a story that renders as it
is written and notes the rules it misses on the run: since 26 Dec 2026 a Short does not zoom, so the renderer no
longer cuts a long opening shot into two framings, and without those cuts 19 of the 20 stories before that day
missed a rule; sending each back would spend one to three more scene codes a run (on 22 Dec the model, asked twice
to liven a shot, broke the shot order both times).
--opening ask sends them back once a story renders: that story is kept, and
it goes out when the attempts run out or the livelier version breaks something. While a story has real problems the
model hears about those alone (the scene code is usually written by a small fallback model, and asked to fix the
opening and an unknown outfit at once it broke a third thing). Writes <kit>/stories/<slug>/{story.py, meta.json, phrases.json, narration.json, sheet.jpg, tokens.json}.
Exit 1 only when the model could not produce a passing story (or no LLM could answer)."""
import argparse, json, shutil, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from generate_story import DEFAULT_MODEL, call_with_fallback, parse_files, read  # noqa: E402
import check_story  # noqa: E402

REQUIRED = ('meta.json', 'story.py')


def brief(topic, narr, ph, notes):
    rows = '\n'.join(f"{p['i']:3d}  f{p['f0']:5d}-{p['f1']:5d}  {p['text']}" for p in ph['phrases'])
    return (f"TOPIC: {topic}\n\nPHRASES (index, first frame - last frame, text). 30 fps, total_frames = {ph['total_frames']} ({ph['duration']} s). "
            f"Phrase index i can also be used as T.start({{i}}).\n{rows}\n\n"
            + (f"NOTES FROM THE CHANNEL OWNER:\n{notes}\n\n" if notes.strip() else '')
            + 'Write meta.json and story.py for this narration.')


def check_meta(txt):
    """lenient: strip code fences, take the first JSON object, ignore trailing junk (models often append a line after it)"""
    s = txt.strip()
    if s.startswith('```'): s = s.split('\n', 1)[-1]
    i = s.find('{')
    try:
        if i < 0: raise ValueError('no JSON object found')
        m, _ = json.JSONDecoder().raw_decode(s[i:])
    except Exception as e:
        return None, [f'meta.json is not valid JSON: {e}']
    errs = []
    if not isinstance(m, dict) or not str(m.get('title', '')).strip(): errs.append('meta.json needs a non-empty "title"')
    elif not str(m.get('description', '')).strip(): errs.append('meta.json needs a non-empty "description"')
    return (m if isinstance(m, dict) else None), errs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--topic', required=True); ap.add_argument('--narration', required=True); ap.add_argument('--phrases', required=True)
    ap.add_argument('--kit', required=True); ap.add_argument('--slug', required=True)
    ap.add_argument('--provider', default='gemini', choices=list(DEFAULT_MODEL)); ap.add_argument('--model', default='')
    ap.add_argument('--notes', default=''); ap.add_argument('--attempts', type=int, default=4); ap.add_argument('--step', type=int, default=15)
    ap.add_argument('--keep-title', action='store_true', help='publish under the topic, not under the title the scene writer gives')
    ap.add_argument('--opening', default='report', choices=('report', 'ask'),
                    help='opening rules a story that renders still misses: report = note them on the run and publish it as written, ask = send them back while attempts are left')
    a = ap.parse_args()
    model = a.model or DEFAULT_MODEL[a.provider]
    kit = Path(a.kit).resolve(); narr = json.loads(read(a.narration)); ph = json.loads(read(a.phrases))
    sdir = kit / 'stories' / a.slug; sdir.mkdir(parents=True, exist_ok=True)
    shutil.copy(a.phrases, sdir / 'phrases.json'); shutil.copy(a.narration, sdir / 'narration.json')

    system = read(HERE.parent / 'prompt' / 'CONTRACT_FOLK.md')
    system += '\n```python\n' + read(kit / 'example' / 'story_ramayan.py') + '```\n'
    messages = [{'role': 'user', 'content': brief(a.topic, narr, ph, a.notes)}]
    files = {}; total_in = total_out = 0
    kept = None   # (story.py, meta, provider, model, attempt, pacing) of the last story that only missed the opening rules

    def finish(story, meta, provider, used, attempt, pacing, res=None):
        (sdir / 'story.py').write_text(story, encoding='utf-8')
        if res is None:   # an earlier attempt goes out: check it again, which also draws its contact sheet
            res = check_story.check(sdir / 'story.py', sdir / 'phrases.json', kit, a.step, sdir / 'sheet.jpg', topic=a.topic, soft_pacing=True)
            if res['problems']: sys.exit('the story kept from attempt %d no longer passes: %s' % (attempt, '; '.join(res['problems'])[:600]))
        title = ' '.join(str(a.topic if a.keep_title and a.topic.strip() else meta['title']).split())
        (sdir / 'meta.json').write_text(json.dumps({**meta, 'title': title, 'topic': a.topic, 'voice': narr.get('voice'), 'duration': narr['duration'],
                                                    'engine': 'folk-art-video', 'provider': provider, 'model': used}, indent=1, ensure_ascii=False), encoding='utf-8')
        (sdir / 'tokens.json').write_text(json.dumps({'attempts': attempt, 'input_tokens': total_in, 'output_tokens': total_out}), encoding='utf-8')
        for p in pacing: print(f'::{"warning" if a.opening == "ask" else "notice"} title=Story opening::{p[:900]}', flush=True)
        print(f"OK: stories/{a.slug}/story.py passes ({res['frames']} sampled frames" + (f', attempt {attempt}; {len(pacing)} opening rule(s) not met' if pacing else '')
              + f"). tokens total in {total_in} out {total_out}")

    for attempt in range(1, a.attempts + 1):
        print(f'--- attempt {attempt}/{a.attempts} ({a.provider} {model})', flush=True)
        text, usage, used_provider, used_model = call_with_fallback(a.provider, model, system, messages, 16000)
        total_in += usage.get('prompt_tokens') or 0; total_out += usage.get('completion_tokens') or 0
        print(f'    tokens in {usage.get("prompt_tokens")} out {usage.get("completion_tokens")}', flush=True)
        new = parse_files(text); files = {**files, **new}
        errs = [f'missing block for {m}' for m in REQUIRED if m not in files]
        if not new: errs = ['your reply contained no `=== FILE: name ===` blocks; reply with meta.json and story.py only, no prose'] + errs
        meta = None
        if not errs:
            meta, meta_errs = check_meta(files['meta.json'])
            (sdir / 'story.py').write_text(files['story.py'], encoding='utf-8')
            res = check_story.check(sdir / 'story.py', sdir / 'phrases.json', kit, a.step, sdir / 'sheet.jpg', topic=a.topic)
            for w in res['warnings']: print('    warning:', w, flush=True)
            pacing = res.get('pacing', [])
            hard = [p for p in res['problems'] if p not in pacing]
            if meta_errs and not hard:
                # story passes; a bad meta.json is not worth another full attempt - fall back to the topic
                print('    warning: ' + '; '.join(meta_errs) + ' -> using topic as title/description', flush=True)
                meta = {**(meta or {}), 'title': str((meta or {}).get('title') or a.topic), 'description': str((meta or {}).get('description') or a.topic)}
                meta_errs = []
            errs += (hard + meta_errs) if hard else pacing
            if not hard:
                if not pacing or attempt == a.attempts or a.opening == 'report':
                    return finish(files['story.py'], meta, used_provider, used_model, attempt, pacing, res)
                kept = (files['story.py'], meta, used_provider, used_model, attempt, pacing)
        only_opening = bool(errs) and kept is not None and kept[4] == attempt
        print(('    the story renders; its opening can be livelier:\n' if only_opening else '    problems:\n') + '\n'.join(f'      {e[:600]}' for e in errs), flush=True)
        ask = ('The story renders and is valid. Only its first 10 seconds need work. Change only shot 1 to shot 4 for the points below and keep every other shot, '
               'every name and every phrase substring exactly as it is; use only poses, expressions and props from the lists in the contract. '
               if only_opening else 'The validator reported these problems. Fix them and ')
        messages += [{'role': 'assistant', 'content': text},
                     {'role': 'user', 'content': ask + ('Return' if only_opening else 'return') + ' BOTH files again (meta.json, story.py), each complete inside its own `=== FILE: name ===` block, no prose:\n\n' + '\n'.join(errs)}]
    if kept:
        print(f'    attempt {kept[4]} only missed the opening rules and later attempts did not pass: using it', flush=True)
        return finish(*kept)
    sys.exit(f'gave up after {a.attempts} attempts; last files are in stories/{a.slug} for inspection')


if __name__ == '__main__':
    main()
