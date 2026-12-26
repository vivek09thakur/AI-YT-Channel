"""From the stage plan a writer made to the reel the low-poly stage plays.

A plan is what Meta AI answers to pipeline/prompt/CONTRACT_LOWPOLY.md:
    {"cast": {id: recipe}, "scenes": [{"id", "place", "light", "effect", "camera": [...], "cast": {id: mark},
                                       "beats": [{"at", "who", "do", "to", "text", "color"}]}]}
normalise() never refuses a plan for what is in it. A word it does not know is read as the nearest it does (lowpoly_words),
what is missing is filled in, what cannot be played is left out, and every such step is noted. What comes out is complete:
one scene per script scene with a place, a cast on marks, beats in seconds and camera shots with their times, which the
stage (.github/skills/low-poly/engine/web/stage.js) plays without looking at it again. problems() turns the notes into
what a writer is told when a plan lost too much to be worth playing.
"""
import re

from lowpoly_words import (ARRIVE, CAMERAS, CREATURE, CREATURE_COLOURS, EFFECTS, LIGHTS, MARKS, NEED_OTHER, PERSON, PERSON_COLOURS, PLACES, SHAPES, SIZES, SKY,
                           SYN, VERBS, colour, ident, pick)

MAX_CAST, MAX_ON_STAGE, MAX_BEATS = 14, 5, 7
ROWS = {1: ['center'], 2: ['left', 'right'], 3: ['left', 'center', 'right'], 4: ['far-left', 'left', 'right', 'far-right'],
        5: ['far-left', 'left', 'right', 'far-right', 'back']}
SPARE = ['center', 'left', 'right', 'back', 'far-left', 'far-right', 'back-left', 'back-right', 'front', 'front-left', 'front-right']
FILL = ['look', 'nod', 'jump', 'wave', 'think']          # what a character does in a scene the writer left empty
LEAVE = ('vanish', 'exit', 'explode')                    # after these the actor is gone: no shot is put on it
TRAVEL = ('enter', 'walk', 'run', 'dash', 'fly')
HOST = {'kind': 'person', 'top': '#3a6ee0', 'legs': '#2a3a6a', 'hair': '#3a2a22', 'face': 'happy', 'extras': []}


def word_key(w):
    return re.sub(r'[^a-z0-9]+', '', str(w).lower())


def tag_text(v, limit=12):
    """Pixel letters only: capitals, digits and a few signs."""
    return re.sub(r"[^A-Z0-9 .\-?!:%+/,']+", '', str(v if v is not None else '').upper()).strip()[:limit].strip()


def recipe(cid, r, notes):
    """One member of the cast as the stage builds it, or None."""
    if not isinstance(r, dict):
        return None
    kind = pick(r.get('kind') or r.get('type'), ['person', 'creature', 'prop'], SYN['kind'])
    if not kind:
        kind = 'prop' if r.get('shape') else 'creature' if r.get('body') else 'person'
        notes.append(('fix', f'cast {cid}: no kind, taken as a {kind}'))
    out = {'kind': kind}
    size = pick(r.get('size'), SIZES, SYN['size'])
    if size and size != 'normal':
        out['size'] = size
    if kind == 'person':
        for k in PERSON_COLOURS:
            c = colour(r.get(k))
            if c:
                out[k] = c
        for k in ('hairStyle', 'face', 'build'):
            v = pick(r.get(k), PERSON[k], SYN[k])
            if v:
                out[k] = v
        ex = r.get('extras')
        ex = re.split(r'[,;/]+', ex) if isinstance(ex, str) else ex if isinstance(ex, list) else []
        out['extras'] = list(dict.fromkeys(e for e in (pick(x, PERSON['extras'], SYN['extras']) for x in ex) if e))[:8]
    elif kind == 'creature':
        for k in CREATURE_COLOURS:
            c = colour(r.get(k))
            if c:
                out[k] = c
        for k, allowed in CREATURE.items():
            v = pick(r.get(k), allowed, SYN[k])
            if v:
                out[k] = v
        out.setdefault('body', 'biped')
        if r.get('spikes') in (True, 1) or str(r.get('spikes')).lower() in ('true', 'yes'):
            out['spikes'] = True
    else:
        shape = pick(r.get('shape'), SHAPES, SYN['shape']) or pick(cid.replace('_', ' '), SHAPES, SYN['shape']) or pick(r.get('name'), SHAPES, SYN['shape'])
        if not shape:
            shape = 'sign' if tag_text(r.get('text')) else 'cube'
            notes.append(('fix', f'cast {cid}: no shape like "{str(r.get("shape"))[:20]}", drawn as a {shape}'))
        out['shape'] = shape
        for k in ('color', 'color2'):
            c = colour(r.get(k))
            if c:
                out[k] = c
        text = tag_text(r.get('text'), 18)
        if text:
            out['text'] = text
    return out


