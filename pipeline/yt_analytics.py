#!/usr/bin/env python3
"""YouTube analytics report for every configured channel: what the videos did and where viewers left.

Reads the same account secrets as the uploads (pipeline/notebooklm/upload_accounts.py; the refresh tokens minted by
yt_get_refresh_token.py carry the yt-analytics.readonly scope) and asks, per channel:
  - YouTube Data API      : the last --videos uploads (title, published, length, public counts)
  - YouTube Analytics API : per video views, watch time, average view duration and % viewed, likes, shares, subscribers
                            gained; the share of plays that went past the first frame instead of being swiped away
                            (engagedViews / views, Studio's "Viewed vs swiped away"); the audience retention curve of
                            each video (where half the viewers are gone, how many survive the first 3 s); traffic
                            sources (Shorts feed vs browse / suggested / search)
and writes a Markdown report (stdout + $GITHUB_STEP_SUMMARY) and a JSON file per channel under --out. Standard library
only. Impressions and click-through rate are Studio-only, the API does not expose them; analytics lag 2-3 days.

The report ends with a monetization meter per channel: subscribers, public uploads and Shorts views in the last 90 days
(views in the Shorts feed), watch hours in the last 365 days (long-form only: Shorts do not count, see ypp_split), the
28-day pace of each, and how far that is from every YouTube Partner Program tier (YPP_TIERS). --meter PATH writes the
same numbers as one JSON file (notes/meter.json on the videos branch in the Maintain workflow, which the dashboard shows
on the account tiles).

  python pipeline/yt_analytics.py --days 28 --videos 30 --out analytics [--meter notes/meter.json]
"""
import argparse, json, math, os, re, statistics, sys, urllib.error, urllib.parse, urllib.request
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / 'notebooklm'))
import upload_accounts  # noqa: E402

DATA = 'https://www.googleapis.com/youtube/v3'
ANALYTICS = 'https://youtubeanalytics.googleapis.com/v2/reports'
VIDEO_METRICS = 'views,estimatedMinutesWatched,averageViewDuration,averageViewPercentage,likes,shares,comments,subscribersGained'
# a Short's `views` count every time it starts to play in the feed; engagedViews only the plays that went past the first
# frame. Their ratio is what Studio shows as "Viewed vs swiped away". Asked for on top of VIDEO_METRICS and dropped again
# when a report does not offer it, so the rest of the numbers never depend on it.
ENGAGED = 'engagedViews'
# Studio names for the API's traffic source types (SUBSCRIBER is what Studio calls "Browse features")
SOURCE_NAMES = {'SHORTS': 'Shorts feed', 'YT_SEARCH': 'YouTube search', 'SUBSCRIBER': 'Browse features', 'RELATED_VIDEO': 'Suggested videos',
                'NO_LINK_OTHER': 'Direct / unknown', 'EXT_URL': 'External', 'YT_CHANNEL': 'Channel pages', 'NOTIFICATION': 'Notifications',
                'PLAYLIST': 'Playlists', 'YT_OTHER_PAGE': 'Other YouTube pages', 'END_SCREEN': 'End screens', 'HASHTAGS': 'Hashtag pages',
                'SOUND_PAGE': 'Sound pages', 'ADVERTISING': 'Ads', 'PROMOTED': 'Promoted', 'ANNOTATION': 'Annotations', 'CAMPAIGN_CARD': 'Cards',
                'NO_LINK_EMBEDDED': 'Embedded players', 'VIDEO_REMIXES': 'Remixes', 'LIVE_REDIRECT': 'Live redirects'}
# YouTube Partner Program gates (support.google.com/youtube/answer/72851, checked 18 Dec 2026): subscribers AND
# UPLOADS_90D public uploads in the last 90 days AND (public Shorts views in the last 90 days OR public watch hours in the
# last 365 days). Watch time in the Shorts feed does not count toward the hours. The last tier is the rule from 1 Feb 2027.
YPP_TIERS = [{'id': 'fan', 'name': 'Fan funding', 'from': None, 'subs': 500, 'shorts_views': 3_000_000, 'watch_hours': 3_000},
             {'id': 'ads', 'name': 'Ads', 'from': None, 'subs': 1_000, 'shorts_views': 10_000_000, 'watch_hours': 4_000},
             {'id': 'ads_2027', 'name': 'Ads from 1 Feb 2027', 'from': '2027-02-01', 'subs': 1_000, 'shorts_views': 20_000_000, 'watch_hours': 8_000}]
UPLOADS_90D = 3
PACE_DAYS = 28


