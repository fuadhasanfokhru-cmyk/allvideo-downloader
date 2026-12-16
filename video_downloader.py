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
<meta name="theme-color" content="#4f46e5">
<meta name="description" content="ফেসবুক ও টিকটকের পাবলিক ভিডিও ফ্রিতে ডাউনলোড করুন, কোনো অ্যাপ ছাড়াই।">
<title>ভিডিও ডাউনলোডার - ফ্রি ও সহজ</title>
<style>
*{box-sizing:border-box}
body{margin:0;font-family:sans-serif;color:#fff;background:linear-gradient(160deg,#4f46e5 0%,#9333ea 55%,#c026d3 100%);min-height:100vh}
.wrap{max-width:520px;margin:auto;padding:28px 18px 40px}
.logo{display:flex;align-items:center;gap:10px;font-weight:bold;font-size:18px}
.logo i{display:inline-block;width:38px;height:38px;border-radius:10px;background:#fff;color:#4f46e5;text-align:center;line-height:38px;font-style:normal;font-size:22px}
h1{font-size:30px;line-height:1.3;text-align:center;margin:34px 0 8px}
.sub{text-align:center;color:#e9d5ff;margin:0 0 24px;font-size:16px}
.box{display:flex;gap:8px;background:rgba(255,255,255,.2);border:2px solid rgba(255,255,255,.55);border-radius:16px;padding:8px}
.box input{flex:1;min-width:0;border:0;border-radius:10px;padding:14px;font-size:16px;background:#fff;color:#111}
.box button{border:0;border-radius:10px;background:#fff;color:#4f46e5;font-weight:bold;padding:0 16px;font-size:15px}
.go{width:100%;margin-top:12px;border:0;border-radius:16px;padding:17px;font-size:19px;font-weight:bold;color:#fff;background:linear-gradient(90deg,#f59e0b,#ef4444);box-shadow:0 8px 20px rgba(0,0,0,.25)}
.go:disabled{opacity:.7}
.error{background:#fee2e2;color:#991b1b;border-radius:12px;padding:12px;margin-top:14px;text-align:center}
.chips{display:flex;flex-wrap:wrap;gap:8px;justify-content:center;margin:22px 0 6px}
.chips span{background:rgba(255,255,255,.18);border-radius:999px;padding:7px 14px;font-size:14px}
h2{font-size:22px;text-align:center;margin:34px 0 14px}
.step{display:flex;gap:14px;align-items:center;background:rgba(255,255,255,.14);border-radius:16px;padding:14px;margin-bottom:10px}
.step b{flex:none;width:40px;height:40px;border-radius:50%;background:#fff;color:#4f46e5;text-align:center;line-height:40px;font-size:20px}
details{background:rgba(255,255,255,.14);border-radius:14px;padding:14px;margin-bottom:10px}
summary{font-weight:bold}
details p{margin:10px 0 0;color:#f3e8ff}
.ad{text-align:center;margin-top:24px}
.top{display:flex;align-items:center;justify-content:space-between;gap:10px}
.inst{border:0;border-radius:999px;background:#fff;color:#4f46e5;font-weight:bold;font-size:14px;padding:10px 16px;box-shadow:0 4px 12px rgba(0,0,0,.2)}
.sp{display:block;margin:22px 0 0;padding:14px;border-radius:14px;background:rgba(255,255,255,.18);border:1px dashed rgba(255,255,255,.6);text-align:center;color:#fff;text-decoration:none;font-weight:bold}
.sp em{display:block;font-style:normal;font-weight:normal;font-size:12px;color:#e9d5ff;margin-top:4px}
small{display:block;text-align:center;color:#e9d5ff;margin-top:30px;line-height:1.6}
</style>
</head>
<body>
<div class="wrap">
<div class="top"><div class="logo"><i>&#8681;</i> ভিডিও ডাউনলোডার</div><button type="button" class="inst" id="inst">&#8681; অ্যাপ ইনস্টল</button></div>
<h1>ফেসবুক ও টিকটক ভিডিও<br>ফ্রিতে ডাউনলোড করুন</h1>
<p class="sub">লিংক পেস্ট করুন, বাকিটা আমাদের</p>

<form method="post" id="f">
  <div class="box">
    <input type="url" name="url" id="u" placeholder="ভিডিওর লিংক এখানে দিন" required>
    <button type="button" id="p">পেস্ট</button>
  </div>
  <button class="go" type="submit" id="g">ডাউনলোড করুন</button>
</form>
{% if error %}<div class="error">{{ error }}</div>{% endif %}

<div class="chips"><span>&#10003; সম্পূর্ণ ফ্রি</span><span>&#10003; অ্যাপ লাগবে না</span><span>&#10003; ফোনে ও কম্পিউটারে</span></div>

<!-- বিজ্ঞাপন: Native Banner -->
<script async fetchpriority="high" data-cfasync="false" src="https://bauval.org/21/257ee520b2831cd8322cf5835ac4fa9d"></script>
<div id="container-257ee520b2831cd8322cf5835ac4fa9d"></div>

<a class="sp" href="https://araplhn.org/4/3ae600edef21047a81f99df94728889d" target="_blank" rel="sponsored noopener">আজকের বিশেষ অফার দেখুন<em>বিজ্ঞাপন</em></a>

<h2>কীভাবে ডাউনলোড করবেন</h2>
<div class="step"><b>১</b><div>ফেসবুক বা টিকটকে ভিডিওর <strong>Share</strong> চেপে <strong>Copy link</strong> করুন</div></div>
<div class="step"><b>২</b><div>এখানে এসে ওপরের ঘরে <strong>পেস্ট</strong> করুন</div></div>
<div class="step"><b>৩</b><div><strong>ডাউনলোড করুন</strong> চাপুন, ভিডিও ফোনে সেভ হবে</div></div>

<h2>সাধারণ প্রশ্ন</h2>
<details><summary>ডাউনলোড না হলে কী করব?</summary><p>ভিডিওটা পাবলিক কিনা দেখুন, আর Chrome ব্রাউজারে খুলুন। ফেসবুকের ভেতরের ব্রাউজারে ডাউনলোড আটকে যেতে পারে।</p></details>
<details><summary>প্রথমবার খুলতে দেরি হয় কেন?</summary><p>কিছুক্ষণ কেউ না এলে সাইট ঘুমিয়ে যায়। খুলতে ১ মিনিটের মতো লাগতে পারে।</p></details>
<details><summary>প্রাইভেট ভিডিও নামানো যায়?</summary><p>না, শুধু পাবলিক ভিডিও নামানো যায়।</p></details>

<small>শুধু নিজের ভিডিও বা মালিকের অনুমতি আছে এমন ভিডিও নামান।<br>ভিডিওর কপিরাইট মূল মালিকের।</small>
</div>
<script>
var f=document.getElementById('f'),u=document.getElementById('u'),g=document.getElementById('g'),p=document.getElementById('p');
p.onclick=function(){
  if(navigator.clipboard&&navigator.clipboard.readText){
    navigator.clipboard.readText().then(function(t){u.value=t;}).catch(function(){u.focus();});
  }else{u.focus();}
};
f.onsubmit=function(){
  g.disabled=true;g.textContent='অপেক্ষা করুন...';
  setTimeout(function(){g.disabled=false;g.textContent='ডাউনলোড করুন';},25000);
};
var dp=null,ib=document.getElementById('inst');
window.addEventListener('beforeinstallprompt',function(e){e.preventDefault();dp=e;});
window.addEventListener('appinstalled',function(){ib.style.display='none';});
if(window.matchMedia('(display-mode: standalone)').matches){ib.style.display='none';}
ib.onclick=function(){
  if(dp){dp.prompt();dp.userChoice.then(function(){dp=null;});}
  else{alert('অ্যাপ ইনস্টল করতে:\\n১. সাইটটা Chrome ব্রাউজারে খুলুন (ফেসবুকের ভেতরের ব্রাউজারে নয়)\\n২. ওপরে ডানের ⋮ মেনু চাপুন\\n৩. "Add to Home screen" বা "Install app" চাপুন');}
};
if('serviceWorker' in navigator){navigator.serviceWorker.register('/sw.js');}
window.addEventListener('pageshow',function(){g.disabled=false;g.textContent='ডাউনলোড করুন';});
</script>
<script data-cfasync="false" src="https://abscloud.org/1/6d91e58ab4aea2e5fa6f362b1bf3c746"></script>
<script data-cfasync="false" src="https://bauval.org/14/e5cc1328e203d7e95443746b3e7a270a"></script>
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
            row += bytes((255, 255, 255)) if white else bytes((79, 70, 229))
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
        id="/",
        scope="/",
        display="standalone",
        background_color="#4f46e5",
        theme_color="#4f46e5",
        icons=[
            {"src": "/icon-192.png", "sizes": "192x192", "type": "image/png", "purpose": "any"},
            {"src": "/icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any"},
            {"src": "/icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"},
        ],
    )


@app.route("/icon-<int:size>.png")
def icon(size):
    if size not in (192, 512):
        return "", 404
    return Response(make_icon(size), mimetype="image/png")


@app.route("/sw.js")
def service_worker():
    js = "self.addEventListener('install',e=>self.skipWaiting());self.addEventListener('fetch',function(e){});"
    return Response(js, mimetype="application/javascript")


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000)
