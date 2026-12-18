#!/usr/bin/env python3
"""YouTube analytics report for every configured channel: what the videos did and where viewers left.

Reads the same account secrets as the uploads (pipeline/notebooklm/upload_accounts.py; the refresh tokens minted by
yt_get_refresh_token.py carry the yt-analytics.readonly scope) and asks, per channel:
  - YouTube Data API      : the last --videos uploads (title, published, length, public counts)
  - YouTube Analytics API : per video views, watch time, average view duration and % viewed, likes, shares, subscribers
                            gained; the audience retention curve of each video (where half the viewers are gone, how
                            many survive the first 3 s); traffic sources (Shorts feed vs browse / suggested / search)
and writes a Markdown report (stdout + $GITHUB_STEP_SUMMARY) and a JSON file per channel under --out. Standard library
only. Impressions and click-through rate are Studio-only, the API does not expose them; analytics lag 2-3 days.

  python pipeline/yt_analytics.py --days 28 --videos 30 --out analytics
"""
import argparse, json, os, re, statistics, sys, urllib.error, urllib.parse, urllib.request
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / 'notebooklm'))
import upload_accounts  # noqa: E402

DATA = 'https://www.googleapis.com/youtube/v3'
ANALYTICS = 'https://youtubeanalytics.googleapis.com/v2/reports'
VIDEO_METRICS = 'views,estimatedMinutesWatched,averageViewDuration,averageViewPercentage,likes,shares,comments,subscribersGained'
# Studio names for the API's traffic source types (SUBSCRIBER is what Studio calls "Browse features")
SOURCE_NAMES = {'SHORTS': 'Shorts feed', 'YT_SEARCH': 'YouTube search', 'SUBSCRIBER': 'Browse features', 'RELATED_VIDEO': 'Suggested videos',
                'NO_LINK_OTHER': 'Direct / unknown', 'EXT_URL': 'External', 'YT_CHANNEL': 'Channel pages', 'NOTIFICATION': 'Notifications',
                'PLAYLIST': 'Playlists', 'YT_OTHER_PAGE': 'Other YouTube pages', 'END_SCREEN': 'End screens', 'HASHTAGS': 'Hashtag pages',
                'SOUND_PAGE': 'Sound pages', 'ADVERTISING': 'Ads', 'PROMOTED': 'Promoted', 'ANNOTATION': 'Annotations', 'CAMPAIGN_CARD': 'Cards',
                'NO_LINK_EMBEDDED': 'Embedded players', 'VIDEO_REMIXES': 'Remixes', 'LIVE_REDIRECT': 'Live redirects'}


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
    """Per video: id, title, published (date), seconds, public views / likes / comments."""
    ch = get(f'{DATA}/channels', token, {'part': 'snippet,contentDetails,statistics', 'mine': 'true'})['items']
    if not ch:
        raise ApiError('no channel for this token')
    ch = ch[0]
    uploads = ch['contentDetails']['relatedPlaylists']['uploads']
    ids, page = [], None
    while len(ids) < max_videos:
        p = {'part': 'contentDetails', 'playlistId': uploads, 'maxResults': 50}
        if page:
            p['pageToken'] = page
        r = get(f'{DATA}/playlistItems', token, p)
        ids += [i['contentDetails']['videoId'] for i in r.get('items', [])]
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
            'total_views': int(ch['statistics'].get('viewCount', 0)), 'videos': videos}


