"""Create reproducible edge response data and a 24-second comparative film.
Dependencies: numpy, pillow, ffmpeg. Set FONT for another CJK typeface."""
import numpy as np,os,subprocess,csv
from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
os.chdir(Path(__file__).parent)
def font(n):return ImageFont.truetype(os.environ.get('FONT','/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'),n,index=0)
def gate(x):
    return 1/(1+np.exp(-.5-(x-x.mean())**2/(4*(x.var(ddof=1)+.001))))
def fields(name):
    im=Image.open(name+'.jpg').convert('RGB').resize((600,400),Image.Resampling.LANCZOS)
    a=np.asarray(im.convert('L'),dtype=float)/255
    def sobel(x):
        t=np.pad(x,1,mode='edge')
        v=t[:,2:]-t[:,:-2]
        return (v[2:]+2*v[1:-1]+v[:-2])/8
    dx=sobel(a);dy=sobel(a.T).T
    return im,[np.hypot(dx,dy),abs(dx),abs(dy)]
def color(a):
    colors=np.array([[13,18,42],[44,68,121],[90,196,204],[254,185,97],[255,252,210]])
    return Image.fromarray(np.stack([np.interp(a,np.linspace(.62,1,5),c) for c in colors.T],-1).astype('uint8'))
if __name__=='__main__':
 p=subprocess.Popen('ffmpeg -loglevel error -y -f rawvideo -pix_fmt rgb24 -s 1280x720 -r 20 -i - -c:v libx264 -preset veryfast -crf 17 -pix_fmt yuv420p -movflags +faststart edges.mp4'.split(),stdin=-1)
 with open('../data/edges.csv','w') as f:
  w=csv.writer(f);w.writerow(['image','feature','mean','variance','gate_mean','gate_above_0.9_fraction'])
  for j,name in enumerate(['flower','china']):
   im,x=fields(name)
   for k,a in enumerate(x):
    g=gate(a);w.writerow([name,['magnitude','abs_dx','abs_dy'][k],a.mean(),a.var(ddof=1),g.mean(),(g>.9).mean()])
    heat=color(g);heat.save(name+str(k)+'.png')
    base=Image.new('RGB',(1280,720),'#0b1022');d=ImageDraw.Draw(base)
    d.text((48,36),f'SimAM     /     FEATURE STUDY                                  0{1+3*j+k}   —   06',font=font(24),fill='#93e1da')
    d.text((45,93),['Gradient magnitude   ·   All edges','Horizontal derivative   ·   Vertical edges','Vertical derivative   ·   Horizontal edges'][k],font=font(38),fill='white')
    base.paste(im,(34,196));base.paste(heat,(646,196))
    d.text((36,618),['Flower','Architecture'][j]+'    /    Original',font=font(23),fill='white')
    d.text((646,618),'Pixels with weight > 0.9     %.2f%%'%((g>.9).mean()*100),font=font(23),fill='#ffbe81')
    d.text((36,672),'SOBEL   +   SIMAM      /      λ = 0.001       •       PHOTO   '+['VULTILION','DANIELBUECHELE'][j]+'    CC BY 2.0',font=font(16),fill='#abaabd')
    for i in range(80):
     frame=base.copy();dd=ImageDraw.Draw(frame);u=int(600*min(1,i/53))
     if u<600:frame.paste(im.crop((u,0,600,400)),(646+u,196));dd.line((646+u,196,646+u,596),'white',3)
     dd.rectangle((0,714,(j*240+k*80+i+1)*1280//480,720),'#90dfdb')
     p.stdin.write(frame.tobytes())
 p.stdin.close();assert p.wait()==0
