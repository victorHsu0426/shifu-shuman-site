# -*- coding: utf-8 -*-
"""建立全站搜尋索引 search-index.json

來源：
  1. 網站上的 HTML 頁面（標題、描述、各級標題）
  2. dharma-ask.json（511 筆法語問心題庫）
  3. shorts.json（短開示影片）

重新產生：python tools/build_search_index.py
"""
import glob
import html as htmllib
import json
import os
import re
from urllib.parse import quote

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = 'https://shifu-shuman.org/'

# 舊版或重複頁面，不進搜尋；尚未上線的樣板頁也先排除
SKIP_FILES = {'404.html', 'faxun.html', 'jiane.html', 'juejian.html', 'juelv.html', 'jueyin.html'}
SKIP_REL = {'talks/FHAU5TBOLxo.html', 'talks/8zmfVFPv6X0.html', 'platform-sutra.html'}
SKIP_RE = re.compile(r'-LAPTOP-[A-Z0-9]+\.(html|md)$|\.sync-conflict', re.I)

CATEGORY = {
    'index.html': '首頁',
    'about-me.html': '見額法師',
    'books.html': '出版著作',
    'dharma-talks.html': '佛法覺音',
    'dharma-events.html': '法訊',
    'platform-sutra.html': '六祖壇經',
    'pilgrimage.html': '菩薩覺旅',
    'ask.html': '法語問心',
    'chat.html': '與師父對話',
    'faq.html': '菩提覺見',
    'shorts.html': '短開示',
    'wallpaper.html': '法語桌布',
    'english.html': 'English',
    'privacy.html': '隱私權',
}


def strip_tags(s):
    s = re.sub(r'<(script|style)\b.*?</\1>', ' ', s, flags=re.S | re.I)
    s = re.sub(r'<[^>]+>', ' ', s)
    s = htmllib.unescape(s)
    return re.sub(r'\s+', ' ', s).strip()


def clean_title(t):
    t = strip_tags(t or '')
    t = re.sub(r'[｜|]\s*殊曼讀心.*$', '', t).strip()
    t = re.sub(r'[｜|]\s*殊曼覺文.*$', '', t).strip()
    t = re.sub(r'\s*[・·]\s*殊曼(讀心|覺文)$', '', t).strip()
    return t


def category_of(rel):
    rel = rel.replace('\\', '/')
    FIXED = {
        'talks/index.html': '單集導讀',
        'talks/fahua.html': '法華經全景',
        'talks/tiantai.html': '天台宗五時八教',
        'talks/liuzu.html': '六祖壇經',
    }
    if rel in FIXED:
        return FIXED[rel]
    if rel.startswith('articles/'):
        return '殊曼覺文'
    if rel.startswith('platform-sutra/'):
        return '六祖壇經'
    if rel.startswith('talks/'):
        return '法華經全景'
    return CATEGORY.get(rel, '網站頁面')


def page_entry(path, rel):
    s = open(path, encoding='utf-8').read()
    m = re.search(r'<title>(.*?)</title>', s, re.S | re.I)
    title = clean_title(m.group(1)) if m else rel
    md = re.search(r'<meta\s+name="description"\s+content="([^"]*)"', s, re.I)
    desc = strip_tags(md.group(1)) if md else ''
    cat = category_of(rel)
    if rel.replace('\\', '/').startswith('talks/'):
        mc = re.search(r'<p class="talk-series">(.*?)｜', s)
        if mc:
            cat = strip_tags(mc.group(1))
    heads = re.findall(r'<h[12][^>]*>(.*?)</h[12]>', s, re.S | re.I)
    heads = [strip_tags(h) for h in heads[:6]]
    if not desc:
        ps = re.findall(r'<p[^>]*>(.*?)</p>', s, re.S | re.I)
        desc = next((strip_tags(p) for p in ps if len(strip_tags(p)) > 20), '')
    desc = desc[:110]
    return {
        't': title,
        'u': rel.replace('\\', '/'),
        'd': desc,
        'c': cat,
        'k': ' '.join(heads)[:240],
    }


def clean_ask_title(t):
    t = strip_tags(t or '')
    t = re.sub(r'#\S+', ' ', t)                 # 去掉 hashtag
    t = re.sub(r'[（(]\s*見額法師[^）)]*[）)]', ' ', t)
    t = re.sub(r'[\U0001F000-\U0001FAFF\u2600-\u27BF]+', ' ', t)  # emoji
    t = re.sub(r'\s+', ' ', t).strip(' ，。、|｜')
    return t


def main():
    out = []
    seen = set()

    for path in sorted(glob.glob(os.path.join(ROOT, '**', '*.html'), recursive=True)):
        rel = os.path.relpath(path, ROOT)
        base = os.path.basename(rel)
        rel_key = rel.replace('\\', '/')
        if base in SKIP_FILES or rel_key in SKIP_REL or SKIP_RE.search(rel):
            continue
        try:
            e = page_entry(path, rel)
        except Exception as exc:
            print('跳過 %s：%s' % (rel, exc))
            continue
        key = (e['t'], e['u'])
        if key in seen:
            continue
        seen.add(key)
        out.append(e)

    # 法語問心題庫
    ask_path = os.path.join(ROOT, 'dharma-ask.json')
    if os.path.exists(ask_path):
        for it in json.load(open(ask_path, encoding='utf-8')):
            t = clean_ask_title(it.get('title'))
            if not t:
                continue
            d = re.sub(r'\s+', ' ', strip_tags(it.get('desc') or ''))[:60]
            key = (t, 'ask.html')
            if key in seen:
                continue
            seen.add(key)
            out.append({
                't': t,
                'u': 'ask.html?q=' + quote(t),
                'd': d,
                'c': '法語問心',
                'k': ' '.join(it.get('cats') or []),
            })

    # 短開示影片
    shorts_path = os.path.join(ROOT, 'shorts.json')
    if os.path.exists(shorts_path):
        for it in json.load(open(shorts_path, encoding='utf-8')):
            name = it.get('name') or ''
            name = re.sub(r'\.mp4$', '', name, flags=re.I)
            t = clean_ask_title(name)
            if not t:
                continue
            key = (t, 'shorts.html')
            if key in seen:
                continue
            seen.add(key)
            out.append({
                't': t,
                'u': 'shorts.html',
                'd': '見額法師短開示影片',
                'c': '短開示',
                'k': '影片 開示 短影音',
            })

    dst = os.path.join(ROOT, 'search-index.json')
    with open(dst, 'w', encoding='utf-8') as f:
        json.dump(out, f, ensure_ascii=False, separators=(',', ':'))
    size = os.path.getsize(dst)
    print('寫入 %s：%d 筆、%.0f KB' % (os.path.basename(dst), len(out), size / 1024.0))
    from collections import Counter
    print('分類：', dict(Counter(x['c'] for x in out)))


if __name__ == '__main__':
    main()
