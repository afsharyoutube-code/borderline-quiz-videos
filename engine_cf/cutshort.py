# cutshort.py SRC START END OUT "LINE1" "LINE2"  -> vertical Short with blurred bg, 2-line headline, end card last 6s
import sys,subprocess
from PIL import Image,ImageDraw,ImageFont
src,a,b,out,l1,l2=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]),sys.argv[4],sys.argv[5],sys.argv[6]
D=b-a; W,H=1080,1920
FB='/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf'
def fit(d,t,sz,maxw):
    while True:
        f=ImageFont.truetype(FB,sz); w=d.textbbox((0,0),t,font=f)[2]
        if w<=maxw or sz<40: return f,w
        sz-=4
def png(path,lines,cols,y0,sz,box=False):
    im=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(im); y=y0
    for t,c in zip(lines,cols):
        f,w=fit(d,t,sz,980); x=(W-w)//2
        if box: d.rounded_rectangle([x-30,y-18,x+w+30,y+f.size+26],radius=18,fill=(150,20,20,235))
        d.text((x,y),t,font=f,fill=c,stroke_width=0 if box else 5,stroke_fill=(0,0,0)); y+=int(f.size*1.25)
    im.save(path)
png(out+'.h.png',[l1,l2],[(245,240,230),(225,40,40)],250,92)
png(out+'.e.png',['FULL CASE ON','COLD FILES ▶'],[(255,255,255),(255,255,255)],1500,74,box=False)
fc=(f"[0:v]split[a][b];[a]scale=-2:{H},crop={W}:{H},boxblur=30:3,eq=brightness=-0.25[bg];"
    f"[b]scale=1240:-2,crop={W}:ih[fg];[bg][fg]overlay=0:(H-h)/2[v1];"
    f"[v1][1:v]overlay=0:0[v2];[v2][2:v]overlay=0:0:enable='gte(t,{D-6:.2f})'[v3];[v3]fade=t=out:st={D-0.5:.2f}:d=0.5[v];"
    f"[0:a]afade=t=in:d=0.15,afade=t=out:st={D-0.6:.2f}:d=0.6[au]")
subprocess.run(['ffmpeg','-v','error','-y','-ss',str(a),'-t',str(D),'-i',src,'-loop','1','-i',out+'.h.png','-loop','1','-i',out+'.e.png',
 '-filter_complex',fc,'-map','[v]','-map','[au]','-t',str(D),'-r','30','-c:v','libx264','-preset','medium','-crf','21','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-movflags','+faststart',out],check=True)
print(out)
