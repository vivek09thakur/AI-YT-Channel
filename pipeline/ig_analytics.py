#!/usr/bin/env python3
"""Instagram report for every configured account: what the Reels did.

Reads the same account secrets as the uploads (IG_USERn_ID + IG_USERn_TOKEN, pipeline/notebooklm/upload_accounts.py)
and asks the Instagram Graph API, per account:
  - the account             : username, followers, number of posts
  - the latest --videos posts: caption, posted (IST), permalink, likes, comments
  - insights per post       : views (plays), reach, saves, shares, total interactions, average watch time of a Reel
and writes a Markdown report (stdout + $GITHUB_STEP_SUMMARY) and a JSON file per account under --out/instagram. The
subfolder keeps them away from the YouTube files in --out, which learn_feedback.py and tune_slots.py read as channels.
With --digest it also writes one small file for the dashboard's Insights page (notes/instagram.json on the videos
branch, published by the notes and slots tasks of the Maintain workflow): per account the followers, the posts of the
period with their counts, the totals, the medians and the posting hours; an account that could not be read is in it
with the reason.
Standard library only. Insights need the instagram_manage_insights (Facebook Login) or instagram_business_manage_insights
(Instagram Login) permission on the token; without it the public counts (likes, comments) are still reported. Insight
counts are lifetime, unlike the YouTube Analytics period, so a post from yesterday is compared against older ones with
that in mind (the hour-of-day finding only uses posts at least 2 days old).

  python pipeline/ig_analytics.py --days 28 --videos 30 --out analytics --digest notes/instagram.json
"""
import argparse, json, os, re, statistics, sys, urllib.error, urllib.parse, urllib.request
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / 'notebooklm'))
import upload_accounts  # noqa: E402

API_VERSION = 'v21.0'
IST = timezone(timedelta(hours=5, minutes=30))
MEDIA_FIELDS = 'id,caption,media_type,media_product_type,timestamp,permalink,like_count,comments_count'
# views replaced plays / impressions in the API (2025); older tokens or versions may still want the old names
METRICS = {'REELS': ('views,reach,likes,comments,saved,shares,total_interactions,ig_reels_avg_watch_time',
                     'plays,reach,likes,comments,saved,shares,total_interactions,ig_reels_avg_watch_time'),
           'FEED': ('views,reach,likes,comments,saved,shares,total_interactions',
                    'impressions,reach,likes,comments,saved,shares,total_interactions')}


class ApiError(RuntimeError):
    def __init__(self, msg, code=None):
        super().__init__(msg)
        self.code = code


def get(host, path, params):
    url = f'https://{host}/{API_VERSION}/{path}?' + urllib.parse.urlencode(params)
    try:
        with urllib.request.urlopen(urllib.request.Request(url), timeout=60) as r:
            return json.loads(r.read().decode('utf-8'))
    except urllib.error.HTTPError as e:
        body = e.read().decode('utf-8', 'replace')
        try:
            err = json.loads(body)['error']
            msg = f"HTTP {e.code} code {err.get('code')}: {err.get('message')}"
            code = err.get('code')
        except (ValueError, KeyError, TypeError):
            msg, code = f'HTTP {e.code} {body[:300]}', None
        raise ApiError(msg, code) from None


def ist(ts):
    """Graph API timestamp (2026-12-18T10:28:33+0000) -> aware datetime in IST."""
    return datetime.strptime(ts, '%Y-%m-%dT%H:%M:%S%z').astimezone(IST)


def mmss(sec):
    sec = int(round(sec or 0))
    return f'{sec // 60}:{sec % 60:02d}'


def hour12(h):
    return f'{(h % 12) or 12} {"am" if h < 12 else "pm"}'


def next_page(link):
    """The path and the parameters of a paging link, as get() takes them. The link names the API version Meta answered
    with, which is not always the one that was asked for (a retired version is answered by a newer one), or none; a
    path that still carried it sent the second page of an account to an address Meta does not know."""
    u = urllib.parse.urlparse(link)
    return re.sub(r'^/*(?:v\d+(?:\.\d+)*/+)?', '', u.path), dict(urllib.parse.parse_qsl(u.query))


