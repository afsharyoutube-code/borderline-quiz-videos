import json, subprocess, os, hashlib, random, numpy as np, soundfile as sf
import render as R
from PIL import Image, ImageDraw
from scipy.signal import butter, lfilter
ns={}; exec(open('long.py').read(),ns); S=ns['S']; D=json.load(open('dur_long.json'))
W,H=1920,1080
# transparent dim base for overlays
DIM=Image.new('RGBA',(W,H),(0,0,0,0))
yy,xx=np.mgrid[0:H,0:W]; v=np.clip(0.25+0.55*(((xx-W/2)/(W/1.4))**2+((yy-H/2)/(H/1.2))**2),0,0.85)
VIG=Image.fromarray(np.dstack([np.zeros((H,W,3),'uint8'),(v*255).astype('uint8')]),'RGBA')
def base(alpha):
    b=Image.new('RGBA',(W,H),(8,8,10,alpha)); b.alpha_composite(VIG); return b
def lower(txt):
    img=base(0); d=ImageDraw.Draw(img)
    if txt:
        f=R.TYPE(30 if len(txt)<60 else 22); d.rectangle([60,960,60+12,1010],fill=R.RED)
        d.text((90,968),txt,font=f,fill=(235,228,210))
    d.text((70,50),'CASE FILE 001 · DYATLOV PASS',font=R.TYPE(24),fill=(200,190,170))
    return img
def overlay(v,i):
    k=v['k']
    if k=='ft': return lower(v.get('lt'))
    R.BG=base(150 if k in ('card','file','tent','slab','stamp','list') else 120)
    return R.make(v,i)
os.makedirs('lseg',exist_ok=True)
fps=30; starts=[]; segd=[]; t=0
for (v,txt),d in zip(S,D):
    dur=d+0.9 if txt else 2.2
    if v['k'] in ('title','end'): dur+=1.0
    starts.append(t); segd.append(dur); t+=dur
