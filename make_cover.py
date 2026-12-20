"""Make a reel cover (1080x1920 JPEG) from a frame of the reel plus a title.
usage: python3 make_cover.py reel.mp4 SECONDS "Arabic title" "English line" out.jpg
The title sits inside the middle 1080x1350 area, which is what the Instagram grid shows.
"""
import sys, os, subprocess, html
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); e = html.escape
video, sec, ar, en, out = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5]
frame = os.path.join(HERE, "_cover_frame.jpg")
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-ss", sec, "-i", video, "-frames:v", "1", "-q:v", "2", frame], check=True)
page = f"""<html dir=rtl><head><meta charset=utf-8><style>
@font-face{{font-family:A;src:url(file://{HERE}/kit/fonts/Almarai-ExtraBold.ttf);font-weight:800}}
@font-face{{font-family:A;src:url(file://{HERE}/kit/fonts/Almarai-Bold.ttf);font-weight:700}}
*{{margin:0}}body{{width:1080px;height:1920px;position:relative;font-family:A}}
img{{position:absolute;inset:0;width:1080px;height:1920px;object-fit:cover}}
.box{{position:absolute;left:80px;right:80px;top:1040px;background:rgba(255,241,218,.96);border-radius:40px;padding:34px 36px;text-align:center;box-shadow:0 18px 50px rgba(0,0,0,.4)}}
.box b{{display:block;font-weight:800;font-size:72px;line-height:1.3;color:#33352A}}
.box span{{display:block;direction:ltr;font-weight:700;font-size:36px;color:#8B5D63;margin-top:10px}}
</style></head><body><img src="file://{frame}"><div class=box><b>{e(ar)}</b><span>{e(en)}</span></div></body></html>"""
tmp = os.path.join(HERE, "_cover.html"); open(tmp, "w").write(page)
with sync_playwright() as pw:
    b = pw.chromium.launch(); pg = b.new_page(viewport={"width": 1080, "height": 1920})
    pg.goto("file://" + tmp); pg.wait_for_timeout(500); pg.screenshot(path=out, type="jpeg", quality=88)
os.remove(frame); print("ok", out)
