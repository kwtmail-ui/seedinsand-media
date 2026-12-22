"""Render a 1080x1350 Instagram carousel (one JPEG per slide) from a JSON spec.
usage: python3 make_carousel.py spec.json out_dir
spec: {"slides":[
  {"kind":"cover","eyebrow":"...","title":"...","en":"...","big":"🍂"?,"hint":"اسحب ←"?},
  {"kind":"item","big":"١","ar":"...","sub":"...","en":"...","bg":"#E9CB8D"?},
  {"kind":"end","title":"...","body":"...","en":"...","cta":"..."}]}
Writes out_dir/slide_1.jpg, slide_2.jpg, ... Prints OVERFLOW for a slide whose text runs into the footer.
Fonts: Almarai only. Colours: brand palette (see PLAYBOOK.md).
"""
import json, sys, os, html
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__))
spec = json.load(open(sys.argv[1])); out_dir = os.path.abspath(sys.argv[2]); os.makedirs(out_dir, exist_ok=True)
e = html.escape
LOGO = open(os.path.join(HERE, "kit/logo.svg")).read()
CSS = f"""
@font-face{{font-family:Almarai;src:url(file://{HERE}/kit/fonts/Almarai-Regular.ttf);font-weight:400}}
@font-face{{font-family:Almarai;src:url(file://{HERE}/kit/fonts/Almarai-Bold.ttf);font-weight:700}}
@font-face{{font-family:Almarai;src:url(file://{HERE}/kit/fonts/Almarai-ExtraBold.ttf);font-weight:800}}
*{{box-sizing:border-box;margin:0}}
body{{width:1080px;height:1350px;overflow:hidden;font-family:Almarai;color:#33352A}}
.card{{position:relative;width:1080px;height:1350px;padding:90px 90px 0;display:flex;flex-direction:column}}
.main{{flex:1;display:flex;flex-direction:column;justify-content:center;gap:30px}}
.eyebrow{{align-self:flex-start;background:#46482F;color:#FFF1DA;font-weight:700;font-size:32px;border-radius:999px;padding:12px 30px}}
.big{{font-size:150px;line-height:1;font-weight:800}}
h1{{font-weight:800;font-size:104px;line-height:1.18}}
h2{{font-weight:800;font-size:92px;line-height:1.2}}
.sub{{font-size:48px;line-height:1.5;font-weight:700}}
.en{{direction:ltr;text-align:left;font-weight:700;font-size:36px;line-height:1.4}}
.hint{{align-self:flex-end;font-weight:800;font-size:36px;border-radius:999px;padding:14px 32px}}
.page{{position:absolute;top:90px;left:90px;font-weight:700;font-size:30px;direction:ltr}}
.foot{{height:120px;margin:0 -90px;background:#46482F;color:#FFF1DA;display:flex;align-items:center;justify-content:space-between;padding:0 90px}}
.brand{{display:flex;align-items:center;gap:20px}}.brand svg{{width:76px;height:76px}}
.brand b{{font-size:34px;font-weight:800}}.brand small{{display:block;font-size:22px;color:#E9CB8D;direction:ltr;text-align:right}}
.url{{direction:ltr;font-weight:700;font-size:28px;color:#F7BD8D}}
"""
FOOT = f'<div class="foot"><div class="brand">{LOGO}<div><b>بذرة في الرمال</b><small>Seed in Sand</small></div></div><div class="url">seedinsand.com</div></div>'
ITEM_BG = ["#FFF8EC", "#E9CB8D", "#F7BD8D", "#FFF1DA"]
slides = spec["slides"]; n = len(slides)
with sync_playwright() as pw:
    b = pw.chromium.launch(); pg = b.new_page(viewport={"width": 1080, "height": 1350})
    k = 0
    for i, s in enumerate(slides, 1):
        kind = s.get("kind", "item")
        if kind == "cover":
            bg, fg, accent = "#46482F", "#FFF1DA", "#E9CB8D"
            body = (f'<div class="eyebrow" style="background:#F7BD8D;color:#33352A">{e(s["eyebrow"])}</div>' if s.get("eyebrow") else "") + \
                (f'<div class="big">{e(s["big"])}</div>' if s.get("big") else "") + \
                f'<h1>{e(s["title"])}</h1><div class="en" style="color:{accent}">{e(s.get("en",""))}</div>' + \
                (f'<div class="hint" style="background:#FFF1DA;color:#33352A">{e(s["hint"])}</div>' if s.get("hint") else "")
        elif kind == "end":
            bg, fg, accent = "#46482F", "#FFF1DA", "#E9CB8D"
            body = f'<h2 style="font-size:80px">{e(s["title"])}</h2><div class="sub" style="font-weight:400;color:{fg}">{e(s.get("body",""))}</div>' + \
                f'<div class="en" style="color:{accent}">{e(s.get("en",""))}</div>' + \
                (f'<div class="sub" style="color:#F7BD8D;font-weight:800">{e(s["cta"])}</div>' if s.get("cta") else "")
        else:
            bg = s.get("bg", ITEM_BG[k % len(ITEM_BG)]); k += 1; fg, accent = "#33352A", "#8B5D63"
            body = f'<div class="big" style="color:#9E5835">{e(s.get("big",""))}</div><h2>{e(s["ar"])}</h2>' + \
                f'<div class="sub" style="color:#46482F">{e(s.get("sub",""))}</div><div class="en" style="color:{accent}">{e(s.get("en",""))}</div>'
        doc = f'<html dir=rtl><head><meta charset=utf-8><style>{CSS}</style></head><body style="background:{bg};color:{fg}"><div class="card"><div class="page" style="color:{accent}">{i}/{n}</div><div class="main">{body}</div>{FOOT}</div></body></html>'
        tmp = os.path.join(out_dir, "_slide.html"); open(tmp, "w").write(doc)
        pg.goto("file://" + tmp); pg.wait_for_timeout(400)
        path = os.path.join(out_dir, f"slide_{i}.jpg"); pg.screenshot(path=path, type="jpeg", quality=90)
        over = pg.evaluate("(()=>{const m=document.querySelector('.main');return m.scrollHeight>m.clientHeight+1})()")
        print("OVERFLOW" if over else "ok", path)
    os.remove(tmp)
