"""Turn a make_photo_carousel.py spec into a YouTube Short (1080x1920, 30 fps, soft original music).
usage: python3 make_carousel_video.py spec.json out.mp4 [preview seconds...]   (previews -> _reel/cv_NN.jpg)
Optional per slide: "dur" (s), "vcta"/"ven" (text used in the video instead of cta/en; "" hides it).
"""
import json,sys,os,html,subprocess,wave,numpy as np
from playwright.sync_api import sync_playwright
R=os.path.dirname(os.path.abspath(__file__));e=html.escape;W=R+"/_reel";os.makedirs(W,exist_ok=True)
sl=json.load(open(sys.argv[1]))["slides"];out=sys.argv[2];FPS=30;X=.55
src=open(R+"/make_photo_carousel.py").read();ns={"R":R};a=src.index("LOGO=");b=src.index("with sync_playwright()");exec(src[a:b],ns);CSS,LOGO=ns["CSS"],ns["LOGO"]
dur=[s.get("dur",3.2 if s.get("cover") else 4.2 if s.get("end") else 3.9) for s in sl];st=[sum(dur[:i]) for i in range(len(sl))];T=sum(dur)
def slide(s):
    bg=s["bg"];dk=bg=="#46482F";fg="#FFF1DA" if dk else "#33352A";ac="#E9CB8D" if dk else "#7A4A50";h=s.get("h",1010 if s.get("cover") else 1050)
    lg=s.get("cover") or s.get("end")
    badge=f'<div class="num a" style="background:{bg};border-color:{bg}"><div style="transform:scale(1.35);height:92px">{LOGO.replace("sbcnak0","lg%d"%sl.index(s))}</div></div>' if lg else f'<div class="num a" style="background:#9E5835;color:#FFF1DA;border-color:{bg}">{e(s["num"])}</div>'
    cta=s.get("vcta",s.get("cta"));en=s.get("ven",s["en"])
    return f'''<section style="background:{bg};color:{fg}"><div class="ph" style="height:{h+80}px"><div class="im" data-z="{s.get("zoom",1)}" style="background-image:url(file://{R}/kit/photos/{s["photo"]});background-position:{s.get("pos","50% 50%")};transform-origin:{s.get("pos","50% 50%")}"></div></div>
<div class="panel" style="top:{h}px;background:{bg}">{badge}<h1 class="a" style="font-size:{s.get("size",84)}px">{e(s["title"]).replace("|","<br>")}</h1>{f'<p class="a">{e(s["text"])}</p>' if s.get("text") else ""}<div class="en a" style="color:{ac}">{e(en)}</div>{f'<div class="a"><span class="sw">{e(cta)}</span></div>' if cta else ""}</div></section>'''
JS=f"const st={json.dumps(st)},du={json.dumps(dur)},X={X};"+"""
const S=[...document.querySelectorAll('section')],c=x=>Math.max(0,Math.min(1,x)),io=x=>x<.5?4*x*x*x:1-Math.pow(-2*x+2,3)/2,o3=x=>1-Math.pow(1-x,3),bk=x=>1+2.6*Math.pow(x-1,3)+1.6*Math.pow(x-1,2);
function render(t){S.forEach((s,i)=>{const l=t-st[i],on=l>=-X/2&&l<du[i]+X/2;s.style.visibility=on?'visible':'hidden';if(!on)return;
 const inn=i?io(c((l+X/2)/X)):1,ou=i<S.length-1?io(c((l-du[i]+X/2)/X)):0;s.style.transform=`translateX(${-1080*(1-inn)+1080*ou}px)`;
 const im=s.querySelector('.im'),q=c((l+X)/(du[i]+2*X));im.style.transform=`scale(${+im.dataset.z*(i%2?1.09-.08*q:1.01+.08*q)})`;
 s.querySelectorAll('.a').forEach((e,j)=>{if(!i&&j<2){return}const p=c((l-.05-.16*j)/.5);if(e.classList.contains('num')){e.style.transform=`scale(${Math.max(0,bk(p))})`}else{e.style.opacity=p;e.style.transform=`translateY(${46*(1-o3(p))}px)`}})})}"""
