"""Animated radish lesson: renders anim.html frame by frame, synthesises original music/sfx, writes media/2026-12-25/reel.mp4
usage: python3 build.py            full render
       python3 build.py 1.2 3.9    preview stills only (seconds) -> _reel/prev_*.jpg"""
import os,sys,subprocess,wave,numpy as np
from playwright.sync_api import sync_playwright
D=os.path.dirname(os.path.abspath(__file__));R=os.path.abspath(D+"/../..");W=R+"/_reel";os.makedirs(W,exist_ok=True);DUR=18.0;FPS=30
def audio():
    sr=44100;n=int(DUR*sr);a=np.zeros(n);rng=np.random.default_rng(3)
    def add(t,s):
        i=int(t*sr);s=s[:max(0,n-i)];a[i:i+len(s)]+=s
    def pluck(f,d=.7,v=.13):
        t=np.arange(int(d*sr))/sr;return v*np.exp(-t*6)*(np.sin(2*np.pi*f*t)+.35*np.sin(4*np.pi*f*t)+.12*np.sin(6*np.pi*f*t))*np.minimum(1,t*250)
    def sweep(f0,f1,d,v):
        t=np.arange(int(d*sr))/sr;return v*np.sin(2*np.pi*(f0*t+(f1-f0)*t*t/(2*d)))*np.exp(-t*5/d*.6)*np.minimum(1,t*300)
    N={k:261.63*2**(s/12) for k,s in dict(C=0,D=2,E=4,G=7,A=9,c=12,d=14,e=16,g=19).items()}
    beat=.3
    for bar in range(int(DUR/beat)//8+1):
        for j,k in enumerate(["CGecAecG","AEcAGEcD","CGecAecg","DGdAGEDC"][bar%4]):
            t=(bar*8+j)*beat
            if t<DUR-.9: add(t,pluck(N[k],v=.10 if j%2 else .13))
        for j,f in((0,130.8),(4,[98,110,98,98][bar%4])):
            t=(bar*8+j)*beat
            if t<DUR-.9: add(t,pluck(f,1.0,.16))
    for t in(.12,12.95,13.11,13.27): add(t,sweep(180,760,.22,.3))
    add(2.05,sweep(900,160,.42,.14))
    for i in range(3): add(2.75+i*.22+.40,sweep(320,120,.12,.3)); add(5.25+i*.03,sweep(300,620,.16,.13))
    w=rng.normal(0,1,int(1.6*sr));w=np.convolve(w,np.ones(9)/9,'same');e=np.minimum(1,np.minimum(np.arange(len(w))/8000,(len(w)-np.arange(len(w)))/8000));add(8.2,.05*w*e)
    for i in range(5): add(10.2+i*.5,sweep(420+90*i,520+90*i,.1,.14))
    f=np.ones(n);f[-int(.9*sr):]=np.linspace(1,0,int(.9*sr));a=np.tanh(a*1.15)*f*.8
    with wave.open(W+"/a.wav","wb") as o:o.setnchannels(1);o.setsampwidth(2);o.setframerate(sr);o.writeframes((a*32767).astype('<i2').tobytes())
with sync_playwright() as pw:
    b=pw.chromium.launch();p=b.new_page(viewport={"width":1080,"height":1920});p.goto("file://"+D+"/anim.html")
    p.evaluate("l=>{const e=document.getElementById('logo');e.innerHTML=l;const s=e.querySelector('svg');s.setAttribute('width',250);s.setAttribute('height',250)}",open(R+"/kit/logo.svg").read())
    p.evaluate("Promise.all([document.fonts.load('800 40px A','١س'),document.fonts.load('700 40px A','a')])")
    if len(sys.argv)>1:
        for i,t in enumerate(sys.argv[1:]): p.evaluate("t=>render(t)",float(t));p.screenshot(path=f"{W}/prev_{i:02d}.jpg",type="jpeg",quality=80)
        sys.exit()
    audio()
    f=subprocess.Popen(["ffmpeg","-y","-v","error","-f","image2pipe","-c:v","mjpeg","-r",str(FPS),"-i","-","-i",W+"/a.wav","-c:v","libx264","-preset","veryfast","-crf","18","-pix_fmt","yuv420p","-c:a","aac","-b:a","160k","-t",str(DUR),"-movflags","+faststart",R+"/media/2026-12-25/reel.mp4"],stdin=subprocess.PIPE)
    for i in range(int(DUR*FPS)): p.evaluate("t=>render(t)",i/FPS);f.stdin.write(p.screenshot(type="jpeg",quality=95))
    f.stdin.close();f.wait()
