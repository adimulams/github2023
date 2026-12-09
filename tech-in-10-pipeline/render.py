import sys, json, math, subprocess, os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from topics import ALL as VIDEOS
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np, soundfile as sf, glob
slug=sys.argv[1]   # run from the work dir that holds {slug}.json and {slug}_{i}.wav (see audio.py)
V=[v for v in VIDEOS if v["slug"]==slug][0]
T=json.load(open(f"{slug}.json")); tm=T["timings"]; D=max(15.0,T["total"])
W,H,FPS,S=1080,1920,30,2
FB="/usr/share/fonts/truetype/google-fonts/ofl/dmsans/DMSans[opsz,wght].ttf"
if not os.path.exists(FB):
    _c=glob.glob("/usr/share/fonts/**/DMSans*.ttf",recursive=True)+glob.glob(os.path.expanduser("~/**/DMSans*.ttf"),recursive=True)
    FB=_c[0] if _c else os.environ.get("FONT_PATH","DejaVuSans-Bold.ttf")  # run: pip fonts or download DMSans[opsz,wght].ttf from github.com/google/fonts
def font(sz,w=700):
    f=ImageFont.truetype(FB,int(sz*S))
    try: f.set_variation_by_axes([14,w])
    except Exception: pass
    return f
bg=Image.new("RGB",(W,H)); px=bg.load()
for y in range(H):
    for x in range(W):
        gx=(x-W/2)/W; gy=(y-700)/H
        g=max(0,1-math.sqrt(gx*gx*1.6+gy*gy*1.2)*1.7)
        px[x,y]=(int(14+g*70),int(12+g*22),int(34+g*95))
bg=bg.resize((W*S,H*S))
ACC=(150,110,255); CYAN=(110,170,255); TXT=(240,238,255); MUTED=(170,165,210); PANEL=(24,26,64); EDGE=(70,75,150)
def ease(x): x=max(0,min(1,x)); return 1-(1-x)**3
def rr(d,box,fill,outline,wd=3,r=26): d.rounded_rectangle([v*S for v in box],radius=r*S,fill=fill,outline=outline,width=wd*S)
def ctext(d,txt,cx,y,f,col): w=d.textlength(txt,font=f); d.text((cx*S-w/2,y*S),txt,font=f,fill=col)
def fit(d,txt,size,w,maxw):
    while d.textlength(txt,font=font(size,w))/S>maxw and size>30: size-=2
    return font(size,w),size
def glow(im,box,k):
    g=Image.new("RGBA",im.size,(0,0,0,0)); gd=ImageDraw.Draw(g)
    gd.rounded_rectangle([v*S for v in box],radius=26*S,outline=ACC+(int(200*k),),width=10*S)
    g=g.filter(ImageFilter.GaussianBlur(18*S)); im.paste(g,(0,0),g)