def music(p):
    sr=44100;n=int(T*sr);a=np.zeros(n)
    def add(t,s):
        i=int(t*sr);s=s[:max(0,n-i)];a[i:i+len(s)]+=s
    H=lambda s:220*2**(s/12)
    def kal(f,v):
        t=np.arange(int(2.2*sr))/sr;return v*np.minimum(1,t*200)*(np.exp(-t*2.6)*np.sin(2*np.pi*f*t)+.25*np.exp(-t*7)*np.sin(2*np.pi*f*3*t))
    def pad(f,d,v):
        t=np.arange(int(d*sr))/sr;env=np.minimum(1,t/.9)*np.minimum(1,(d-t)/.9);return v*env*sum(np.sin(2*np.pi*f*k*t+.6*np.sin(2*np.pi*.17*t+k))/k**2 for k in(1,1.003,2))
    ch=[[-4,3,8,12],[1,5,8,13],[-7,0,5,8],[-2,3,7,10]];bar=2.6;pat=[0,2,3,1,2,3]
    for b in range(int(T/bar)+1):
        c=ch[b%4]
        for s in c[:3]: add(b*bar,pad(H(s-12),bar+.9,.045))
        for j,k in enumerate(pat): add(b*bar+j*bar/6,kal(H(c[k]+12),.10 if j%2==0 else .07))
    w=np.random.default_rng(1).normal(0,1,int(.5*sr));w=np.convolve(w,np.ones(25)/25,'same')*np.sin(np.linspace(0,np.pi,len(w)))**2
    for s in st[1:]: add(s-.28,.10*w)
    f=np.ones(n);k=int(1.4*sr);f[-k:]=np.linspace(1,0,k)**1.5;a=np.tanh(a*1.5)*f;a*=.6/np.abs(a).max()
    with wave.open(p,"wb") as o:o.setnchannels(1);o.setsampwidth(2);o.setframerate(sr);o.writeframes((a*32767).astype('<i2').tobytes())
with sync_playwright() as pw:
    b=pw.chromium.launch();pg=b.new_page(viewport={"width":1080,"height":1920})
    h=W+"/cv.html";open(h,"w").write(f'<html dir=rtl><meta charset=utf-8><style>{CSS}html{{overflow:hidden}}#w{{position:fixed;inset:0;overflow:hidden;direction:ltr}}section{{position:absolute;top:0;left:0;width:1080px;height:1920px;overflow:hidden;direction:rtl}}</style><body><div id=w>{"".join(map(slide,sl))}</div><script>{JS}</script>');pg.goto("file://"+h);pg.evaluate("document.fonts.ready");pg.evaluate("render(0)");pg.wait_for_timeout(500)
    if len(sys.argv)>3:
        for i,t in enumerate(sys.argv[3:]): pg.evaluate("t=>render(t)",float(t));pg.screenshot(path=f"{W}/cv_{i:02d}.jpg",type="jpeg",quality=85)
        print("total",T);sys.exit()
    music(W+"/cv.wav")
    f=subprocess.Popen(["ffmpeg","-y","-v","error","-f","image2pipe","-c:v","mjpeg","-r",str(FPS),"-i","-","-i",W+"/cv.wav","-c:v","libx264","-preset","veryfast","-crf","19","-pix_fmt","yuv420p","-c:a","aac","-b:a","160k","-t",f"{T:.3f}","-movflags","+faststart",out],stdin=subprocess.PIPE)
    for i in range(int(T*FPS)): pg.evaluate("t=>render(t)",i/FPS);f.stdin.write(pg.screenshot(type="jpeg",quality=94))
    f.stdin.close();f.wait();print("ok",out,round(T,1))
