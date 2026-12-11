#!/usr/bin/env python3
"""A kapagi (numune susu v2) gorsellerini hazirlar. Yalnizca yerel araclar: OpenCV, numpy, scipy, Pillow.

1) kapak-numune-susu-v2-rotus.jpg: numune yuzeyindeki ince, capraz "fircalanmis metal" cizgileri
   yumusatilir; yuzey ayna gibi parlatilmis ve daglanmis gorunur.
   - Yalnizca numune yuzu maskesinde (renk + poligon + en buyuk bilesen, kenardan 3 px iceride, yumusak kenar).
   - Kenar koruyan guided filter (r=13, eps=120) + cizgi yonune DIK yonlu blur (cizgiler ~29 derece
     yukselir; blur ~61 derece yonunde, 15 px). Yonlu blur yalnizca puruzsuz tanelerde ve normalize
     konvolusyonla uygulanir; dagli dokulu taneler bulasmaz.
   - Puruzsuz / dokulu tane ayrimi yerel doku enerjisiyle yapilir; dokulu (dagli) taneler korunur.
   - Tane sinirlari guclu gradyan maskesiyle korunur; plastik gorunmesin diye detayin bir kismi
     (puruzsuz tanede ~%22, dokuluda %55) ve cok ince bir gren geri eklenir.
2) kapak-numune-susu-v2-duzeltilmis.jpg: rotus + kurdele rengi marka kirmizisina (#F20000) yaklastirilir.
   Fotograf KAYDIR (18) px saga kaydirilir.
3) kapak-numune-susu-on-katman.png: YALNIZCA kurdele, temiz kenarli alfa maskesi (morfolojik temizlik,
   ~1,2 px yumusatma). Cizgi kurdelenin arkasindan cikar, ignelerin onunden kesintisiz devam eder.
"""
from pathlib import Path
import numpy as np
import cv2
from scipy import ndimage as ndi
from PIL import Image, ImageFilter

HERE = Path(__file__).resolve().parent
KAYNAK = HERE / "kapak-numune-susu-v2.jpg"
ROTUS = HERE / "kapak-numune-susu-v2-rotus.jpg"
DUZELTILMIS = HERE / "kapak-numune-susu-v2-duzeltilmis.jpg"
ON_KATMAN = HERE / "kapak-numune-susu-on-katman.png"

# Olculer (px, 2000 x 2000 kaynakta). build.py ayni degerleri kullanir.
NUMUNE_BOLGE = (1150, 1050, 1800, 1680)
KURDELE_BOLGE = (1430, 140, 1615, 960)     # x0, y0, x1, y1
KAYDIR = 18                                # fotograf saga kaydirilir (px): "2027"nin "0"i ile en soldaki igne ucu arasina bosluk
ON_CROP = (1500 + KAYDIR, 150, 1660, 250)  # on katman bolgesi (kaydirilmis gorselde, px)


