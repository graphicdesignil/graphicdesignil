from PIL import Image, ImageDraw, ImageFont, ImageOps
import numpy as np
from scipy import ndimage as nd
E='../eps2/'
items=[('karpuz','Karpuz'),('limon','Limon'),('armut','Armut'),('ananas','Ananas'),('kiraz','Kiraz'),
       ('muz','Muz'),('cilek','Çilek'),('portakal','Portakal'),('elma','Elma')]
OV=110; WB=70          # beyaz yapıştırma payı ~6 mm
W,H=3508,2480; FX=W//2         # A4 yatay, 300 dpi; katlama çizgisi ortada
MINCHORD=650                   # menteşe en az ~5,5 cm
fB=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',46)
fS=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',36)
MAXW,MAXH=1640,2150
def fscale(name):
    f=Image.open(E+name+'.png'); l=Image.open(f'lab_{name}.png')
    return min((MAXW-2*WB-4)/f.width,(MAXH-l.height+OV-2*WB-4)/f.height)
def front(name):
    S=fscale(name)
    f=Image.open(E+name+'.png'); f=f.resize((round(f.width*S),round(f.height*S)),Image.LANCZOS)
    l=Image.open(f'lab_{name}.png')
    w=max(f.width,l.width)+2*WB+4; h=f.height+l.height-OV+2*WB+4
    art=Image.new('RGBA',(w,h),(0,0,0,0)); o=WB+2
    art.alpha_composite(f,((w-f.width)//2,o)); art.alpha_composite(l,((w-l.width)//2,o+f.height-OV))
    m=np.array(art)[...,3]>20
    shape=nd.distance_transform_edt(~m)<=WB
    return art,shape
pages=[]
for name,tr in items:
    art,shape=front(name)
    h,w=shape.shape
    # sağ kenardan ne kadar içeride kesersek menteşe >= MINCHORD olur
    d=0
    for d in range(40,400,5):
        if shape[:,w-1-d].sum()>=MINCHORD: break
    ox=FX+d-w; oy=(H-h)//2
    page_shape=np.zeros((H,W),bool)
    page_shape[oy:oy+h,ox:ox+w]=shape
    page_shape[:,FX:]=False
    page_shape|=page_shape[:,::-1]
    page_shape=nd.binary_fill_holes(page_shape)
    # boyalı katman
    pg=np.full((H,W,3),255,np.uint8)
    img=Image.fromarray(pg)
    a_front=Image.new('RGBA',(W,H),(0,0,0,0)); a_front.alpha_composite(art,(ox,oy))
    fa=np.array(a_front); fa[:,FX:,3]=0
    # arka: sadece meyve ayna, etiket düz
    S=fscale(name)
    f=Image.open(E+name+'.png'); f=f.resize((round(f.width*S),round(f.height*S)),Image.LANCZOS)
    l=Image.open(f'lab_{name}.png')
    back=Image.new('RGBA',(W,H),(0,0,0,0))
    o=WB+2
    fx=ox+(w-f.width)//2; lx=ox+(w-l.width)//2
    back.alpha_composite(ImageOps.mirror(f),(W-fx-f.width,oy+o))
    back.alpha_composite(l,(W-lx-l.width,oy+o+f.height-OV))
    ba=np.array(back); ba[:,:FX,3]=0
    img=img.convert('RGBA'); img.alpha_composite(Image.fromarray(fa)); img.alpha_composite(Image.fromarray(ba))
    out=np.array(img.convert('RGB'))
    # kesim çizgisi
    dist=nd.distance_transform_edt(~page_shape)
    out[(dist>0)&(dist<=5)]=(40,40,40)
    im=Image.fromarray(out); dr=ImageDraw.Draw(im)
    ys=np.where(page_shape[:,FX-1])[0]; y0,y1=ys.min(),ys.max()
    for y in range(y0+10,y1-10,50): dr.line([(FX,y),(FX,min(y+28,y1-10))],fill=(40,40,40),width=5)
    dr.text((90,70),f'{tr.upper()}  ·  ÖN YÜZ',font=fB,fill=(70,70,70))
    t='ARKA YÜZ'; dr.text((W-90-dr.textlength(t,font=fB),70),t,font=fB,fill=(70,70,70))
    note='Düz çizgi: KES   ·   Kesikli çizgi: KATLA   ·   Kenardaki beyaz pay yapıştırma payıdır'
    dr.text(((W-dr.textlength(note,font=fS))/2,H-85),note,font=fS,fill=(120,120,120))
    assert page_shape[:, :60].sum()==0 and page_shape[:60].sum()==0 and page_shape[-130:].sum()==0, name
    im.save(f'p_{name}.png',dpi=(300,300)); pages.append(im); print(name,'S',round(fscale(name),2),'d',d,'hinge',y1-y0,'piece cm',round(w/118.1,1),round(h/118.1,1))
pages[0].save('arapca-meyveler-squishy-acilim-A4.pdf',save_all=True,append_images=pages[1:],resolution=300)
