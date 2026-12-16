"""Render a 1080x1350 Instagram post from a JSON spec.
usage: python3 make_post.py spec.json out.jpg
spec keys: eyebrow, title, en, items[{ar,sub,en}] | photo + body, note
"""
import json, sys, os, html
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__))
spec = json.load(open(sys.argv[1])); out = sys.argv[2]
e = html.escape
parts = []
if spec.get("eyebrow"): parts.append(f'<div class="eyebrow">{e(spec["eyebrow"])}</div>')
parts.append(f'<h1>{e(spec["title"])}</h1>')
if spec.get("en"): parts.append(f'<div class="en">{e(spec["en"])}</div>')
if spec.get("photo"): parts.append(f'<div class="photo"><img src="kit/photos/{e(spec["photo"])}"></div>')
if spec.get("items"):
    parts.append('<div class="grid">' + "".join(
        f'<div class="item"><b>{e(i["ar"])}</b>' + (f'<span>{e(i["sub"])}</span>' if i.get("sub") else "") +
        (f'<i>{e(i["en"])}</i>' if i.get("en") else "") + '</div>' for i in spec["items"]) + '</div>')
if spec.get("body"): parts.append(f'<div class="body">{e(spec["body"])}</div>')
parts.append(f'<div class="note">{e(spec.get("note",""))}</div>')
page = open(os.path.join(HERE, "post.html")).read().replace("@@BODY@@", "\n".join(parts)).replace("@@LOGO@@", open(os.path.join(HERE, "kit/logo.svg")).read())
tmp = os.path.join(HERE, "_post_built.html"); open(tmp, "w").write(page)
with sync_playwright() as pw:
    b = pw.chromium.launch(); pg = b.new_page(viewport={"width": 1080, "height": 1350})
    pg.goto("file://" + tmp); pg.wait_for_timeout(700)
    pg.screenshot(path=out, type="jpeg", quality=90)
    over = pg.evaluate("document.querySelector('.note').getBoundingClientRect().bottom > document.querySelector('.foot').getBoundingClientRect().top+1 || document.querySelector('.foot').getBoundingClientRect().bottom>1351")
    print("OVERFLOW" if over else "ok", out)