def rotus():
    src = cv2.imread(str(KAYNAK))
    X0, Y0, X1, Y1 = NUMUNE_BOLGE
    c=src[Y0:Y1,X0:X1].astype(np.float32)
    hsv=cv2.cvtColor(src[Y0:Y1,X0:X1],cv2.COLOR_BGR2HSV)
    S=hsv[...,1].astype(float);V=hsv[...,2].astype(float)
    cand=(S<45)&(V>95)
    poly=np.array([(60,175),(240,55),(495,35),(545,160),(575,300),(560,505),(400,545),(115,565),(40,420)],np.int32)
    pm=np.zeros(cand.shape,np.uint8);cv2.fillPoly(pm,[poly],1)
    cand&=pm.astype(bool)
    lab,n=ndi.label(cand); m=lab==lab[300,300]
    m=ndi.binary_closing(m,iterations=4); m=ndi.binary_fill_holes(m); m=ndi.binary_erosion(m,iterations=3)
    mask=cv2.GaussianBlur(m.astype(np.float32),(0,0),2.5)

    def guided(I,p,r,eps):
        mI=cv2.boxFilter(I,-1,(r,r)); mp=cv2.boxFilter(p,-1,(r,r))
        cIp=cv2.boxFilter(I*p,-1,(r,r))-mI*mp; vI=cv2.boxFilter(I*I,-1,(r,r))-mI*mI
        a=cIp/(vI+eps); b=mp-a*mI
        return cv2.boxFilter(a,-1,(r,r))*I+cv2.boxFilter(b,-1,(r,r))
    R=13
    EPS=120.0
    gray=cv2.cvtColor(c.astype(np.uint8),cv2.COLOR_BGR2GRAY).astype(np.float32)
    sm=np.stack([guided(gray,c[...,i],R,EPS) for i in range(3)],-1)
    # puruzsuz (cizgili) taneler ile dagli dokulu taneleri ayir: yerel doku enerjisi
    _d=gray-cv2.GaussianBlur(gray,(0,0),3)
    _sd=np.sqrt(cv2.GaussianBlur(_d*_d,(0,0),8))
    light=np.clip((12.5-_sd)/3.5,0,1)   # 1: puruzsuz tane (cizgiler giderilir), 0: dagli doku (korunur)
    # cizgi yonune dik yonlu blur (cizgiler ~29 derece yukselir; gradyan yonu ~61 derece)
    def motion_kernel(L, ang):
        k=np.zeros((L,L),np.float32); c=(L-1)/2; t=np.radians(ang)
        for i in np.linspace(-c,c,L*4):
            x=int(round(c+i*np.cos(t))); y=int(round(c+i*np.sin(t))); k[y,x]=1
        return k/k.sum()
    K=motion_kernel(15, 60.75)
    lm=(np.clip((light-0.5)/0.4,0,1)).astype(np.float32)  # yalnizca puruzsuz tane pikselleri
    num=cv2.filter2D(sm*lm[...,None],-1,K); den=cv2.filter2D(lm,-1,K)[...,None]
    smd=np.where(den>0.05, num/np.maximum(den,1e-3), sm)
    # ince doku: cok kucuk, yonsuz bir gren (orijinal detayin yuksek frekansli kismindan az miktar)
    detail=c-sm
    L=cv2.GaussianBlur(gray,(0,0),3)
    keep=0.55-0.33*light                # acik tanede %15, koyu dagli tanede %55 detay kalir
    # tane sinirlari: guclu gradyan -> orijinali koru
    gx=cv2.Sobel(cv2.GaussianBlur(gray,(0,0),2),cv2.CV_32F,1,0);gy=cv2.Sobel(cv2.GaussianBlur(gray,(0,0),2),cv2.CV_32F,0,1)
    edge=np.clip((np.hypot(gx,gy)-60)/120,0,1); edge=cv2.GaussianBlur(edge,(0,0),2)
    keep=np.maximum(keep,edge)
    rng=np.random.default_rng(7); grain=rng.normal(0,1.6,gray.shape).astype(np.float32); grain=cv2.GaussianBlur(grain,(0,0),0.6)[...,None]
    res=(sm*(1-(light*lm)[...,None])+smd*(light*lm)[...,None])
    res=res*(1-edge[...,None])+sm*edge[...,None]
    res=res+detail*keep[...,None]+grain*light[...,None]
    out=c*(1-mask[...,None])+res*mask[...,None]
    full = src.copy()
    full[Y0:Y1, X0:X1] = np.clip(out, 0, 255).astype(np.uint8)
    cv2.imwrite(str(ROTUS), full, [cv2.IMWRITE_JPEG_QUALITY, 95])
    print("rotus:", ROTUS.name, "maske piksel:", int(m.sum()))


def kurdele():
    src = Image.open(ROTUS).convert("RGB")
    a = np.asarray(src).astype(np.float32)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    red = np.clip((r - np.maximum(g, b) * 1.6 - 25) / 60, 0, 1)
    x0, y0, x1, y1 = KURDELE_BOLGE
    region = np.zeros_like(red)
    region[y0:y1, x0:x1] = 1
    m = red * region
    m = np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.5))) / 255.0
    med_r = float(np.median(r[m > 0.6]))
    lum = r / med_r
    tr = np.clip(242 * lum ** 0.85, 0, 255)
    tg = np.clip(g * 0.35, 0, 255)
    tb = np.clip(b * 0.35, 0, 255)
    k = (m * 0.85)[..., None]
    out = a * (1 - k) + np.stack([tr, tg, tb], -1) * k
    out = np.clip(out, 0, 255).astype(np.uint8)
    print("kurdele once (medyan):", np.median(a[m > 0.6], 0).round(), "sonra:", np.median(out[m > 0.6], 0).round())
    # fotografi KAYDIR px saga kaydir: sol kenar sutunu tekrarlanir (koyu zemin), sagdan kirpilir
    out = np.concatenate([np.repeat(out[:, :1], KAYDIR, axis=1), out[:, :-KAYDIR]], axis=1)
    Image.fromarray(out).save(DUZELTILMIS, quality=95, subsampling=0)


def kurdele_on_katman():
    """Yalnizca kurdele: temiz kenarli alfa maskesi. Cizgi kurdelenin ARKASINDAN cikar,
    ignelerin onunden duz ve kesintisiz devam eder."""
    c = Image.open(DUZELTILMIS).convert("RGB").crop(ON_CROP)
    a = np.asarray(c).astype(np.float32)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    m = (r - np.maximum(g, b) * 1.6 - 25) / 60 > 0.5
    m = ndi.binary_opening(m, iterations=1)
    m = ndi.binary_closing(m, iterations=3)
    m = ndi.binary_fill_holes(m)
    lab, n = ndi.label(m)
    if n:
        sizes = ndi.sum(m, lab, range(1, n + 1))
        m = np.isin(lab, [i + 1 for i, sz in enumerate(sizes) if sz >= 300])
    alpha = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 1.2)
    rgba = c.copy()
    rgba.putalpha(Image.fromarray((np.clip(alpha, 0, 1) * 255).astype(np.uint8)))
    rgba.save(ON_KATMAN, optimize=True)
    print("kurdele on katman:", rgba.size, "bilesen:", n)


if __name__ == "__main__":
    rotus()
    kurdele()
    kurdele_on_katman()