def query(token, start, end, **params):
    p = {'ids': 'channel==MINE', 'startDate': start, 'endDate': end, **params}
    r = get(ANALYTICS, token, p)
    cols = [c['name'] for c in r.get('columnHeaders', [])]
    return [dict(zip(cols, row)) for row in r.get('rows', [])]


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
        v.update({'views': 0, 'minutes': 0, 'avg_view': 0, 'pct_viewed': 0, 'likes': 0, 'shares': 0, 'comments': 0, 'subs': 0, 'retention': None})
    try:
        stats = {}
        for k in range(0, len(videos), 200):
            ids = [v['id'] for v in videos[k:k + 200]]
            for r in query(token, start, end, dimensions='video', metrics=VIDEO_METRICS, filters='video==' + ','.join(ids), sort='-views', maxResults=200):
                stats[r['video']] = r
    except ApiError as e:
        # Analytics API disabled / no access: keep the public counts from the Data API so the report still says something
        info['analytics_error'] = str(e)
        return info
    for v in videos:
        r = stats.get(v['id'], {})
        v.update({'views': int(r.get('views', 0)), 'minutes': round(float(r.get('estimatedMinutesWatched', 0)), 1),
                  'avg_view': round(float(r.get('averageViewDuration', 0)), 1), 'pct_viewed': round(float(r.get('averageViewPercentage', 0)), 1),
                  'likes': int(r.get('likes', 0)), 'shares': int(r.get('shares', 0)), 'comments': int(r.get('comments', 0)),
                  'subs': int(r.get('subscribersGained', 0))})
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
        return '\n'.join(lines) + '\n'
    lines += ['', '### Where the views came from', '', '| Source | Views | Share | Watch min |', '|---|---:|---:|---:|']
    lines += [f'| {s["source"]} | {s["views"]} | {s["share"]} % | {s["minutes"]} |' for s in info['sources']] or ['| (no data yet) | | | |']
    lines += ['', '### Videos', '', '| Published | Video | Length | Views | Avg view | Watched | Likes | Shares | Subs | Still at 3 s | Half gone by |',
              '|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|']
    for v in vids:
        r = v.get('retention') or {}
        lines.append(f'| {v["published"]} | [{v["title"][:60]}](https://youtube.com/shorts/{v["id"]}) | {mmss(v["seconds"])} | {v["views"]} | {mmss(v["avg_view"])} | '
                     f'{v["pct_viewed"]:.0f} % | {v["likes"]} | {v["shares"]} | {v["subs"]:+d} | '
                     f'{(str(round(100 * r["at3s"])) + " %") if r else "-"} | {mmss(r["half_at"]) if r.get("half_at") is not None else "-"} |')
    return '\n'.join(lines) + '\n'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--days', type=int, default=28, help='period ending yesterday (0 = since the first video)')
    ap.add_argument('--videos', type=int, default=30, help='how many of the latest uploads to report')
    ap.add_argument('--group', default='', help='only channels whose YT_USERn_FOR includes this group')
    ap.add_argument('--out', default='analytics')
    a = ap.parse_args()
    accs = [x for x in upload_accounts.accounts()['youtube'] if upload_accounts.allowed(x, a.group)]
    if not accs:
        print('::error::no YouTube account configured (YT_CLIENT_ID + YT_CLIENT_SECRET + YT_USERn_REFRESH_TOKEN)', file=sys.stderr)
        sys.exit(1)
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    md, failed = [], []
    for acc in accs:
        try:
            info = analyse(acc, a.days, a.videos)
        except (ApiError, urllib.error.URLError, KeyError) as e:
            failed.append(acc['name'])
            hint = (' Enable "YouTube Analytics API" and "YouTube Data API v3" for the OAuth client\'s Google Cloud project.' if 'accessNotConfigured' in str(e) or 'PERMISSION_DENIED' in str(e) else '')
            print(f"::error::youtube/{acc['name']} ({acc['label']}): {e}{hint}", file=sys.stderr)
            md.append(f'## youtube/{acc["name"]} ({acc["label"]})\n\nReport failed: {e}{hint}\n')
            continue
        (out / f"{acc['name']}.json").write_text(json.dumps(info, indent=1, ensure_ascii=False), encoding='utf-8')
        md.append(markdown(info))
        if info.get('analytics_error'):
            print(f"::warning title=YouTube Analytics API::youtube/{acc['name']} ({acc['label']}): public counts only. {info['analytics_error'][:400]}", file=sys.stderr)
        print(f"youtube/{acc['name']}: {info['channel']}, {len(info['videos'])} videos, {sum(v['views'] for v in info['videos'])} views in the period", flush=True)
    text = '# YouTube analytics\n\n' + '\n'.join(md)
    (out / 'report.md').write_text(text, encoding='utf-8')
    print(text)
    if gh := os.environ.get('GITHUB_STEP_SUMMARY'):
        with open(gh, 'a', encoding='utf-8') as f:
            f.write(text)
    sys.exit(1 if failed and len(failed) == len(accs) else 0)


if __name__ == '__main__':
    main()
