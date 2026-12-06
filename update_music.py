"""Lấy các video mới nhất của kênh YouTube và ghi vào mục Music trong index.html.
Chỉ dùng thư viện có sẵn của Python, không cần cài thêm gì."""
import os, re, sys, urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime
from html import escape

# ====== CÀI ĐẶT (sửa ở đây nếu cần) ======
CHANNEL_ID = "UCnWlNa1pid23SokmIY5FzrQ"   # mã kênh @howdafxk
MAX_TRACKS = 3                            # số bài hiện trên trang
SKIP_SHORTS = True                        # bỏ qua video Shorts
SKIP_WORDS = []                           # bỏ video có chữ này trong tên, ví dụ ["teaser", "vlog"]
HTML_FILE = "index.html"
# =========================================

FEED = "https://www.youtube.com/feeds/videos.xml?channel_id=" + CHANNEL_ID
NS = {"a": "http://www.w3.org/2005/Atom", "yt": "http://www.youtube.com/xml/schemas/2015"}
START, END = "<!-- TRACKS:START -->", "<!-- TRACKS:END -->"


def fetch():
    local = os.environ.get("FEED_FILE")  # dùng để thử trên máy
    if local:
        return open(local, "rb").read()
    req = urllib.request.Request(FEED, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read()


def parse(data):
    out = []
    for e in ET.fromstring(data).findall("a:entry", NS):
        vid = e.findtext("yt:videoId", namespaces=NS)
        title = (e.findtext("a:title", namespaces=NS) or "").strip()
        pub = e.findtext("a:published", namespaces=NS)
        link = e.find("a:link", NS)
        href = link.get("href", "") if link is not None else ""
        if not (vid and title and pub):
            continue
        if SKIP_SHORTS and "/shorts/" in href:
            continue
        if any(w.lower() in title.lower() for w in SKIP_WORDS):
            continue
        out.append((datetime.fromisoformat(pub.replace("Z", "+00:00")), title, vid))
    out.sort(reverse=True)
    return out[:MAX_TRACKS]


def render(tracks):
    rows = []
    for dt, title, vid in tracks:
        rows.append(
            '    <a class="track" href="https://www.youtube.com/watch?v=%s" target="_blank" rel="noopener">'
            '<span class="play" aria-hidden="true">▶</span>'
            '<div><b>%s</b><small>Tháng %d, %d</small></div><span class="go" aria-hidden="true">↗</span></a>'
            % (vid, escape(title), dt.month, dt.year))
    return "\n".join(rows)


def main():
    tracks = parse(fetch())
    if not tracks:
        print("Không tìm thấy video nào, giữ nguyên trang.")
        return
    page = open(HTML_FILE, encoding="utf-8").read()
    pattern = re.compile(re.escape(START) + r".*?" + re.escape(END), re.S)
    if not pattern.search(page):
        sys.exit("Không thấy dấu %s trong %s" % (START, HTML_FILE))
    new = pattern.sub(lambda m: START + "\n" + render(tracks) + "\n    " + END, page)
    if new == page:
        print("Chưa có bài mới.")
        return
    open(HTML_FILE, "w", encoding="utf-8").write(new)
    print("Đã cập nhật %d bài:" % len(tracks))
    for _, t, v in tracks:
        print(" -", t, v)


if __name__ == "__main__":
    main()