def cast_of(plan, notes):
    raw = plan.get('cast')
    if isinstance(raw, list):
        raw = {str(c.get('id') or c.get('name') or f'c{i}'): c for i, c in enumerate(raw) if isinstance(c, dict)}
    cast = {}
    for rid, r in (raw.items() if isinstance(raw, dict) else []):
        cid = ident(rid)
        rec = recipe(cid, r, notes) if cid else None
        if rec and cid not in cast and len(cast) < MAX_CAST:
            cast[cid] = rec
        elif cid:
            notes.append(('bad', f'cast {cid}: left out'))
    host = None
    if not any(r['kind'] != 'prop' for r in cast.values()):
        host = 'host'
        cast[host] = dict(HOST)
        notes.append(('bad', 'no character in the cast: a host was added, who stands in every scene'))
    return cast, host


def beat_times(beats, words, dur):
    """Seconds into the scene for every beat: at its word (the action starts just before it), at its share of the scene,
    or spread evenly; in order, clear of the cut at the end, and never two of one actor on top of each other."""
    last, n = -1.0, max(1, len(beats))
    for k, b in enumerate(beats):
        at, t = b.pop('at', None), None
        if isinstance(at, bool):
            at = None
        if isinstance(at, str):
            try:
                at = float(at)
            except ValueError:
                pass
        if isinstance(at, (int, float)):
            t = 0.2 + float(at) * max(0.0, dur - 1.3) if at <= 1 else float(at)
        elif isinstance(at, str):
            for cand in at.split():
                key = word_key(cand)
                hit = [s for w, s in words if w == key and key] or [s for w, s in words if key and len(key) > 3 and w.startswith(key[:5])]
                later = [s for s in hit if s > last - 0.05]
                if hit:
                    t = (later or hit)[0] - 0.12
                    break
        if t is None:
            t = 0.25 + (k + 0.5) / n * max(0.0, dur - 1.3)
        b['t'] = t
        last = max(last, t)
    beats.sort(key=lambda b: b['t'])
    busy = {}
    for b in beats:
        t = max(b['t'], busy.get(b['who'], -9) + 0.3, 0.12)
        b['t'] = round(min(t, max(0.12, dur - 0.9)), 3)
        busy[b['who']] = b['t']
    beats.sort(key=lambda b: b['t'])
    return beats


def shots(kinds, beats, on, cast, dur):
    """The camera of a scene: one, two or three shots by its length, each with its time and, where it matters, whom it
    is on. A cut lands just before the beat nearest to it, so the action starts in the new shot."""
    kinds = [k for k in kinds if k] or ['wide']
    n = 3 if dur >= 9.5 else 2 if dur >= 4.6 else 1
    while len(kinds) < n:
        kinds.append('close' if kinds[-1] not in ('close', 'follow') else 'wide')
    kinds = kinds[:n]
    for i in range(1, len(kinds)):
        if kinds[i] == kinds[i - 1]:
            kinds[i] = 'close' if kinds[i] != 'close' else 'wide'
    edges = [0.0]
    for i in range(1, n):
        e = dur * i / n
        near = [b['t'] for b in beats if e - 0.8 <= b['t'] <= e + 1.2]
        if near:
            e = min(near, key=lambda t: abs(t - e)) - 0.2
        edges.append(round(min(max(e, edges[-1] + 1.5), dur - 1.5), 3))
    edges.append(round(dur, 3))
    acting = [b['who'] for b in beats]
    lead = max(dict.fromkeys(acting), key=acting.count) if acting else next((c for c in on if cast[c]['kind'] != 'prop'), next(iter(on), None))
    out = []
    for i, kind in enumerate(kinds):
        t0, t1 = edges[i], edges[i + 1]
        if t1 - t0 < 1.2 and out:
            out[-1]['t1'] = t1
            continue
        shot = {'kind': kind, 't0': t0, 't1': t1}
        if kind in ('close', 'follow'):
            # close: whoever does most in the shot and is still there at its end (of two alike a character before a thing,
            # then the later one);
            # follow: whoever moves across the stage in it
            here = [b for b in beats if t0 - 0.25 <= b['t'] < t1 and b['do'] not in LEAVE]
            if kind == 'follow':
                here = [b for b in here if b['do'] in TRAVEL] or here
            acts = [b['who'] for b in here]
            order = list(dict.fromkeys(acts))
            shot['focus'] = max(order, key=lambda c: (acts.count(c), cast[c]['kind'] != 'prop', order.index(c))) if acts else lead
        out.append(shot)
    return out


