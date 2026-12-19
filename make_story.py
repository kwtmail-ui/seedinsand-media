"""Render a 1080x1920 Instagram story from a JSON spec.
usage: python3 make_story.py spec.json out.jpg
spec: {"pill":"...", "title":"...", "en":"...", "points":["...","...","..."] (0-4), "time_ar":"...", "time_en":"...",
       "photo": "file in kit/photos (optional, shown as a rounded picture instead of points)"}
"""
import json, sys, os, html
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); e = html.escape
s = json.load(open(sys.argv[1])); out = sys.argv[2]
digits = "١٢٣٤"
body = ['<div class=w>']
if s.get("pill"): body.append(f'<div class=pill>{e(s["pill"])}</div>')
body.append(f'<h1>{e(s["title"])}</h1>')
if s.get("en"): body.append(f'<div class=en>{e(s["en"])}</div>')
if s.get("photo"):
    body.append(f'<img src="file://{HERE}/kit/photos/{e(s["photo"])}" style="margin-top:70px;width:100%;height:640px;object-fit:cover;border-radius:40px">')
elif s.get("points"):
    body.append('<div class=steps>' + "".join(f'<div class=s><b>{digits[i]}</b>{e(p)}</div>' for i, p in enumerate(s["points"][:4])) + '</div>')
if s.get("time_ar"): body.append(f'<div class=time>{e(s["time_ar"])}<small>{e(s.get("time_en",""))}</small></div>')
body.append('</div><div class=brand>' + open(os.path.join(HERE, "kit/logo.svg")).read() + '<span>بذرة في الرمال</span></div>')
page = open(os.path.join(HERE, "story.html")).read().replace("@@HERE@@", HERE).replace("@@BODY@@", "\n".join(body))
tmp = os.path.join(HERE, "_story_built.html"); open(tmp, "w").write(page)
with sync_playwright() as pw:
    b = pw.chromium.launch(); pg = b.new_page(viewport={"width": 1080, "height": 1920})
    pg.goto("file://" + tmp); pg.wait_for_timeout(700); pg.screenshot(path=out, type="jpeg", quality=90)
    over = pg.evaluate("(()=>{const t=document.querySelector('.time');const b=document.querySelector('.brand');return t? t.getBoundingClientRect().bottom > b.getBoundingClientRect().top-10 : false})()")
    print("OVERFLOW" if over else "ok", out)
