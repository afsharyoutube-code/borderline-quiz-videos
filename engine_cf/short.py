import sys, json, math, subprocess, numpy as np, soundfile as sf, random
sys.path.insert(0,'/home/claude/dp'); from render import *
from scipy.signal import butter, lfilter
W2,H2=1080,1920; FPS=30
ns={}; exec(open('sh/lines.py').read(),ns); L=ns['L']; D=json.load(open('sh/dur.json'))
GAP=0.22; starts=[]; t=0.15
for d in D: starts.append(t); t+=d+GAP
T=t+1.4; NF=int(T*FPS)
VBG=BG.resize((W2*2,H2)).crop((W2//2,0,W2//2+W2,H2)).convert('RGBA')
WHITE=(240,234,220)

def bigc(d,y,txt,f,fill,stroke=0):
    b=d.textbbox((0,0),txt,font=f)
    while b[2]-b[0]>900 and f.size>30:
        f=ImageFont.truetype(f.path,int(f.size*0.92)); b=d.textbbox((0,0),txt,font=f)
    d.text(((W2-(b[2]-b[0]))/2,y),txt,font=f,fill=fill,stroke_width=stroke,stroke_fill=(0,0,0))

def person(d,x,y,s,col):
    d.ellipse([x-s*.22,y,x+s*.22,y+s*.44],fill=col); d.rounded_rectangle([x-s*.35,y+s*.5,x+s*.35,y+s*1.3],radius=int(s*.2),fill=col)

TENT=tent().crop((360,190,1560,890)).convert('RGBA')
def vis(key,lt,dur):
    img=VBG.copy(); d=ImageDraw.Draw(img); p=min(1,lt/max(dur,.01))
    if key=='nine':
        bigc(d,260,'1959',SERIF(230),RED)
        n=min(9,int(lt/ (dur*0.75)*9)+1)
        for i in range(n):
            x=180+(i%3)*360; y=680+(i//3)*260; person(d,x,y,170,WHITE)
    elif key=='nobody':
        for i in range(9):
            x=180+(i%3)*360; y=680+(i//3)*260; person(d,x,y,170,(70,66,60))
        bigc(d,300,'0 CAME BACK',SERIF(140),RED)
    elif key in ('tent','inside'):
        c=TENT.resize((1020,595)); img.alpha_composite(c,(30,560))
        if key=='inside':
            for j,(x,y) in enumerate([(380,380),(430,350),(470,330)]):
                q=min(1,max(0,(lt-j*.12)/.18)); X=30+x*0.85; Y=560+y*0.85
                d.line([X,Y+34,X+17*q,Y+34+68*q],fill=RED,width=12)
            bigc(d,300,'FROM THE',SERIF(120),WHITE); bigc(d,1240,'INSIDE',SERIF(200),RED)
        else: bigc(d,300,'THE TENT',SERIF(150),WHITE)
    elif key=='cold':
        bigc(d,330,'-25°C',SERIF(260),(150,190,235))
        d.rounded_rectangle([490,700,590,1300],radius=50,outline=WHITE,width=8)
        h=int(560*(1-p*0.85)); d.rounded_rectangle([510,1280-h,570,1280],radius=30,fill=(120,170,230))
        img=Image.blend(img,Image.new('RGBA',img.size,(30,60,110,255)),0.18)
    elif key=='feet':
        bigc(d,260,'NO BOOTS',SERIF(170),WHITE)
        n=int(p*16)+1
        for i in range(n):
            x=540+(-1)**i*55; y=1500-i*60; d.ellipse([x-24,y-38,x+24,y+38],fill=(225,215,195))
    elif key=='fire':
        bigc(d,260,'ALMOST NAKED',SERIF(130),WHITE)
        r=random.Random(int(lt*12)); g=Image.new('RGBA',img.size,(0,0,0,0)); gd=ImageDraw.Draw(g)
        for i in range(60):
            x=540+r.gauss(0,50); y=1150-abs(r.gauss(0,120)); s=r.uniform(15,45)
            gd.ellipse([x-s,y-s,x+s,y+s],fill=(255,int(r.uniform(80,170)),20,110))
        gd.ellipse([290,900,790,1350],fill=(255,110,20,70))
        img.alpha_composite(g.filter(ImageFilter.GaussianBlur(30)))
        f2=Image.new('RGBA',img.size,(0,0,0,0)); fd=ImageDraw.Draw(f2)
        for i in range(14):
            x=540+r.gauss(0,35); h=r.uniform(120,260); w=r.uniform(25,50)
            fd.polygon([(x-w,1190),(x+w,1190),(x+r.gauss(0,15),1190-h)],fill=(255,int(r.uniform(120,210)),30,230))
        img.alpha_composite(f2.filter(ImageFilter.GaussianBlur(7))); d=ImageDraw.Draw(img)
        for a in (-20,15): d.line([540-140,1200+a*0.2,540+140,1215-a*0.2],fill=(45,30,20),width=26)
    elif key in ('ribs','marks'):
        bigc(d,240,'BROKEN RIBS' if key=='ribs' else 'NO MARKS?',SERIF(150),RED if key=='ribs' else WHITE)
        d.line([540,600,540,1400],fill=WHITE,width=10)
        for i in range(8):
            y=680+i*85; d.arc([220,y-60,860,y+140],200,340,fill=WHITE,width=9)
        if key=='ribs':
            for (x,y) in [(330,780),(760,950),(300,1120)]: d.line([x-30,y-30,x+10,y+5,x-10,y+20,x+30,y+40],fill=RED,width=8)
    elif key in ('stamp','force'):
        c=paper(940,700,9); cd=ImageDraw.Draw(c); cd.text((50,50),'OFFICIAL CONCLUSION',font=TYPEB(48),fill=RED)
        cd.text((50,140),'USSR · 1959',font=TYPE(44),fill=INK)
        txt='"a compelling\nnatural force"'; n=len(txt) if key=='force' else int(len(txt)*p*0.6)
        cd.text((50,260),txt[:n],font=TYPEB(70),fill=INK)
        img.alpha_composite(c,(70,560))
        if key=='force':
            s=max(1,2.2-lt*6); st=Image.new('RGBA',(820,230),(0,0,0,0)); sd=ImageDraw.Draw(st)
            sd.rectangle([8,8,812,222],outline=RED+(235,),width=12); bigc2=TYPEB(110); b=sd.textbbox((0,0),'CASE CLOSED',font=bigc2)
            sd.text(((820-(b[2]-b[0]))/2,50),'CASE CLOSED',font=bigc2,fill=RED+(235,))
            st=st.rotate(10,expand=True).resize((int(st.width*s*1.05),int(st.height*s*1.1)))
            img.alpha_composite(st,(W2//2-st.width//2,1100-st.height//2))
    elif key=='end':
        bigc(d,600,'WHAT',SERIF(230),WHITE); bigc(d,840,'HAPPENED?',SERIF(170),RED)
        bigc(d,1150,'full case file on the channel',TYPE(46),(190,180,160))
    return img

HIT={'inside','force','nobody'}
def frame(fi):
    t=fi/FPS; idx=max([i for i,s in enumerate(starts) if s<=t] or [0]); key,txt=L[idx]
    if idx==len(L)-1 and t>starts[idx]+D[idx]: pass
    lt=t-starts[idx]; dur=D[idx]+GAP
    img=vis(key,lt,dur)
    # punch zoom + shake
    z=1+0.10*max(0,1-lt/0.25)+0.03*min(1,lt/dur)
    if z!=1:
        w,h=int(W2*z),int(H2*z); img=img.resize((w,h)); img=img.crop(((w-W2)//2,(h-H2)//2,(w-W2)//2+W2,(h-H2)//2+H2))
    if key in HIT and lt<0.3:
        r=random.Random(fi); dx,dy=r.randint(-18,18),r.randint(-18,18); img=ImageChops_offset(img,dx,dy)
    d=ImageDraw.Draw(img)
    # captions: word by word
    words=txt.split(); tot=sum(len(w)+1 for w in words); acc=0; cur=0; prog=min(1,lt/max(D[idx],.01))
    for i,w in enumerate(words):
        acc+=len(w)+1
        if acc/tot<=prog+0.02: cur=i
    lines=[]; line=[]
    for i,w in enumerate(words[:cur+1]):
        line.append((i,w))
        if len(' '.join(x for _,x in line))>16: lines.append(line); line=[]
    if line: lines.append(line)
    lines=lines[-2:]; f=F('LiberationSans-Bold.ttf',78); y=1560
    for ln in lines:
        s=' '.join(w for _,w in ln); b=d.textbbox((0,0),s,font=f); x=(W2-(b[2]-b[0]))/2
        for i,w in ln:
            col=(255,214,40) if i==cur else (255,255,255)
            d.text((x,y),w,font=f,fill=col,stroke_width=7,stroke_fill=(0,0,0)); x+=d.textlength(w+' ',font=f)
        y+=100
    # progress bar
    d.rectangle([0,0,int(W2*t/T),10],fill=RED)
    if key in HIT and lt<0.07: img=Image.blend(img,Image.new('RGBA',img.size,(255,255,255,255)),0.6)
    return img.convert('RGB')

from PIL import ImageChops
def ImageChops_offset(img,dx,dy): return ImageChops.offset(img,dx,dy)

# audio
SR=24000; N=int(T*SR); v=np.zeros(N)
for (key,_),s in zip(L,starts):
    a,_=sf.read(f'sh/{key}.wav'); i=int(s*SR); v[i:i+len(a)]+=a[:N-i]
tt=np.arange(N)/SR; rng=np.random.default_rng(3)
beat=np.zeros(N)
for b in np.arange(0.1,T,0.75):
    for o,g in ((0,1),(0.16,.6)):
        i=int((b+o)*SR); L2=int(.18*SR); x=np.arange(L2)/SR
        beat[i:i+L2]+=(np.sin(2*np.pi*50*x)*np.exp(-x*25)*g)[:max(0,N-i)]
drone=(np.sin(2*np.pi*55*tt)+0.5*np.sin(2*np.pi*82.4*tt))*0.05*(0.6+0.4*np.sin(2*np.pi*.2*tt))
bb,aa=butter(2,[300/(SR/2),1200/(SR/2)],'band'); wind=lfilter(bb,aa,rng.normal(0,1,N))*0.05
fx=np.zeros(N)
for (key,_),s in zip(L,starts):
    i=int(s*SR)
    if key in HIT:
        L2=int(1.2*SR); x=np.arange(L2)/SR; fx[i:i+L2]+=(np.sin(2*np.pi*(60-30*x)*x)*np.exp(-x*3)*0.8+rng.normal(0,1,L2)*np.exp(-x*30)*0.3)[:N-i]
    else:
        L2=int(.35*SR); x=np.arange(L2)/SR; bb2,aa2=butter(2,[1500/(SR/2),7000/(SR/2)],'band'); fx[i:i+L2]+=(lfilter(bb2,aa2,rng.normal(0,1,L2))*np.sin(np.pi*x/.35)*0.18)[:N-i]
env=np.convolve(np.abs(v),np.ones(SR//6)/(SR//6),'same'); duck=1-0.5*np.clip(env/0.05,0,1)
mix=v+(beat*0.35+drone+wind)*duck+fx*0.6; mix/=np.abs(mix).max()*1.05; sf.write('sh/mix.wav',mix,SR)

p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W2}x{H2}','-r',str(FPS),'-i','-','-i','sh/mix.wav',
  '-af','loudnorm=I=-14:TP=-1.5','-c:v','libx264','-preset','veryfast','-crf','20','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-shortest','sh/dyatlov_short.mp4'],stdin=subprocess.PIPE)
for fi in range(NF): p.stdin.write(frame(fi).tobytes())
p.stdin.close(); p.wait(); print('T',T)
