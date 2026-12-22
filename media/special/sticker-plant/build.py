"""Rebuild the owner's sticker-plant clip in the brand theme: sliding Almarai banners cover the burned-in white text
(visible in clip.mp4 at 0-2.2 s and from 8.75 s on), then a brand end card. Output: reel.mp4"""
import subprocess, os
from playwright.sync_api import sync_playwright
D=os.path.dirname(os.path.abspath(__file__)); R=os.path.abspath(os.path.join(D,"../../..")); W=os.path.join(R,"_reel"); os.makedirs(W,exist_ok=True)
FONT="".join(f"@font-face{{font-family:A;src:url(file://{R}/kit/fonts/Almarai-{n}.ttf);font-weight:{w}}}" for n,w in(("Bold",700),("ExtraBold",800)))
LOGO=open(f"{R}/kit/logo.svg").read().replace("<svg","<svg width=240 height=240",1)
def card(ar,en,bg,fg,fg2): return f'<div style="position:absolute;top:0;left:0;right:0;height:410px;background:{bg};border-radius:0 0 64px 64px;padding-top:215px;text-align:center;box-shadow:0 10px 36px rgba(0,0,0,.3)"><div style="font-weight:800;font-size:84px;line-height:1.25;color:{fg}">{ar}</div><div dir=ltr style="font-weight:700;font-size:36px;color:{fg2};margin-top:4px">{en}</div></div>'
end=f'<div style="position:absolute;inset:0;background:#46482F;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:36px;text-align:center;color:#FFF1DA">{LOGO}<div style="font-weight:800;font-size:84px">بذرة في الرمال</div><div dir=ltr style="font-weight:700;font-size:42px;color:#E9CB8D">Seed in Sand</div><div dir=ltr style="font-weight:800;font-size:46px;color:#F7BD8D;margin-top:20px">seedinsand.com</div></div>'
with sync_playwright() as pw:
    b=pw.chromium.launch(); pg=b.new_page(viewport={"width":1080,"height":1920})
    for n,h in(("c1",card("النبتة مو ورق وبس","A plant is more than its leaves","#FFF1DA","#33352A","#8B5D63")),("c2",card("النبتة اهتمام","A plant is care","#46482F","#FFF1DA","#E9CB8D")),("ce",end)):
        open(f"{W}/s.html","w").write(f"<html dir=rtl><meta charset=utf-8><style>{FONT}*{{margin:0;box-sizing:border-box}}body{{font-family:A;background:transparent}}</style><body>{h}")
        pg.goto(f"file://{W}/s.html"); pg.wait_for_timeout(300); pg.screenshot(path=f"{W}/{n}.png",omit_background=True)
fl="""[0:v]scale=1080:1920:flags=lanczos,setsar=1,format=yuv420p[v];
[v][1:v]overlay=x=0:y='-480*pow(clip((t-2.2)/0.4,0,1),2)':enable='lt(t,2.62)'[x];
[x][2:v]overlay=x=0:y='-480*pow(1-clip((t-8.3)/0.4,0,1),2)':enable='gte(t,8.3)',settb=1/24,fps=24[y];
[3:v]format=yuv420p,setsar=1,settb=1/24,fps=24[e];[y][e]xfade=duration=0.5:offset=11.65,format=yuv420p[o];
[4:a]afade=t=out:st=11.6:d=0.6,apad[au]"""
L=lambda n,t:["-loop","1","-framerate","24","-t",t,"-i",f"{W}/{n}.png"]
subprocess.run(["ffmpeg","-y","-v","error","-i",f"{D}/clip.mp4",*L("c1","12.2"),*L("c2","12.2"),*L("ce","2.5"),"-i",f"{D}/clip.mp4","-filter_complex",fl,"-map","[o]","-map","[au]","-t","14.1","-c:v","libx264","-preset","veryfast","-crf","18","-pix_fmt","yuv420p","-c:a","aac","-b:a","160k","-ar","44100","-movflags","+faststart",f"{D}/reel.mp4"],check=True)
