#!/usr/bin/env python3
"""Build news.json snapshot for ipad-mini-hub (text-only Korean news + short body text).

Run by the snapshot GitHub Actions workflow (together with weather_snapshot.py)
every 10 minutes. The iPad mini 1st gen (iOS 8.4.1 Safari) cannot be relied on
to fetch arbitrary news sites directly (old TLS roots, heavy pages), so the hub
reads this same-origin file instead (news.json?t=<5-min bucket>).

Stored per item (plain text only - no images, no HTML):

  title      headline (<= 120 chars)
  source     feed label (연합뉴스 / SBS 뉴스 / ...)
  when       short KST display time: "HH:MM" today, "MM-DD HH:MM" otherwise, "" if no date
  published  ISO-8601 KST timestamp, "" if no date
  url        original article link, normalised to an absolute https:// URL ("" if unusable)
  link       same value as url (kept for older clients / cache records)
  body       clean text summary from the RSS description / summary / content:encoded
             (HTML tags, images and boilerplate removed, <= 600 chars), "" if the feed has none
             (falls back to the article page's meta description when that is available)

Output (v1):
{
  "v": 1,
  "generated": <epoch ms>,
  "source": "rss",
  "items": [ {...}, ... ]
}
"""
import html
import json
import os
import re
import sys
import time
import urllib.parse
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
MAX_BODY = 600
MAX_PAGE_FETCH = 8      # article-page fallbacks per run (only for items without an RSS summary)
PAGE_TIMEOUT = 8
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
CONTENT_ENCODED = '{http://purl.org/rss/1.0/modules/content/}encoded'
TAG_RE = re.compile(r'<[^>]+>')
COMMENT_RE = re.compile(r'<!--.*?-->', re.S)
SCRIPT_STYLE_RE = re.compile(r'<\s*(script|style)\b[^>]*>.*?<\s*/\s*\1\s*>', re.I | re.S)
MEDIA_RE = re.compile(r'<\s*(img|picture|source|iframe|video|audio|svg)\b[^>]*>', re.I)
BLOCK_RE = re.compile(r'<\s*br\s*/?\s*>|<\s*/\s*(p|div|li|h[1-6]|tr|blockquote|figure|figcaption)\s*>', re.I)
META_RE = re.compile(
    r'<meta\b[^>]*(?:property|name)\s*=\s*["\'](?:og:description|description|twitter:description)["\'][^>]*>',
    re.I)
META_CONTENT_RE = re.compile(r'content\s*=\s*("([^"]*)"|\'([^\']*)\')', re.I)

# RSS boilerplate lines that are not article text (copyright, ads, subscribe banners).
BOILER_PATTERNS = [
    re.compile(r'ⓒ'),
    re.compile(r'copyright', re.I),
    re.compile(r'무단\s*전재'),
    re.compile(r'무단전재'),
    re.compile(r'재배포\s*금지'),
    re.compile(r'재배포금지'),
    re.compile(r'RSS\s*피드', re.I),
    re.compile(r'기사\s*제보'),
    re.compile(r'제보\s*(환영|는\s*)/'),
    re.compile(r'^▶'),
    re.compile(r'^☞'),
    re.compile(r'이미지\s*확대'),
    re.compile(r'사진\s*확대'),
    re.compile(r'많이\s*본\s*뉴스'),
    re.compile(r'추천\s*기사'),
    re.compile(r'^광고\b'),
    re.compile(r'^후원\b'),
    re.compile(r'구독\s*(하기|신청|버튼)'),
    re.compile(r'구독하고\s*알림'),
]
SENT_END_RE = re.compile(r'(?:[.!?…]|다\.)\s')


def clean_text(s):
    s = TAG_RE.sub('', s or '')
    s = html.unescape(s)
    s = re.sub(r'\s+', ' ', s).strip()
    return s


def is_boiler(text):
    if len(text) < 2:
        return True
    for rx in BOILER_PATTERNS:
        if rx.search(text):
            return True
    return False


