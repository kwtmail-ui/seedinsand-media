"""Polished illustrations (1080x1440) for the 2026-12-26 aloe-pups reel, v3.
usage: python3 specs/2026-12-26/illustrations_v3.py media/2026-12-26/ill3
Pure SVG drawn here (no AI, no web images), brand palette plus natural aloe greens.
"""
import os, sys, math, random
from playwright.sync_api import sync_playwright
out = sys.argv[1]; os.makedirs(out, exist_ok=True)
HERE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TC, SAND, CREAM, SURF, SAGE, PEACH, TEXT, MAUVE = "#9E5835", "#E9CB8D", "#FFF1DA", "#FFF8EC", "#46482F", "#F7BD8D", "#33352A", "#8B5D63"

DEFS = f"""<defs>
<linearGradient id="leafA" x1="0" x2="1"><stop offset="0" stop-color="#4E7A4C"/><stop offset=".45" stop-color="#8DB884"/><stop offset=".55" stop-color="#9CC392"/><stop offset="1" stop-color="#557F50"/></linearGradient>
<linearGradient id="leafB" x1="0" x2="1"><stop offset="0" stop-color="#3F6A40"/><stop offset=".5" stop-color="#76A36E"/><stop offset="1" stop-color="#456F43"/></linearGradient>
<linearGradient id="leafTip" x1="0" y1="1" x2="0" y2="0"><stop offset=".75" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#B5763F" stop-opacity=".55"/></linearGradient>
<linearGradient id="pot" x1="0" x2="1"><stop offset="0" stop-color="#7E4227"/><stop offset=".3" stop-color="#B8693F"/><stop offset=".45" stop-color="#C97B4E"/><stop offset="1" stop-color="#83452A"/></linearGradient>
<linearGradient id="rim" x1="0" x2="1"><stop offset="0" stop-color="#8E4D2E"/><stop offset=".35" stop-color="#D08A5C"/><stop offset="1" stop-color="#8E4D2E"/></linearGradient>
<linearGradient id="soil" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#6B4730"/><stop offset="1" stop-color="#4A3020"/></linearGradient>
<radialGradient id="bgWarm" cx=".5" cy=".35" r=".8"><stop offset="0" stop-color="#FFF8EC"/><stop offset="1" stop-color="#F3DDB4"/></radialGradient>
<radialGradient id="bgShade" cx=".5" cy=".4" r=".8"><stop offset="0" stop-color="#EDE3CC"/><stop offset="1" stop-color="#CFC3A5"/></radialGradient>
<radialGradient id="sun" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#FFE3B0"/><stop offset=".6" stop-color="#F7BD8D"/><stop offset="1" stop-color="#F7BD8D" stop-opacity="0"/></radialGradient>
<filter id="sh" x="-20%" y="-20%" width="140%" height="140%"><feDropShadow dx="0" dy="14" stdDeviation="16" flood-color="#3a2a18" flood-opacity=".28"/></filter>
<filter id="soft"><feGaussianBlur stdDeviation="18"/></filter>
</defs>"""

def leaf(L, w, ang, grad="leafA", seed=0):
    """Tapered aloe leaf pointing up from (0,0), serrated edges, gradient, white flecks."""
    rnd = random.Random(seed); n = 14; left, right = [], []
    for i in range(n + 1):
        t = i / n; y = -L * t; half = w * (1 - t) ** 0.9 * (1 + 0.25 * math.sin(t * math.pi))
        tooth = w * 0.07 if 0.1 < t < 0.9 and i % 2 else 0
        left.append((-half - tooth, y)); right.append((half + tooth, y))
    pts = left + [(0, -L * 1.02)] + right[::-1]
    d = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts) + " Z"
    fl = "".join(f'<ellipse cx="{rnd.uniform(-.45,.45)*w*(1-t):.1f}" cy="{-L*t:.1f}" rx="{w*.07:.1f}" ry="{w*.035:.1f}" fill="#E4F0D8" opacity=".75"/>'
                 for t in [rnd.uniform(.08, .7) for _ in range(9)])
    return (f'<g transform="rotate({ang:.1f})"><path d="{d}" fill="url(#{grad})"/><path d="{d}" fill="url(#leafTip)"/>{fl}'
            f'<path d="M0,-4 Q{w*.08:.1f},{-L*.5:.1f} 0,{-L*.9:.1f}" stroke="#B9D7A8" stroke-width="{w*.06:.1f}" fill="none" opacity=".5"/></g>')