T=t
FTD={f[:-4]:float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0','ft/'+f])) for f in os.listdir('ft')}
rnd=random.Random(5); lst=open('lseg/list.txt','w')
HOTT={'THE TENT','THE BOOTS','THE INJURIES','THE TEST','CASE CLOSED','DEAD MOUNTAIN','NINE','5 OF 9','THE CEDAR TREE','THE DELAY','SOLVED?'}
def FX(k):
    if not k: return ''
    z="1+0.09*max(0,1-t/0.35)" if k=='hot' else "1+0.05*max(0,1-t/0.3)"
    sh="if(lt(t,0.35),14*sin(t*95),0)" if k=='hot' else "0"
    out=f",scale=w='2*trunc(960*({z}))':h='2*trunc(540*({z}))':eval=frame,crop=1920:1080:x='(iw-1920)/2+{sh}':y='(ih-1080)/2+{sh}'"
    if k=='hot': out+=",eq=brightness='if(lt(t,0.09),0.35,0)':eval=frame"
    return out
def kind(v):
    if v.get('t') in HOTT or v['k'] in ('stamp','theories'): return 'hot'
    if v['k'] in ('card','date','file','tent','map','slab','list','title','end'): return 'punch'
    return None
for i,((v,txt),dur) in enumerate(zip(S,segd)):
    lst.write(f"file '{i:03d}.mp4'\n")
    if os.path.exists(f'lseg/{i:03d}.mp4') and os.path.getsize(f'lseg/{i:03d}.mp4')>1000: continue
    overlay(v,i).save(f'lseg/o{i:03d}.png')
    f=v.get('f','heavysnow'); fd=FTD[f]; ss=rnd.uniform(0,max(0,fd-dur-0.5)) if fd>dur+1 else 0
    flt=(f"[0:v]scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,fps={fps},"
         f"eq=saturation=0.45:contrast=1.06:brightness=-0.05,colorbalance=bs=0.10:bm=0.05,"
         f"fade=t=in:st=0:d=0.4,fade=t=out:st={dur-0.4:.2f}:d=0.4[bg];"
         f"[1:v]format=rgba,fade=t=in:st=0.2:d=0.5:alpha=1[ov];[bg][ov]overlay=0:0"+FX(kind(v))+",format=yuv420p")
    cmd=['ffmpeg','-y','-loglevel','error','-stream_loop','-1','-ss',f'{ss:.2f}','-i','ft/'+f+'.mp4','-loop','1','-i',f'lseg/o{i:03d}.png',
         '-filter_complex',flt,'-t',f'{dur:.3f}','-an','-c:v','libx264','-preset','ultrafast','-crf','20',f'lseg/{i:03d}.mp4']
    subprocess.run(cmd,check=True)
lst.close()
# audio
SR=24000; N=int(T*SR)+SR; voice=np.zeros(N); music=np.zeros(N); sfx=np.zeros(N)
for (v,txt),s in zip(S,starts):
    if txt:
        a,_=sf.read('aud/'+hashlib.md5(txt.encode()).hexdigest()[:12]+'.wav'); i=int((s+0.4)*SR); voice[i:i+len(a)]+=a
tt=np.arange(N)/SR; rng=np.random.default_rng(1)
roots=[55,49,51.91,46.25,55,43.65]; nseg=len(roots)
for k in range(nseg):
    a0,a1=k*T/nseg,(k+1)*T/nseg+3; m=(tt>=a0)&(tt<a1); env=np.clip(np.minimum(tt-a0,a1-tt)/3,0,1)
    w=sum(np.sin(2*np.pi*roots[k]*h*tt+h)*(0.5/h) for h in (1,1.5,2,3))*(0.6+0.4*np.sin(2*np.pi*0.06*tt))
    music+=w*env*m
b,a=butter(2,[200/(SR/2),900/(SR/2)],'band'); wind=lfilter(b,a,rng.normal(0,1,N))*(0.5+0.5*np.sin(2*np.pi*0.05*tt+1))**2
music=music*0.045+wind*0.05
def boom():
    L=int(2.0*SR); x=np.arange(L)/SR; return np.sin(2*np.pi*(45-15*x)*x)*np.exp(-x*2.2)*0.5
def clicks(k=6):
    out=np.zeros(int(0.9*SR))
    for j in range(k):
        p=int((0.05+j*0.12+rng.uniform(0,.03))*SR); L=int(0.025*SR); out[p:p+L]+=rng.normal(0,1,L)*np.exp(-np.arange(L)/(0.004*SR))*0.22
    return out
for (v,txt),s in zip(S,starts):
    k=v['k']; i=int(s*SR)
    kk=kind(v)
    x=boom() if (kk=='hot' or not txt) else None
    if x is not None: sfx[i:i+len(x)]+=x[:N-i]
    if kk:
        L=int(.45*SR); xx=np.arange(L)/SR; bb,aa=butter(2,[800/(SR/2),6000/(SR/2)],'band')
        w=lfilter(bb,aa,rng.normal(0,1,L))*np.sin(np.pi*xx/.45)**2*(0.35 if kk=='hot' else 0.2); j=max(0,i-int(.25*SR)); sfx[j:j+L]+=w[:N-j]
    if k in ('card','date','file'):
        c=clicks(); sfx[i+int(.3*SR):i+int(.3*SR)+len(c)]+=c[:max(0,N-i-int(.3*SR))]
env=np.convolve(np.abs(voice),np.ones(SR//5)/(SR//5),'same'); duck=1-0.55*np.clip(env/0.05,0,1)
mix=voice+music*duck+sfx*0.7; mix/=np.abs(mix).max()*1.05; sf.write('lmix.wav',mix,SR)
import re
def ats(x): h=int(x//3600); m=int(x%3600//60); s_=x%60; return f"{h}:{m:02d}:{s_:05.2f}"
ev=[]
for (v,txt),s0,d in zip(S,starts,D):
    if not txt: continue
    parts=re.split(r'(?<=[,.?!])\s+',txt); chunks=[]
    for p in parts:
        w=p.split()
        while len(w)>8: chunks.append(' '.join(w[:7])); w=w[7:]
        if w: chunks.append(' '.join(w))
    tot=sum(len(c) for c in chunks); t0=s0+0.4
    for c in chunks:
        dt=d*len(c)/tot; ev.append(f"Dialogue: 0,{ats(t0)},{ats(t0+dt)},S,,0,0,0,,{c}"); t0+=dt
open('subs.ass','w').write('''[Script Info]
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: S,Liberation Sans,58,&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,1,0,0,0,100,100,0,0,1,4,2,2,80,80,70,1
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
'''+'\n'.join(ev)+'\n')
subprocess.run(['ffmpeg','-y','-loglevel','error','-f','concat','-safe','0','-i','lseg/list.txt','-i','lmix.wav','-vf','subtitles=subs.ass','-af','loudnorm=I=-14:TP=-1.5:LRA=11',
  '-c:v','libx264','-preset','veryfast','-crf','28','-maxrate','950k','-bufsize','1900k','-c:a','aac','-b:a','128k','-shortest','cf01_long.mp4'],check=True)
def ts(x): h=int(x//3600); m=int(x%3600//60); s=x%60; return f"{h:02d}:{m:02d}:{s:06.3f}".replace('.',',')
with open('dyatlov_long.srt','w') as f:
    n=1
    for (v,txt),s,d in zip(S,starts,D):
        if txt: f.write(f"{n}\n{ts(s+0.4)} --> {ts(s+0.4+d)}\n{txt}\n\n"); n+=1
# chapters
print('T',T)
for (v,txt),s in zip(S,starts):
    if v['k'] in ('date','title','stamp','theories') : print(int(s//60),int(s%60),v.get('d') or v.get('t') or v['k'])