class ApiError(RuntimeError):
    pass


def get(url, token, params=None):
    if params:
        url += ('&' if '?' in url else '?') + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={'Authorization': f'Bearer {token}'})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.loads(r.read().decode('utf-8'))
    except urllib.error.HTTPError as e:
        body = e.read().decode('utf-8', 'replace')
        try:
            msg = json.loads(body)['error']
            msg = f"{msg.get('status') or msg.get('code')}: {msg.get('message')}"
        except (ValueError, KeyError, TypeError):
            msg = body[:300]
        raise ApiError(f'HTTP {e.code} {msg}') from None


def access_token(acc):
    data = urllib.parse.urlencode({'client_id': acc['client_id'], 'client_secret': acc['client_secret'],
                                   'refresh_token': acc['refresh_token'], 'grant_type': 'refresh_token'}).encode()
    with urllib.request.urlopen(urllib.request.Request('https://oauth2.googleapis.com/token', data=data), timeout=30) as r:
        body = json.loads(r.read().decode('utf-8'))
    scopes = body.get('scope', '')
    if 'yt-analytics.readonly' not in scopes:
        raise ApiError('the refresh token has no yt-analytics.readonly scope: mint a new one with pipeline/notebooklm/yt_get_refresh_token.py')
    return body['access_token']


def iso_seconds(d):
    m = re.fullmatch(r'P(?:(\d+)D)?T?(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?', d or '')
    if not m:
        return 0
    days, h, mi, s = (int(x or 0) for x in m.groups())
    return days * 86400 + h * 3600 + mi * 60 + s


def mmss(sec):
    sec = int(round(sec or 0))
    return f'{sec // 60}:{sec % 60:02d}'


def channel_videos(token, max_videos):
    """Per video: id, title, published (date), seconds, public views / likes / comments, for the latest max_videos
    uploads; `titles` is the title of every upload on the channel, newest first (pipeline/told.py)."""
    ch = get(f'{DATA}/channels', token, {'part': 'snippet,contentDetails,statistics', 'mine': 'true'})['items']
    if not ch:
        raise ApiError('no channel for this token')
    ch = ch[0]
    uploads = ch['contentDetails']['relatedPlaylists']['uploads']
    ids, titles, page = [], [], None
    for _ in range(40):  # 2000 uploads: one quota unit a page
        p = {'part': 'snippet,contentDetails', 'playlistId': uploads, 'maxResults': 50}
        if page:
            p['pageToken'] = page
        r = get(f'{DATA}/playlistItems', token, p)
        for i in r.get('items', []):
            ids.append(i['contentDetails']['videoId'])
            title = str((i.get('snippet') or {}).get('title') or '').strip()
            if title and title not in ('Private video', 'Deleted video'):
                titles.append(title)
        page = r.get('nextPageToken')
        if not page:
            break
    ids = ids[:max_videos]
    videos = []
    for k in range(0, len(ids), 50):
        r = get(f'{DATA}/videos', token, {'part': 'snippet,contentDetails,statistics', 'id': ','.join(ids[k:k + 50])})
        for v in r.get('items', []):
            st = v.get('statistics', {})
            videos.append({'id': v['id'], 'title': v['snippet']['title'], 'published': v['snippet']['publishedAt'][:10],
                           'published_at': v['snippet']['publishedAt'],
                           'seconds': iso_seconds(v['contentDetails']['duration']), 'public_views': int(st.get('viewCount', 0)),
                           'public_likes': int(st.get('likeCount', 0)), 'public_comments': int(st.get('commentCount', 0))})
    return {'channel': ch['snippet']['title'], 'channel_id': ch['id'], 'subscribers': int(ch['statistics'].get('subscriberCount', 0)),
            'total_views': int(ch['statistics'].get('viewCount', 0)), 'videos': videos, 'titles': titles}


def query(token, start, end, **params):
    p = {'ids': 'channel==MINE', 'startDate': start, 'endDate': end, **params}
    r = get(ANALYTICS, token, p)
    cols = [c['name'] for c in r.get('columnHeaders', [])]
    return [dict(zip(cols, row)) for row in r.get('rows', [])]


def chose_to_view(views, engaged):
    """Percent of a video's plays that went past the first frame (Studio: "Viewed vs swiped away"), None when unknown."""
    if engaged is None or not views:
        return None
    return round(min(100.0, 100 * engaged / views), 1)


