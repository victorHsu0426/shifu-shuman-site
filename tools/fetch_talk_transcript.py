# -*- coding: utf-8 -*-
"""抓取 YouTube 上傳的 zh-Hant 字幕，快取到 _talk_cache/<id>.json。

用法：python tools/fetch_talk_transcript.py <videoId> [<videoId> ...]
"""
import json
import os
import sys

from youtube_transcript_api import YouTubeTranscriptApi as A

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE = os.path.join(ROOT, '_talk_cache')


def fetch(vid):
    os.makedirs(CACHE, exist_ok=True)
    p = os.path.join(CACHE, vid + '.json')
    if os.path.exists(p):
        return json.load(open(p, encoding='utf-8'))
    t = A().fetch(vid, languages=['zh-Hant', 'zh-Hans'])
    lines = []
    for s in t.snippets:
        x = (s.text or '').strip()
        if x:
            lines.append({'t': round(float(s.start), 2), 'x': x})
    json.dump(lines, open(p, 'w', encoding='utf-8'), ensure_ascii=False)
    return lines


if __name__ == '__main__':
    for vid in sys.argv[1:]:
        lines = fetch(vid)
        chars = sum(len(l['x']) for l in lines)
        print('%s：%d 段、%d 字' % (vid, len(lines), chars))
