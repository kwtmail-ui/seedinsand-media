"""Rebuild the owner's sticker-plant clip in the brand theme (reel_v2.mp4). The burned-in white text (0-2.2 s, 8.95 s on) is
removed with clean footage from the same clip: wall patches from text-free frames, and the hand's exit played in reverse
for its entrance. Then Almarai text with no background, and a brand end card."""

import subprocess, os, cv2, numpy as np
from playwright.sync_api import sync_playwright
D=os.path.dirname(os.path.abspath(__file__)); R=os.path.abspath(os.path.join(D,"../../..")); W=os.path.join(R,"_reel"); os.makedirs(W,exist_ok=True)
c=cv2.VideoCapture(f"{D}/clip.mp4"); F=[]
while True:
    ok,f=c.read()
    if not ok: break
    F.append(f)
low=np.zeros((1280,720),np.uint8); low[420:]=255
gray=lambda f:cv2.cvtColor(f,cv2.COLOR_BGR2GRAY)
def align(src,dst):  # warp src so its camera position matches dst (measured below the hand/text area)
    w=np.eye(2,3,dtype=np.float32)
    _,w=cv2.findTransformECC(gray(dst),gray(src),w,cv2.MOTION_AFFINE,(3,100,1e-6),low,5)
    o=cv2.warpAffine(src,w,(720,1280),flags=cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE)
    v=cv2.warpAffine(np.full((1280,720),255,np.uint8),w,(720,1280),flags=cv2.INTER_NEAREST|cv2.WARP_INVERSE_MAP)
    v=cv2.erode(v,np.ones((9,9),np.uint8),borderValue=255); v=(cv2.GaussianBlur(v,(0,0),3)/255.)[...,None]
    return (o*v+dst*(1-v)).astype(np.uint8)       # edges the camera move leaves empty come from the original frame
k=np.zeros((1280,720),np.float32); k[0:172,125:595]=1; k=cv2.GaussianBlur(k,(0,0),7)[...,None]
patch=lambda f,plate:(f*(1-k)+align(plate,f)*k).astype(np.uint8)
G=[f.copy() for f in F]
T=30                                        # last frame before the hand comes in
for i in range(1,T): G[i]=patch(F[i],F[0])
top=np.zeros((1280,720),np.float32); top[:270]=1; top=cv2.GaussianBlur(top,(0,0),10)[...,None]
for i in range(T,54):
    G[i]=align(F[round(np.interp(i,[T,54],[211,196]))],F[i])
    if i<40: G[i]=(G[i]*top+F[i]*(1-top)).astype(np.uint8)  # the watering can is already entering lower down in those frames
for i in range(214,len(F)): G[i]=patch(F[i],F[212])
p=subprocess.Popen(["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","bgr24","-s","720x1280","-r","24","-i","-","-c:v","libx264","-crf","12","-preset","veryfast",f"{W}/clean.mp4"],stdin=subprocess.PIPE)
for f in G: p.stdin.write(f.tobytes())
p.stdin.close(); p.wait()
FONT="".join(f"@font-face{{font-family:A;src:url(file://{R}/kit/fonts/Almarai-{n}.ttf);font-weight:{w}}}" for n,w in(("Bold",700),("ExtraBold",800)))
LOGO=open(f"{R}/kit/logo.svg").read().replace("<svg","<svg width=240 height=240",1)
SHD="text-shadow:0 2px 6px rgba(35,28,18,.75),0 0 26px rgba(35,28,18,.55)"
def card(ar,en): return f'<div style="position:absolute;top:128px;left:0;right:0;text-align:center;{SHD}"><div style="font-weight:800;font-size:82px;line-height:1.2;color:#FFF8EC">{ar}</div><div dir=ltr style="font-weight:700;font-size:36px;line-height:1.2;color:#FFF1DA">{en}</div></div>'
end=f'<div style="position:absolute;inset:0;background:#46482F;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:36px;text-align:center;color:#FFF1DA">{LOGO}<div style="font-weight:800;font-size:84px">بذرة في الرمال</div><div dir=ltr style="font-weight:700;font-size:42px;color:#E9CB8D">Seed in Sand</div><div dir=ltr style="font-weight:800;font-size:46px;color:#F7BD8D;margin-top:20px">seedinsand.com</div></div>'
with sync_playwright() as pw:
    b=pw.chromium.launch(); pg=b.new_page(viewport={"width":1080,"height":1920})
    for n,h in(("c1",card("النبتة مو ورق وبس","A plant is more than its leaves")),("c2",card("النبتة اهتمام","A plant is care")),("ce",end)):
        open(f"{W}/s.html","w").write(f"<html dir=rtl><meta charset=utf-8><style>{FONT}*{{margin:0;box-sizing:border-box}}body{{font-family:A;background:transparent}}</style><body>{h}")
        pg.goto(f"file://{W}/s.html"); pg.wait_for_timeout(300); pg.screenshot(path=f"{W}/{n}.png",omit_background=True)
fl="""[0:v]scale=1080:1920:flags=lanczos,setsar=1,format=yuv420p[v];
[1:v]format=rgba,fade=t=out:st=2.1:d=0.3:alpha=1[a];[2:v]format=rgba,fade=t=in:st=8.75:d=0.35:alpha=1[b];
[v][a]overlay=enable='lt(t,2.45)'[x];[x][b]overlay=enable='gte(t,8.75)',settb=1/24,fps=24[y];
[3:v]format=yuv420p,setsar=1,settb=1/24,fps=24[e];[y][e]xfade=duration=0.5:offset=11.65,format=yuv420p[o];
[4:a]afade=t=out:st=11.6:d=0.6,apad[au]"""
L=lambda n,t:["-loop","1","-framerate","24","-t",t,"-i",f"{W}/{n}.png"]
subprocess.run(["ffmpeg","-y","-v","error","-i",f"{W}/clean.mp4",*L("c1","12.2"),*L("c2","12.2"),*L("ce","2.5"),"-i",f"{D}/clip.mp4","-filter_complex",fl,"-map","[o]","-map","[au]","-t","14.1","-c:v","libx264","-preset","veryfast","-crf","18","-pix_fmt","yuv420p","-c:a","aac","-b:a","160k","-ar","44100","-movflags","+faststart",f"{D}/reel_v2.mp4"],check=True)