def video_stats(token, start, end, ids):
    """Analytics rows of the given videos keyed by video id, with engagedViews when the report offers that metric."""
    stats, metrics = {}, f'{VIDEO_METRICS},{ENGAGED}'
    for k in range(0, len(ids), 200):
        params = dict(dimensions='video', filters='video==' + ','.join(ids[k:k + 200]), sort='-views', maxResults=200)
        try:
            rows = query(token, start, end, metrics=metrics, **params)
        except ApiError:
            if metrics == VIDEO_METRICS:
                raise
            metrics = VIDEO_METRICS
            rows = query(token, start, end, metrics=metrics, **params)
        stats.update({r['video']: r for r in rows})
    return stats


def retention(token, start, end, vid, seconds):
    """Audience retention curve -> {'at3s': share still watching at 3 s, 'half_at': seconds when half are gone,
    'curve': [ratio per percent]} or None when YouTube has too few views to report it."""
    rows = query(token, start, end, dimensions='elapsedVideoTimeRatio', metrics='audienceWatchRatio', filters=f'video=={vid}')
    if not rows:
        return None
    curve = [float(r['audienceWatchRatio']) for r in sorted(rows, key=lambda r: float(r['elapsedVideoTimeRatio']))]
    n = len(curve)
    idx3 = min(n - 1, int(round(3 / seconds * n))) if seconds else 0
    half = next((i for i, w in enumerate(curve) if w < 0.5), None)
    # the steepest fall over any 10 % of the video, as a (from s, to s, loss) triple
    step = max(1, n // 10)
    drops = [(i, curve[i] - curve[min(n - 1, i + step)]) for i in range(0, n - 1)]
    i, loss = max(drops, key=lambda d: d[1])
    return {'at3s': round(curve[idx3], 3), 'half_at': round(half / n * seconds, 1) if half is not None else None,
            'end': round(curve[-1], 3), 'steepest': {'from': round(i / n * seconds, 1), 'to': round(min(n - 1, i + step) / n * seconds, 1), 'loss': round(loss, 3)},
            'curve': [round(c, 3) for c in curve]}


def _window(first, today, days):
    """Start date and length of a window of `days` ending yesterday, cut at the channel's first upload."""
    start = max(first, (today - timedelta(days=days)).isoformat())
    length = max(1, (today - date.fromisoformat(start)).days)
    return start, length


def _by(token, start, end, dim):
    """Views and minutes watched of a window keyed by one dimension's values (upper-cased, stripped)."""
    rows = query(token, start, end, dimensions=dim, metrics='views,estimatedMinutesWatched')
    return {str(r.get(dim) or '').strip().upper(): {'views': int(r.get('views') or 0), 'minutes': float(r.get('estimatedMinutesWatched') or 0)}
            for r in rows}


def ypp_split(types, places):
    """One window's (Shorts views, long-form watch hours, method) from the creatorContentType rows (`types`) and the
    insightPlaybackLocationType rows (`places`) of _by().

    The Partner Program counts "views from Shorts that appear in the Shorts Feed", so the Shorts views are the views at
    the SHORTS_FEED playback location. The hours are "watch hours from long-form videos": the minutes of every content
    type but SHORTS. Live (18 Dec 2026) the API labelled none of two Shorts-only channels' rows SHORTS although 90 % of
    their views came from the Shorts feed, which put all their Shorts time into the hours; so when there is no SHORTS
    row while the Shorts feed has views, the content types are not trusted and the minutes watched outside the Shorts
    feed stand in for the hours (a little high: a Short replayed from search or a channel page counts), method
    'playback_location'. With no feed views at all (a long-form channel) the content types are taken as they are."""
    feed = places.get('SHORTS_FEED', {'views': 0, 'minutes': 0.0})
    trusted = 'SHORTS' in types or not feed['views']
    if trusted:
        minutes = sum(r['minutes'] for k, r in types.items() if k != 'SHORTS')
    else:
        minutes = sum(r['minutes'] for k, r in places.items() if k != 'SHORTS_FEED')
    views = feed['views'] if 'SHORTS_FEED' in places else types.get('SHORTS', {}).get('views', 0)
    return views, minutes / 60, 'content_type' if trusted else 'playback_location'


def ypp_numbers(token, videos, subscribers, first, today=None):
    """The numbers the Partner Program looks at, from the Analytics API: Shorts views in the last 90 days, long-form watch
    hours in the last 365 days (see ypp_split), public uploads in the last 90 days, and the last PACE_DAYS days of each
    for the pace. Returns (numbers, raw rows per window) so the rows can be kept with the channel's JSON."""
    today = today or date.today()
    end = (today - timedelta(days=1)).isoformat()
    d90, _ = _window(first, today, 90)
    d365, _ = _window(first, today, 365)
    d28, window = _window(first, today, PACE_DAYS)
    raw, split = {}, {}
    for name, start in (('90d', d90), ('365d', d365), ('28d', d28)):
        types, places = _by(token, start, end, 'creatorContentType'), _by(token, start, end, 'insightPlaybackLocationType')
        raw[name] = {'start': start, 'creatorContentType': types, 'insightPlaybackLocationType': places}
        split[name] = ypp_split(types, places)
    method = 'playback_location' if any(s[2] == 'playback_location' for s in split.values()) else 'content_type'
    subs = query(token, d28, end, metrics='subscribersGained,subscribersLost')
    gained = (int(subs[0]['subscribersGained']) - int(subs[0]['subscribersLost'])) if subs else 0
    return ({'subscribers': subscribers, 'uploads_90d': sum(1 for v in videos if v['published'] >= d90),
             'shorts_views_90d': split['90d'][0], 'watch_hours_365d': round(split['365d'][1], 1), 'window_days': window,
             'shorts_views_28d': split['28d'][0], 'watch_hours_28d': round(split['28d'][1], 2), 'subs_28d': gained,
             'approx': False, 'method': method}, raw)


def ypp_public(videos, subscribers, first, error, today=None):
    """The same shape from the Data API's lifetime public counts when the Analytics API is unavailable: views of the
    videos published in the window stand in for the window's views (an estimate), watch hours and gained subscribers
    are unknown."""
    today = today or date.today()
    d90, _ = _window(first, today, 90)
    d28, window = _window(first, today, PACE_DAYS)
    return {'subscribers': subscribers, 'uploads_90d': sum(1 for v in videos if v['published'] >= d90),
            'shorts_views_90d': sum(v['public_views'] for v in videos if v['published'] >= d90), 'watch_hours_365d': None,
            'window_days': window, 'shorts_views_28d': sum(v['public_views'] for v in videos if v['published'] >= d28),
            'watch_hours_28d': None, 'subs_28d': None, 'approx': True, 'error': error[:200]}


def _share(have, need):
    return round(min(1.0, (have or 0) / need), 4) if need else 1.0


def _days_to(have, need, per_day, window=None):
    """Days until `have` reaches `need` at `per_day`; None when the pace is zero or, for a rolling window, when the pace
    sustained over the whole window would still fall short (the total can never get there)."""
    if have is not None and have >= need:
        return 0
    if not per_day or per_day <= 0 or (window and per_day * window < need):
        return None
    return math.ceil((need - (have or 0)) / per_day)


def meter(ypp):
    """Progress toward every Partner Program tier from ypp_numbers() / ypp_public(): per tier the share of each gate,
    the overall share (subscribers AND uploads AND the better of Shorts views / watch hours), the daily pace the rolling
    gates need, and the days to each gate at the current pace. `next` is the first tier not met, `headline` one line."""
    days = max(1, ypp.get('window_days') or 1)
    pace = {'subs': None if ypp.get('subs_28d') is None else round(ypp['subs_28d'] / days, 2),
            'shorts_views': round((ypp.get('shorts_views_28d') or 0) / days, 1),
            'watch_hours': None if ypp.get('watch_hours_28d') is None else round(ypp['watch_hours_28d'] / days, 3)}
    tiers = []
    for t in YPP_TIERS:
        progress = {'subs': _share(ypp['subscribers'], t['subs']), 'uploads': _share(ypp['uploads_90d'], UPLOADS_90D),
                    'shorts_views': _share(ypp['shorts_views_90d'], t['shorts_views']), 'watch_hours': _share(ypp.get('watch_hours_365d'), t['watch_hours'])}
        overall = min(progress['subs'], progress['uploads'], max(progress['shorts_views'], progress['watch_hours']))
        tiers.append({**t, 'progress': progress, 'overall': round(overall, 4), 'met': overall >= 1.0,
                      'needed_per_day': {'shorts_views': round(t['shorts_views'] / 90), 'watch_hours': round(t['watch_hours'] / 365, 1)},
                      'eta_days': {'subs': _days_to(ypp['subscribers'], t['subs'], pace['subs']),
                                   'shorts_views': _days_to(ypp['shorts_views_90d'], t['shorts_views'], pace['shorts_views'], 90),
                                   'watch_hours': _days_to(ypp.get('watch_hours_365d'), t['watch_hours'], pace['watch_hours'], 365)}})
    nxt = next((t for t in tiers if not t['met']), None)
    if nxt is None:
        headline = 'Every Partner Program gate is met.'
    else:
        parts = [f"{ypp['subscribers']:,} of {nxt['subs']:,} subscribers", f"{ypp['shorts_views_90d']:,} of {nxt['shorts_views']:,} Shorts views in 90 days"]
        if ypp['uploads_90d'] < UPLOADS_90D:
            parts.append(f"{ypp['uploads_90d']} of {UPLOADS_90D} public uploads in 90 days")
        headline = f"{100 * nxt['overall']:.0f} % of the way to {nxt['name'].lower()}: " + ', '.join(parts) + '.'
    return {'pace': pace, 'tiers': tiers, 'next': nxt['id'] if nxt else None, 'headline': headline}


def compact(n):
    if n is None:
        return '-'
    for unit, div in (('M', 1_000_000), ('k', 1_000)):
        if abs(n) >= div:
            v = n / div
            return f'{v:.1f}{unit}' if v < 10 else f'{v:.0f}{unit}'
    return f'{n:,.0f}' if isinstance(n, float) else f'{n:,}'


def meter_markdown(info):
    y, m = info['ypp'], info['meter']
    lines = ['', '### Monetization meter', '', f'- {m["headline"]}']
    if y.get('approx'):
        lines.append('- Estimate from public counts (Analytics API unavailable): the views of the videos published in the window stand in for the window; watch hours and subscriber pace unknown.')
    elif y.get('method') == 'playback_location':
        lines.append('- Shorts views are the views in the Shorts feed. The API labelled no content as Shorts, so the hours are the watch time outside the Shorts feed (a little high: Shorts replayed from search or a channel page count).')
    p = m['pace']
    pace = [f'{compact(p["shorts_views"])} Shorts views/day' + (f', {p["subs"]:+.2f} subscribers/day' if p['subs'] is not None else '')
            + (f', {p["watch_hours"]:.2f} watch hours/day' if p['watch_hours'] is not None else '') + f' over the last {y["window_days"]} days']
    nxt = next((t for t in m['tiers'] if t['id'] == m['next']), None)
    if nxt:
        pace.append(f'{nxt["name"].lower()} needs {compact(nxt["needed_per_day"]["shorts_views"])} Shorts views/day sustained for 90 days, or {nxt["needed_per_day"]["watch_hours"]} watch hours/day for a year')
        eta = nxt['eta_days']['subs']
        if eta:
            pace.append(f'{nxt["subs"]:,} subscribers in about {eta} days at this pace')
        elif eta is None and p['subs'] is not None:
            pace.append(f'{nxt["subs"]:,} subscribers never at this pace')
    lines.append('- Pace: ' + '; '.join(pace) + '.')
    hours = '-' if y.get('watch_hours_365d') is None else f'{y["watch_hours_365d"]:,.0f}'
    lines += ['', '| Gate | Now | ' + ' | '.join(t['name'] for t in m['tiers']) + ' |', '|---|---:|' + '---:|' * len(m['tiers'])]
    lines.append(f'| Subscribers | {y["subscribers"]:,} | ' + ' | '.join(f'{t["subs"]:,} ({100 * t["progress"]["subs"]:.0f} %)' for t in m['tiers']) + ' |')
    lines.append(f'| Public uploads, 90 days | {y["uploads_90d"]} | ' + ' | '.join(f'{UPLOADS_90D} ({100 * t["progress"]["uploads"]:.0f} %)' for t in m['tiers']) + ' |')
    lines.append(f'| Shorts views, 90 days | {y["shorts_views_90d"]:,} | ' + ' | '.join(f'{compact(t["shorts_views"])} ({100 * t["progress"]["shorts_views"]:.0f} %)' for t in m['tiers']) + ' |')
    lines.append(f'| Watch hours, 365 days (not the Shorts feed) | {hours} | ' + ' | '.join(f'{t["watch_hours"]:,} ({100 * t["progress"]["watch_hours"]:.0f} %)' for t in m['tiers']) + ' |')
    lines.append('| Overall | | ' + ' | '.join(('met' if t['met'] else f'{100 * t["overall"]:.0f} %') for t in m['tiers']) + ' |')
    return lines


def analyse(acc, days, max_videos):
    token = access_token(acc)
    info = channel_videos(token, max_videos)
    videos = info['videos']
    end = (date.today() - timedelta(days=1)).isoformat()
    first = min((v['published'] for v in videos), default=end)
    start = max(first, (date.today() - timedelta(days=days)).isoformat()) if days else first
    info.update({'account': acc['name'], 'label': acc['label'], 'groups': sorted(acc.get('for') or []), 'start': start, 'end': end,
                 'sources': [], 'daily': [], 'generated': datetime.now(timezone.utc).isoformat(timespec='minutes')})
    for v in videos:
        v.update({'views': 0, 'minutes': 0, 'avg_view': 0, 'pct_viewed': 0, 'likes': 0, 'shares': 0, 'comments': 0, 'subs': 0,
                  'chose_to_view': None, 'retention': None})
    try:
        info['ypp'], info['ypp_rows'] = ypp_numbers(token, videos, info['subscribers'], first)
    except ApiError as e:
        info['ypp'] = ypp_public(videos, info['subscribers'], first, str(e))
    info['meter'] = meter(info['ypp'])
    try:
        stats = video_stats(token, start, end, [v['id'] for v in videos])
    except ApiError as e:
        # Analytics API disabled / no access: keep the public counts from the Data API so the report still says something
        info['analytics_error'] = str(e)
        return info
    for v in videos:
        r = stats.get(v['id'], {})
        v.update({'views': int(r.get('views', 0)), 'minutes': round(float(r.get('estimatedMinutesWatched', 0)), 1),
                  'avg_view': round(float(r.get('averageViewDuration', 0)), 1), 'pct_viewed': round(float(r.get('averageViewPercentage', 0)), 1),
                  'likes': int(r.get('likes', 0)), 'shares': int(r.get('shares', 0)), 'comments': int(r.get('comments', 0)),
                  'subs': int(r.get('subscribersGained', 0)),
                  'chose_to_view': chose_to_view(int(r.get('views', 0)), int(r[ENGAGED]) if r.get(ENGAGED) is not None else None)})
        v['retention'] = retention(token, start, end, v['id'], v['seconds']) if v['views'] >= 20 else None
    sources = query(token, start, end, dimensions='insightTrafficSourceType', metrics='views,estimatedMinutesWatched', sort='-views')
    total = sum(int(s['views']) for s in sources) or 1
    info['sources'] = [{'source': SOURCE_NAMES.get(s['insightTrafficSourceType'], s['insightTrafficSourceType']), 'views': int(s['views']),
                        'share': round(100 * int(s['views']) / total, 1), 'minutes': round(float(s['estimatedMinutesWatched']), 1)} for s in sources]
    daily = query(token, start, end, dimensions='day', metrics='views,subscribersGained,subscribersLost', sort='day')
    info['daily'] = [{'day': d['day'], 'views': int(d['views']), 'subs': int(d['subscribersGained']) - int(d['subscribersLost'])} for d in daily]
    return info


def public_findings(info):
    """What the public counts alone can say (Analytics API unavailable)."""
    vids = [v for v in info['videos'] if v['public_views'] > 0]
    out = [f'Analytics API unavailable ({info["analytics_error"][:160]}). Public counts only: no watch time, retention or traffic sources.']
    if not vids:
        return out + ['No public views yet.']
    views = sorted(v['public_views'] for v in vids)
    out.append(f'{len(vids)} videos with views, {sum(views)} views in total, median {views[len(views) // 2]} per video, best {views[-1]}.')
    buckets = {}
    for v in vids:
        buckets.setdefault('under 60 s' if v['seconds'] < 60 else '60-75 s' if v['seconds'] <= 75 else 'over 75 s', []).append(v['public_views'])
    if len(buckets) > 1:
        out.append('Length vs views: ' + ', '.join(f'{k} = {statistics.median(b):.0f} median ({len(b)})' for k, b in sorted(buckets.items(), key=lambda kv: statistics.median(kv[1]), reverse=True)) + '.')
    top = sorted(vids, key=lambda v: v['public_views'], reverse=True)[:3]
    out.append('Most viewed: ' + '; '.join(f'"{v["title"][:50]}" ({v["public_views"]}, {mmss(v["seconds"])})' for v in top) + '.')
    liked = [v for v in vids if v['public_views'] >= 20]
    if liked:
        best = max(liked, key=lambda v: v['public_likes'] / v['public_views'])
        out.append(f'Best like rate: "{best["title"][:50]}" ({best["public_likes"]} likes on {best["public_views"]} views).')
    return out


def findings(info):
    """Plain-language conclusions the numbers support, for the top of the report."""
    if info.get('analytics_error'):
        return public_findings(info)
    out = []
    vids = [v for v in info['videos'] if v['views'] > 0]
    if not vids:
        return ['No views in the period yet (analytics lag 2-3 days).']
    shorts = next((s for s in info['sources'] if s['source'] == 'Shorts feed'), None)
    share = shorts['share'] if shorts else 0.0
    if share < 30:
        out.append(f'Only {share:.0f} % of views come from the Shorts feed: YouTube is not pushing these into the swipe feed yet. '
                   'That gate opens on viewed-vs-swiped-away and % watched, so retention is the number to move.')
    else:
        out.append(f'{share:.0f} % of views come from the Shorts feed: the videos are being tested in the swipe feed.')
    pct = [v['pct_viewed'] for v in vids if v['pct_viewed']]
    if pct:
        med = statistics.median(pct)
        out.append(f'Median {med:.0f} % of a video is watched (average view {mmss(statistics.median(v["avg_view"] for v in vids))}). '
                   + ('Below 50 % is where Shorts stall; aim for 70 %+.' if med < 50 else 'Above 50 %, which is healthy for 60-80 s Shorts.' if med < 70 else 'Strong.'))
    stay = sorted((v for v in vids if v.get('chose_to_view') is not None and v['views'] >= 50), key=lambda v: v['chose_to_view'])
    if stay:
        out.append(f'{statistics.median(v["chose_to_view"] for v in stay):.0f} % of the plays went past the first frame on a typical video, the rest '
                   'were swiped away (Studio: "Viewed vs swiped away")'
                   + (f'; from {stay[0]["chose_to_view"]:.0f} % ("{stay[0]["title"][:50]}") to {stay[-1]["chose_to_view"]:.0f} % ("{stay[-1]["title"][:50]}")' if len(stay) > 1 else '')
                   + '. The first frame decides this number, the rest of the video the % watched.')
    buckets = {}
    for v in vids:
        if v['pct_viewed']:
            buckets.setdefault('under 60 s' if v['seconds'] < 60 else '60-75 s' if v['seconds'] <= 75 else 'over 75 s', []).append(v['pct_viewed'])
    if len(buckets) > 1:
        out.append('Length vs % watched: ' + ', '.join(f'{k} = {statistics.mean(b):.0f} % ({len(b)})' for k, b in sorted(buckets.items(), key=lambda kv: statistics.mean(kv[1]), reverse=True))
                   + '. Shorter videos keep a bigger share of the viewer.')
    ret = [v['retention'] for v in vids if v['retention']]
    if ret:
        at3 = statistics.mean(r['at3s'] for r in ret)
        halves = [r['half_at'] for r in ret if r['half_at'] is not None]
        out.append(f'{100 * at3:.0f} % of viewers are still there after 3 s (the hook)' + (f'; half of them are gone by {mmss(statistics.median(halves))} on a typical video' if halves else '') + '.')
        worst = max(ret, key=lambda r: r['steepest']['loss'])
        v = next(v for v in vids if v['retention'] is worst)
        out.append(f'Biggest single drop: "{v["title"]}" loses {100 * worst["steepest"]["loss"]:.0f} % of its audience between '
                   f'{mmss(worst["steepest"]["from"])} and {mmss(worst["steepest"]["to"])}.')
    best = max(vids, key=lambda v: v['pct_viewed'])
    out.append(f'Best kept: "{best["title"]}" ({best["pct_viewed"]:.0f} % watched, {best["views"]} views, {mmss(best["seconds"])} long). Make more like it.')
    days = len(info['daily']) or 1
    out.append(f'{len(vids)} videos with views in {days} days ({info["daily"] and sum(d["views"] for d in info["daily"])} views, '
               f'{sum(v["subs"] for v in vids):+d} subscribers from them).')
    return out


def markdown(info):
    lines = [f'## {info["channel"]} ({info["label"]}) - {info["start"]} to {info["end"]}',
             f'{info["subscribers"]} subscribers, {info["total_views"]} lifetime views. Analytics lag 2-3 days; impressions and click-through rate exist only in Studio.', '']
    lines += [f'- {f}' for f in findings(info)]
    vids = sorted(info['videos'], key=lambda v: v['published'], reverse=True)
    if info.get('analytics_error'):
        lines += ['', '### Videos (public counts, lifetime)', '', '| Published | Video | Length | Views | Likes | Comments |', '|---|---|---:|---:|---:|---:|']
        lines += [f'| {v["published"]} | [{v["title"][:60]}](https://youtube.com/shorts/{v["id"]}) | {mmss(v["seconds"])} | {v["public_views"]} | {v["public_likes"]} | {v["public_comments"]} |' for v in vids]
        return '\n'.join(lines + meter_markdown(info)) + '\n'
    lines += ['', '### Where the views came from', '', '| Source | Views | Share | Watch min |', '|---|---:|---:|---:|']
    lines += [f'| {s["source"]} | {s["views"]} | {s["share"]} % | {s["minutes"]} |' for s in info['sources']] or ['| (no data yet) | | | |']
    lines += ['', '### Videos', '', '| Published | Video | Length | Views | Chose to view | Avg view | Watched | Likes | Shares | Subs | Still at 3 s | Half gone by |',
              '|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|']
    for v in vids:
        r = v.get('retention') or {}
        stayed = f'{v["chose_to_view"]:.0f} %' if v.get('chose_to_view') is not None else '-'
        lines.append(f'| {v["published"]} | [{v["title"][:60]}](https://youtube.com/shorts/{v["id"]}) | {mmss(v["seconds"])} | {v["views"]} | {stayed} | {mmss(v["avg_view"])} | '
                     f'{v["pct_viewed"]:.0f} % | {v["likes"]} | {v["shares"]} | {v["subs"]:+d} | '
                     f'{(str(round(100 * r["at3s"])) + " %") if r else "-"} | {mmss(r["half_at"]) if r.get("half_at") is not None else "-"} |')
    return '\n'.join(lines + meter_markdown(info)) + '\n'


def meter_file(infos):
    """notes/meter.json: the Partner Program numbers of every channel in one file for the dashboard."""
    return {'generated': datetime.now(timezone.utc).isoformat(timespec='minutes'), 'uploads_90d': UPLOADS_90D,
            'channels': [{'account': i['account'], 'label': i['label'], 'channel': i['channel'], 'channel_id': i['channel_id'], 'groups': i['groups'],
                          'numbers': i['ypp'], **i['meter']} for i in infos]}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--days', type=int, default=28, help='period ending yesterday (0 = since the first video)')
    ap.add_argument('--videos', type=int, default=30, help='how many of the latest uploads to report')
    ap.add_argument('--group', default='', help='only channels whose YT_USERn_FOR includes this group')
    ap.add_argument('--out', default='analytics')
    ap.add_argument('--meter', default='', help='also write the monetization meter of every channel to this JSON file')
    a = ap.parse_args()
    accs = [x for x in upload_accounts.accounts()['youtube'] if upload_accounts.allowed(x, a.group)]
    if not accs:
        print('::error::no YouTube account configured (YT_CLIENT_ID + YT_CLIENT_SECRET + YT_USERn_REFRESH_TOKEN)', file=sys.stderr)
        sys.exit(1)
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    md, failed, infos = [], [], []
    for acc in accs:
        try:
            info = analyse(acc, a.days, a.videos)
        except (ApiError, urllib.error.URLError, KeyError) as e:
            failed.append(acc['name'])
            hint = (' Enable "YouTube Analytics API" and "YouTube Data API v3" for the OAuth client\'s Google Cloud project.' if 'accessNotConfigured' in str(e) or 'PERMISSION_DENIED' in str(e) else '')
            print(f"::error::youtube/{acc['name']} ({acc['label']}): {e}{hint}", file=sys.stderr)
            md.append(f'## youtube/{acc["name"]} ({acc["label"]})\n\nReport failed: {e}{hint}\n')
            continue
        infos.append(info)
        (out / f"{acc['name']}.json").write_text(json.dumps(info, indent=1, ensure_ascii=False), encoding='utf-8')
        md.append(markdown(info))
        if info.get('analytics_error'):
            print(f"::warning title=YouTube Analytics API::youtube/{acc['name']} ({acc['label']}): public counts only. {info['analytics_error'][:400]}", file=sys.stderr)
        print(f"youtube/{acc['name']}: {info['channel']}, {len(info['videos'])} videos, {sum(v['views'] for v in info['videos'])} views in the period; {info['meter']['headline']}", flush=True)
    if a.meter and infos:
        Path(a.meter).parent.mkdir(parents=True, exist_ok=True)
        Path(a.meter).write_text(json.dumps(meter_file(infos), indent=1, ensure_ascii=False), encoding='utf-8')
        print(f'meter: {a.meter}')
    text = '# YouTube analytics\n\n' + '\n'.join(md)
    (out / 'report.md').write_text(text, encoding='utf-8')
    print(text)
    if gh := os.environ.get('GITHUB_STEP_SUMMARY'):
        with open(gh, 'a', encoding='utf-8') as f:
            f.write(text)
    sys.exit(1 if failed and len(failed) == len(accs) else 0)


if __name__ == '__main__':
    main()
