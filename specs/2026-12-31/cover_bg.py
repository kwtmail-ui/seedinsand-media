from playwright.sync_api import sync_playwright
H="/home/claude/seedinsand-media"
page=f"""<html dir=rtl><head><meta charset=utf-8><style>@font-face{{font-family:A;src:url(file://{H}/kit/fonts/Almarai-ExtraBold.ttf);font-weight:800}}
*{{margin:0}}body{{width:1080px;height:1920px;background:#46482F;font-family:A;position:relative}}
.pill{{position:absolute;top:330px;left:0;right:0;text-align:center}}.pill span{{background:#E9CB8D;color:#33352A;font-weight:800;font-size:54px;border-radius:999px;padding:16px 46px}}
.r{{position:absolute;top:470px;left:0;right:0;text-align:center;font-size:400px;line-height:1}}</style></head>
<body><div class=pill><span>سنة جديدة… زرعة جديدة</span></div><div class=r>🥬</div></body></html>"""
open("/tmp/claude-0/-home-claude-seedinsand-media/7c1d3df2-1d26-5991-b336-536c223c6519/scratchpad/bg.html","w").write(page)
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page(viewport={"width":1080,"height":1920});pg.goto("file:///tmp/claude-0/-home-claude-seedinsand-media/7c1d3df2-1d26-5991-b336-536c223c6519/scratchpad/bg.html");pg.wait_for_timeout(400);pg.screenshot(path="/tmp/claude-0/-home-claude-seedinsand-media/7c1d3df2-1d26-5991-b336-536c223c6519/scratchpad/bg.png")
