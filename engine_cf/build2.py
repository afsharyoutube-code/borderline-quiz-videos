import os, sys, json, math, random, hashlib, subprocess, re, numpy as np, soundfile as sf
sys.path.insert(0,'/home/claude/dp'); import render as R
from PIL import Image, ImageDraw, ImageFilter
from scipy.signal import butter, lfilter
os.chdir('/home/claude/sm')
ns={}; exec(open('beats.py').read(),ns); B=ns['B']
SR=24000; W,H=1920,1080; FPS=30
VOX={'N':('bm_george',1.0),'P':('am_michael',0.95),'R':('bm_lewis',1.0),'W':('af_bella',1.0)}
os.makedirs('aud',exist_ok=True); os.makedirs('shots',exist_ok=True); os.makedirs('ov',exist_ok=True)
# ---------- TTS
def tts_all():
    from kokoro_onnx import Kokoro
    k=None; D=[]
    for v,t,_,_ in B:
        if not t: D.append(0); continue
        f=f'aud/{hashlib.md5((v+t).encode()).hexdigest()[:12]}.wav'
        if not os.path.exists(f):
            if k is None: k=Kokoro('/home/claude/tts/kokoro-v1.0.onnx','/home/claude/tts/voices-v1.0.bin')
            a,sr=k.create(t,voice=VOX[v][0],speed=VOX[v][1],lang='en-gb' if VOX[v][0][0]=='b' else 'en-us'); sf.write(f,a,sr)
        D.append(sf.info(f).duration)
    return D