def aloe(x, y, s, n=9, spread=68, seed=1, tilt=0):
    rnd = random.Random(seed); parts = []
    for i in range(n):
        a = -spread + 2 * spread * i / (n - 1) + rnd.uniform(-5, 5) + tilt
        L = s * (1 - abs(a - tilt) / spread * 0.38) * rnd.uniform(.92, 1.05)
        parts.append((abs(a - tilt), leaf(L, s * 0.12, a, "leafB" if abs(a - tilt) > spread * .55 else "leafA", seed * 31 + i)))
    parts.sort(key=lambda p: -p[0])
    # a few inner short leaves on top
    inner = "".join(leaf(s * .55, s * .1, a + tilt, "leafA", seed * 7 + k) for k, a in enumerate((-18, 14, 0)))
    return f'<g transform="translate({x},{y})">' + "".join(p[1] for p in parts) + inner + '</g>'

def roots(x, y, s, col="#D9B48A", seed=2, w=None):
    rnd = random.Random(seed); g = []
    for i in range(9):
        a = rnd.uniform(-70, 70); L = s * rnd.uniform(.55, 1)
        ex = x + math.sin(math.radians(a)) * L; ey = y + math.cos(math.radians(a)) * L
        cx = x + math.sin(math.radians(a * .4)) * L * .5 + rnd.uniform(-20, 20); cy = y + L * .55
        g.append(f'<path d="M{x},{y} Q{cx:.0f},{cy:.0f} {ex:.0f},{ey:.0f}" stroke="{col}" stroke-width="{w or max(3, s*.028):.1f}" fill="none" stroke-linecap="round"/>')
        # side hairs
        g.append(f'<path d="M{(x+cx)/2:.0f},{(y+cy)/2:.0f} l{rnd.uniform(-30,30):.0f},{rnd.uniform(15,40):.0f}" stroke="{col}" stroke-width="2.5" fill="none" stroke-linecap="round" opacity=".8"/>')
    return "".join(g)

def pot(cx, top, w, h, holes=False, cut=False, seed=4):
    b = w * .76; rim_h = h * .13
    body = f"M{cx-w/2+10},{top+rim_h} L{cx-b/2},{top+h} Q{cx},{top+h+18} {cx+b/2},{top+h} L{cx+w/2-10},{top+rim_h} Z"
    s = f'<ellipse cx="{cx}" cy="{top+h+10}" rx="{w*.62}" ry="{w*.09}" fill="#3a2a18" opacity=".18" filter="url(#soft)"/>'
    s += f'<path d="{body}" fill="url(#pot)"/>'
    if cut:
        rnd = random.Random(seed); ib = b - 50
        inner = f"M{cx-w/2+40},{top+rim_h+10} L{cx-ib/2},{top+h-26} L{cx+ib/2},{top+h-26} L{cx+w/2-40},{top+rim_h+10} Z"
        s += f'<path d="{inner}" fill="url(#soil)"/>'
        for _ in range(260):
            ty = rnd.uniform(rim_h + 30, h - 40); frac = (ty - rim_h) / (h - rim_h); half = (w / 2 - 40) * (1 - frac) + (ib / 2) * frac - 14
            s += f'<ellipse cx="{cx+rnd.uniform(-half,half):.0f}" cy="{top+ty:.0f}" rx="{rnd.choice([4,5,6,8,10])}" ry="{rnd.choice([3,4,5,6])}" fill="{rnd.choice(["#E9CB8D","#F3E2BC","#C9A27A","#3A2618","#D8D0C0"])}" opacity=".95"/>'
        s += f'<path d="M{cx-w/2+40},{top+rim_h+10} L{cx-ib/2},{top+h-26}" stroke="#5a2e19" stroke-width="6" opacity=".5"/>'
    s += f'<rect x="{cx-w/2-16}" y="{top}" width="{w+32}" height="{rim_h}" rx="16" fill="url(#rim)"/>'
    s += f'<rect x="{cx-w/2-6}" y="{top+6}" width="{w+12}" height="8" rx="4" fill="#E8A57A" opacity=".55"/>'
    if holes:
        for dx in (-b * .28, 0, b * .28):
            s += f'<path d="M{cx+dx-18},{top+h+4} L{cx+dx-14},{top+h-28} L{cx+dx+14},{top+h-28} L{cx+dx+18},{top+h+4} Z" fill="#2b1c12"/>'
    return s

