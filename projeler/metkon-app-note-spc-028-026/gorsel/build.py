#!/usr/bin/env python3
"""Metkon Application Note SPC-028-026: 6 karelik panoramik carousel.

Tasarim tek bir 6480 x 1080 pt panoramik tuval olarak kurgulanir. Butun kareler koyu zeminde.
Kirmizi cizgi global koordinatlarda tek yol olarak tanimlanir ve kare sinirlarinda
(x = 1080, 2160, ... 5400) birebir bolunur; 6. karede indirme ikonunun tepsisine donusup biter.
Birimler pt (SVG viewBox 0 0 1080 1080).

Kullanim:  python3 build.py   ->  carousel.html + carousel-panoramik.html
"""
import math
import re
from pathlib import Path

from fontTools.ttLib import TTFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
FONTS = ROOT / "musteriler/metkon/varliklar/fonts"
LOGO_DIR = ROOT / "musteriler/metkon/varliklar"

# --- Marka degerleri (musteriler/metkon/kurallar.md) -------------------------
RED = "#F20000"
WHITE = "#FFFFFF"
DARK = "#0E0F12"      # butun kareler: siyaha yakin (yeni yil kapagiyla ayni ton)
ANTRASIT = "#3A3D49"  # kart / tablo hucresi
GRAY = "#DADADA"      # acik gri (veri)
MUTED = "#A9ABB3"     # ikincil metin (koyu zeminde, kontrast > 7:1)
N = 6                 # kare sayisi
LINE_W = 8
M = 64
X = M + 40            # icerik sol hizasi (kirmizi dikey blogun sagi)
FRAME_R = 991
FRAME_T = 107
FRAME_B = 927
H = LINE_W / 2
MU = "µ"         # mikro isareti: Mic 32'de Yunanca mu (U+03BC) yok, ayni gorunumlu U+00B5 var

# --- Font olcumu -------------------------------------------------------------
_fonts = {}
F_STENCIL = "Mic32NewStencil-Bold-TT.ttf"
F_BOLD = "Mic_32_New_Rounded_W00_Bold.ttf"
F_LIGHT = "Mic_32_New_Rounded_W00_Light.ttf"
CAP = 0.676           # uc fontta da sCapHeight = 676 / 1000


def font(name):
    if name not in _fonts:
        t = TTFont(FONTS / name)
        _fonts[name] = (t.getBestCmap(), t["hmtx"], t["head"].unitsPerEm)
    return _fonts[name]


def text_w(s, fname, size):
    cm, hm, upm = font(fname)
    missing = [c for c in s if ord(c) not in cm]
    assert not missing, (fname, missing)  # fontta olmayan karakter -> yedek font gomulur
    return sum(hm[cm[ord(c)]][0] for c in s) * size / upm


def wrap(s, fname, size, maxw):
    lines, cur = [], ""
    for w in s.split(" "):
        t = (cur + " " + w).strip()
        if cur and text_w(t, fname, size) > maxw:
            lines.append(cur)
            cur = w
        else:
            cur = t
    lines.append(cur)
    return lines


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


CLS_FONT = {"stencil": F_STENCIL, "bold": F_BOLD, "light": F_LIGHT}


def text_block(lines, x, y, size, lh, cls, fill, extra=""):
    """Cok satirli SVG metni. y = ilk satirin taban cizgisi."""
    for ln in lines:
        text_w(ln, CLS_FONT[cls], size)  # karakter denetimi
    out = [f'<text class="{cls}" x="{x}" y="{y:.2f}" font-size="{size}" fill="{fill}" {extra}>']
    for i, ln in enumerate(lines):
        dy = 0 if i == 0 else lh
        out.append(f'<tspan x="{x}" dy="{dy:.2f}">{esc(ln)}</tspan>')
    out.append("</text>")
    return "".join(out)


def t(x, y, s, size, cls, fill=WHITE, anchor="start", extra=""):
    text_w(s, CLS_FONT[cls], size)
    a = f' text-anchor="{anchor}"' if anchor != "start" else ""
    return (f'<text class="{cls}" x="{x:.2f}" y="{y:.2f}" font-size="{size}" fill="{fill}"{a} {extra}>'
            f"{esc(s)}</text>")


