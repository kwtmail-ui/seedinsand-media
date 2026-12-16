"""Build a 1080x1920 reel (~12-18 s) from photos + bilingual captions.
usage: python3 make_reel.py spec.json out.mp4
spec: {"scenes":[{"photo":"then.jpg","ar":"...","en":"...","dur":3.6,"tag":"..."}], "end":{"ar":"...","en":"..."}}
Photos come from kit/photos. Silent AAC track included (platforms need audio).
"""
import json, sys, os, html, subprocess
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__))
spec = json.load(open(sys.argv[1])); out = sys.argv[2]
work = os.path.join(HERE, "_reel"); os.makedirs(work, exist_ok=True)
e = html.escape
FONT = f"""@font-face{{font-family:A;src:url(file://{HERE}/kit/fonts/Almarai-Bold.ttf);font-weight:700}}
@font-face{{font-family:A;src:url(file://{HERE}/kit/fonts/Almarai-ExtraBold.ttf);font-weight:800}}
*{{margin:0;box-sizing:border-box}}body{{width:1080px;height:1920px;font-family:A;background:transparent}}"""
LOGO = open(os.path.join(HERE, "kit/logo.svg")).read()
def shot(pg, body, path, bg="transparent"):
    tmp = os.path.join(work, "_s.html")
    open(tmp, "w").write(f"<html dir=rtl><head><meta charset=utf-8><style>{FONT} body{{background:{bg}}}</style></head><body>{body}</body></html>")
    pg.goto("file://" + tmp); pg.wait_for_timeout(300); pg.screenshot(path=path, omit_background=(bg == "transparent"))
scenes = spec["scenes"]; X = 0.9
with sync_playwright() as pw:
    b = pw.chromium.launch(); pg = b.new_page(viewport={"width": 1080, "height": 1920})
    # photo frames: cover-crop into 1080x1440 top area over cream
    CARD_BG = ["#FFF1DA", "#E9CB8D", "#46482F", "#F7BD8D"]
    for i, s in enumerate(scenes):
        if not s.get("photo"):  # pure design scene: big text on a brand colour
            bg = s.get("bg", CARD_BG[i % len(CARD_BG)]); fg = "#FFF1DA" if bg == "#46482F" else "#33352A"; fg2 = "#E9CB8D" if bg == "#46482F" else "#8B5D63"
            shot(pg, f"""<div style="position:absolute;inset:0;background:{bg}"></div>""", f"{work}/p{i}.png", bg)
            big = f'<div style="font-size:150px;line-height:1">{e(s["big"])}</div>' if s.get("big") else ""
            shot(pg, f"""<div style="position:absolute;inset:0;padding:150px 100px;display:flex;flex-direction:column;justify-content:center;gap:40px;color:{fg}">{big}
            <div style="font-weight:800;font-size:{s.get('size',88)}px;line-height:1.35">{e(s['ar'])}</div>
            <div style="direction:ltr;text-align:left;font-weight:700;font-size:44px;line-height:1.4;color:{fg2}">{e(s.get('en',''))}</div></div>""", f"{work}/t{i}.png")
            continue
        shot(pg, f"""<div style="position:absolute;inset:0;background:#FFF1DA"></div>
        <img src="file://{HERE}/kit/photos/{e(s['photo'])}" style="position:absolute;top:0;left:0;width:1080px;height:1440px;object-fit:cover">""", f"{work}/p{i}.png", "#FFF1DA")
        tag = f'<div style="position:absolute;top:110px;right:70px;background:rgba(255,248,236,.94);color:#33352A;font-weight:800;font-size:46px;border-radius:999px;padding:14px 34px">{e(s["tag"])}</div>' if s.get("tag") else ""
        shot(pg, f"""{tag}<div style="position:absolute;top:1440px;left:0;right:0;bottom:0;padding:70px 80px;display:flex;flex-direction:column;gap:22px;justify-content:center">
        <div style="font-weight:800;font-size:{s.get('size',64)}px;line-height:1.35;color:#33352A">{e(s['ar'])}</div>
        <div style="direction:ltr;text-align:left;font-weight:700;font-size:36px;line-height:1.35;color:#8B5D63">{e(s.get('en',''))}</div></div>""", f"{work}/t{i}.png")
    end = spec["end"]
    shot(pg, f"""<div style="position:absolute;inset:0;background:#46482F;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:40px;padding:120px;text-align:center;color:#FFF1DA">
      <div style="width:240px;height:240px">{LOGO.replace('<svg', '<svg width=240 height=240', 1)}</div>
      <div style="font-weight:800;font-size:76px;line-height:1.35">{e(end['ar'])}</div>
      <div style="direction:ltr;font-weight:700;font-size:40px;color:#E9CB8D;line-height:1.4">{e(end.get('en',''))}</div>
      <div style="margin-top:30px;direction:ltr;font-weight:800;font-size:46px;color:#F7BD8D">seedinsand.com</div></div>""", f"{work}/end.png", "#46482F")
D = [s.get("dur", 3.6) for s in scenes] + [spec["end"].get("dur", 3.4)]
n = len(scenes); inp = []; fl = []
for i in range(n):
    inp += ["-loop", "1", "-framerate", "30", "-t", str(D[i]), "-i", f"{work}/p{i}.png"]
    fl.append(f"[{i}:v]scale=w='trunc((1084+60*t/{D[i]})/2)*2':h=-2:eval=frame:flags=lanczos,crop=1080:1920:(iw-1080)/2:0,setsar=1,format=yuv420p,fps=30[v{i}]")
inp += ["-loop", "1", "-framerate", "30", "-t", str(D[n]), "-i", f"{work}/end.png"]
fl.append(f"[{n}:v]scale=1080:1920,setsar=1,format=yuv420p,fps=30[v{n}]")
starts = [0.0]; prev = "v0"
for i in range(1, n + 1):
    starts.append(starts[-1] + D[i - 1] - X)
    fl.append(f"[{prev}][v{i}]xfade=transition=fade:duration={X}:offset={starts[i]:.2f}[x{i}]"); prev = f"x{i}"
total = sum(D) - X * n; k = n + 1; base = prev
for i in range(n):
    inp += ["-loop", "1", "-framerate", "30", "-t", f"{total:.2f}", "-i", f"{work}/t{i}.png"]
    fin = f",fade=t=in:st={starts[i]+X/2:.2f}:d=0.4:alpha=1" if i else ""
    fl.append(f"[{k}:v]format=rgba{fin},fade=t=out:st={starts[i+1]-0.35:.2f}:d=0.4:alpha=1[t{i}]")
    fl.append(f"[{base}][t{i}]overlay=0:0:format=auto[b{i}]"); base = f"b{i}"; k += 1
fl.append(f"[{base}]format=yuv420p,fade=t=in:st=0:d=0.5,fade=t=out:st={total-0.5:.2f}:d=0.5[vout]")
cmd = ["ffmpeg", "-y", "-loglevel", "error", *inp, "-f", "lavfi", "-t", f"{total:.2f}", "-i", "anullsrc=r=44100:cl=stereo",
       "-filter_complex", ";".join(fl), "-map", "[vout]", "-map", f"{k}:a", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
       "-pix_fmt", "yuv420p", "-r", "30", "-c:a", "aac", "-b:a", "96k", "-shortest", "-movflags", "+faststart", out]
r = subprocess.run(cmd, capture_output=True, text=True)
print("ok" if r.returncode == 0 else r.stderr[-600:], out, f"{total:.1f}s")
