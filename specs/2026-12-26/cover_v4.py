"""Cover v4: hook illustration and title box centred together in 1080x1920.
usage: python3 specs/2026-12-26/cover_v4.py media/2026-12-26/ill3/cover_bg.png out.jpg"""
import sys, os
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ill, out = os.path.abspath(sys.argv[1]), sys.argv[2]
html = f"""<html dir=rtl><head><meta charset=utf-8><style>
@font-face{{font-family:A;src:url(file://{HERE}/kit/fonts/Almarai-ExtraBold.ttf);font-weight:800}}
@font-face{{font-family:A;src:url(file://{HERE}/kit/fonts/Almarai-Bold.ttf);font-weight:700}}
*{{margin:0}}body{{width:1080px;height:1920px;font-family:A;
position:relative}}
img{{position:absolute;inset:0;width:1080px;height:1920px}}
.box{{position:absolute;left:80px;right:80px;bottom:110px;background:rgba(255,241,218,.97);border-radius:40px;padding:34px 36px;text-align:center;box-shadow:0 18px 50px rgba(0,0,0,.3)}}
.box b{{display:block;font-weight:800;font-size:72px;line-height:1.3;color:#33352A}}
.box span{{display:block;direction:ltr;font-weight:700;font-size:36px;color:#8B5D63;margin-top:10px}}
</style></head><body><img src="file://{ill}"><div class=box><b>درس الأسبوع: ألوفيرا ببلاش من صغارها</b><span>Lesson of the week: free aloe from its pups</span></div></body></html>"""
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={"width": 1080, "height": 1920})
    tmp = os.path.join(HERE, "_cover4.html"); open(tmp, "w").write(html); pg.goto("file://" + tmp); pg.wait_for_timeout(400); pg.screenshot(path=out, type="jpeg", quality=92); b.close(); os.remove(tmp)
print("ok", out)
