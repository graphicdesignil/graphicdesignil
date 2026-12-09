from PIL import Image, ImageDraw, ImageFont, ImageOps
import numpy as np
from scipy import ndimage as nd
E='../eps/'
order=[['karpuz','limon','armut'],['ananas','kiraz','muz'],['cilek','portakal','elma']]
S=0.5; OV=55; WB=30; CL=5
W,H=2480,3508; M=100; HEAD=110
cw=(W-2*M)//3; ch=(H-2*M-HEAD)//3
def piece(name,mirror):
    f=Image.open(E+name+'.png'); f=f.resize((round(f.width*S),round(f.height*S)),Image.LANCZOS)
    if mirror: f=ImageOps.mirror(f)
    l=Image.open(f'lab_{name}.png')
    w=max(f.width,l.width)+2*(WB+CL)+4; h=f.height+l.height-OV+2*(WB+CL)+4
    c=Image.new('RGBA',(w,h),(0,0,0,0)); o=WB+CL+2
    c.alpha_composite(f,((w-f.width)//2,o))
    c.alpha_composite(l,((w-l.width)//2,o+f.height-OV))
    m=np.array(c)[...,3]>20
    d=nd.distance_transform_edt(~m)
    white=d<=WB; line=(d>WB)&(d<=WB+CL)
    base=np.zeros((h,w,4),np.uint8)
    base[white]=(255,255,255,255); base[line]=(150,150,150,255)
    b=Image.fromarray(base); b.alpha_composite(c)
    return b
fontB=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',48)
fontS=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',34)
def page(mirror,title,sub):
    pg=Image.new('RGB',(W,H),'white'); dr=ImageDraw.Draw(pg)
    dr.text((M,M-20),title,font=fontB,fill=(60,60,60))
    dr.text((M,M+40),sub,font=fontS,fill=(120,120,120))
    for r,row in enumerate(order):
        cols=row[::-1] if mirror else row
        for c,name in enumerate(cols):
            p=piece(name,mirror)
            x=M+c*cw+(cw-p.width)//2; y=M+HEAD+r*ch+(ch-p.height)//2
            assert p.width<=cw and p.height<=ch, (name,p.size)
            pg.paste(p,(x,y),p)
    return pg
a=page(False,'ARAPÇA MEYVELER · 1. sayfa: ÖN YÜZLER','Gri çizgiden kesin. 2. sayfadaki arka yüzle eşleştirip arasına dolgu koyun.')
b=page(True,'ARAPÇA MEYVELER · 2. sayfa: ARKA YÜZLER (ayna görüntü)','Ön yüzle sırt sırta yapıştırınca kenarlar birebir oturur.')
a.save('on.png',dpi=(300,300)); b.save('arka.png',dpi=(300,300))
a.save('arapca-meyveler-squishy-A4.pdf',save_all=True,append_images=[b],resolution=300)
