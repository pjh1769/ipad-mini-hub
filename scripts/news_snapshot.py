#!/usr/bin/env python3
"""Build news.json snapshot for ipad-mini-hub (text-only Korean news).

Run by the snapshot GitHub Actions workflow (together with weather_snapshot.py)
every 10 minutes. The iPad mini 1st gen (iOS 8.4.1 Safari) cannot be relied on
to fetch arbitrary news sites directly (old TLS roots, heavy pages), so the hub
reads this same-origin file instead (news.json?t=<5-min bucket>).

Only plain text fields are stored: title, source, time, original link.
No images, no article body, no HTML.

Output (v1):
{
  "v": 1,
  "generated": <epoch ms>,
  "source": "rss",
  "items": [
    {"title": "…", "source": "연합뉴스", "when": "16:53",
     "published": "2026-12-27T16:53:12+09:00", "link": "https://…"},
    …
  ]
}
`when` is a short KST display string: "HH:MM" for today, "MM-DD HH:MM" otherwise
(empty string when the feed gives no date).
"""
import html
import json
import os
import re
import sys
import time
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime

KST = timezone(timedelta(hours=9))
UA = 'Mozilla/5.0 (compatible; ipad-mini-hub-news-snapshot/1.0; +https://pjh1769.github.io/ipad-mini-hub/)'
TIMEOUT = 20
MAX_ITEMS = 30
MAX_PER_SOURCE = 4
MAX_TITLE = 120
FRESH_MS = 55 * 60 * 1000  # rewrite (heartbeat) at least hourly even if items are unchanged

# (source label, RSS url). Every feed is optional: a failing feed is skipped.
FEEDS = [
    ('연합뉴스', 'https://www.yna.co.kr/rss/news.xml'),
    ('연합뉴스', 'https://www.yna.co.kr/rss/politics.xml'),
    ('연합뉴스', 'https://www.yna.co.kr/rss/economy.xml'),
    ('SBS 뉴스', 'https://news.sbs.co.kr/news/SectionRssFeed.do?sectionId=01&plink=RSSREADER'),
    ('SBS 뉴스', 'https://news.sbs.co.kr/news/SectionRssFeed.do?sectionId=02&plink=RSSREADER'),
    ('SBS 뉴스', 'https://news.sbs.co.kr/news/SectionRssFeed.do?sectionId=03&plink=RSSREADER'),
    ('한겨레', 'https://www.hani.co.kr/rss/'),
    ('경향신문', 'https://www.khan.co.kr/rss/rssdata/total_news.xml'),
    ('조선일보', 'https://www.chosun.com/arc/outboundfeeds/rss/?outputType=xml'),
    ('매일경제', 'https://www.mk.co.kr/rss/30000001/'),
    ('노컷뉴스', 'https://rss.nocutnews.co.kr/nocutnews.xml'),
    ('오마이뉴스', 'https://rss.ohmynews.com/rss/ohmynews.xml'),
    ('BBC 코리아', 'https://feeds.bbci.co.uk/korean/rss.xml'),
]

DC_DATE = '{http://purl.org/dc/elements/1.1/}date'
TAG_RE = re.compile(r'<[^>]+>')


def clean_text(s):
    s = TAG_RE.sub('', s or '')
    s = html.unescape(s)
    s = re.sub(r'\s+', ' ', s).strip()
    return s


def clean_link(s):
    s = (s or '').strip()
    if not re.match(r'^https?://', s, re.I):
        return ''
    if len(s) > 600 or re.search(r'\s', s):
        return ''
    return s


def parse_dt(s, now):
    s = (s or '').strip()
    if not s:
        return None
    # Some feeds write "+09:00" instead of RFC 822's "+0900" (parsedate_to_datetime
    # mis-reads the colon form as UTC), so normalise the numeric offset first.
    rfc = re.sub(r'([+-]\d{2}):(\d{2})\s*$', r'\1\2', s)
    dt = None
    try:
        dt = parsedate_to_datetime(rfc)
        if dt is not None and dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
    except Exception:
        dt = None
    if dt is None:
        try:
            dt = datetime.fromisoformat(s.replace('Z', '+00:00'))
            if dt.tzinfo is None:
                dt = dt.replace(tzinfo=KST)
        except Exception:
            return None
    # Some Korean feeds stamp local (KST) wall-clock time with "GMT"/"+0000",
    # which would put the item hours in the future. If the parsed time is more
    # than an hour ahead of now, read the wall clock as KST instead.
    if dt > now + timedelta(hours=1):
        dt = dt.replace(tzinfo=None).replace(tzinfo=KST)
    return dt


