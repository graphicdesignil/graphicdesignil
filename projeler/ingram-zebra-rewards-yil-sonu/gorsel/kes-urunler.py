import numpy as np
from PIL import Image, ImageFilter, ImageDraw
from scipy import ndimage
SRC='/home/user/graphicdesignil/projeler/ingram-zebra-rewards-yil-sonu/kaynak/zebra-5x-points-kampanya-gorseli-en.png'
OUT='/home/user/graphicdesignil/projeler/ingram-zebra-rewards-yil-sonu/gorsel/urunler/'
im=np.asarray(Image.open(SRC).convert('RGB')).astype(np.float32)
H,W,_=im.shape
pink=np.array([255,222,254],np.float32)
pm=Image.new('L',(W,H),0); ImageDraw.Draw(pm).rounded_rectangle((670,48,1373,431),radius=18,fill=255)
pm=np.asarray(pm)>128
d=np.sqrt(((im-pink)**2).sum(2))
hard=(d>16)&pm
hard=ndimage.binary_opening(hard,iterations=1)
lab,n=ndimage.label(hard)
sizes=ndimage.sum(np.ones_like(d),lab,range(1,n+1))
boxes=ndimage.find_objects(lab)
big=[(i+1,boxes[i]) for i,s in enumerate(sizes) if s>3000]
for idx,(ys,xs) in big:
    cx=(xs.start+xs.stop)/2; cy=(ys.start+ys.stop)/2
    if cx<760 and cy<220: nm='barkod-okuyucu'
    elif cx>1100 and cy<230: nm='mobil-bilgisayar'
    elif cx>1100: nm='etiket-rulosu'
    elif cy>300 and cx<1000: nm='yazici'
    else: nm='tablet'
    m=lab==idx
    m=ndimage.binary_closing(m,iterations=2)
    m=ndimage.binary_fill_holes(m)&pm
    # soft edge: combine hard mask (eroded) with keyed alpha at the rim
    soft=np.clip((d-8)/30,0,1)
    core=ndimage.binary_erosion(m,iterations=2)
    rim=ndimage.binary_dilation(m,iterations=1)&~core
    alpha=np.where(core,1.0,np.where(rim,soft,0.0))
    alpha=ndimage.gaussian_filter(alpha,0.5)*ndimage.binary_dilation(m,iterations=2)
    alpha[~pm]=0
    aa=np.maximum(alpha,1e-3)[...,None]
    col=np.where(core[...,None],im,np.clip((im-(1-aa)*pink)/aa,0,255))
    if nm=='etiket-rulosu':
        # pembe yansımayı nötrle: hafif desatürasyon
        g=col.mean(2,keepdims=True); col=g+(col-g)*0.35
    y0,y1=max(ys.start-4,0),min(ys.stop+4,H); x0,x1=max(xs.start-4,0),min(xs.stop+4,W)
    rgba=np.dstack([col[y0:y1,x0:x1],alpha[y0:y1,x0:x1,None]*255]).clip(0,255).astype(np.uint8)
    img=Image.fromarray(rgba,'RGBA'); img.save(OUT+f'{nm}-1x.png')
    pre=rgba.astype(np.float32); pre[...,:3]*=pre[...,3:]/255
    up=np.asarray(Image.fromarray(pre.astype(np.uint8),'RGBA').resize((img.width*2,img.height*2),Image.LANCZOS)).astype(np.float32)
    al=up[...,3:]/255
    rgb=np.where(al>0.01,up[...,:3]/np.maximum(al,1e-3),0)
    rgbI=Image.fromarray(np.clip(rgb,0,255).astype(np.uint8)).filter(ImageFilter.UnsharpMask(radius=1.6,percent=60,threshold=2))
    Image.fromarray(np.dstack([np.asarray(rgbI),np.clip(up[...,3],0,255)]).astype(np.uint8),'RGBA').save(OUT+f'{nm}.png')
    print(nm,(x0,y0,x1,y1),'2x:',(img.width*2,img.height*2))
