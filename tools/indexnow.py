#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""IndexNow：把網站更新即時通知 Bing／Yandex 等搜尋引擎。

用法：
  python tools/indexnow.py                  # 送出 sitemap 全部網址
  python tools/indexnow.py --recent 10      # 只送最新的 N 個（依 sitemap 順序）
  python tools/indexnow.py --url https://shifu-shuman.org/articles/anxiety.html
"""
import argparse
import json
import os
import re
import sys
import urllib.error
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KEY_FILE = 'indexnow-key.txt'
HOST = 'shifu-shuman.org'
ENDPOINT = 'https://api.indexnow.org/indexnow'


def read_key():
    p = os.path.join(ROOT, KEY_FILE)
    if not os.path.exists(p):
        sys.exit('找不到 %s' % KEY_FILE)
    return open(p, encoding='utf-8').read().strip()


def sitemap_urls():
    s = open(os.path.join(ROOT, 'sitemap.xml'), encoding='utf-8').read()
    return re.findall(r'<loc>(.*?)</loc>', s)


def submit(urls):
    key = read_key()
    payload = {
        'host': HOST,
        'key': key,
        'keyLocation': 'https://%s/%s' % (HOST, KEY_FILE),
        'urlList': urls[:10000],
    }
    req = urllib.request.Request(ENDPOINT, data=json.dumps(payload).encode(),
                                 method='POST')
    req.add_header('Content-Type', 'application/json; charset=utf-8')
    req.add_header('User-Agent', 'shuman-indexnow/1.0')
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            print('HTTP %s：已送出 %d 個網址' % (r.status, len(payload['urlList'])))
            return 0
    except urllib.error.HTTPError as e:
        body = e.read().decode('utf-8', 'replace')[:300]
        print('HTTP %s：%s' % (e.code, body))
        if e.code == 403:
            print('提示：確認 key 檔已部署到 https://%s/%s 並可讀取。' % (HOST, KEY_FILE))
        return 1


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--url', action='append', default=[])
    ap.add_argument('--recent', type=int, default=0)
    args = ap.parse_args()

    if args.url:
        urls = args.url
    else:
        urls = sitemap_urls()
        if args.recent:
            urls = urls[-args.recent:]

    print('準備送出 %d 個網址' % len(urls))
    return submit(urls)


if __name__ == '__main__':
    sys.exit(main())
