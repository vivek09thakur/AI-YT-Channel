"""Captions and hashtags for Shorts / Reels, shared by the pipelines that write meta.json.

A post is one short line (5 to 6 words) and a wall of hashtags: the topic's own tags first, then the niche's trending
tags. YouTube ignores every hashtag when a description has more than 15, so caption_youtube stops at 15; Instagram
rejects a caption with more than 30, so caption_instagram stops at 30.
"""
import re

YT_MAX, IG_MAX = 15, 30

TRENDING = {
    'mythology': ['#hinduism', '#sanatandharma', '#hindu', '#mahadev', '#harharmahadev', '#krishna', '#ramayana', '#mahabharat',
                  '#hindugods', '#bhakti', '#indianmythology', '#mythology', '#jaishreeram', '#spirituality', '#bhagavadgita',
                  '#hindustories', '#mythologyfacts', '#ancientindia', '#sanatan', '#devotion', '#shiva', '#vishnu', '#hanuman',
                  '#india', '#animation', '#storytelling', '#explore', '#viral', '#trending', '#fyp'],
    'facts':     ['#facts', '#didyouknow', '#sciencefacts', '#science', '#interestingfacts', '#funfacts', '#amazingfacts', '#factsdaily',
                  '#factoftheday', '#knowledge', '#learning', '#education', '#mindblown', '#explained', '#curiosity', '#howitworks',
                  '#humanbody', '#psychology', '#brain', '#nature', '#space', '#stem', '#educational', '#animation', '#explainer',
                  '#explore', '#viral', '#trending', '#fyp', '#learnsomethingnew'],
    'pokemon':   ['#pokemon', '#pokemonfacts', '#pikachu', '#pokemoncommunity', '#pokemontrivia', '#pokedex', '#pokemonlore',
                  '#pokemonanime', '#pokemongo', '#pokemoncards', '#pokemontcg', '#nintendo', '#charizard', '#eevee', '#anime',
                  '#gaming', '#gamingfacts', '#didyouknow', '#facts', '#explained', '#nostalgia', '#90skids', '#animation',
                  '#explainer', '#explore', '#viral', '#trending', '#fyp', '#funfacts'],
    'ben10':     ['#ben10', '#omnitrix', '#ben10facts', '#cartoonnetwork', '#ben10aliens', '#alienforce', '#ultimatealien',
                  '#omniverse', '#fourarms', '#heatblast', '#alienx', '#vilgax', '#cartoon', '#cartoonfacts', '#animation',
                  '#2000skids', '#nostalgia', '#childhood', '#didyouknow', '#facts', '#explained', '#trivia', '#explainer',
                  '#cartoons', '#explore', '#viral', '#trending', '#fyp', '#funfacts'],
    'mcu':       ['#marvel', '#mcu', '#avengers', '#marvelfacts', '#marvelstudios', '#ironman', '#spiderman', '#thor', '#captainamerica',
                  '#thanos', '#infinitystones', '#doctorstrange', '#marveltrivia', '#mcufacts', '#marvelcomics', '#superhero',
                  '#superheroes', '#movies', '#moviefacts', '#didyouknow', '#facts', '#explained', '#animation', '#explainer',
                  '#explore', '#viral', '#trending', '#fyp', '#funfacts'],
}

STOP = {'the', 'a', 'an', 'and', 'or', 'of', 'to', 'in', 'on', 'for', 'with', 'is', 'are', 'was', 'were', 'be', 'that', 'this',
        'it', 'its', 'his', 'her', 'their', 'your', 'you', 'we', 'our', 'does', 'do', 'did', 'why', 'how', 'what', 'when', 'where'}


def tag(text):
    """'#Jai Shree Ram!' -> '#jaishreeram'; '' when nothing is left."""
    t = re.sub(r'[^a-z0-9]', '', str(text).lower())
    return '#' + t if len(t) > 1 and not t.isdigit() else ''


def tags(items):
    """Clean + dedupe a list (or a string) of hashtags, keeping order."""
    if isinstance(items, str):
        items = re.findall(r'#?\w[\w-]*', items)
    seen, out = set(), []
    for x in items or []:
        t = tag(x)
        if t and t not in seen:
            seen.add(t)
            out.append(t)
    return out


def one_liner(text, fallback='', max_words=6):
    """A clean 5 to 6 word line: no hashtags, no trailing punctuation, first letter upper-case. Without text the fallback
    (a title) is kept whole up to 10 words rather than cut mid-sentence."""
    if not str(text or '').strip():
        text, max_words = fallback, max(max_words, 10)
    text = ' '.join(re.sub(r'#\w+', '', str(text or '')).split())
    words = text.split()
    if len(words) > max_words:
        words = words[:max_words]
    line = ' '.join(words).strip(' .,;:-')
    return (line[:1].upper() + line[1:]) if line else ''


def topic_tags(title, extra=(), limit=4):
    """Hashtags from the words of a title (for pipelines whose plan gave none)."""
    words = [w for w in re.findall(r'[a-z]{4,}', str(title).lower()) if w not in STOP]
    return tags(list(extra) + words)[:limit + len(list(extra))]


def captions(line, topic, niche, kind='short'):
    """meta.json fields: one_liner, hashtags, description, caption_youtube, caption_instagram."""
    topic = tags(topic)
    trend = TRENDING[niche]
    yt = tags((['#shorts'] if kind == 'short' else []) + topic[:8] + trend)[:YT_MAX]
    ig = tags((['#reels'] if kind == 'short' else []) + topic[:12] + trend + ['#shorts'])[:IG_MAX]
    yt_caption = (line + '\n\n' if line else '') + ' '.join(yt)
    ig_caption = (line + '\n\n' if line else '') + ' '.join(ig)
    return {'one_liner': line, 'hashtags': ig, 'description': yt_caption,
            'caption_youtube': yt_caption[:4900], 'caption_instagram': ig_caption[:2100]}