def account_media(host, acc, max_videos):
    token = acc['access_token']
    me = get(host, acc['user_id'], {'fields': 'username,name,followers_count,media_count', 'access_token': token})
    media, params = [], {'fields': MEDIA_FIELDS, 'limit': min(max_videos, 50), 'access_token': token}
    path = f"{acc['user_id']}/media"
    while path and len(media) < max_videos:
        page = get(host, path, params)
        media += page.get('data', [])
        nxt = page.get('paging', {}).get('next')
        if not nxt:
            break
        # the next link carries every parameter, including the token
        path, params = next_page(nxt)
    out = []
    for m in media[:max_videos]:
        at = ist(m['timestamp'])
        caption = (m.get('caption') or '').strip()
        out.append({'id': m['id'], 'title': caption.split('\n', 1)[0][:120] or m['id'], 'permalink': m.get('permalink', ''),
                    'kind': 'REELS' if m.get('media_product_type') == 'REELS' else 'FEED', 'published': at.date().isoformat(),
                    'published_at': at.isoformat(timespec='minutes'), 'hour_ist': at.hour,
                    'public_likes': int(m.get('like_count') or 0), 'public_comments': int(m.get('comments_count') or 0),
                    'views': 0, 'reach': 0, 'likes': 0, 'comments': 0, 'saves': 0, 'shares': 0, 'interactions': 0, 'avg_watch': 0.0})
    return {'username': me.get('username', ''), 'channel': me.get('name') or me.get('username', ''), 'followers': int(me.get('followers_count') or 0),
            'media_count': int(me.get('media_count') or 0), 'videos': out}


def insights(host, token, v):
    """Fill the insight counts of one post in place; raises ApiError when the token may not read insights at all."""
    for metric in METRICS[v['kind']]:
        try:
            data = get(host, f"{v['id']}/insights", {'metric': metric, 'access_token': token}).get('data', [])
        except ApiError as e:
            if e.code == 100 and metric != METRICS[v['kind']][-1]:
                continue   # a metric name this version does not know: try the older names
            if e.code == 100:
                v['insights_error'] = str(e)   # e.g. a post from before the account turned professional
                return
            raise
        vals = {d['name']: (d.get('values') or [{}])[0].get('value', 0) for d in data}
        v.update({'views': int(vals.get('views') or vals.get('plays') or vals.get('impressions') or 0), 'reach': int(vals.get('reach') or 0),
                  'likes': int(vals.get('likes') or 0), 'comments': int(vals.get('comments') or 0), 'saves': int(vals.get('saved') or 0),
                  'shares': int(vals.get('shares') or 0), 'interactions': int(vals.get('total_interactions') or 0),
                  'avg_watch': round(float(vals.get('ig_reels_avg_watch_time') or 0) / 1000, 1)})
        return


def analyse(host, acc, days, max_videos):
    info = account_media(host, acc, max_videos)
    end = date.today() - timedelta(days=1)
    start = (end - timedelta(days=days - 1)).isoformat() if days else min((v['published'] for v in info['videos']), default=end.isoformat())
    info.update({'account': acc['name'], 'label': acc['label'], 'groups': sorted(acc.get('for') or []), 'start': start, 'end': end.isoformat(),
                 'generated': datetime.now(timezone.utc).isoformat(timespec='minutes')})
    info['videos'] = [v for v in info['videos'] if v['published'] >= start]
    for v in info['videos']:
        try:
            insights(host, acc['access_token'], v)
        except ApiError as e:
            info['insights_error'] = str(e)   # no permission: keep the public counts for the whole account
            break
    return info


