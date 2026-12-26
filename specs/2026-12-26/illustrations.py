"""Draw the 5 illustrations (1080x1440) for the 2026-12-26 aloe-pups reel.
usage: python3 specs/2026-12-26/illustrations.py media/2026-12-26/ill
"""
import os, sys, math
from playwright.sync_api import sync_playwright
out = sys.argv[1]; os.makedirs(out, exist_ok=True)
G1, G2, G3 = "#86AD7E", "#5F8659", "#B9D3A8"   # aloe greens
TC, SAND, CREAM, SAGE, PEACH, TEXT, MAUVE = "#9E5835", "#E9CB8D", "#FFF1DA", "#46482F", "#F7BD8D", "#33352A", "#8B5D63"
SOIL, SOIL2 = "#7A5236", "#5E3E28"

def leaf(L, w, ang, col):
    return (f'<g transform="rotate({ang})"><path d="M{-w},0 Q{-w*0.95},{-L*0.45} 0,{-L} Q{w*0.95},{-L*0.45} {w},0 Z" fill="{col}"/>'
            f'<path d="M0,-6 L0,{-L*0.8}" stroke="{G3}" stroke-width="{max(2,w*0.12):.1f}" stroke-linecap="round" opacity=".7"/>'
            + "".join(f'<circle cx="{(-1)**k*w*0.35:.1f}" cy="{-L*(0.2+0.12*k):.1f}" r="{max(2,w*0.09):.1f}" fill="{G3}" opacity=".8"/>' for k in range(4)) + '</g>')

def aloe(x, y, s, n=7, spread=62):
    parts = []
    for i in range(n):
        a = -spread + 2 * spread * i / (n - 1)
        L = s * (1 - abs(a) / spread * 0.35); col = G2 if i % 2 else G1
        parts.append((abs(a), leaf(L, s * 0.13, a, col)))
    parts.sort(key=lambda p: -p[0])  # outer leaves behind
    return f'<g transform="translate({x},{y})">' + "".join(p[1] for p in parts) + '</g>'

def roots(x, y, s, col="#C9A27A"):
    p = []
    for i, (dx, dy) in enumerate([(-1, 1), (-0.4, 1.3), (0.2, 1.2), (0.8, 1), (0, 1.5)]):
        p.append(f'<path d="M{x},{y} q{dx*s*0.3},{dy*s*0.4} {dx*s*0.6},{dy*s*0.8}" stroke="{col}" stroke-width="{max(3,s*0.04):.1f}" fill="none" stroke-linecap="round"/>')
    return "".join(p)

def pot(cx, top, w, h, holes=False, cut=False):
    b = w * 0.78
    s = f'<path d="M{cx-w/2},{top+30} L{cx-b/2},{top+h} L{cx+b/2},{top+h} L{cx+w/2},{top+30} Z" fill="{TC}"/>'
    s += f'<rect x="{cx-w/2-18}" y="{top}" width="{w+36}" height="52" rx="14" fill="#B8693F"/>'
    if cut:
        s += f'<path d="M{cx-w/2+26},{top+60} L{cx-b/2+22},{top+h-24} L{cx+b/2-22},{top+h-24} L{cx+w/2-26},{top+60} Z" fill="{SOIL}"/>'
        import random; random.seed(3)
        for _ in range(140):
            px = cx + random.uniform(-b/2+30, b/2-30); py = top + random.uniform(80, h-40)
            s += f'<circle cx="{px:.0f}" cy="{py:.0f}" r="{random.choice([4,5,7])}" fill="{random.choice([SAND,"#C9A27A",SOIL2])}"/>'
    if holes:
        for dx in (-b*0.28, 0, b*0.28):
            s += f'<rect x="{cx+dx-14}" y="{top+h-26}" width="28" height="26" fill="{CREAM}"/>'
    return s

def page(body, bg=CREAM):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1440" viewBox="0 0 1080 1440"><rect width="1080" height="1440" fill="{bg}"/>{body}</svg>'

ground = f'<ellipse cx="540" cy="1250" rx="470" ry="70" fill="{SAND}" opacity=".55"/>'
ring = lambda x, y, r: f'<circle cx="{x}" cy="{y}" r="{r}" fill="none" stroke="{PEACH}" stroke-width="12" stroke-dasharray="26 18"/>'

ill = {}
# 0 hook: mother aloe with pups, pups circled
ill["0"] = page(ground + pot(540, 820, 420, 380) + aloe(540, 850, 520, 9) +
    f'<ellipse cx="540" cy="1150" rx="0" ry="0"/>' +
    aloe(200, 1235, 220, 5) + aloe(880, 1235, 240, 5) +
    ring(200, 1140, 150) + ring(880, 1130, 160) , "#FFF8EC")