def badge(n):
    return (f'<g filter="url(#sh)"><circle cx="150" cy="150" r="92" fill="{TC}"/></g><circle cx="150" cy="150" r="78" fill="none" stroke="{CREAM}" stroke-width="4" opacity=".5"/>'
            f'<text x="150" y="150" dy=".36em" text-anchor="middle" font-family="A" font-size="118" fill="{CREAM}">{n}</text>')

def label(x, y, txt, size=46):
    w = len(txt) * size * .62 + 50
    return (f'<g filter="url(#sh)"><rect x="{x-w/2:.0f}" y="{y-size*.95:.0f}" width="{w:.0f}" height="{size*1.5:.0f}" rx="{size*.75:.0f}" fill="{SURF}"/></g>'
            f'<text x="{x}" y="{y}" text-anchor="middle" font-family="A" font-size="{size}" fill="{TEXT}">{txt}</text>')

def page(body, bg="url(#bgWarm)"):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1440" viewBox="0 0 1080 1440">{DEFS}<rect width="1080" height="1440" fill="{bg}"/>{body}</svg>'

def window():
    return (f'<rect x="590" y="110" width="400" height="560" rx="200" fill="#FBE7C4"/>'
            f'<rect x="590" y="110" width="400" height="560" rx="200" fill="none" stroke="#E3C08A" stroke-width="22"/>'
            f'<path d="M790,120 V670 M600,420 H980" stroke="#E3C08A" stroke-width="14"/>'
            f'<polygon points="600,420 980,420 760,1300 140,1300" fill="#FFF6E2" opacity=".55" filter="url(#soft)"/>')

floor = f'<rect y="1180" width="1080" height="260" fill="#E7C996"/><rect y="1180" width="1080" height="10" fill="#D7B47C"/>'
ring = lambda x, y, r: f'<circle cx="{x}" cy="{y}" r="{r}" fill="none" stroke="{TC}" stroke-width="9" stroke-dasharray="24 16" opacity=".85"/>'

ill = {}
# 0 hook: big aloe in a pot by a sunny window, pups around it circled
ill["0"] = page(window() + floor + pot(520, 800, 400, 420) + aloe(520, 830, 560, 11, seed=3) +
    aloe(200, 1250, 200, 7, seed=5, tilt=-6) + aloe(860, 1255, 230, 7, seed=8, tilt=5) +
    ring(200, 1160, 150) + ring(860, 1150, 165) + label(200, 960, "صغار", 50) + label(860, 940, "صغار", 50))
# 1 pup ~8 cm with its own roots, soil cross-section, ruler from soil line
U = 62; soil_y = 860
ruler = f'<g filter="url(#sh)"><rect x="720" y="{soil_y-10*U-40}" width="120" height="{10*U+40}" rx="14" fill="#F1D9A6"/></g>'
for k in range(11):
    yy = soil_y - k * U; ln = 60 if k % 2 == 0 else 34
    ruler += f'<line x1="720" y1="{yy}" x2="{720+ln}" y2="{yy}" stroke="{TEXT}" stroke-width="5"/>'
    if k % 2 == 0: ruler += f'<text x="806" y="{yy+13}" font-family="A" font-size="38" fill="{TEXT}">{"٠١٢٣٤٥٦٧٨٩"[k] if k < 10 else "١٠"}</text>'