def findings(info):
    vids = info['videos']
    out = []
    if info.get('insights_error'):
        out.append(f'Insights unavailable ({info["insights_error"][:160]}): likes and comments only. Add instagram_business_manage_insights '
                   '(Instagram login; instagram_manage_insights with Facebook login) to the app, generate the token again and update IG_USERn_TOKEN.')
    if not vids:
        return out + ['No posts in the period.']
    seen = [v for v in vids if v['views'] > 0]
    if not seen:
        return out + [f'{len(vids)} posts, {sum(v["public_likes"] for v in vids)} likes in total; no view counts.']
    views = sorted(v['views'] for v in seen)
    out.append(f'{len(seen)} Reels with views, {sum(views)} views in total, median {views[len(views) // 2]} per Reel, best {views[-1]} '
               f'(reach {sum(v["reach"] for v in seen)} accounts in total).')
    top = sorted(seen, key=lambda v: v['views'], reverse=True)[:3]
    out.append('Most viewed: ' + '; '.join(f'"{v["title"][:50]}" ({v["views"]}, {v["published"]})' for v in top) + '.')
    watch = [v['avg_watch'] for v in seen if v['avg_watch']]
    if watch:
        out.append(f'Average watch time {mmss(statistics.median(watch))} on a typical Reel.')
    inter = sum(v['interactions'] for v in seen)
    if inter:
        out.append(f'{inter} interactions: {sum(v["likes"] for v in seen)} likes, {sum(v["comments"] for v in seen)} comments, '
                   f'{sum(v["saves"] for v in seen)} saves, {sum(v["shares"] for v in seen)} shares '
                   f'({100 * inter / max(sum(views), 1):.1f} per 100 views).')
    settled = [v for v in seen if v['published'] <= (date.today() - timedelta(days=2)).isoformat()]
    buckets = {}
    for v in settled:
        buckets.setdefault(v['hour_ist'], []).append(v['views'])
    if len(buckets) > 1:
        ranked = sorted(buckets.items(), key=lambda kv: statistics.median(kv[1]), reverse=True)
        out.append('Posting hour (IST) vs views, posts at least 2 days old: ' + ', '.join(f'{hour12(h)} = {statistics.median(b):.0f} median ({len(b)})' for h, b in ranked) + '.')
    return out


def scrub(message):
    """An API message as it may be published: account ids and other long numbers taken out, cut to a line."""
    return re.sub(r'\d{9,}', '<id>', str(message))[:200]


def median(values):
    """Median as a whole number where it is one, else with one decimal; 0 for no values."""
    if not values:
        return 0
    m = statistics.median(values)
    return int(m) if m == int(m) else round(m, 1)


def summary(info, today=None):
    """One account for the dashboard: its posts newest first with the counts that are known (the likes and comments
    of the insights, else the public ones), their totals and medians, and the posting hours. The hours only count
    posts at least 2 days old, like the report: the counts are lifetime, so a post of today has had no time."""
    posts = [{'title': v['title'][:100], 'url': v['permalink'], 'published': v['published'], 'hour': v['hour_ist'],
              'likes': v['likes'] or v['public_likes'], 'comments': v['comments'] or v['public_comments'],
              'views': v['views'], 'reach': v['reach'], 'saves': v['saves'], 'shares': v['shares'], 'watch': v['avg_watch']}
             for v in sorted(info['videos'], key=lambda v: v['published_at'], reverse=True)]
    settled = ((today or date.today()) - timedelta(days=2)).isoformat()
    hours = {}
    for p in posts:
        if p['published'] <= settled:
            hours.setdefault(p['hour'], []).append(p)
    seen = [p['views'] for p in posts if p['views']]
    return {'account': info['account'], 'label': info['label'], 'username': info['username'], 'groups': info['groups'],
            'followers': info['followers'], 'media_count': info['media_count'], 'start': info['start'], 'end': info['end'],
            'insights': not info.get('insights_error'), 'insights_error': scrub(info.get('insights_error', '')),
            'totals': {k: sum(p[k] for p in posts) for k in ('likes', 'comments', 'views', 'reach', 'saves', 'shares')},
            'median': {'likes': median([p['likes'] for p in posts]), 'views': median(seen)},
            'hours': [{'hour': h, 'n': len(b), 'median_likes': median([p['likes'] for p in b]),
                       'median_views': median([p['views'] for p in b if p['views']])} for h, b in sorted(hours.items())],
            'posts': posts}