def scene_of(i, raw, sc, tm, cast, prev, notes, host=None):
    sid, dur = sc.get('id') or f's{i + 1}', float(tm['end']) - float(tm['start'])
    place = pick(raw.get('place'), PLACES, SYN['place'])
    if not place:
        place = prev['place'] if prev else 'void'
        notes.append(('fix' if not raw.get('place') else 'bad', f'{sid}: no place like "{str(raw.get("place"))[:20]}", set in the {place}'))
    light = pick(raw.get('light') or raw.get('time'), LIGHTS, SYN['light']) or (prev['light'] if prev else 'day')
    effect = pick(raw.get('effect') or raw.get('weather'), EFFECTS, SYN['effect'])
    # who is on stage, and where
    on, rc = {}, raw.get('cast')
    pairs = list(rc.items()) if isinstance(rc, dict) else [((c.get('id'), c.get('mark')) if isinstance(c, dict) else (c, None)) for c in rc] if isinstance(rc, list) else []
    for cid, mark in pairs:
        cid = ident(cid)
        if cid in cast and cid not in on:
            on[cid] = pick(mark, MARKS, SYN['mark'])
        elif cid not in cast:
            notes.append(('bad', f'{sid}: "{cid}" is on stage but not in the cast'))
    beats = []
    for b in raw.get('beats') if isinstance(raw.get('beats'), list) else []:
        if not isinstance(b, dict):
            continue
        who, do = ident(b.get('who')), pick(b.get('do') or b.get('verb') or b.get('action'), VERBS, SYN['verb'])
        if who not in cast or not do:
            notes.append(('bad', f'{sid}: beat left out ({who or "nobody"} / {str(b.get("do"))[:20]})'))
            continue
        to = ident(b.get('to')) if isinstance(b.get('to'), str) else ''
        out = {'at': b.get('at', b.get('when')), 'who': who, 'do': do}
        if to in cast and to != who:
            out['to'] = to
        elif pick(b.get('to'), MARKS, SYN['mark']):
            out['to'] = pick(b.get('to'), MARKS, SYN['mark'])
        if do in ('label', 'count', 'talk'):
            text = tag_text(b.get('text'))
            if text:
                out['text'] = text
            elif do != 'talk':
                notes.append(('fix', f'{sid}: {do} without text left out'))
                continue
        c = colour(b.get('color') or b.get('colour'))
        if c:
            out['color'] = c
        beats.append(out)
    for b in beats:                                        # whoever acts or is acted on is on stage
        for cid in (b['who'], b.get('to')):
            if cid in cast and cid not in on:
                on[cid] = None
    if host and host not in on:
        on[host] = None
    if not on:
        keep = [c for c in (prev['cast'] if prev else []) if cast[c['id']]['kind'] != 'prop'][:2]
        on = {c['id']: c['mark'] for c in keep} or {next(c for c in cast if cast[c]['kind'] != 'prop'): 'center'}
        notes.append(('bad', f'{sid}: nobody on stage, {", ".join(on)} stayed'))
    if len(on) > MAX_ON_STAGE:
        acts = {c: sum(1 for b in beats if c in (b['who'], b.get('to'))) for c in on}
        out_ = sorted(on, key=lambda c: (-acts[c], list(on).index(c)))[MAX_ON_STAGE:]
        on = {c: m for c, m in on.items() if c not in out_}
        beats = [b for b in beats if b['who'] in on and (b.get('to') not in out_)]
        notes.append(('fix', f'{sid}: more than {MAX_ON_STAGE} on stage, {", ".join(out_)} left out'))
    # a verb between two needs the other one
    for b in list(beats):
        if b['do'] in NEED_OTHER and b.get('to') not in on:
            want_prop = b['do'] in ('hold', 'wear')
            other = None if b['do'] == 'swap' else next((c for c in on if c != b['who'] and (cast[c]['kind'] == 'prop') == want_prop), None)
            if other:
                b['to'] = other
            elif NEED_OTHER[b['do']]:
                notes.append(('fix', f'{sid}: {b["who"]} {b["do"]} without a partner became {NEED_OTHER[b["do"]]}'))
                b['do'] = NEED_OTHER[b['do']]; b.pop('to', None)
            else:
                beats.remove(b)
    beats = beats[:MAX_BEATS]
    # marks: everyone on one, nobody on another's
    used = set()
    for c in list(on):
        if on[c] in used or (on[c] and cast[c].get('shape') in SKY and not on[c].startswith('back')):
            on[c] = None
        if on[c]:
            used.add(on[c])
    ground = [c for c in on if cast[c].get('shape') not in SKY]
    for c in on:
        if on[c]:
            continue
        order = ['back', 'back-left', 'back-right'] if cast[c].get('shape') in SKY else ROWS[min(len(ground), 5)] + SPARE
        on[c] = next((m for m in order if m not in used), 'center')
        used.add(on[c])
    words = [(word_key(w['w']), float(w['s']) - float(tm['start'])) for w in tm.get('words') or []]
    beats = beat_times(beats, words, dur)
    early = set()                                          # what a character turns into is not seen before the change
    for k, b in enumerate(beats):
        if b['do'] == 'swap':
            early |= {id(x) for x in beats[:k] if x['who'] == b['to']}
    beats = [b for b in beats if id(b) not in early]
    lively = [b for b in beats if b['do'] not in ('idle', 'label', 'count')]
    if len(lively) < 2:                                    # a scene with nothing in it still moves
        cid = next((c for c in on if cast[c]['kind'] != 'prop'), next(iter(on)))
        had = len(lively)
        if not had:
            beats.append({'t': 0.25, 'who': cid, 'do': 'enter' if i == 0 or not prev or cid not in [c['id'] for c in prev['cast']] else FILL[i % len(FILL)]})
        beats.append({'t': round(max(0.9, dur * 0.55), 3), 'who': cid, 'do': FILL[(i + 2) % len(FILL)]})
        beats.sort(key=lambda b: b['t'])
        notes.append(('bad' if not had else 'fix', f'{sid}: {had} beat(s) with movement, {cid} was given something to do'))
    kinds = raw.get('camera')
    kinds = [kinds] if isinstance(kinds, (str, dict)) else kinds if isinstance(kinds, list) else []
    kinds = [pick(k.get('kind') if isinstance(k, dict) else k, CAMERAS, SYN['camera']) for k in kinds]
    return {'id': sid, 'start': round(float(tm['start']), 3), 'end': round(float(tm['end']), 3), 'place': place, 'light': light, 'effect': effect,
            'cast': [{'id': c, 'mark': m} for c, m in on.items()], 'beats': beats, 'camera': shots(kinds, beats, on, cast, dur)}


