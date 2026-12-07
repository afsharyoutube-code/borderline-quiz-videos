import sys, json, os, hashlib, soundfile as sf
from kokoro_onnx import Kokoro
k=Kokoro('/home/claude/tts/kokoro-v1.0.onnx','/home/claude/tts/voices-v1.0.bin')
ns={}; exec(open(sys.argv[1] if len(sys.argv)>1 else 'script.py').read(),ns); S=ns['S']
os.makedirs('aud',exist_ok=True); d=[]
for i,(v,t) in enumerate(S):
    if not t: d.append(0); continue
    f='aud/'+hashlib.md5(t.encode()).hexdigest()[:12]+'.wav'
    if not os.path.exists(f):
        a,sr=k.create(t,voice='af_heart',speed=0.9,lang='en-us'); sf.write(f,a,sr)
    a,sr=sf.read(f); d.append(len(a)/sr)
json.dump(d,open(sys.argv[2] if len(sys.argv)>2 else 'dur.json','w')); print('TOTAL',sum(d), len(S))