def markdown(info):
    lines = [f'## @{info["username"]} ({info["label"]}) - {info["start"]} to {info["end"]}',
             f'{info["followers"]} followers, {info["media_count"]} posts. Counts are lifetime per post.', '']
    lines += [f'- {f}' for f in findings(info)]
    lines += ['', '### Posts', '', '| Posted (IST) | Reel | Views | Reach | Likes | Comments | Saves | Shares | Avg watch |', '|---|---|---:|---:|---:|---:|---:|---:|---:|']
    for v in sorted(info['videos'], key=lambda v: v['published_at'], reverse=True):
        at = datetime.fromisoformat(v['published_at'])
        when = at.strftime('%Y-%m-%d ') + f'{(at.hour % 12) or 12}:{at.minute:02d} {"am" if at.hour < 12 else "pm"}'
        title = v['title'][:60].replace('|', '/')
        link = f'[{title}]({v["permalink"]})' if v['permalink'] else title
        likes = v['likes'] or v['public_likes']
        comments = v['comments'] or v['public_comments']
        lines.append(f'| {when} | {link} | {v["views"] or "-"} | {v["reach"] or "-"} | {likes} | {comments} | {v["saves"] or "-"} | {v["shares"] or "-"} | '
                     f'{mmss(v["avg_watch"]) if v["avg_watch"] else "-"} |')
    return '\n'.join(lines) + '\n'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--days', type=int, default=28, help='posts from this many days ending yesterday (0 = every post fetched)')
    ap.add_argument('--videos', type=int, default=30, help='how many of the latest posts to fetch per account')
    ap.add_argument('--group', default='', help='only accounts whose IG_USERn_FOR includes this group')
    ap.add_argument('--out', default='analytics')
    ap.add_argument('--digest', default='', help='also write the accounts in short for the dashboard (notes/instagram.json)')
    a = ap.parse_args()
    accs = [x for x in upload_accounts.accounts()['instagram'] if upload_accounts.allowed(x, a.group)]
    if not accs:
        print('::notice::no Instagram account configured (IG_USERn_ID + IG_USERn_TOKEN): nothing to report')
        return
    host = os.environ.get('IG_GRAPH_HOST', '').strip() or 'graph.facebook.com'
    out = Path(a.out) / 'instagram'
    out.mkdir(parents=True, exist_ok=True)
    parts, short = [], []
    for acc in accs:
        try:
            info = analyse(host, acc, a.days, a.videos)
        except (ApiError, urllib.error.URLError, OSError, KeyError, ValueError) as e:
            print(f"::warning::Instagram account {acc['label']} ({acc['name']}): {e}", file=sys.stderr)
            parts.append(f'## {acc["label"]} ({acc["name"]})\n\nNot reported: {e}\n')
            short.append({'account': acc['name'], 'label': acc['label'], 'groups': sorted(acc.get('for') or []), 'error': scrub(e)})
            continue
        (out / f"{acc['name']}.json").write_text(json.dumps(info, indent=1, ensure_ascii=False), encoding='utf-8')
        parts.append(markdown(info))
        short.append(summary(info))
    if a.digest:
        Path(a.digest).parent.mkdir(parents=True, exist_ok=True)
        Path(a.digest).write_text(json.dumps({'generated': datetime.now(timezone.utc).isoformat(timespec='minutes'), 'days': a.days, 'accounts': short},
                                             indent=1, ensure_ascii=False), encoding='utf-8')
    text = '# Instagram\n\n' + '\n'.join(parts)
    (out / 'report.md').write_text(text, encoding='utf-8')
    print(text)
    if os.environ.get('GITHUB_STEP_SUMMARY'):
        with open(os.environ['GITHUB_STEP_SUMMARY'], 'a', encoding='utf-8') as f:
            f.write(text + '\n')


if __name__ == '__main__':
    main()
