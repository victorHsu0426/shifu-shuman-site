# -*- coding: utf-8 -*-
"""從公開 Google 行事曆（ICS）產生「近期活動」卡片，寫回 dharma-events.html。

用法：python tools/build_event_cards.py
特性：
  - 只列今天以後的活動
  - 同一天若一場活動的時間完全包含另一場，只留較長的那場（避免重複）
  - 每張卡片附「加到我的 Google 行事曆」連結（Google 日曆 TEMPLATE）
"""
import html
import os
import re
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGE = os.path.join(ROOT, 'dharma-events.html')
PAGES = [PAGE, os.path.join(ROOT, 'index.html')]
CID = 'fec3f8cbdd53c18c7491e976513039b98101574190a9e74c7249749249cd0470@group.calendar.google.com'
URL = 'https://calendar.google.com/calendar/ical/%s/public/basic.ics' % CID
TW = timezone(timedelta(hours=8))
WEEK = ['週一', '週二', '週三', '週四', '週五', '週六', '週日']
MAX_EVENTS = 8
HOME_MAX = 4


def unfold(s):
    return re.sub(r'\r?\n[ \t]', '', s)


def field(ev, key):
    m = re.search(r'^' + key + r'([^:]*):(.*)$', ev, re.M)
    return (m.group(1), m.group(2)) if m else (None, None)


def parse_dt(params, value):
    if params and 'VALUE=DATE' in params:
        return datetime.strptime(value.strip(), '%Y%m%d').replace(tzinfo=TW), True
    value = value.strip()
    if value.endswith('Z'):
        return datetime.strptime(value, '%Y%m%dT%H%M%SZ').replace(tzinfo=timezone.utc), False
    return datetime.strptime(value, '%Y%m%dT%H%M%S').replace(tzinfo=TW), False


def fetch_events():
    raw = urllib.request.urlopen(
        urllib.request.Request(URL, headers={'User-Agent': 'Mozilla/5.0'}), timeout=30
    ).read().decode('utf-8', 'ignore')
    raw = unfold(raw)
    now = datetime.now(TW)
    out = []
    for ev in re.findall(r'BEGIN:VEVENT(.*?)END:VEVENT', raw, re.S):
        p, v = field(ev, 'DTSTART')
        if not v:
            continue
        start, allday = parse_dt(p, v)
        p2, v2 = field(ev, 'DTEND')
        end = parse_dt(p2, v2)[0] if v2 else (start + timedelta(days=1) if allday else start)
        if end < now - timedelta(hours=6):
            continue
        _, summary = field(ev, 'SUMMARY')
        _, loc = field(ev, 'LOCATION')
        _, desc = field(ev, 'DESCRIPTION')
        out.append({
            'start': start, 'end': end, 'allday': allday,
            'summary': (summary or '').strip(),
            'loc': (loc or '').replace('\\,', ',').replace('\\n', ' ').strip(),
            'desc': (desc or '').replace('\\n', '\n').replace('\\,', ',').strip(),
        })
    return out


def dedupe(events):
    """同一天，若某活動時間完全被另一場涵蓋，移除較短者。"""
    keep = []
    for a in events:
        drop = False
        for b in events:
            if a is b:
                continue
            if a['start'].date() != b['start'].date():
                continue
            if b['start'] <= a['start'] and b['end'] >= a['end'] and (b['end'] - b['start']) > (a['end'] - a['start']):
                drop = True
                break
        if not drop:
            keep.append(a)
    return keep


def gcal_link(e):
    if e['allday']:
        dates = '%s/%s' % (e['start'].strftime('%Y%m%d'), e['end'].strftime('%Y%m%d'))
    else:
        s = e['start'].astimezone(timezone.utc).strftime('%Y%m%dT%H%M%SZ')
        t = e['end'].astimezone(timezone.utc).strftime('%Y%m%dT%H%M%SZ')
        dates = '%s/%s' % (s, t)
    params = {
        'action': 'TEMPLATE',
        'text': e['summary'],
        'dates': dates,
        'details': e['desc'][:800],
        'location': e['loc'],
        'ctz': 'Asia/Taipei',
    }
    return 'https://calendar.google.com/calendar/render?' + urllib.parse.urlencode(params)


def fmt_time(e):
    if e['allday']:
        return '全天'
    s, t = e['start'].astimezone(TW), e['end'].astimezone(TW)
    if s.date() != t.date():
        return '%s–%s' % (s.strftime('%m/%d %H:%M'), t.strftime('%m/%d %H:%M'))
    return '%s–%s' % (s.strftime('%H:%M'), t.strftime('%H:%M'))


def clean_loc(s):
    s = re.sub(r'\s+', ' ', s).strip()
    s = re.sub(r'號號$', '號', s)
    return s


def build_cards(events, limit=MAX_EVENTS):
    events = sorted(events, key=lambda e: e['start'])[:limit]
    if not events:
        return '<p class="meta">目前沒有近期活動。</p>'
    cards = []
    for e in events:
        d = e['start'].astimezone(TW)
        desc = re.sub(r'\s+', ' ', e['desc']).strip()
        desc = html.unescape(re.sub(r'<[^>]+>', ' ', desc))
        desc = re.sub(r'\s+', ' ', desc).strip()
        if len(desc) > 90:
            desc = desc[:90] + '…'
        loc = clean_loc(e['loc'])
        cards.append(
            '<article class="ev-card">'
            '<div class="ev-date"><span class="m">%d月</span><span class="d">%d</span><span class="w">%s</span></div>'
            '<div class="ev-body"><h3>%s</h3>'
            '<p class="ev-time">%s</p>'
            '%s'
            '%s'
            '<div class="ev-actions"><a class="btn solid" href="%s" target="_blank" rel="noopener">加到我的 Google 行事曆</a></div>'
            '</div></article>' % (
                d.month, d.day, WEEK[d.weekday()],
                html.escape(e['summary']),
                html.escape(fmt_time(e)),
                '<p class="ev-loc">%s</p>' % html.escape(loc) if loc else '',
                '<p class="ev-desc">%s</p>' % html.escape(desc) if desc else '',
                html.escape(gcal_link(e)),
            )
        )
    return '<div class="ev-grid">' + ''.join(cards) + '</div>'


def main():
    events = dedupe(fetch_events())
    block_all = build_cards(events, MAX_EVENTS)
    block_home = build_cards(events, HOME_MAX)
    for page in PAGES:
        s = open(page, encoding='utf-8').read()
        if '<!-- EVENTS:START -->' not in s:
            print('跳過（沒有標記）：', os.path.basename(page))
            continue
        block = block_home if os.path.basename(page) == 'index.html' else block_all
        s = re.sub(r'<!-- EVENTS:START -->.*?<!-- EVENTS:END -->',
                   '<!-- EVENTS:START -->\n' + block + '\n<!-- EVENTS:END -->', s, flags=re.S)
        open(page, 'w', encoding='utf-8').write(s)
        print('已更新', os.path.basename(page), '（%d 場）' % block.count('ev-card'))
    print('行事曆共 %d 場；首頁顯示 %d 場' % (min(len(events), MAX_EVENTS), min(len(events), HOME_MAX)))


if __name__ == '__main__':
    main()