def fetch(url):
    req = urllib.request.Request(url, headers={
        'User-Agent': UA,
        'Accept': 'application/rss+xml, application/xml, text/xml;q=0.9, */*;q=0.5',
    })
    with urllib.request.urlopen(req, timeout=TIMEOUT) as r:
        return r.read()


def parse_feed(label, url, now):
    """Return a list of raw items (feed order) from one RSS feed."""
    root = ET.fromstring(fetch(url))
    ch = root.find('channel')
    if ch is None:
        return []
    out = []
    for idx, it in enumerate(ch.findall('item')):
        title = clean_text(it.findtext('title'))
        link = clean_link(it.findtext('link'))
        if not title or not link:
            continue
        if len(title) > MAX_TITLE:
            title = title[:MAX_TITLE - 1].rstrip() + '…'
        dt = parse_dt(it.findtext('pubDate') or it.findtext(DC_DATE), now)
        # Items without a date keep feed order (newest first) by a tiny offset.
        sort_dt = dt if dt is not None else (now - timedelta(seconds=idx + 1))
        out.append({
            'title': title,
            'source': label,
            'link': link,
            'dt': dt,
            'sort_dt': sort_dt,
            'feed_order': idx,
        })
    return out


def build(now):
    all_items = []
    ok_feeds = 0
    for label, url in FEEDS:
        try:
            items = parse_feed(label, url, now)
            ok_feeds += 1
            all_items.extend(items)
            print('feed ok: %-8s %3d items  %s' % (label, len(items), url))
        except Exception as e:
            print('feed FAIL: %-8s %s (%r)' % (label, url, e))

    all_items.sort(key=lambda x: (-x['sort_dt'].timestamp(), x['feed_order']))

    seen_links = set()
    seen_titles = set()
    per_source = {}
    picked = []
    for it in all_items:
        src = it['source']
        if per_source.get(src, 0) >= MAX_PER_SOURCE:
            continue
        lk = it['link'].split('#')[0]
        tk = re.sub(r'[\s"\'“”‘’·…,.!?]', '', it['title']).lower()
        if lk in seen_links or (tk and tk in seen_titles):
            continue
        seen_links.add(lk)
        seen_titles.add(tk)
        per_source[src] = per_source.get(src, 0) + 1
        picked.append(it)
        if len(picked) >= MAX_ITEMS:
            break

    today = now.astimezone(KST).date()
    out = []
    for it in picked:
        when = ''
        published = ''
        if it['dt'] is not None:
            k = it['dt'].astimezone(KST)
            published = k.isoformat(timespec='seconds')
            when = k.strftime('%H:%M') if k.date() == today else k.strftime('%m-%d %H:%M')
        out.append({
            'title': it['title'],
            'source': it['source'],
            'when': when,
            'published': published,
            'link': it['link'],
        })
    return out, ok_feeds


def main():
    out_path = sys.argv[1] if len(sys.argv) > 1 else 'news.json'
    now = datetime.now(timezone.utc)
    now_ms = int(time.time() * 1000)
    items, ok_feeds = build(now)
    if ok_feeds == 0 or not items:
        print('ERROR: no feed could be fetched / no items - keeping previous file')
        return 1

    prev = None
    try:
        with open(out_path, encoding='utf-8') as f:
            prev = json.load(f)
    except Exception:
        prev = None
    if (
        isinstance(prev, dict)
        and prev.get('items') == items
        and isinstance(prev.get('generated'), int)
        and now_ms - prev['generated'] < FRESH_MS
    ):
        print('unchanged and fresh (<55 min): keep previous file, no write')
        return 0

    doc = {'v': 1, 'generated': now_ms, 'source': 'rss', 'items': items}
    tmp = out_path + '.tmp'
    with open(tmp, 'w', encoding='utf-8') as f:
        json.dump(doc, f, ensure_ascii=False, separators=(',', ':'))
        f.write('\n')
    os.replace(tmp, out_path)
    print('wrote', out_path, '(%d items from %d feeds)' % (len(items), ok_feeds))
    for it in items[:5]:
        print('  -', it['source'], it['when'], it['title'][:50], it['link'])
    return 0


if __name__ == '__main__':
    sys.exit(main())
