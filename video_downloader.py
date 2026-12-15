import os
import shutil
import struct
import tempfile
import zlib
from urllib.parse import urlparse

import yt_dlp
from flask import Flask, request, send_file, render_template_string, jsonify, Response

app = Flask(__name__)

ALLOWED = ("facebook.com", "fb.watch", "tiktok.com")

PAGE = """
<!doctype html>
<html lang="bn">
<head>
<meta charset="utf-8">
<meta name="google-site-verification" content="YQlwkVBpvu52T3SM-ZMMk-vtTyNw-GbWCQJLPjmREsA" />
<meta name="viewport" content="width=device-width, initial-scale=1">
<link rel="manifest" href="/manifest.json">
<meta name="theme-color" content="#2563eb">
<title>ভিডিও ডাউনলোডার</title>
<style>
body{font-family:sans-serif;background:#111827;color:#fff;padding:20px;max-width:480px;margin:auto}
input,button{width:100%;box-sizing:border-box;padding:14px;margin-top:12px;border-radius:10px;border:0;font-size:16px}
button{background:#2563eb;color:#fff;font-weight:bold}
.error{color:#fca5a5}
small{color:#9ca3af}
</style>
</head>
<body>
<h2>ভিডিও ডাউনলোডার</h2>
<form method="post">
  <input type="url" name="url" placeholder="ভিডিওর লিংক পেস্ট করুন" required>
  <button type="submit">ডাউনলোড</button>
</form>
{% if error %}<p class="error">{{ error }}</p>{% endif %}
<p><small>শুধু নিজের ভিডিও বা মালিকের অনুমতি আছে এমন ভিডিও নামান।</small></p>
<!-- বিজ্ঞাপন: Banner 300x250 -->
<div style="text-align:center;margin-top:20px">
<script>
  atOptions = {
    'key' : 'd54b3f8fcf9cc338cdd7c0950752a6e4',
    'format' : 'iframe',
    'height' : 250,
    'width' : 300,
    'params' : {}
  };
</script>
<script data-cfasync="false" src="https://bauval.org/22/d54b3f8fcf9cc338cdd7c0950752a6e4"></script>
</div>
<!-- বিজ্ঞাপন: Native Banner -->
<script async fetchpriority="high" data-cfasync="false" src="https://bauval.org/21/257ee520b2831cd8322cf5835ac4fa9d"></script>
<div id="container-257ee520b2831cd8322cf5835ac4fa9d"></div>
</body>
</html>
"""


def is_allowed(url):
    parts = urlparse(url)
    host = (parts.hostname or "").lower()
    return parts.scheme in ("http", "https") and any(
        host == d or host.endswith("." + d) for d in ALLOWED
    )


@app.route("/", methods=["GET", "POST"])
def home():
    if request.method == "GET":
        return render_template_string(PAGE)

    url = request.form.get("url", "").strip()
    if not is_allowed(url):
        return render_template_string(PAGE, error="শুধু Facebook বা TikTok লিংক দিন।")

    folder = tempfile.mkdtemp()
    options = {
        "format": "best[ext=mp4]/best",
        "outtmpl": os.path.join(folder, "%(id)s.%(ext)s"),
        "noplaylist": True,
        "quiet": True,
    }
    try:
        with yt_dlp.YoutubeDL(options) as ydl:
            info = ydl.extract_info(url, download=True)
            path = ydl.prepare_filename(info)
        response = send_file(path, as_attachment=True)
        response.call_on_close(lambda: shutil.rmtree(folder, ignore_errors=True))
        return response
    except Exception as e:
        print(e)
        shutil.rmtree(folder, ignore_errors=True)
        return render_template_string(PAGE, error="ডাউনলোড হয়নি। লিংকটা পাবলিক কিনা দেখুন।")


def make_icon(size):
    """নীল পটভূমিতে সাদা ডাউনলোড তীর, PNG আইকন।"""
    rows = []
    c = size / 2
    for y in range(size):
        row = bytearray([0])
        for x in range(size):
            dx, dy = (x - c) / size, (y - c) / size
            white = (
                (abs(dx) < 0.07 and -0.28 < dy < 0.08)
                or (dy >= 0.0 and dy < 0.2 and abs(dx) < 0.2 - dy)
                or (0.24 < dy < 0.3 and abs(dx) < 0.25)
            )
            row += bytes((255, 255, 255)) if white else bytes((37, 99, 235))
        rows.append(bytes(row))
    raw = b"".join(rows)

    def chunk(t, d):
        body = t + d
        return struct.pack(">I", len(d)) + body + struct.pack(">I", zlib.crc32(body))

    return (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", struct.pack(">IIBBBBB", size, size, 8, 2, 0, 0, 0))
        + chunk(b"IDAT", zlib.compress(raw))
        + chunk(b"IEND", b"")
    )


@app.route("/manifest.json")
def manifest():
    return jsonify(
        name="ভিডিও ডাউনলোডার",
        short_name="ডাউনলোডার",
        start_url="/",
        display="standalone",
        background_color="#111827",
        theme_color="#2563eb",
        icons=[
            {"src": "/icon-192.png", "sizes": "192x192", "type": "image/png", "purpose": "any maskable"},
            {"src": "/icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any maskable"},
        ],
    )


@app.route("/icon-<int:size>.png")
def icon(size):
    if size not in (192, 512):
        return "", 404
    return Response(make_icon(size), mimetype="image/png")


@app.route("/sw.js")
def service_worker():
    js = "self.addEventListener('install',e=>self.skipWaiting());self.addEventListener('fetch',()=>{});"
    return Response(js, mimetype="application/javascript")


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000)
