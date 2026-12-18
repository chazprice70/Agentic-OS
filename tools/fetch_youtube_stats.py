#!/usr/bin/env python3
"""Fetch The Survivor's Tavern channel stats into stats.json for the Analytics screen.

Runs in the scheduled GitHub Action (.github/workflows/youtube-stats.yml) or by hand.
Credentials come only from the environment, never from the repo:
  YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN
Or pass --token-dir with client_secret.json + youtube.token.json (Yutu's files).

Views, likes and comments come from the YouTube Data API. Watch time, average view
duration and subscribers gained per Short come from the YouTube Analytics API, which
needs the yt-analytics.readonly scope; without it those fields are left out.
"""
import argparse, datetime as dt, json, os, sys, urllib.error, urllib.parse, urllib.request

API = 'https://www.googleapis.com/youtube/v3/'
ANALYTICS = 'https://youtubeanalytics.googleapis.com/v2/reports'


def creds(token_dir):
    if token_dir:
        s = json.load(open(os.path.join(token_dir, 'client_secret.json')))
        s = s.get('web') or s.get('installed') or next(iter(s.values()))
        t = json.load(open(os.path.join(token_dir, 'youtube.token.json')))
        return s['client_id'], s['client_secret'], t['refresh_token']
    try:
        return os.environ['YT_CLIENT_ID'], os.environ['YT_CLIENT_SECRET'], os.environ['YT_REFRESH_TOKEN']
    except KeyError as e:
        sys.exit(f'missing {e.args[0]}: set the YT_* secrets or pass --token-dir')


def access_token(cid, secret, refresh):
    body = urllib.parse.urlencode({'client_id': cid, 'client_secret': secret,
                                   'refresh_token': refresh, 'grant_type': 'refresh_token'}).encode()
    r = json.load(urllib.request.urlopen('https://oauth2.googleapis.com/token', body))
    return r['access_token'], r.get('scope', '')


def get(url, token, **params):
    req = urllib.request.Request(url + '?' + urllib.parse.urlencode(params),
                                 headers={'Authorization': 'Bearer ' + token})
    return json.load(urllib.request.urlopen(req))


def iso_secs(d):
    """PT1M5S -> 65"""
    n, total = '', 0
    for c in d.replace('PT', ''):
        if c.isdigit():
            n += c
        else:
            total += int(n or 0) * {'H': 3600, 'M': 60, 'S': 1}.get(c, 0)
            n = ''
    return total


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--token-dir')
    ap.add_argument('--out', default='stats.json')
    a = ap.parse_args()
    tok, scope = access_token(*creds(a.token_dir))

    ch = get(API + 'channels', tok, part='snippet,statistics,contentDetails', mine='true')['items'][0]
    uploads = ch['contentDetails']['relatedPlaylists']['uploads']
    ids, page = [], None
    while True:
        p = dict(part='contentDetails', playlistId=uploads, maxResults=50)
        if page:
            p['pageToken'] = page
        r = get(API + 'playlistItems', tok, **p)
        ids += [i['contentDetails']['videoId'] for i in r.get('items', [])]
        page = r.get('nextPageToken')
        if not page:
            break

    videos = []
    for i in range(0, len(ids), 50):
        r = get(API + 'videos', tok, part='snippet,statistics,contentDetails,status', id=','.join(ids[i:i + 50]))
        for v in r.get('items', []):
            s = v.get('statistics', {})
            videos.append({
                'id': v['id'], 'title': v['snippet']['title'],
                'published': v['snippet'].get('publishedAt', ''),
                'privacy': v['status'].get('privacyStatus', ''),
                'seconds': iso_secs(v['contentDetails'].get('duration', 'PT0S')),
                'views': int(s.get('viewCount', 0)), 'likes': int(s.get('likeCount', 0)),
                'comments': int(s.get('commentCount', 0)),
            })

    analytics = 'yt-analytics.readonly' in scope or 'yt-analytics' in scope
    if analytics and videos:
        try:
            start = min(v['published'][:10] for v in videos if v['published']) or '2026-01-01'
            r = get(ANALYTICS, tok, ids='channel==MINE', startDate=start, endDate=dt.date.today().isoformat(),
                    metrics='views,estimatedMinutesWatched,averageViewDuration,subscribersGained',
                    dimensions='video', maxResults=200, sort='-views')
            rows = {row[0]: row[1:] for row in r.get('rows', [])}
            for v in videos:
                if v['id'] in rows:
                    _, mins, avg, subs = rows[v['id']]
                    v.update(watchMinutes=round(mins, 1), avgViewSeconds=int(avg), subsGained=int(subs))
        except urllib.error.HTTPError as e:
            print('analytics skipped:', e.code, e.read()[:200], file=sys.stderr)
            analytics = False

    videos.sort(key=lambda v: v['published'], reverse=True)
    cs = ch['statistics']
    out = {
        'updated': dt.datetime.now(dt.timezone.utc).strftime('%Y-%m-%dT%H:%MZ'),
        'channel': {'id': ch['id'], 'title': ch['snippet']['title'],
                    'handle': ch['snippet'].get('customUrl', ''),
                    'subscribers': int(cs.get('subscriberCount', 0)),
                    'views': int(cs.get('viewCount', 0)), 'videos': int(cs.get('videoCount', 0))},
        'analytics': analytics,
        'videos': videos,
    }
    with open(a.out, 'w') as f:
        json.dump(out, f, indent=1, ensure_ascii=False)
        f.write('\n')
    print(f"{out['channel']['title']}: {len(videos)} videos, {out['channel']['subscribers']} subs, analytics={analytics}")


if __name__ == '__main__':
    main()