h8 = soil_y - 8 * U
ill["1"] = page(
    f'<rect y="{soil_y}" width="1080" height="{1440-soil_y}" fill="url(#soil)"/>' +
    "".join(f'<ellipse cx="{random.Random(i).uniform(0,1080):.0f}" cy="{random.Random(i+99).uniform(soil_y+20,1430):.0f}" rx="7" ry="5" fill="#C9A27A" opacity=".5"/>' for i in range(120)) +
    f'<rect y="{soil_y-6}" width="1080" height="14" fill="#7E583C"/>' +
    roots(420, soil_y + 6, 420, seed=11) + aloe(420, soil_y + 10, 8 * U * 1.02, 9, 50, seed=12) + ruler +
    f'<path d="M660,{h8} V{soil_y}" stroke="{MAUVE}" stroke-width="6" stroke-dasharray="14 10"/><path d="M640,{h8} h40 M640,{soil_y} h40" stroke="{MAUVE}" stroke-width="6"/>' +
    label(760, h8 - 110, "٨ سم تقريباً", 46) + label(260, 1260, "له جذوره", 46) + badge("١"))
# 2 mother out of the pot as a root ball, pup pulled away with its roots
ill["2"] = page(floor + f'<g opacity=".5">{pot(150, 1000, 210, 220)}</g>' +
    f'<ellipse cx="420" cy="1190" rx="250" ry="30" fill="#3a2a18" opacity=".18" filter="url(#soft)"/>' +
    roots(420, 1060, 230, "#4A3020", seed=21, w=7) + f'<ellipse cx="420" cy="1000" rx="215" ry="160" fill="url(#soil)"/>' +
    "".join(f'<circle cx="{420+random.Random(i).uniform(-180,180):.0f}" cy="{1000+random.Random(i+7).uniform(-120,130):.0f}" r="6" fill="#C9A27A" opacity=".6"/>' for i in range(40)) +
    aloe(420, 900, 470, 11, seed=22) +
    f'<ellipse cx="830" cy="1200" rx="120" ry="18" fill="#3a2a18" opacity=".18" filter="url(#soft)"/>' +
    roots(830, 1040, 170, seed=23) + aloe(830, 1045, 260, 7, seed=24, tilt=8) +
    f'<path d="M600,760 C670,640 760,650 800,740" stroke="{TC}" stroke-width="13" fill="none" stroke-linecap="round"/>'
    f'<path d="M760,712 L802,745 L812,692" stroke="{TC}" stroke-width="13" fill="none" stroke-linecap="round" stroke-linejoin="round"/>' +
    label(830, 1330, "مع جذوره", 46) + badge("٢"))
# 3 drying two days in the shade: under an awning, sun outside, calendar shows 2
ill["3"] = page(
    f'<rect width="1080" height="1440" fill="url(#bgWarm)"/><circle cx="930" cy="190" r="170" fill="url(#sun)"/>' +
    f'<circle cx="930" cy="190" r="90" fill="#F9C98F"/>' + "".join(f'<line x1="{930+math.cos(a)*120:.0f}" y1="{190+math.sin(a)*120:.0f}" x2="{930+math.cos(a)*175:.0f}" y2="{190+math.sin(a)*175:.0f}" stroke="#F4A96E" stroke-width="12" stroke-linecap="round"/>' for a in [math.radians(d) for d in range(0, 360, 30)]) +
    f'<polygon points="60,1260 1020,1260 1020,470 60,520" fill="url(#bgShade)"/>' +
    f'<g filter="url(#sh)"><path d="M30,520 L1050,450 L1050,520 L30,590 Z" fill="{SAGE}"/></g>' +
    "".join(f'<path d="M{30+i*102},{520-i*7} q51,40 102,-7" fill="#5A5C3E"/>' for i in range(10)) +
    f'<rect x="120" y="585" width="26" height="680" fill="{SAGE}"/><rect x="930" y="520" width="26" height="745" fill="{SAGE}"/>' +
    f'<rect y="1260" width="1080" height="180" fill="#D9BC86"/>' +
    f'<g filter="url(#sh)"><rect x="250" y="1090" width="600" height="56" rx="18" fill="#F4E4C4"/></g>' +
    "".join(f'<line x1="{290+i*40}" y1="1100" x2="{290+i*40}" y2="1138" stroke="#E2CDA2" stroke-width="4"/>' for i in range(13)) +
    f'<g transform="translate(560,1060) rotate(-88)">{roots(0, 6, 150, seed=31)}{aloe(0, 10, 270, 7, seed=32)}</g>' +
    f'<g filter="url(#sh)"><rect x="700" y="680" width="210" height="210" rx="26" fill="{SURF}"/></g><rect x="700" y="680" width="210" height="58" rx="22" fill="{TC}"/><rect x="700" y="716" width="210" height="22" fill="{TC}"/>'
    f'<circle cx="750" cy="680" r="9" fill="{SAGE}"/><circle cx="860" cy="680" r="9" fill="{SAGE}"/>'
    f'<text x="805" y="845" text-anchor="middle" font-family="A" font-size="120" fill="{TEXT}">٢</text>' +
    label(805, 980, "يومين", 46) + label(540, 1370, "في الظل", 46) + badge("٣"), "#FFF8EC")
