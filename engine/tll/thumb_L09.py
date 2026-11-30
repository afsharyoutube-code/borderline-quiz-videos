import sys; sys.path.insert(0,'.')
from scenes import *
def base(seed):
    W,H=1280,720; img=paper(W,H); u=H/1080; p=Pen(img,seed,u)
    p.d.rectangle([0,0,W,H*0.66],fill=SKY); rain(p,W,H*0.75,70)
    trees(p,W*0.35,W,H*0.7,H*0.9,12)
    return img,p,W,H,u
img,p,W,H,u=base(3)
jet(p,W*0.7,H*0.24,H*0.85,stairs=True,gear=True); chute(p,W*0.47,H*0.42,H*0.42)
p.d.rectangle([0,H*0.7,W,H],fill=(70,72,74))
character(p,W*0.18,H*0.62,H*1.2,'shock')
p.d.text((W*0.66,H*0.86),"NEVER FOUND",font=font(165*u),fill=ORANGE,anchor='mm',stroke_width=7,stroke_fill=(25,25,25))
p.d.text((W*0.9,H*0.08),"VANISHED #3",font=font(60*u),fill=WHITE,anchor='mm')
img.save(sys.argv[1]+'/thumb_A.png')
img,p,W,H,u=base(5)
jet(p,W*0.72,H*0.22,H*0.8,stairs=True); moneybag(p,W*0.52,H*0.45,H*0.4)
p.d.rectangle([0,H*0.7,W,H],fill=(70,72,74))
character(p,W*0.18,H*0.62,H*1.2,'scared')
p.d.text((W*0.66,H*0.86),"$200,000 GONE",font=font(140*u),fill=ORANGE,anchor='mm',stroke_width=7,stroke_fill=(25,25,25))
p.d.text((W*0.9,H*0.08),"VANISHED #3",font=font(60*u),fill=WHITE,anchor='mm')
img.save(sys.argv[1]+'/thumb_B.png')
C={1:("HE JUMPED","plane:stairs"),2:("NOT HIS NAME","news:x"),3:("FOUND IN SAND","money:found")}
for k,(t,v) in C.items():
    im=compose(v,'',1080,1920,77); q=Pen(im,9,1)
    q.d.rectangle([0,1280,1080,1560],fill=(40,40,42))
    q.d.text((540,1420),t,font=font(118),fill=ORANGE,anchor='mm',stroke_width=6,stroke_fill=(15,15,15))
    im.save(sys.argv[1]+f'/cover{k}.png')
