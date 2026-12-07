# Grafik depo zemini: koridor perspektifinde raf silüetleri, yoğun bulanık, koyu-mavi tonlu. İnsan yok.
import numpy as np, random
from PIL import Image, ImageDraw, ImageFilter
random.seed(11)
W,H=1600,1500
VX,VY=820,600
img=Image.new('RGB',(W,H),(8,16,30)); d=ImageDraw.Draw(img)
def lerp(a,b,t): return a+(b-a)*t
for y in range(H):
    if y<VY:
        t=y/VY; c=(int(lerp(6,30,t)),int(lerp(10,46,t)),int(lerp(20,70,t)))
    else:
        t=(y-VY)/(H-VY); c=(int(lerp(120,40,t**0.5)),int(lerp(140,62,t**0.5)),int(lerp(165,92,t**0.5)))
    d.line([(0,y),(W,y)],fill=c)
def P(x,y,z): return (VX+(x-VX)*z, VY+(y-VY)*z)
zs=[3.0]
while zs[-1]>0.05: zs.append(zs[-1]*0.8)
levels=[(-900,-560),(-520,-200),(-160,160),(200,520)]
for side in (-1,1):
    xin=VX+side*640
    for i in range(len(zs)-1):
        z0,z1=zs[i],zs[i+1]
        for (ya,yb) in levels:
            col=random.choice([(130,92,56),(104,76,50),(160,128,86),(70,80,98),(178,160,128),(90,96,110)])
            if random.random()<0.25: col=(30,36,48)
            d.polygon([P(xin,VY+ya+24,z0),P(xin,VY+yb,z0),P(xin,VY+yb,z1),P(xin,VY+ya+24,z1)],fill=col)
            d.polygon([P(xin,VY+yb,z0),P(xin,VY+yb+40,z0),P(xin,VY+yb+40,z1),P(xin,VY+yb,z1)],fill=(206,104,38))
        if i%2==0:
            x0,y0=P(xin,VY-1000,z0); x1,y1=P(xin,VY+620,z0); w=max(4,50*z0)
            d.rectangle([x0-w/2,y0,x0+w/2,y1],fill=(36,104,186))
    # rafın dış yüzeyi (koyu)
for i,z in enumerate([1.4,0.9,0.6,0.4,0.27,0.18,0.12]):
    x,y=P(VX,VY-1000,z); r=70*z+5
    d.ellipse([x-r*2.6,y-r*0.5,x+r*2.6,y+r*0.5],fill=(230,240,255))
# koridor sonundaki ışık
d.ellipse([VX-260,VY-200,VX+260,VY+140],fill=(110,140,175))
img=img.filter(ImageFilter.GaussianBlur(30))
a=np.asarray(img).astype(np.float32)/255
tint=np.array([0.16,0.40,0.78])
lum=a.mean(2,keepdims=True)
a=(lum*0.5+a*0.5)
a=a*0.55+lum*tint*0.55
yy,xx=np.mgrid[0:H,0:W]
v=1-0.6*np.clip(((xx-W/2)/(W*0.75))**2+((yy-H*0.42)/(H*0.75))**2,0,1)
a=a*v[...,None]
Image.fromarray(np.clip(a*255,0,255).astype(np.uint8)).save('/home/user/graphicdesignil/projeler/ingram-zebra-rewards-yil-sonu/gorsel/depo-zemin.png')