# --- Logo ---------------------------------------------------------------------
def logo(variant="beyaz"):
    """Logo, kurallardaki konumda: sol alt, icerik ~x 112 -> 458, y 963 -> 1053."""
    svg = (LOGO_DIR / f"metkon-logo-{variant}.svg").read_text()
    inner = re.sub(r"^.*?<svg[^>]*>", "", svg, flags=re.S)
    inner = re.sub(r"</svg>\s*$", "", inner.strip())
    s = 0.95
    tx, ty = 112 - 7.5 * s, 963 - 18 * s
    return (f'<g id="logo-{variant}" transform="translate({tx:.2f} {ty:.2f}) scale({s})">'
            f"{inner}</g>")


# --- Imza oge: logodaki kureden turetilen nokta deseni ------------------------
def sphere_dots(cx, cy, R, fill, opacity, step=13, rmax=0.075, tilt=-18):
    out = [f'<g fill="{fill}" fill-opacity="{opacity}">']
    tl = math.radians(tilt)
    for lat in range(-84, 85, step):
        n = max(1, round(360 / step * math.cos(math.radians(lat))))
        for j in range(n):
            lon = 360 * j / n + (step / 2 if (lat // step) % 2 else 0)
            la, lo = math.radians(lat), math.radians(lon)
            x, y, z = math.cos(la) * math.sin(lo), math.sin(la), math.cos(la) * math.cos(lo)
            y, z = y * math.cos(tl) - z * math.sin(tl), y * math.sin(tl) + z * math.cos(tl)
            if z <= 0.08:
                continue
            px, py = cx + R * x, cy - R * y
            r = R * rmax * (0.35 + 0.65 * z)
            out.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="{r * z ** 0.5:.1f}"/>')
    out.append("</g>")
    return "".join(out)


# --- Panoramik cizgi ------------------------------------------------------------
# Rota: K1 alt -> K2 alt + sag kose yukari -> K3 ust, adim sutununda asagi (01-03 cizgiye
# dizilir) -> K4 alt -> K5 alt + sag kose yukari -> K6 ust, sag kenardan asagi inip indirme
# ikonunun tepsisine donusur ve tepsinin sol duvarinda yuvarlak uc ile biter.
CX3 = M + 48          # K3 adim sutunu (dikey cizgi + daire merkezleri)
# Indirme ikonu (K6). Tepsinin sag duvari = panoramik cizginin devami (x = FRAME_R).
TRAY_R = 16           # tepsi kose yaricapi (cizgi ekseni)
TRAY_B = 948          # tepsi tabani (cizgi ekseni)
TRAY_L = FRAME_R - 112
TRAY_T = 904          # tepsinin sol duvarinin ust ucu
ICON_CX = (TRAY_L + FRAME_R) / 2

PANO = [
    (1, [(0, FRAME_B), (1080, FRAME_B)]),
    (2, [(0, FRAME_B), (FRAME_R, FRAME_B), (FRAME_R, FRAME_T), (1080, FRAME_T)]),
    (3, [(0, FRAME_T), (CX3, FRAME_T), (CX3, FRAME_B), (1080, FRAME_B)]),
    (4, [(0, FRAME_B), (1080, FRAME_B)]),
    (5, [(0, FRAME_B), (FRAME_R, FRAME_B), (FRAME_R, FRAME_T), (1080, FRAME_T)]),
    (6, [(0, FRAME_T), (FRAME_R, FRAME_T), (FRAME_R, TRAY_B - TRAY_R)]),
]


def tray_tail(ox=0):
    """K6: cizginin ikon tepsisine donusen son kismi (yay komutlari)."""
    r = TRAY_R
    return (f" A{r} {r} 0 0 1 {ox + FRAME_R - r:g} {TRAY_B:g}"
            f" L{ox + TRAY_L + r:g} {TRAY_B:g}"
            f" A{r} {r} 0 0 1 {ox + TRAY_L:g} {TRAY_B - r:g}"
            f" L{ox + TRAY_L:g} {TRAY_T:g}")


def pano_global():
    pts = []
    for k, p in PANO:
        for x, y in p:
            g = (x + 1080 * (k - 1), y)
            if not pts or pts[-1] != g:
                pts.append(g)
    # kare sinirlarindaki ara noktalar (duz devam eden) atilir
    out = [pts[0]]
    for i in range(1, len(pts) - 1):
        a, b, c = out[-1], pts[i], pts[i + 1]
        if (a[0] == b[0] == c[0]) or (a[1] == b[1] == c[1]):
            continue
        out.append(b)
    out.append(pts[-1])
    return out


def check_pano():
    """Kare sinirlarinda cizgi gecislerinin birebir hizali oldugunu dogrula."""
    for k in range(1, N):
        a = [p for kk, p in PANO if kk == k][0]
        b = [p for kk, p in PANO if kk == k + 1][0]
        assert a[-1][0] == 1080 and b[0][0] == 0 and a[-1][1] == b[0][1], (k, a[-1], b[0])


def _d(pts):
    return "M" + " L".join(f"{x:g} {y:g}" for x, y in pts)


def line_path(d, pid="", cap="round"):
    idattr = f' id="{pid}"' if pid else ""
    return (f'<path class="panorama-cizgi"{idattr} d="{d}" fill="none" stroke="{RED}" '
            f'stroke-width="{LINE_W}" stroke-linejoin="miter" stroke-linecap="{cap}"/>')


def pano_line(k):
    """Tek sayfalik dosyada karenin cizgi parcasi. Kenardaki uclar viewBox disina tasar
    (yuvarlak uc yalnizca K6'daki bitiste gorunur)."""
    p = [p for kk, p in PANO if kk == k][0]
    d = _d(p) + (tray_tail() if k == N else "")
    return line_path(d, cap="round" if k == N else "butt")


def label(text, size=40):
    """Ust kenara yapisik kirmizi etiket."""
    w = text_w(text, F_STENCIL, size) + 2 * 30
    return (f'<g class="etiket"><rect x="{M}" y="0" width="{w:.1f}" height="79" fill="{RED}"/>'
            f'<text class="stencil" x="{M + 30}" y="55" font-size="{size}" fill="{WHITE}">{esc(text)}</text></g>')


def red_block(y_top, h):
    return f'<rect class="kirmizi-blok" x="0" y="{y_top:.1f}" width="40" height="{h:.1f}" fill="{RED}"/>'


def title(lines, y, size=67, lh=None, x=X, fill=WHITE, block=True):
    """Stencil baslik + solunda kirmizi dikey blok (baslik yuksekliginde)."""
    lh = lh or round(size * 1.08)
    out = []
    if block:
        out.append(red_block(y - CAP * size, lh * (len(lines) - 1) + CAP * size))
    out.append(text_block(lines, x, y, size, lh, "stencil", fill))
    return "".join(out), y + lh * (len(lines) - 1)


def bg():
    return f'<rect width="1080" height="1080" fill="{DARK}"/>'


def img(href, x, y, w, h, extra=""):
    return (f'<image href="{href}" x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" '
            f'preserveAspectRatio="xMidYMid slice" {extra}/>')


# --- Kareler: her biri (govde, on katman) dondurur. On katman cizginin USTUNDE cizilir.
def kare1():
    """Kapak: operator fotografi, alttan karartma, buyuk Stencil baslik."""
    s = [bg()]
    s.append('<g id="kapak-gorsel">' + img("kapak-operator.jpg", 0, 0, 1080, 1080) + "</g>")
    s.append('<rect id="kapak-karartma" width="1080" height="1080" fill="url(#kapak-gradyan)"/>')
    s.append(label("APPLICATION NOTE · SPC-028-026"))
    size, lh = 72, 76
    lines = ["Spectroscopic", "preparation of", "steel specimens"]
    y0 = 690
    tt, yl = title(lines, y0, size, lh)
    s.append(tt)
    s.append(t(X, yl + 66, "Surface milling for OES on SPECTRAL MM 102", 29, "light"))
    s.append(logo())
    return s, []


# Sertlik olcegi (K2) ve Ra olcegi (K5) ayni gorsel dil: antrasit ray + aralik cubugu
def scale_bar(x0, x1, y, h, v0, v1, a, b, fill, ticks=(), tick_fill=MUTED):
    f = lambda v: x0 + (v - v0) / (v1 - v0) * (x1 - x0)
    out = [f'<rect x="{x0}" y="{y}" width="{x1 - x0}" height="{h}" rx="{h / 2}" fill="{ANTRASIT}"/>']
    for v in ticks:
        out.append(f'<rect x="{f(v) - 1:.2f}" y="{y + h + 6}" width="2" height="10" fill="{tick_fill}"/>')
    w = max(f(b) - f(a), h * 0.6)
    out.append(f'<rect x="{f(a):.2f}" y="{y}" width="{w:.2f}" height="{h}" rx="{min(h / 2, w / 2):.2f}" fill="{fill}"/>')
    return "".join(out), f


def kare2():
    """THE CHALLENGE: 228 -> 603 HB sertlik olcegi + 3 geometri, olcekli cizim."""
    s = [bg()]
    s.append(label("THE CHALLENGE"))
    tt, yl = title(["11 steel samples.", "One machine setup."], 196)
    s.append(tt)
    body = ("Mixed, low-alloy and stainless steels, round and rectangular, from soft to very hard. "
            "The goal: a surface ready for spectroscopic analysis.")
    bl = wrap(body, F_LIGHT, 29, 820)
    yb = yl + 70
    s.append(text_block(bl, X, yb, 29, 39, "light", WHITE))
    # Sertlik olcegi: 200 -> 650 HB ekseni; aralik 228 -> 603, yumusaktan (acik gri) serte (kirmizi)
    x0, x1 = X, 930
    yb_end = yb + 39 * (len(bl) - 1)
    ys = yb_end + 190         # cubugun ustu
    bar, f = scale_bar(x0, x1, ys, 18, 200, 650, 228, 603, "url(#sertlik-gr)", ticks=range(200, 651, 50))
    s.append(bar)
    ny = ys - 30
    s.append(t(f(228), ny, "228", 130, "stencil"))
    s.append(t(f(603), ny, "603", 130, "stencil", RED, "end"))
    # etiketler cubugun altinda, ilgili ucun hizasinda
    s.append(t(f(228), ys + 18 + 52, "HB, softest", 26, "light", MUTED))
    s.append(t(f(603), ys + 18 + 52, "HB, hardest", 26, "light", MUTED, "end"))
    # 3 geometri: olcekli dis hatlar (3 pt / mm)
    k = 2.6
    yg = ys + 18 + 100           # sekillerin ust hizasi
    s.append(t(X, yg + 42 * k * 0.5 + 0.5 * CAP * 130 - 6, "3", 130, "stencil"))
    gx = X + text_w("3", F_STENCIL, 130) + 22
    s.append(t(gx, yg + 18, "geometries:", 26, "light", MUTED))
    cx = gx + 170
    shapes = []
    labels = []
    for kind, dims, lab in (("c", 32, "Ø32"), ("c", 42, "Ø42"), ("r", (22, 36), "22×36 mm")):
        if kind == "c":
            r = dims * k / 2
            shapes.append(f'<circle cx="{cx + r:.1f}" cy="{yg + 42 * k / 2:.1f}" r="{r:.1f}"/>')
            labels.append(t(cx + r, yg + 42 * k + 34, lab, 26, "bold", anchor="middle"))
            cx += 2 * r + 40
        else:
            w, h = dims[1] * k, dims[0] * k
            shapes.append(f'<rect x="{cx:.1f}" y="{yg + (42 * k - h) / 2:.1f}" width="{w:.1f}" height="{h:.1f}" rx="2"/>')
            labels.append(t(cx + w / 2, yg + 42 * k + 34, lab, 26, "bold", anchor="middle"))
            cx += w
    s.append(f'<g id="geometriler" fill="{ANTRASIT}" stroke="{WHITE}" stroke-width="3">' + "".join(shapes) + "</g>")
    s.extend(labels)
    s.append(logo())
    return s, []


def pill(x, y_mid, text, size=26, fill="#000000", stroke=None):
    """Siyah hap etiket: urun model adi, beyaz buyuk harf."""
    h = 46
    w = text_w(text, F_BOLD, size) + 2 * 20
    st = f' stroke="{stroke}" stroke-width="2"' if stroke else ""
    return (f'<rect x="{x}" y="{y_mid - h / 2:.1f}" width="{w:.1f}" height="{h}" rx="{h / 2}" fill="{fill}"{st}/>'
            + t(x + 20, y_mid + CAP * size / 2, text, size, "bold"))


def kare3():
    """THE SETUP: 01-03 adimlar panoramik cizgiye dizilir; frezeleme yakin plani + dekupe makine."""
    s = [bg()]
    front = []
    s.append(label("THE SETUP"))
    tx = CX3 + 70
    s.append(t(tx, 200, "Clamp. Mill. Done.", 67, "stencil"))
    # Frezeleme yakin plani: sag kenardan tasar (815 px -> 540 pt = 1000 px, 1.23x)
    pw = 540
    ph = pw * 471 / 815
    px, py = 1080 - pw, 256
    s.append(f'<g id="foto-freze">{img("kurulum-freze.jpg", px, py, pw, ph)}'
             f'<rect x="{px}" y="{py}" width="{pw}" height="{ph:.1f}" fill="url(#freze-sol-gr)"/></g>')
    # Dekupe makine: kirmizi cizginin onunde durur, cizgiye basar (726 px -> 440 pt = 815 px, 1.12x)
    mw = 440
    mh = mw * 706 / 726
    mx, my = 1080 - mw - 40, FRAME_B + 34 - mh
    front.append(f'<g id="dekupe-makine">{img("kurulum-makine.png", mx, my, mw, mh)}</g>')
    steps = [
        ("SPECTRAL MM 102", "automatic surface milling"),
        ("GR 1913", "pneumatic clamping device"),
        ("GR 1835 + TIPO", "63 mm head, tips for medium-hard and hard steels"),
    ]
    r = 40
    cys = [330, 500, 670]
    for i, (cy, (code, desc)) in enumerate(zip(cys, steps)):
        front.append(f'<circle cx="{CX3}" cy="{cy}" r="{r}" fill="{WHITE}"/>')
        front.append(t(CX3, cy + CAP * 38 / 2, f"{i + 1:02d}", 38, "stencil", RED, "middle"))
        s.append(pill(tx, cy, code))
        dl = wrap(desc, F_LIGHT, 29, 330)
        s.append(text_block(dl, tx, cy + 70, 29, 38, "light", WHITE))
    s.append(logo())
    return s, front


def kare4():
    """THE PARAMETERS: Metkon tablo dili, koyu zemine uyarlanmis + ayri ipucu karti."""
    s = [bg()]
    s.append(label("THE PARAMETERS"))
    tt, yl = title(["Fast and programmable."], 196)
    s.append(tt)
    rows = [
        ("Feed rate", f"2000–3000 {MU}m/s"),
        ("Wheel speed", "1000–1250 rpm"),
        ("Milling depth", "0.25 or 0.15 mm"),
        ("Cycles", "2–3 (6 for P10)"),
        ("Time per sample", "1:05–3:10 min"),
    ]
    y = 262
    rh, gap = 74, 8
    c0, c1, c2 = X, X + 310, 960
    for a, b in rows:
        s.append(f'<rect x="{c0}" y="{y}" width="{c1 - c0 - gap}" height="{rh}" fill="{RED}"/>')
        s.append(f'<rect x="{c1}" y="{y}" width="{c2 - c1}" height="{rh}" fill="{ANTRASIT}"/>')
        bl = y + rh / 2 + CAP * 29 / 2
        s.append(t(c0 + 24, bl, a, 29, "bold"))
        s.append(t(c1 + 28, y + rh / 2 + CAP * 34 / 2, b, 34, "bold"))
        y += rh + gap
    # Ipucu karti: yari saydam kirmizi, yuvarlak koseli (imza oge 8)
    ky = y + 34
    tip = ("the GR 1909 air cooling system cools the milling zone without liquid, so the surface "
           "stays clean for spark analysis.")
    tl = wrap("Tip: " + tip, F_LIGHT, 26, c2 - c0 - 2 * 32)
    kh = 36 + 35 * (len(tl) - 1) + 36 + CAP * 26
    s.append(f'<rect x="{c0}" y="{ky}" width="{c2 - c0}" height="{kh:.1f}" rx="18" fill="{RED}" fill-opacity="0.16" '
             f'stroke="{RED}" stroke-width="2"/>')
    # ilk satirda "Tip:" kalin
    first = tl[0][len("Tip: "):]
    yy = ky + 36 + CAP * 26
    s.append(f'<text class="light" x="{c0 + 32}" y="{yy:.2f}" font-size="26" fill="{WHITE}">'
             f'<tspan class="bold">Tip: </tspan>{esc(first)}</text>')
    if len(tl) > 1:
        s.append(text_block(tl[1:], c0 + 32, yy + 35, 26, 35, "light", WHITE))
    s.append(logo())
    return s, []


def kare5():
    """THE RESULT: numune fotografi + Ra degerleri, K2'deki olcek diliyle (0 -> 1.0 um)."""
    s = [bg()]
    s.append(label("THE RESULT"))
    tt, yl = title(["All 11 surfaces", "fully cleaned."], 196)
    s.append(tt)
    pw = 856
    ph = pw * 654 / 1472
    px, py = X, yl + 46
    s.append(f'<g id="foto-numuneler">{img("sonuc-numuneler.jpg", px, py, pw, ph)}</g>')
    y = py + ph + 98
    rows = [
        ("0.24–0.92", f"Ra ({MU}m) across all samples", 0.24, 0.92, WHITE),
        ("0.33–0.34", f"Ra ({MU}m) on P8, 603 HB: the tightest band", 0.33, 0.34, RED),
    ]
    vx = X
    lx = X + 330
    for val, lab, a, b, col in rows:
        s.append(t(vx, y, val, 64, "stencil", col))
        ll = wrap(lab, F_LIGHT, 26, 960 - lx)
        s.append(text_block(ll, lx, y - 30 if len(ll) > 1 else y - 2, 26, 32, "light", WHITE))
        y += 92
    s.append(logo())
    return s, []


def dial(cx, cy, R, a_s, b_s, total=240, n=48):
    """Sure halkasi: logodaki kure gibi noktalardan; 0-4 min, her nokta 5 sn.
    1:05 -> 3:10 araligi kirmizi ve buyuk."""
    out = []
    for i in range(n):
        v = total * i / n
        ang = math.radians(-90 + 360 * i / n)
        x, y = cx + R * math.cos(ang), cy + R * math.sin(ang)
        on = a_s <= v <= b_s
        if on:
            out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="7.5" fill="{RED}"/>')
        else:
            out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4.5" fill="{WHITE}" fill-opacity="0.35"/>')
    def at(v, rr):
        a = math.radians(-90 + 360 * v / total)
        return cx + rr * math.cos(a), cy + rr * math.sin(a)
    x, y = at(a_s, R + 30)
    out.append(t(x, y + 9, "1:05", 24, "bold", anchor="start"))
    x, y = at(b_s, R + 30)
    out.append(t(x, y + 9, "3:10", 24, "bold", anchor="end"))
    x, y = at(0, R - 30)
    out.append(t(x, y + 8, "0", 22, "light", MUTED, "middle"))
    out.append(t(cx, cy + 10, "min", 30, "light", MUTED, "middle"))
    return "".join(out)


def kare6():
    """KEY OUTCOME: kapanis + indirme ikonu; panoramik cizgi ikonun tepsisinde biter."""
    s = [bg()]
    front = []
    s.append(label("KEY OUTCOME"))
    tt, yl = title(["OES-ready steel", "surfaces in", "1:05 to 3:10 min."], 236, 80, 86)
    s.append(tt)
    desc = ("Full method, parameters, roughness table and order codes are in the application note.")
    dl = wrap(desc, F_LIGHT, 29, 560)
    yd = yl + 84
    s.append(text_block(dl, X, yd, 29, 39, "light", WHITE))
    # Sure halkasi (0-4 min, 5 sn'lik noktalar)
    s.append(f'<g id="sure-halkasi">{dial(760, 650, 125, 65, 190)}</g>')
    # CTA: >>> dogrudan indirme ikonunu gosterir (ayni taban hizasinda, ikonun solunda)
    yc = 912
    xe = TRAY_L - H - 26
    s.append(t(xe, yc, ">>>", 29, "stencil", RED, "end"))
    s.append(t(xe - text_w(">>>", F_STENCIL, 29) - 14, yc, "Download the app note", 29, "bold", anchor="end"))
    # Indirme ikonu: cubuk + ok (tepsi = cizginin kendisi)
    cx = ICON_CX
    front.append(
        f'<g id="indirme-ikonu" fill="{RED}">'
        f'<rect x="{cx - 14}" y="840" width="28" height="14" rx="5"/>'
        f'<rect x="{cx - 12}" y="858" width="24" height="30" rx="3"/>'
        f'<path d="M{cx - 33} 884 L{cx + 33} 884 L{cx} 928 Z" stroke="{RED}" stroke-width="6" '
        f'stroke-linejoin="round"/></g>')
    front.append(t(FRAME_R + H, 1004, "Application Note", 26, "bold", anchor="end"))
    s.append(logo())
    return s, front


KARELER = (kare1, kare2, kare3, kare4, kare5, kare6)


def page(k, body, defs=""):
    return (f'<section class="kare" id="kare-{k}"><svg xmlns="http://www.w3.org/2000/svg" '
            f'viewBox="0 0 1080 1080" width="1440" height="1440">{defs}' + "".join(body) + "</svg></section>")


DEFS = ('<defs>'
        '<linearGradient id="kapak-gradyan" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0" stop-color="{DARK}" stop-opacity="0.15"/>'
        f'<stop offset="0.35" stop-color="{DARK}" stop-opacity="0"/>'
        f'<stop offset="0.56" stop-color="{DARK}" stop-opacity="0.82"/>'
        f'<stop offset="0.75" stop-color="{DARK}" stop-opacity="0.96"/>'
        f'<stop offset="1" stop-color="{DARK}" stop-opacity="1"/></linearGradient>'
        '<linearGradient id="sertlik-gr" x1="0" y1="0" x2="1" y2="0">'
        f'<stop offset="0" stop-color="{GRAY}"/><stop offset="1" stop-color="{RED}"/></linearGradient>'
        '<linearGradient id="freze-sol-gr" x1="0" y1="0" x2="1" y2="0">'
        f'<stop offset="0" stop-color="{DARK}" stop-opacity="1"/>'
        f'<stop offset="0.22" stop-color="{DARK}" stop-opacity="0"/></linearGradient>'
        '</defs>')


def main():
    check_pano()
    rel = lambda f: Path("../../../musteriler/metkon/varliklar/fonts") / f
    head = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<title>Metkon · Application Note SPC-028-026 carousel</title>
<style>
@font-face {{ font-family: "Mic32Stencil"; src: url("{rel(F_STENCIL)}"); font-weight: 700; }}
@font-face {{ font-family: "Mic32Rounded"; src: url("{rel(F_BOLD)}"); font-weight: 700; }}
@font-face {{ font-family: "Mic32Rounded"; src: url("{rel(F_LIGHT)}"); font-weight: 300; }}
@page {{ size: PAGEW PAGEH; margin: 0; }}
html, body {{ margin: 0; padding: 0; background: #888; }}
.kare {{ width: 1440px; height: 1440px; overflow: hidden; break-after: page; }}
.kare:last-child {{ break-after: auto; }}
svg {{ display: block; }}
.stencil {{ font-family: "Mic32Stencil"; font-weight: 700; }}
.bold {{ font-family: "Mic32Rounded"; font-weight: 700; }}
.light {{ font-family: "Mic32Rounded"; font-weight: 300; }}
text {{ font-kerning: normal; }}
</style></head>
<body>
"""
    built = [fn() for fn in KARELER]
    # 1) 6 sayfalik dosya: her kare ayri sayfa, cizgi kare sinirlarinda bolunmus
    pages = []
    for k, (body, front) in enumerate(built, start=1):
        pages.append(page(k, body + [pano_line(k)] + front, DEFS if k == 1 else ""))
    html = (head.replace("PAGEW PAGEH", "1440px 1440px")
            + "<!-- 6480 x 1080 pt panoramik tuval, 6 kareye bolunmus. Birimler pt. Uretim: uret.sh -->\n"
            + "".join(pages) + "\n</body></html>\n")
    # 2) Tek sayfalik panoramik dosya: cizgi tek butun yol, on katmanlar cizginin ustunde
    groups, fronts = [], []
    for k, (body, front) in enumerate(built, start=1):
        tr = f'transform="translate({1080 * (k - 1)} 0)" clip-path="url(#kare-kirp)"'
        groups.append(f'<g id="kare-{k}" {tr}>' + "".join(body) + "</g>")
        if front:
            fronts.append(f'<g id="kare-{k}-on" {tr}>' + "".join(front) + "</g>")
    d = _d(pano_global()) + tray_tail(1080 * (N - 1))
    W = 1080 * N
    pano = (head.replace("PAGEW PAGEH", f"{W * 4 // 3}px 1440px")
            + f"<!-- Tek parca {W} x 1080 pt panoramik tuval. Birimler pt. Uretim: uret.sh -->\n"
            + f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} 1080" width="{W * 4 // 3}" height="1440">'
            + DEFS.replace("</defs>", '<clipPath id="kare-kirp"><rect width="1080" height="1080"/></clipPath></defs>')
            + "".join(groups) + f'<g id="panoramik-cizgi">{line_path(d, "cizgi-kirmizi")}</g>'
            + "".join(fronts) + "</svg>\n</body></html>\n")
    (HERE / "carousel.html").write_text(html)
    (HERE / "carousel-panoramik.html").write_text(pano)
    print("carousel.html + carousel-panoramik.html yazildi; cizgi:", d)


if __name__ == "__main__":
    main()
