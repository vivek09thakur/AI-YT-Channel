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
    # the brainrot lane of the fact reel (pipeline/explainer/brainrot.py): what such a reel is, not names of other people's memes
    'brainrot':  ['#brainrot', '#brainrotmemes', '#meme', '#memes', '#funny', '#funnyvideos', '#funnymemes', '#animation', '#3danimation',
                  '#animationmeme', '#lowpoly', '#ps1', '#cartoon', '#comedy', '#silly', '#weirdcore', '#catchy', '#earworm', '#rhyme',
                  '#beat', '#phonk', '#genz', '#genalpha', '#relatable', '#lol', '#explore', '#explorepage', '#viral', '#trending', '#fyp'],
    'folk':      ['#folktale', '#folktales', '#indianfolktales', '#mythology', '#indianmythology', '#hindumythology', '#hinduism',
                  '#sanatandharma', '#mahabharat', '#ramayana', '#krishna', '#mahadev', '#hindugods', '#bhakti', '#moralstories',
                  '#storytime', '#indianstories', '#folklore', '#panchatantra', '#bedtimestories', '#ancientindia', '#india',
                  '#indianculture', '#animation', '#storytelling', '#animatedstories', '#explore', '#viral', '#trending', '#fyp'],
}

STOP = {'the', 'a', 'an', 'and', 'or', 'of', 'to', 'in', 'on', 'for', 'with', 'is', 'are', 'was', 'were', 'be', 'that', 'this',
        'it', 'its', 'his', 'her', 'their', 'your', 'you', 'we', 'our', 'does', 'do', 'did', 'why', 'how', 'what', 'when', 'where'}

# words a Title Case title may leave in lower case
SMALL = {'a', 'an', 'the', 'of', 'in', 'on', 'to', 'at', 'by', 'for', 'and', 'or', 'but', 'nor', 'as', 'is', 'vs', 'from',
         'with', 'into', 'onto', 'than', 'that', 'so', 'if', 'up', 'out', 'off', 'per', 'its', 'it', 'do', 'does', 'not'}


def title_case(text):
    """True when every word that is not a short joining word starts with a capital (the fact channel's breakout titles all
    do): 'Why Ice Floats on Water' yes, 'Why ice floats on water' no. Words with digits or inner capitals (GPS, iPhone) pass."""
    ws = str(text).split()
    if not ws or not ws[0][:1].isupper():
        return False
    for w in ws[1:]:
        core = w.strip('"\'()[]:,.!?-')
        if not core or core.lower() in SMALL or any(ch.isdigit() for ch in core):
            continue
        if not (core[0].isupper() or any(ch.isupper() for ch in core[1:])):
            return False
    return True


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


def niche_of(genre, default='facts'):
    """TRENDING key for a genre: the pop-culture genres have their own list, everything else uses the channel's."""
    g = str(genre or '').lower()
    return g if g in TRENDING else default


def tag_lists(topic, niche, kind='short', extra=()):
    """(youtube, instagram) hashtag lists: the topic's own tags first, then `extra`, then the niche's trending tags,
    cut at the platform limits (15 / 30) so neither platform ignores them."""
    topic = tags(topic)
    trend = TRENDING[niche]
    extra = list(extra)
    yt = tags((['#shorts'] if kind == 'short' else []) + topic[:8] + extra + trend)[:YT_MAX]
    ig = tags((['#reels'] if kind == 'short' else []) + topic[:12] + extra + trend + ['#shorts'])[:IG_MAX]
    return yt, ig


def captions(line, topic, niche, kind='short'):
    """meta.json fields: one_liner, hashtags, description, caption_youtube, caption_instagram."""
    yt, ig = tag_lists(topic, niche, kind)
    yt_caption = (line + '\n\n' if line else '') + ' '.join(yt)
    ig_caption = (line + '\n\n' if line else '') + ' '.join(ig)
    return {'one_liner': line, 'hashtags': ig, 'description': yt_caption,
            'caption_youtube': yt_caption[:4900], 'caption_instagram': ig_caption[:2100]}