xs=[60,395,730]; BW,BH,BY=290,170,720
cs,ce=tm[1]; es,ee=tm[2]; ts,te=tm[3]
os.makedirs(f"frames_{slug}",exist_ok=True)
N=int(D*FPS)
for fi in range(N):
    t=fi/FPS
    im=bg.copy().convert("RGBA"); d=ImageDraw.Draw(im)
    rr(d,(240,140,840,204),(40,36,100),ACC,3,32)
    ctext(d,V["tag"],540,158,font(28,600),CYAN)
    off=(1-ease(t/0.6))*40
    f,_=fit(d,V["title"],92,800,960); ctext(d,V["title"],540,290+off,f,TXT)
    f,_=fit(d,V["subtitle"],44,500,960); ctext(d,V["subtitle"],540,420+off,f,(190,150,255))
    # boxes during concept
    for i,(nm,sb) in enumerate(V["boxes"]):
        st=cs+0.25+i*(ce-cs-0.6)/3
        p=ease((t-st)/0.45)
        if p<=0: continue
        yo=(1-p)*60; x=xs[i]; box=(x,BY+yo,x+BW,BY+BH+yo)
        rr(d,box,PANEL,ACC if i==2 else EDGE,4 if i==2 else 3)
        f,_=fit(d,nm,46,800,BW-30); ctext(d,nm,x+BW/2,BY+yo+30,f,TXT)
        f,_=fit(d,sb,28,500,BW-30); ctext(d,sb,x+BW/2,BY+yo+104,f,MUTED)
        act=min(2,int((t-cs)/max(0.1,(ce-cs))*3)) if cs<=t<=ce+0.5 else -1
        if i==act:
            glow(im,box,0.5+0.5*math.sin(t*6)); d=ImageDraw.Draw(im)
        rr(d,(x,BY+yo+BH+55,x+BW,BY+yo+BH+135),(20,22,56),EDGE,2,18)
        f,_=fit(d,V["under"][i],30,600,BW-24); ctext(d,V["under"][i],x+BW/2,BY+yo+BH+78,f,TXT if i<2 else (200,170,255))
        d.line([(x+BW/2)*S,(BY+yo+BH)*S,(x+BW/2)*S,(BY+yo+BH+55)*S],fill=EDGE,width=3*S)
        if i<2:
            nx=ease((t-(cs+0.25+(i+1)*(ce-cs-0.6)/3)+0.3)/0.4)
            if nx>0:
                ax=x+BW+8; ay=BY+BH/2
                d.line([ax*S,ay*S,(ax+int(55*nx))*S,ay*S],fill=ACC,width=4*S)
                if nx>0.9: d.polygon([((ax+55)*S,(ay-10)*S),((ax+55)*S,(ay+10)*S),((ax+72)*S,ay*S)],fill=ACC)
    # example panel
    p=ease((t-es)/0.5)
    if p>0:
        y0=1090+(1-p)*50
        rr(d,(60,y0,1020,y0+400),PANEL,ACC,3,28)
        d.rounded_rectangle([90*S,(y0+28)*S,330*S,(y0+80)*S],radius=14*S,fill=(60,50,140))
        ctext(d,"EXAMPLE",210,y0+38,font(30,800),(220,205,255))
        f,_=fit(d,V["ex_title"].split(": ")[1],44,700,600)
        d.text((350*S,(y0+30)*S),V["ex_title"].split(": ")[1],font=f,fill=TXT)
        for j,ln in enumerate(V["ex_lines"]):
            lp=ease((t-(es+0.35+j*(ee-es-0.5)/3))/0.4)
            if lp<=0: continue
            f,_=fit(d,ln,42,600,860)
            d.text(((100+(1-lp)*40)*S,(y0+120+j*85)*S),ln,font=f,fill=TXT if lp>0.5 else MUTED)
    # takeaway
    p=ease((t-ts)/0.5)
    if p>0:
        y=1590+(1-p)*60
        rr(d,(60,y,1020,y+130),(30,28,80),ACC,3,24)
        d.ellipse([90*S,(y+41)*S,138*S,(y+89)*S],outline=ACC,width=4*S); ctext(d,"i",114,y+45,font(34,800),ACC)
        f,_=fit(d,V["takeaway"],42,700,800); d.text((165*S,(y+38)*S),V["takeaway"],font=f,fill=TXT)
    d.rectangle([0,(H-14)*S,int(W*S*t/D),H*S],fill=ACC)
    im.convert("RGB").resize((W,H),Image.LANCZOS).save(f"frames_{slug}/f{fi:04d}.png")
# audio
sr=44100; tt=np.arange(int(sr*D))/sr
notes=[261.63,329.63,392.0,329.63,293.66,349.23,440.0,349.23]
m=np.zeros_like(tt); beat=0.3125
for i in range(int(D/beat)):
    f0=notes[i%8]; st=int(i*beat*sr); n=int(0.25*sr)
    if st+n>len(m): break
    sg=np.arange(n)/sr; m[st:st+n]+=(np.sin(2*np.pi*f0*sg)+0.3*np.sin(4*np.pi*f0*sg))*np.exp(-sg*9)*0.5
m=m/np.max(np.abs(m))*0.5
sf.write(f"music_{slug}.wav",m.astype(np.float32),sr)
ins=["-i",f"music_{slug}.wav"]+sum([["-i",f"{slug}_{i}.wav"] for i in range(4)],[])
fl="[0]volume=0.16[m];"+"".join(f"[{i+1}]adelay={int(tm[i][0]*1000)}|{int(tm[i][0]*1000)},volume=1.4[a{i}];" for i in range(4))+"[m][a0][a1][a2][a3]amix=inputs=5:normalize=0,alimiter=limit=0.95,atrim=0:%.2f[o]"%D
subprocess.run(["ffmpeg","-y","-loglevel","error"]+ins+["-filter_complex",fl,"-map","[o]","-ar","44100",f"audio_{slug}.wav"],check=True)
subprocess.run(["ffmpeg","-y","-loglevel","error","-framerate","30","-i",f"frames_{slug}/f%04d.png","-i",f"audio_{slug}.wav","-map","0:v","-map","1:a","-c:v","libx264","-pix_fmt","yuv420p","-crf","22","-preset","veryfast","-c:a","aac","-b:a","128k","-shortest","-movflags","+faststart",f"{slug}.mp4"],check=True)
print("done",slug,D)
