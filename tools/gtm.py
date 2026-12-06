# -*- coding: utf-8 -*-
"""把全站換成標準的 Google Tag Manager 安裝片段（可重複執行）。

用法：
  python tools/gtm.py            # 套用到所有 html
  python tools/gtm.py <file>...  # 只處理指定檔案

會做的事：
  1. 移除舊的混用寫法（async gtm.js + gtag()）
  2. 移除舊的 GTM 片段（避免重複）
  3. 在 </head> 前插入標準 head 片段
  4. 在 <body> 後插入 noscript 片段
"""
import glob
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GTM_ID = 'GTM-TVX7VCGR'

GTM_HEAD = '''<!-- Google Tag Manager -->
<script>(function(w,d,s,l,i){w[l]=w[l]||[];w[l].push({'gtm.start':
new Date().getTime(),event:'gtm.js'});var f=d.getElementsByTagName(s)[0],
j=d.createElement(s),dl=l!='dataLayer'?'&l='+l:'';j.async=true;j.src=
'https://www.googletagmanager.com/gtm.js?id='+i+dl;f.parentNode.insertBefore(j,f);
})(window,document,'script','dataLayer','%s');</script>
<!-- End Google Tag Manager -->''' % GTM_ID

GTM_BODY = '''<!-- Google Tag Manager (noscript) -->
<noscript><iframe src="https://www.googletagmanager.com/ns.html?id=%s"
height="0" width="0" style="display:none;visibility:hidden"></iframe></noscript>
<!-- End Google Tag Manager (noscript) -->''' % GTM_ID

RE_ASYNC = re.compile(r'<script[^>]*src="https://www\.googletagmanager\.com/gtm\.js\?id=%s"[^>]*>\s*</script>\s*' % GTM_ID, re.I)
RE_GTAG = re.compile(r"<script>(?:(?!</script>)[\s\S])*?gtag\('js', new Date\(\)\);[\s\S]*?</script>\s*")
RE_HEAD = re.compile(r'<!-- Google Tag Manager -->[\s\S]*?<!-- End Google Tag Manager -->\s*', re.I)
RE_BODY = re.compile(r'<!-- Google Tag Manager \(noscript\) -->[\s\S]*?<!-- End Google Tag Manager \(noscript\) -->\s*', re.I)


def ensure_gtm(path):
    s = open(path, encoding='utf-8').read()
    orig = s
    s = RE_ASYNC.sub('', s)
    s = RE_GTAG.sub('', s)
    s = RE_HEAD.sub('', s)
    s = RE_BODY.sub('', s)
    if '</head>' not in s or '<body' not in s:
        return False
    s = s.replace('</head>', GTM_HEAD + '\n</head>', 1)
    m = re.search(r'<body[^>]*>', s)
    if not m:
        return False
    s = s[:m.end()] + '\n' + GTM_BODY + s[m.end():]
    if s != orig:
        open(path, 'w', encoding='utf-8').write(s)
        return True
    return False


def main():
    args = sys.argv[1:]
    files = args or sorted(glob.glob(os.path.join(ROOT, '**', '*.html'), recursive=True))
    changed = 0
    for f in files:
        rel = os.path.relpath(f, ROOT).replace('\\', '/')
        if rel.startswith('_'):
            continue
        try:
            if ensure_gtm(f):
                changed += 1
                print('更新', rel)
        except Exception as e:
            print('跳過', rel, e)
    print('完成：%d 頁' % changed)


if __name__ == '__main__':
    main()