D=tts_all()
def bp(x,lo,hi): b,a=butter(2,[lo/(SR/2),hi/(SR/2)],'band'); return lfilter(b,a,x)
rng=np.random.default_rng(2)
def vfx(v,a):
    if v=='P': a=bp(a,300,3400)*1.6; a+=rng.normal(0,0.004,len(a))
    elif v=='R':
        a=bp(a,400,3000)*1.7; cr=np.zeros(len(a)); idx=rng.integers(0,len(a),len(a)//900); cr[idx]=rng.normal(0,0.15,len(idx)); a+=cr+rng.normal(0,0.003,len(a))
    elif v=='W': a=bp(a,350,3200)*1.5
    return a
# ---------- timeline
starts=[];durs=[];t=0
for (v,txt,sh,ex),d in zip(B,D):
    lead=1.2 if ex.get('chap') else 0.0
    dur=lead+(d+0.45 if txt else 1.6)
    starts.append(t); durs.append((dur,lead)); t+=dur
T=t
files={}
for f in sorted(os.listdir('ft')):
    k=f[6:-4]; files.setdefault(k,[]).append(f)
FD={f:float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0','ft/'+f])) for fs in files.values() for f in fs}
use={f:0 for f in FD}
# ---------- overlays
def txtimg(kind,val):
    img=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(img)
    if kind=='chap':
        img=Image.new('RGBA',(W,H),(6,6,8,255)); d=ImageDraw.Draw(img)
        R.ctext(d,500,val,R.TYPE(52),(225,218,200)); d.line([860,590,1060,590],fill=R.RED,width=3)
    elif kind=='pop':
        f=R.SERIF(120)
        while d.textlength(val,font=f)>1700: f=R.SERIF(int(f.size*0.9))
        b=d.textbbox((0,0),val,font=f); x=(W-(b[2]-b[0]))/2; y=380
        sh=Image.new('RGBA',(W,H),(0,0,0,0)); sd=ImageDraw.Draw(sh); sd.text((x,y),val,font=f,fill=(0,0,0,200)); sh=sh.filter(ImageFilter.GaussianBlur(10))
        img.alpha_composite(sh); d=ImageDraw.Draw(img); d.text((x,y),val,font=f,fill=(240,234,220)); d.line([x,y+f.size+20,x+min(300,b[2]-b[0]),y+f.size+20],fill=R.RED,width=6)
    elif kind=='doc':
        t1,b1=val; c=R.paper(820,470,hash(t1)%97); cd=ImageDraw.Draw(c)
        cd.text((50,40),t1,font=R.TYPEB(34),fill=R.RED); cd.line([50,95,770,95],fill=(120,110,95),width=2)
        y=130
        for ln in b1.split('\n'): cd.text((50,y),ln,font=R.TYPE(56),fill=R.INK); y+=78
        R.paste_rot(img,c,W*0.68,H*0.45,random.Random(t1).uniform(-3,3))
    return img
# ---------- shots
lst=open('shots/list.txt','w'); n=0; rnd=random.Random(7)
FX_HOT=",scale=w='2*trunc(960*(1+0.10*max(0,1-t/0.35)))':h='2*trunc(540*(1+0.10*max(0,1-t/0.35)))':eval=frame,crop=1920:1080:x='(iw-1920)/2+if(lt(t,0.3),14*sin(t*95),0)':y='(ih-1080)/2+if(lt(t,0.3),12*cos(t*90),0)',eq=brightness='if(lt(t,0.08),0.35,0)':eval=frame"
for bi,((v,txt,sh,ex),(dur,lead)) in enumerate(zip(B,durs)):
    k=max(len(sh),math.ceil(dur/4.2)); pieces=[dur/k]*k
    for j,p in enumerate(pieces):
        key=sh[j%len(sh)]; fl=sorted(files[key],key=lambda f:use[f]); f=fl[0]; use[f]+=1
        off=rnd.uniform(0,max(0,FD[f]-p-0.2)); dirn=rnd.choice([1,-1]); zoom=rnd.choice([1.10,1.14,1.18])
        sw,shh=2*int(W*zoom/2),2*int(H*zoom/2); mx=sw-W; my=shh-H
        xs=f"{mx}*(t/{p:.3f})" if dirn>0 else f"{mx}*(1-t/{p:.3f})"
        base=(f"[0:v]scale={sw}:{shh}:force_original_aspect_ratio=increase,crop={sw}:{shh},fps={FPS},setpts=PTS-STARTPTS,"
              f"crop={W}:{H}:x='{xs}':y='{my}/2',eq=saturation=0.55:contrast=1.08:brightness=-0.03,colorbalance=bs=0.06:rs=0.02")
        ovs=[]
        if j==0:
            if ex.get('chap'): ovs.append(('chap',ex['chap'],0,lead))
            if ex.get('pop'): ovs.append(('pop',ex['pop'],lead+0.15,min(p,lead+2.6)))
            if ex.get('doc'): ovs.append(('doc',ex['doc'],lead+0.2,p))
        inputs=['-ss',f'{off:.2f}','-t',f'{p:.3f}','-i','ft/'+f]; flt=base+'[v0]'; last='v0'
        for oi,(kd,val,a0,a1) in enumerate(ovs):
            png=f'ov/{bi:03d}_{oi}.png'; txtimg(kd,val).save(png); inputs+=['-loop','1','-t',f'{p:.3f}','-i',png]
            fade='' if kd=='chap' else f",fade=t=in:st={a0}:d=0.2:alpha=1,fade=t=out:st={max(a0,a1-0.25):.2f}:d=0.25:alpha=1"
            flt+=f";[{oi+1}:v]format=rgba{fade}[o{oi}];[{last}][o{oi}]overlay=0:0:enable='between(t,{a0},{a1})'[v{oi+1}]"; last=f'v{oi+1}'
        if j==0 and ex.get('hot'): flt+=f";[{last}]null{FX_HOT}[vh]"; last='vh'
        if j==0: flt+=f";[{last}]fade=t=in:st=0:d=0.15[vf]"; last='vf'
        out=f'shots/{n:04d}.mp4'
        if not (os.path.exists(out) and os.path.getsize(out)>1000):
            subprocess.run(['ffmpeg','-y','-loglevel','error',*inputs,'-filter_complex',flt,'-map',f'[{last}]','-t',f'{p:.3f}','-an','-r',str(FPS),'-c:v','libx264','-preset','ultrafast','-crf','20','-pix_fmt','yuv420p',out],check=True)
        lst.write(f"file '{n:04d}.mp4'\n"); n+=1
lst.close(); print('shots',n,'T',T,flush=True)
# ---------- audio
N=int(T*SR)+SR; voice=np.zeros(N); mus=np.zeros(N); fx=np.zeros(N); tt=np.arange(N)/SR
for (v,txt,sh,ex),s,(dur,lead) in zip(B,starts,durs):
    if txt:
        a,_=sf.read(f'aud/{hashlib.md5((v+txt).encode()).hexdigest()[:12]}.wav'); a=vfx(v,a); i=int((s+lead+0.2)*SR); voice[i:i+len(a)]+=a[:N-i]
chaps=[s for (v,t_,sh,ex),s in zip(B,starts) if ex.get('chap')]+[T]
roots=[49,55,46.25,51.91,43.65,58.27,41.2,49,55]
for ci in range(len(chaps)-1):
    a0,a1=chaps[ci],chaps[ci+1]+1.5; m=(tt>=a0)&(tt<a1); env=np.clip(np.minimum(tt-a0,a1-tt)/2,0,1); f0=roots[ci%len(roots)]
    pulse=0.7+0.3*np.sin(2*np.pi*(0.08+0.03*(ci%3))*tt)
    w=sum(np.sin(2*np.pi*f0*h*tt+h)*(0.5/h) for h in (1,1.5,2,2.5,3))*pulse
    if ci%2: w+=0.4*np.sin(2*np.pi*f0*4*tt)*(np.sin(2*np.pi*0.5*tt)>0.6)  # sparse high tone
    mus+=w*env*m
sea=bp(rng.normal(0,1,N),150,700)*(0.5+0.5*np.sin(2*np.pi*0.09*tt))**2
mus=mus*0.04+sea*0.045
def boom(): L=int(1.8*SR); x=np.arange(L)/SR; return np.sin(2*np.pi*(48-18*x)*x)*np.exp(-x*2.5)*0.55
def riser(L=1.2): n_=int(L*SR); x=np.arange(n_)/SR; return bp(rng.normal(0,1,n_),800,7000)*(x/L)**2*0.22
def whoosh(): L=int(.45*SR); x=np.arange(L)/SR; return bp(rng.normal(0,1,L),700,6000)*np.sin(np.pi*x/.45)**2*0.18
def clicks():
    o=np.zeros(int(0.8*SR))
    for j in range(6):
        p=int((0.05+j*0.11)*SR); L=int(0.02*SR); o[p:p+L]+=rng.normal(0,1,L)*np.exp(-np.arange(L)/(0.004*SR))*0.2
    return o
def put(x,t0):
    i=max(0,int(t0*SR)); fx[i:i+len(x)]+=x[:max(0,N-i)]
gate=np.ones(N)
for (v,txt,sh,ex),s,(dur,lead) in zip(B,starts,durs):
    if ex.get('hot'):
        r=riser(); put(r,s+lead-len(r)/SR); put(boom(),s+lead); i=int((s+lead-0.5)*SR); gate[max(0,i):i+int(0.5*SR)]=0.05
    if ex.get('chap'): put(boom()*0.6,s); put(whoosh(),s+lead-0.2)
    if ex.get('pop'): put(whoosh(),s+lead)
    if ex.get('doc'): put(clicks(),s+lead+0.25)
env=np.convolve(np.abs(voice),np.ones(SR//5)/(SR//5),'same'); duck=1-0.5*np.clip(env/0.05,0,1)
# room tone on narrator for realism
rv=np.convolve(voice,np.r_[np.zeros(int(0.03*SR)),np.exp(-np.arange(int(0.25*SR))/(0.06*SR))*0.12],'full')[:N]
mix=voice+rv+mus*duck*gate+fx*0.8; mix/=np.abs(mix).max()*1.05; sf.write('mix.wav',mix,SR)
# ---------- subtitles
def ats(x): h=int(x//3600); m=int(x%3600//60); s_=x%60; return f"{h}:{m:02d}:{s_:05.2f}"
ev=[]
for (v,txt,sh,ex),s,(dur,lead),d in zip(B,starts,durs,D):
    if not txt: continue
    ch=[]
    for p in re.split(r'(?<=[,.?!])\s+',txt):
        w=p.split()
        while len(w)>7: ch.append(' '.join(w[:6])); w=w[6:]
        if w: ch.append(' '.join(w))
    tot=sum(len(c) for c in ch); t0=s+lead+0.2; st='Q' if v!='N' else 'S'
    for c in ch: dt=d*len(c)/tot; ev.append(f"Dialogue: 0,{ats(t0)},{ats(t0+dt)},{st},,0,0,0,,{c}"); t0+=dt
open('subs.ass','w').write("""[Script Info]
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: S,Liberation Sans,58,&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,1,0,0,0,100,100,0,0,1,4,2,2,80,80,70,1
Style: Q,Liberation Sans,58,&H0080E6FF,&H00FFFFFF,&H00000000,&H80000000,1,1,0,0,100,100,0,0,1,4,2,2,80,80,70,1
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""+'\n'.join(ev)+'\n')
subprocess.run(['ffmpeg','-y','-loglevel','error','-f','concat','-safe','0','-i','shots/list.txt','-i','mix.wav','-vf','noise=alls=4:allf=t,subtitles=subs.ass','-af','loudnorm=I=-14:TP=-1.5:LRA=11',
  '-c:v','libx264','-preset','veryfast','-crf','28','-maxrate','1000k','-bufsize','2000k','-c:a','aac','-b:a','128k','-shortest','cf02_long.mp4'],check=True)
json.dump({'T':T,'chap':[(ex.get('chap'),round(s)) for (v,t_,sh,ex),s in zip(B,starts) if ex.get('chap')]},open('meta.json','w'))
print('DONE',T)