# 4 planted in gritty cactus mix, pot with holes, water drains out; water only when dry
can = (f'<g transform="translate(690,250) rotate(-28)" filter="url(#sh)"><path d="M0,30 Q0,0 30,0 H200 Q230,0 230,30 V170 Q230,200 200,200 H30 Q0,200 0,170 Z" fill="{MAUVE}"/>'
       f'<path d="M225,60 L380,-30" stroke="{MAUVE}" stroke-width="28" stroke-linecap="round"/><ellipse cx="388" cy="-34" rx="26" ry="16" fill="#A97880"/>'
       f'<path d="M40,0 Q115,-95 190,0" stroke="#74494F" stroke-width="18" fill="none"/></g>')
drops = "".join(f'<path d="M{x},{y} q-15,28 0,36 q15,-8 0,-36 Z" fill="#79AFC8"/>' for x, y in [(395, 1330), (540, 1360), (685, 1330), (470, 1395), (615, 1395)])
ill["4"] = page(f'<rect y="1250" width="1080" height="190" fill="#E7C996"/>' + pot(540, 700, 540, 560, holes=True, cut=True) +
    aloe(540, 780, 400, 9, seed=41) + can + drops +
    label(250, 1080, "تربة صبار", 44) + label(880, 1300, "فتحات", 44) + badge("٤"))

FONT = f"<style>@font-face{{font-family:A;src:url(file://{HERE}/kit/fonts/Almarai-ExtraBold.ttf)}}text{{direction:rtl}}</style>"
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={"width": 1080, "height": 1440})
    for k, svg in ill.items():
        pg.set_content(f'{FONT}<body style="margin:0">{svg}</body>'); pg.wait_for_timeout(400); pg.screenshot(path=f"{out}/s{k}.png")
    b.close()
print("ok", out)

# Tall 1080x1920 version of the hook scene for the cover (scene centred, floor to the bottom).
if len(sys.argv) > 2:
    tall = ill["0"].replace('width="1080" height="1440" viewBox="0 0 1080 1440"', 'width="1080" height="1920" viewBox="0 -170 1080 1920"', 1)
    tall = tall.replace('<rect width="1080" height="1440" fill="url(#bgWarm)"/>', '<rect y="-170" width="1080" height="1920" fill="url(#bgWarm)"/>', 1)
    tall = tall.replace('<rect y="1180" width="1080" height="260" fill="#E7C996"/>', '<rect y="1180" width="1080" height="600" fill="#E7C996"/>', 1)
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(viewport={"width": 1080, "height": 1920})
        tmp = os.path.abspath(os.path.join(out, "_tall.html")); open(tmp, "w").write(f'{FONT}<body style="margin:0">{tall}</body>')
        pg.goto("file://" + tmp); pg.wait_for_timeout(400); pg.screenshot(path=sys.argv[2]); b.close(); os.remove(tmp)
    print("ok", sys.argv[2])
