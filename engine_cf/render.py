import json, math, random, os, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W,H=1920,1080
FD='/usr/share/fonts/truetype/'
def F(name,sz):
    for p in [FD+'liberation/'+name, FD+'dejavu/'+name]:
        if os.path.exists(p): return ImageFont.truetype(p,sz)
    return ImageFont.truetype(FD+'dejavu/DejaVuSerif.ttf',sz)
SERIF=lambda s:F('LiberationSerif-Bold.ttf',s)
SERIFI=lambda s:F('LiberationSerif-Italic.ttf',s)
TYPE=lambda s:F('LiberationMono-Regular.ttf',s)
TYPEB=lambda s:F('LiberationMono-Bold.ttf',s)
RED=(170,28,28); INK=(32,28,24); PAPER=(232,224,205)
rng=np.random.default_rng(7)

def bg():
    n=rng.normal(0,1,(H//4,W//4)); n=np.array(Image.fromarray(((n-n.min())/np.ptp(n)*255).astype('uint8')).resize((W,H),Image.BICUBIC))/255
    base=np.full((H,W,3),[20,19,18],float)+(n[...,None]-.5)*14
    yy,xx=np.mgrid[0:H,0:W]; v=1-0.55*(((xx-W/2)/(W/1.3))**2+((yy-H/2)/(H/1.1))**2)
    return Image.fromarray(np.clip(base*v[...,None],0,255).astype('uint8'))
BG=bg()

def paper(w,h,seed=0):
    r=np.random.default_rng(seed); n=r.normal(0,1,(h//3,w//3))
    n=np.array(Image.fromarray(((n-n.min())/np.ptp(n)*255).astype('uint8')).resize((w,h),Image.BICUBIC))/255
    a=np.full((h,w,3),PAPER,float)+(n[...,None]-.5)*22
    yy,xx=np.mgrid[0:h,0:w]; e=np.minimum.reduce([xx,yy,w-1-xx,h-1-yy]); a-=np.clip(30-e,0,30)[...,None]*1.2
    return Image.fromarray(np.clip(a,0,255).astype('uint8')).convert('RGBA')

def paste_rot(img,card,cx,cy,ang):
    sh=Image.new('RGBA',(card.width+60,card.height+60),(0,0,0,0)); d=ImageDraw.Draw(sh)
    d.rectangle([30,40,card.width+30,card.height+40],fill=(0,0,0,150)); sh=sh.filter(ImageFilter.GaussianBlur(14))
    sh=sh.rotate(ang,expand=True,resample=Image.BICUBIC); img.alpha_composite(sh,(int(cx-sh.width/2),int(cy-sh.height/2+10)))
    c=card.rotate(ang,expand=True,resample=Image.BICUBIC); img.alpha_composite(c,(int(cx-c.width/2),int(cy-c.height/2)))

def ctext(d,y,t,f,fill,w=W):
    b=d.textbbox((0,0),t,font=f); d.text(((w-(b[2]-b[0]))/2,y),t,font=f,fill=fill)

def case_tag(img,txt='CASE FILE 001 · DYATLOV PASS'):
    d=ImageDraw.Draw(img); d.text((70,50),txt,font=TYPE(26),fill=(150,140,120))

def card(t,b,seed):
    img=BG.copy().convert('RGBA'); c=paper(1100,620,seed); d=ImageDraw.Draw(c)
    d.text((70,60),t,font=TYPEB(44),fill=RED); d.line([70,125,1030,125],fill=(120,110,95),width=2)
    y=170
    for ln in b.split('\n'):
        f=TYPE(62 if max(len(x) for x in b.split(chr(10)))<26 else 46); d.text((70,y),ln,font=f,fill=INK); y+=f.size+26
    d.text((880,560),'EVIDENCE',font=TYPE(22),fill=(140,120,100))
    paste_rot(img,c,W/2,H/2+10,random.Random(seed).uniform(-3,3)); case_tag(img); return img

def title(t,s):
    img=BG.copy().convert('RGBA'); d=ImageDraw.Draw(img)
    ctext(d,400,t,SERIF(150),(225,215,195)); ctext(d,600,s,SERIFI(48),(170,160,140))
    d.line([760,580,1160,580],fill=RED,width=4); return img

def date(dd,p):
    img=BG.copy().convert('RGBA'); d=ImageDraw.Draw(img)
    ctext(d,410,dd,TYPEB(110),(225,215,195)); ctext(d,560,p,TYPE(46),RED); case_tag(img); return img

def file_(n,r,seed):
    img=BG.copy().convert('RGBA'); c=paper(900,700,seed); d=ImageDraw.Draw(c)
    d.text((60,50),'PERSONAL FILE',font=TYPE(30),fill=(120,105,90))
    d.rectangle([60,120,330,450],outline=INK,width=3)
    # silhouette (no photo)
    d.ellipse([140,170,250,290],fill=(110,100,88)); d.pieslice([100,290,290,520],180,360,fill=(110,100,88))
    d.rectangle([62,452,328,470],fill=PAPER)
    d.text((370,150),n,font=TYPEB(52 if len(n)<14 else 44),fill=INK)
    y=240
    for part in r.split(' · '): d.text((370,y),part,font=TYPE(36),fill=INK); y+=56
    d.text((60,600),'NO PHOTO ON FILE',font=TYPE(24),fill=(150,135,115))
    paste_rot(img,c,W/2,H/2+10,random.Random(seed).uniform(-2.5,2.5)); case_tag(img); return img

NAMES=['Igor Dyatlov','Zinaida Kolmogorova','Lyudmila Dubinina','Alexander Kolevatov','Rustem Slobodin','Yuri Krivonischenko','Yuri Doroshenko','Nicolai Thibeaux-Brignolle','Semyon Zolotaryov']
def namelist():
    img=BG.copy().convert('RGBA'); c=paper(1000,860,3); d=ImageDraw.Draw(c)
    d.text((60,40),'GROUP LIST',font=TYPEB(40),fill=RED)
    for i,n in enumerate(NAMES): d.text((80,120+i*78),f'{i+1}. {n}',font=TYPE(40),fill=INK)
    d.text((80,120+9*78-10),'',font=TYPE(30),fill=INK)
    paste_rot(img,c,W/2,H/2+10,-1.5); case_tag(img); return img

def contours(d,ox,oy,w,h,seed):
    r=np.random.default_rng(seed); gx,gy=np.meshgrid(np.linspace(0,1,w//6),np.linspace(0,1,h//6))
    z=np.zeros_like(gx)
    for k in range(6):
        cx,cy,s,a=r.random(),r.random(),r.uniform(.08,.25),r.uniform(.5,1.5)
        z+=a*np.exp(-((gx-cx)**2+(gy-cy)**2)/(2*s*s))
    from skimage import measure
    for lv in np.linspace(z.min()+.05,z.max()-.02,14):
        for cnt in measure.find_contours(z,lv):
            pts=[(ox+p[1]*6,oy+p[0]*6) for p in cnt]
            if len(pts)>2: d.line(pts,fill=(95,90,80),width=2)

def mapv(stage):
    img=BG.copy().convert('RGBA'); d=ImageDraw.Draw(img)
    try: contours(d,0,0,W,H,11)
    except Exception: pass
    case_tag(img,'MAP · NORTHERN URALS')
    if stage==1:
        pts=[(300,850),(620,700),(900,620),(1200,450),(1480,300)]
        d.line(pts,fill=RED,width=6)
        for (x,y),n in [((300,850),'Vizhay (last village)'),((1200,450),'Kholat Syakhl'),((1480,300),'Otorten (goal)')]:
            d.ellipse([x-12,y-12,x+12,y+12],fill=RED); d.text((x+24,y-20),n,font=TYPE(34),fill=(225,215,195))
        d.text((70,980),'route: simplified',font=TYPE(24),fill=(130,120,105))
    else:
        T=(1350,330); C=(520,760); R=(470,860)
        d.ellipse([T[0]-16,T[1]-16,T[0]+16,T[1]+16],fill=RED); d.text((T[0]+30,T[1]-22),'TENT',font=TYPEB(40),fill=(225,215,195))
        # footprints
        for i in range(26):
            t=i/25; x=T[0]+(C[0]-T[0])*t+math.sin(t*9)*18; y=T[1]+(C[1]-T[1])*t
            d.ellipse([x-6,y-9,x+6,y+9],fill=(210,200,180))
        d.text(((T[0]+C[0])/2+40,(T[1]+C[1])/2-40),'≈ 1.5 km',font=TYPE(36),fill=(225,215,195))
        if stage>=3:
            d.ellipse([C[0]-16,C[1]-16,C[0]+16,C[1]+16],fill=RED); d.text((C[0]-60,C[1]-70),'CEDAR',font=TYPEB(40),fill=(225,215,195))
            for t in (.25,.45,.62):
                x=T[0]+(C[0]-T[0])*t; y=T[1]+(C[1]-T[1])*t; d.line([x-14,y-14,x+14,y+14],fill=RED,width=5); d.line([x-14,y+14,x+14,y-14],fill=RED,width=5)
            d.ellipse([R[0]-14,R[1]-14,R[0]+14,R[1]+14],outline=RED,width=5); d.text((R[0]+30,R[1]-10),'RAVINE (May)',font=TYPE(32),fill=(200,190,170))
        if stage==4:
            d.line([T[0]-200,T[1]-160,T[0]-30,T[1]-20],fill=(225,215,195),width=8)
            d.text((T[0]-420,T[1]-230),'slab',font=TYPEB(40),fill=(225,215,195))
    return img

def tent():
    img=BG.copy().convert('RGBA'); c=paper(1200,700,5); d=ImageDraw.Draw(c)
    d.text((60,40),'SKETCH · THE TENT AS FOUND',font=TYPEB(34),fill=RED)
    d.polygon([(150,520),(600,260),(1050,520)],outline=INK,width=5)
    d.line([600,260,600,520],fill=INK,width=3)
    for x,y in [(380,380),(430,350),(470,330)]: d.line([x,y+40,x+20,y+120],fill=RED,width=6)
    d.text((240,560),'cuts made from the inside',font=TYPE(36),fill=RED)
    d.polygon([(150,520),(1050,520),(1050,470),(800,420),(400,450)],fill=(250,250,248))
    d.text((760,600),'half buried in snow',font=TYPE(30),fill=INK)
    paste_rot(img,c,W/2,H/2+10,1.2); case_tag(img); return img

def stamp(t,s):
    img=card('OFFICIAL CONCLUSION · 1959',s,9); st=Image.new('RGBA',(760,220),(0,0,0,0)); d=ImageDraw.Draw(st)
    d.rectangle([8,8,752,212],outline=RED+(230,),width=10); ctext(d,52,t,TYPEB(100),RED+(230,),760)
    st=st.rotate(12,expand=True,resample=Image.BICUBIC); img.alpha_composite(st,(W//2-st.width//2,H//2-st.height//2+60)); return img

def theories():
    img=BG.copy().convert('RGBA'); items=['MANSI ATTACK','WEAPONS TEST','INFRASOUND','ALIENS','YETI','AVALANCHE']
    pos=[(420,300),(960,250),(1500,300),(420,760),(960,820),(1500,760)]
    d=ImageDraw.Draw(img)
    for (x,y) in pos: d.line([960,540,x,y],fill=RED,width=3)
    for i,(it,(x,y)) in enumerate(zip(items,pos)):
        c=paper(470,170,20+i); dd=ImageDraw.Draw(c); ctext(dd,55,it,TYPEB(44),INK,470); paste_rot(img,c,x,y,random.Random(i).uniform(-6,6))
    d=ImageDraw.Draw(img)
    d.ellipse([940,520,980,560],fill=RED); case_tag(img,'THEORIES'); return img

def slab():
    img=BG.copy().convert('RGBA'); c=paper(1300,760,8); d=ImageDraw.Draw(c)
    d.text((60,40),'SLAB AVALANCHE (Gaume & Puzrin, 2021)',font=TYPEB(34),fill=RED)
    d.line([100,650,1200,250],fill=INK,width=5)
    d.polygon([(560,483),(700,433),(700,470),(560,520)],fill=(120,110,95)); d.text((460,540),'cut for tent',font=TYPE(30),fill=INK)
    d.polygon([(760,410),(1100,287),(1110,330),(770,452)],fill=(200,200,205),outline=INK); d.text((820,230),'wind-blown snow builds up',font=TYPE(30),fill=INK)
    for i in range(5): d.line([1150-i*40,150,1100-i*40,200],fill=(130,130,140),width=3)
    paste_rot(img,c,W/2,H/2+10,-1); case_tag(img); return img

def end():
    img=BG.copy().convert('RGBA'); d=ImageDraw.Draw(img)
    ctext(d,380,'WHAT HAPPENED THAT NIGHT?',SERIF(96),(225,215,195)); ctext(d,560,'comment your theory  ·  subscribe for the next file',TYPE(40),RED)
    return img

def black():
    return BG.copy().convert('RGBA')

def make(v,i):
    k=v['k']
    if k=='card': return card(v['t'],v['b'],i)
    if k=='title': return title(v['t'],v['s'])
    if k=='date': return date(v['d'],v['p'])
    if k=='file': return file_(v['n'],v['r'],i)
    if k=='list': return namelist()
    if k=='map': return mapv(v['stage'])
    if k=='tent': return tent()
    if k=='stamp': return stamp(v['t'],v['s'])
    if k=='theories': return theories()
    if k=='slab': return slab()
    if k=='end': return end()
    return black()

if __name__=='__main__':
    ns={}; exec(open('script.py').read(),ns); S=ns['S']; os.makedirs('img',exist_ok=True)
    for i,(v,t) in enumerate(S): make(v,i).convert('RGB').save(f'img/{i:02d}.png')
    print('ok',len(S))