def clean_body(raw):
    """Turn an RSS description / content:encoded HTML blob into plain summary text."""
    s = raw or ''
    s = COMMENT_RE.sub(' ', s)
    s = SCRIPT_STYLE_RE.sub(' ', s)
    s = MEDIA_RE.sub(' ', s)
    s = BLOCK_RE.sub('\n', s)
    s = TAG_RE.sub(' ', s)
    s = html.unescape(s)
    s = s.replace('\xa0', ' ').replace('\u200b', '').replace('\ufeff', '')
    lines = []
    for line in s.split('\n'):
        line = re.sub(r'\s+', ' ', line).strip()
        if not line or is_boiler(line):
            continue
        lines.append(line)
    text = re.sub(r'\s+', ' ', ' '.join(lines)).strip()
    if len(text) > MAX_BODY:
        cut = text[:MAX_BODY]
        m = None
        for hit in SENT_END_RE.finditer(cut):
            m = hit
        if m and m.end() >= MAX_BODY // 2:
            cut = cut[:m.end()].strip()
        else:
            cut = cut[:MAX_BODY - 1].rstrip() + '…'
        text = cut
    return text


def normalize_link(raw, base=''):
    """Return an absolute https:// URL, or '' when the link is unusable."""
    s = (raw or '').strip()
    if not s:
        return ''
    s = html.unescape(s)
    if s.startswith('//'):
        s = 'https:' + s
    elif base:
        try:
            s = urllib.parse.urljoin(base, s)
        except Exception:
            pass
    if s.lower().startswith('http://'):
        s = 'https://' + s[7:]
    if not re.match(r'^https://', s, re.I):
        return ''
    if len(s) > 600 or re.search(r'\s', s):
        return ''
    if not re.match(r'^https://[A-Za-z0-9.-]+\.[A-Za-z]{2,}(:\d+)?(/|$)', s):
        return ''
    return s


# Backwards-compatible alias (older callers imported clean_link).
def clean_link(s, base=''):
    return normalize_link(s, base)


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


def fetch(url, timeout=TIMEOUT):
    req = urllib.request.Request(url, headers={
        'User-Agent': UA,
        'Accept': 'application/rss+xml, application/xml, text/xml;q=0.9, */*;q=0.5',
    })
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def feed_body(it):
    """Best plain-text summary from the item's RSS text fields ('' if none)."""
    best = ''
    for tag in ('description', 'summary', CONTENT_ENCODED, 'content'):
        raw = it.findtext(tag)
        if not raw:
            continue
        text = clean_body(raw)
        if len(text) > len(best):
            best = text
    return best


def page_description(url):
    """Fallback for feeds whose RSS has no text: the article page's meta description."""
    try:
        data = fetch(url, timeout=PAGE_TIMEOUT)
    except Exception:
        return ''
    head = data[:200000].decode('utf-8', 'replace')
    for m in META_RE.finditer(head):
        cm = META_CONTENT_RE.search(m.group(0))
        if not cm:
            continue
        val = cm.group(2) if cm.group(2) is not None else cm.group(3)
        val = clean_body(html.unescape(val or ''))
        if val and not val.lower().startswith('http'):
            return val[:MAX_BODY]
    return ''


def parse_feed(label, url, now):
    """Return a list of raw items (feed order) from one RSS feed."""
    root = ET.fromstring(fetch(url))
    ch = root.find('channel')
    if ch is None:
        return []
    base = normalize_link(ch.findtext('link')) or url
    out = []
    for idx, it in enumerate(ch.findall('item')):
        title = clean_text(it.findtext('title'))
        link = normalize_link(it.findtext('link'), base)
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
            'body': feed_body(it),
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

    # Feeds that only carry an image in <description> (e.g. 한겨레) have no RSS text:
    # try the article page's meta description for a few of them.
    fetched = 0
    for it in picked:
        if it['body'] or fetched >= MAX_PAGE_FETCH:
            continue
        fetched += 1
        desc = page_description(it['link'])
        if desc:
            it['body'] = desc
            print('  page description: %-8s %s' % (it['source'], it['link'][:70]))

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
            'url': it['link'],
            'link': it['link'],
            'body': it['body'],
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
    size = os.path.getsize(out_path)
    n_body = sum(1 for it in items if it.get('body'))
    print('wrote', out_path, '(%d items from %d feeds, %d bytes, %d with body)' % (
        len(items), ok_feeds, size, n_body))
    for it in items[:5]:
        print('  -', it['source'], it['when'], it['title'][:50], it['link'])
    return 0


if __name__ == '__main__':
    sys.exit(main())
