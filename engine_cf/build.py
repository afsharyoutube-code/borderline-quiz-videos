import json, subprocess, numpy as np, soundfile as sf, hashlib, os
ns={}; exec(open('script.py').read(),ns); S=ns['S']; D=json.load(open('dur.json'))
SR=24000; fps=30
starts=[]; t=0; segd=[]
for (v,txt),d in zip(S,D):
    dur = d+0.8 if txt else 1.3
    if v['k'] in ('title','end'): dur+=1.0
    starts.append(t); segd.append(dur); t+=dur
T=t; N=int(T*SR)+SR
voice=np.zeros(N); music=np.zeros(N); sfx=np.zeros(N)
for (v,txt),s in zip(S,starts):
    if txt:
        a,_=sf.read('aud/'+hashlib.md5(txt.encode()).hexdigest()[:12]+'.wav'); i=int((s+0.35)*SR); voice[i:i+len(a)]+=a
tt=np.arange(N)/SR
# drone: low fifths + slow beating, changes chord each minute
roots=[55,49,51.91,46.25]
for k in range(len(roots)):
    seg=(tt>=k*T/4)&(tt<(k+1)*T/4+2)
    f=roots[k]; env=np.clip(np.minimum(tt-k*T/4,(k+1)*T/4+2-tt)/2,0,1)
    w=sum(np.sin(2*np.pi*f*m*tt+ m)*(0.5/m) for m in (1,1.5,2,3))*(0.6+0.4*np.sin(2*np.pi*0.07*tt))
    music+=w*env*seg
rng=np.random.default_rng(1); n=rng.normal(0,1,N)
from scipy.signal import butter, lfilter
b,a=butter(2,[200/(SR/2),900/(SR/2)],'band'); wind=lfilter(b,a,n)*(0.5+0.5*np.sin(2*np.pi*0.05*tt+1))**2
music=music*0.05+wind*0.06
# sfx
def boom(i):
    L=int(2.0*SR); x=np.arange(L)/SR; return np.sin(2*np.pi*(45-15*x)*x)*np.exp(-x*2.2)*0.5
def clicks(i,k=6):
    out=np.zeros(int(0.9*SR))
    for j in range(k):
        p=int((0.05+j*0.12+rng.uniform(0,.03))*SR); L=int(0.025*SR)
        out[p:p+L]+=rng.normal(0,1,L)*np.exp(-np.arange(L)/(0.004*SR))*0.25
    return out
def swish():
    L=int(0.5*SR); x=np.arange(L)/SR; bb,aa=butter(2,[1500/(SR/2),6000/(SR/2)],'band')
    return lfilter(bb,aa,rng.normal(0,1,L))*np.sin(np.pi*x/0.5)*0.15
for (v,txt),s in zip(S,starts):
    i=int(s*SR); k=v['k']
    x = boom(i) if k in ('black','title','stamp') else clicks(i) if k in ('card','date','file') else swish()
    sfx[i:i+len(x)]+=x
env=np.convolve(np.abs(voice),np.ones(SR//5)/(SR//5),'same'); duck=1-0.55*np.clip(env/0.05,0,1)
mix=voice*1.0+music*duck+sfx*0.8
mix/=np.max(np.abs(mix))*1.05
sf.write('mix.wav',mix,SR)
# video segments
os.makedirs('seg',exist_ok=True); lst=open('seg/list.txt','w')
for i,d in enumerate(segd):
    fr=int(round(d*fps)); z=f"zoompan=z='1+0.05*on/{fr}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={fr}:s=1920x1080:fps={fps}"
    vf=f"scale=3840:-1,{z},fade=t=in:st=0:d=0.3,fade=t=out:st={d-0.3:.2f}:d=0.3"
    subprocess.run(['ffmpeg','-y','-loglevel','error','-loop','1','-i',f'img/{i:02d}.png','-vf',vf,'-frames:v',str(fr),'-c:v','libx264','-preset','veryfast','-crf','20','-pix_fmt','yuv420p',f'seg/{i:02d}.mp4'],check=True)
    lst.write(f"file '{i:02d}.mp4'\n")
lst.close()
subprocess.run(['ffmpeg','-y','-loglevel','error','-f','concat','-safe','0','-i','seg/list.txt','-i','mix.wav','-vf','noise=alls=7:allf=t,eq=contrast=1.04','-af','loudnorm=I=-14:TP=-1.5:LRA=11','-c:v','libx264','-preset','veryfast','-crf','21','-c:a','aac','-b:a','160k','-shortest','dyatlov.mp4'],check=True)
# srt
def ts(x): h=int(x//3600); m=int(x%3600//60); s=x%60; return f"{h:02d}:{m:02d}:{s:06.3f}".replace('.',',')
with open('dyatlov.srt','w') as f:
    n=1
    for (v,txt),s,d in zip(S,starts,D):
        if txt: f.write(f"{n}\n{ts(s+0.35)} --> {ts(s+0.35+d)}\n{txt}\n\n"); n+=1
print('T',T)
