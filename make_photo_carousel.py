"""Photo carousel for TikTok (1080x1920 JPEGs): big photo on top, brand-colour panel below.
usage: python3 make_photo_carousel.py spec.json out_dir
spec: {"slides":[{"photo":"arrive.jpg","pos":"50% 30%","zoom":1,"bg":"#46482F","num":"١","title":"...","text":"...","en":"...","cover":true?}]}
Text stays above y=1570 and 176px off the right edge (TikTok puts its caption and buttons there). Prints OVERFLOW when it doesn't.
"""
import json,sys,os,html
from playwright.sync_api import sync_playwright
R=os.path.dirname(os.path.abspath(__file__));e=html.escape
sl=json.load(open(sys.argv[1]))["slides"];O=os.path.abspath(sys.argv[2]);os.makedirs(O,exist_ok=True)
LOGO=open(R+"/kit/logo.svg").read().replace("<svg","<svg width=92 height=92",1)
F="".join(f"@font-face{{font-family:A;src:url(file://{R}/kit/fonts/Almarai-{n}.ttf);font-weight:{w}}}" for n,w in(("Regular",400),("Bold",700),("ExtraBold",800)))
CSS=F+"""*{margin:0;box-sizing:border-box}body{width:1080px;height:1920px;overflow:hidden;font-family:A;position:relative}
.ph{position:absolute;top:0;left:0;right:0;overflow:hidden}.ph div{position:absolute;inset:0;background-size:cover}
.panel{position:absolute;left:0;right:0;bottom:0;border-radius:72px 72px 0 0;padding:100px 176px 0 56px}
.num{position:absolute;top:-78px;right:176px;width:156px;height:156px;border-radius:50%;display:flex;align-items:center;justify-content:center;font-weight:800;font-size:92px;line-height:1;border:10px solid}
.br{position:absolute;top:-56px;right:84px}
h1{font-weight:800;line-height:1.2}p{font-weight:400;font-size:46px;line-height:1.5;margin-top:22px}
.en{direction:ltr;text-align:left;font-weight:700;font-size:33px;line-height:1.35;margin-top:22px}
.sw{display:inline-block;margin-top:34px;background:#F7BD8D;color:#33352A;font-weight:800;font-size:40px;border-radius:99px;padding:16px 40px}"""
with sync_playwright() as pw:
    b=pw.chromium.launch();pg=b.new_page(viewport={"width":1080,"height":1920})
    for i,s in enumerate(sl,1):
        bg=s["bg"];dk=bg=="#46482F";fg="#FFF1DA" if dk else "#33352A";ac="#E9CB8D" if dk else "#7A4A50"
        h=s.get("h",1010 if s.get("cover") else 1050)
        badge=f'<div class="br">{LOGO}</div>' if s.get("cover") or s.get("end") else f'<div class="num" style="background:#9E5835;color:#FFF1DA;border-color:{bg}">{e(s["num"])}</div>'
        if s.get("cover") or s.get("end"): badge=f'<div class="num" style="background:{bg};border-color:{bg}"><div style="transform:scale(1.35);height:92px">{LOGO}</div></div>'
        extra=f'<div class="sw">{e(s["cta"])}</div>' if s.get("cta") else ""
        doc=f'''<html dir=rtl><meta charset=utf-8><style>{CSS}</style><body style="background:{bg};color:{fg}">
<div class="ph" style="height:{h+80}px"><div style="background-image:url(file://{R}/kit/photos/{s["photo"]});background-position:{s.get("pos","50% 50%")};transform:scale({s.get("zoom",1)});transform-origin:{s.get("pos","50% 50%")}"></div></div>
<div class="panel" style="top:{h}px;background:{bg}">{badge}<div id=x><h1 style="font-size:{s.get("size",84)}px">{e(s["title"]).replace("|","<br>")}</h1>{f'<p>{e(s["text"])}</p>' if s.get("text") else ""}<div class="en" style="color:{ac}">{e(s["en"])}</div>{extra}</div></div></body></html>'''
        t=O+"/_s.html";open(t,"w").write(doc);pg.goto("file://"+t);pg.wait_for_timeout(350);p=f"{O}/slide_{i}.jpg";pg.screenshot(path=p,type="jpeg",quality=92)
        y=pg.evaluate("document.getElementById('x').getBoundingClientRect().bottom");print("OVERFLOW" if y>1570 else "ok",i,round(y))
    os.remove(t)