def normalise(plan, script, timing):
    """(reel, notes): the reel for the stage (without captions, the caller adds them) and what had to be changed, as
    ('fix' | 'bad', text): a fix loses nothing the writer meant, a bad one does."""
    notes = []
    plan = plan if isinstance(plan, dict) else {}
    cast, host = cast_of(plan, notes)
    raw = [s for s in plan.get('scenes') or [] if isinstance(s, dict)] if isinstance(plan.get('scenes'), list) else []
    by_id = {ident(s.get('id')): s for s in raw if s.get('id')}
    ids = [ident(s.get('id')) for s in script['scenes']]
    named = all(x in by_id for x in ids)                   # the plan's own ids when they are the script's, else scene by scene in order
    scenes, prev = [], None
    for i, (sc, tm) in enumerate(zip(script['scenes'], timing['scenes'])):
        r = by_id[ids[i]] if named else (raw[i] if i < len(raw) else None)
        if r is None:
            notes.append(('bad', f'{sc.get("id")}: no scene in the plan'))
            r = {}
        prev = scene_of(i, r, sc, tm, cast, prev, notes, host)
        scenes.append(prev)
    seen = {c['id'] for s in scenes for c in s['cast']}
    cast = {c: r for c, r in cast.items() if c in seen}     # whoever never comes on is not built
    return {'duration': round(float(timing['total']), 3), 'cast': cast, 'scenes': scenes, 'captions': []}, notes


def problems(plan, script, notes):
    """What a writer is told to redo, or None when the plan is worth playing as normalise() left it."""
    if not isinstance(plan, dict) or not isinstance(plan.get('cast'), (dict, list)) or not plan.get('cast'):
        return 'the plan needs "cast": an object of id -> recipe'
    if not isinstance(plan.get('scenes'), list) or not plan['scenes']:
        return 'the plan needs "scenes": a list with one scene per script scene'
    want, got = len(script['scenes']), len([s for s in plan['scenes'] if isinstance(s, dict)])
    if got != want:
        return f'{got} scenes in the plan, the script has {want}: one scene per script scene, with the same ids ({", ".join(s["id"] for s in script["scenes"])})'
    bad = [text for level, text in notes if level == 'bad']
    if len(bad) > max(2, want // 2):
        return ('too much of the plan could not be played: ' + '; '.join(bad[:6]) + '. Use only the ids of your cast and the listed words for '
                'place, do and marks; every scene needs 3 to 5 beats')
    return None