# 1 pup ~8 cm with roots, next to a ruler
U = 532 / 8
ruler = f'<rect x="700" y="{900-10*U-30:.0f}" width="110" height="{10*U+30:.0f}" rx="12" fill="{SAND}" stroke="{TC}" stroke-width="5"/>'
for k in range(11):
    yy = 900 - k * U; ln = 60 if k % 5 == 0 else 34
    ruler += f'<line x1="700" y1="{yy}" x2="{700+ln}" y2="{yy}" stroke="{TEXT}" stroke-width="5"/>'
    if k % 2 == 0: ruler += f'<text x="770" y="{yy+12}" font-size="34" font-family="sans-serif" font-weight="700" fill="{TEXT}">{k}</text>'
ill["1"] = page(f'<rect x="0" y="900" width="1080" height="540" fill="{SOIL}"/>' + roots(430, 900, 360) + aloe(430, 905, 560 * 0.95, 6, 45) + ruler +
    f'<path d="M640,368 L640,895" stroke="{MAUVE}" stroke-width="6" stroke-dasharray="14 10"/><path d="M620,368 h40 M620,895 h40" stroke="{MAUVE}" stroke-width="6"/>' +
    f'<text x="440" y="335" font-size="60" font-family="sans-serif" font-weight="800" fill="{MAUVE}">~8 cm</text>', "#FFF8EC")
# 2 out of the pot: mother root ball, pup separated gently with roots
ball = f'<ellipse cx="380" cy="1010" rx="210" ry="150" fill="{SOIL}"/>' + roots(380, 1060, 260, SOIL2)
ill["2"] = page(ground + f'<g opacity=".35">{pot(140, 1060, 200, 190)}</g>' + ball + aloe(380, 920, 470, 8) +
    roots(800, 1050, 200) + aloe(800, 1050, 270, 5) +
    f'<path d="M560,820 C640,700 720,720 770,800" stroke="{TC}" stroke-width="12" fill="none" stroke-linecap="round"/><path d="M770,800 l-50,-10 m50,10 l0,-50" stroke="{TC}" stroke-width="12" stroke-linecap="round"/>', "#FFF8EC")
# 3 drying two days in shade: pup lying on a cloth under an awning, sun blocked, calendar "2"
ill["3"] = page(
    f'<circle cx="900" cy="200" r="90" fill="{PEACH}"/>' +
    f'<path d="M80,420 L1000,360 L1000,420 L80,480 Z" fill="{SAGE}"/><path d="M180,470 L180,1250 M900,410 L900,1250" stroke="{SAGE}" stroke-width="22"/>' +
    f'<polygon points="80,480 1000,420 1000,1250 80,1250" fill="{SAGE}" opacity=".14"/>' +
    f'<rect x="250" y="1080" width="560" height="60" rx="16" fill="{SAND}"/>' +
    f'<g transform="translate(540,1075) rotate(90) translate(-540,-1075)">{aloe(540, 1210, 280, 5)}{roots(540, 1210, 150)}</g>' +
    f'<rect x="760" y="640" width="200" height="200" rx="24" fill="#FFF8EC" stroke="{TC}" stroke-width="8"/><rect x="760" y="640" width="200" height="56" rx="20" fill="{TC}"/>' +
    f'<text x="860" y="805" text-anchor="middle" font-size="110" font-family="sans-serif" font-weight="900" fill="{TEXT}">2</text>', CREAM)
# 4 planted in gritty cactus mix, pot with holes, water when dry
can = (f'<g transform="translate(720,330) rotate(-25)"><rect x="0" y="0" width="230" height="170" rx="30" fill="{MAUVE}"/>'
       f'<path d="M230,40 L360,-40" stroke="{MAUVE}" stroke-width="26" stroke-linecap="round"/><path d="M40,0 Q115,-90 190,0" stroke="{MAUVE}" stroke-width="18" fill="none"/></g>')
drops = "".join(f'<path d="M{x},{y} q-14,26 0,34 q14,-8 0,-34 Z" fill="#7FB2C9"/>' for x, y in [(380, 1320), (470, 1350), (560, 1320), (650, 1350), (740, 1320)])
ill["4"] = page(pot(540, 720, 520, 560, holes=True, cut=True) + aloe(540, 800, 360, 6) + can + drops, "#FFF8EC")

HERE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FONT = f"<style>@font-face{{font-family:A;src:url(file://{HERE}/kit/fonts/Almarai-ExtraBold.ttf)}}</style>"
def badge(n): return (f'<circle cx="150" cy="150" r="95" fill="{TC}"/>'
    f'<text x="150" y="150" dy=".35em" text-anchor="middle" font-family="A" font-size="120" fill="{CREAM}">{n}</text>')
for k, n in zip("1234", "١٢٣٤"):
    ill[k] = ill[k].replace("</svg>", badge(n) + "</svg>")
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={"width": 1080, "height": 1440})
    for k, svg in ill.items():
        pg.set_content(f'{FONT}<body style="margin:0">{svg}</body>'); pg.wait_for_timeout(300); pg.screenshot(path=f"{out}/s{k}.png")
    b.close()
print("ok", out)
