# -*- coding: utf-8 -*-
"""从正式版派生网页体验版；同步 PWA。"""
import hashlib, io, os, re, shutil, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))  # 仓库根目录
SRC = os.path.join(ROOT, "source", "app", "有数-撸货记账.html")
WEB = os.path.join(ROOT, "demo", "index.html")
PWA = None  # 仓库内不再维护 PWA 副本

WM_CSS = """
.watermark-layer{position:fixed;inset:0;z-index:9999;pointer-events:none;
  background-repeat:repeat;background-size:260px 160px;opacity:.13;
  background-image:url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='260' height='160'><text x='10' y='85' font-size='26' font-family='sans-serif' fill='%23dc2626' transform='rotate(-25 10 85)'>在线版不会保存数据</text></svg>")}
"""

with io.open(SRC, "r", encoding="utf-8") as f:
    html = f.read()

orig_len = len(html)

# 1) 标题
old_title = "<title>有数 · 撸货记账</title>"
new_title = "<title>有数 · 撸货记账（网页体验版）</title>"
assert html.count(old_title) == 1, "标题锚点数量异常: %d" % html.count(old_title)
html = html.replace(old_title, new_title)

# 2) 水印 CSS：插到第一个 </style> 之前
idx = html.find("</style>")
assert idx > 0
html = html[:idx] + WM_CSS + html[idx:]

# 3) 水印层：<body> 后
assert html.count("<body>") == 1, "body 锚点数量异常"
html = html.replace("<body>", '<body><div class="watermark-layer" aria-hidden="true"></div>')

with io.open(WEB, "w", encoding="utf-8", newline="\n") as f:
    f.write(html)

# 网页体验版直接输出到 demo/index.html

def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()

print("source : %s  %d bytes  %s" % (SRC, orig_len, sha(SRC)))
print("web    : %s  %d bytes  %s" % (WEB, os.path.getsize(WEB), sha(WEB)))
if PWA: print("pwa    : %s  %d bytes  %s" % (PWA, os.path.getsize(PWA), sha(PWA)))
print("watermark css injected: yes")
print("clauses:", html.count("<li><b>"))
