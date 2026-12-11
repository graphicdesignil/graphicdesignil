#!/usr/bin/env python3
"""Metkon blog carousel: "7 metallography trends to watch in 2027". 4 bagimsiz kare, lacivert zemin.

Kural (musteriler/metkon/kurallar.md, imza oge 2 IPTAL, 2026-12-11): kareler arasi dolasan cizgi YOK.
Her kare kendi 8 pt #F20000 L cercevesiyle tek basina tamamlanir; panoramik dosya uretilmez.
L cerceve (sablon): logonun ustunde yatay (y 927, x 64 -> 991), sagda dikey (x 991) ust kenardan tasar.
K4'te L'nin kosesinde "SCAN HERE >>>" QR rozeti durur, cizgi rozete girip cikar.

Fotograflar tam kare arka plan; hepsine ayni islem: lacivert zemin (#0B1A3A) + kenar yumusatma maskesi
+ soldan saga ayni lacivert gradyan. Kirpma/kaydirma kareye gore.
Birimler pt (SVG viewBox 0 0 1080 1080). Kullanim: python3 build.py -> carousel.html
"""
import re
from pathlib import Path

import segno
from fontTools.ttLib import TTFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
FONTS = ROOT / "musteriler/metkon/varliklar/fonts"
LOGO_DIR = ROOT / "musteriler/metkon/varliklar"

RED = "#F20000"
WHITE = "#FFFFFF"
NAVY = "#0B1A3A"
LINE_W = 8
M = 64
TX = 106              # metin sol hizasi (referanslarda ~106 pt)
FRAME_R = 991
FRAME_B = 927
CAP = 0.676
QR_URL = "https://www.metkon.com/blog/"

F_STENCIL = "Mic32NewStencil-Bold-TT.ttf"
F_BOLD = "Mic_32_New_Rounded_W00_Bold.ttf"
F_LIGHT = "Mic_32_New_Rounded_W00_Light.ttf"
CLS_FONT = {"stencil": F_STENCIL, "bold": F_BOLD, "light": F_LIGHT}

_fonts = {}


def font(name):
    if name not in _fonts:
        f = TTFont(FONTS / name)
        _fonts[name] = (f.getBestCmap(), f["hmtx"], f["head"].unitsPerEm)
    return _fonts[name]


def text_w(s, fname, size):
    cm, hm, upm = font(fname)
    missing = [c for c in s if ord(c) not in cm]
    assert not missing, (fname, missing)
    return sum(hm[cm[ord(c)]][0] for c in s) * size / upm


def wrap(s, fname, size, maxw):
    lines, cur = [], ""
    for w in s.split(" "):
        t_ = (cur + " " + w).strip()
        if cur and text_w(t_, fname, size) > maxw:
            lines.append(cur)
            cur = w
        else:
            cur = t_
    lines.append(cur)
    return lines


def wrap_dengeli(s, fname, size, maxw):
    """Greedy ile ayni satir sayisini veren en dar genislik: satirlar dengeli, yetim kelime yok."""
    n = len(wrap(s, fname, size, maxw))
    lo, hi = 50, maxw
    while hi - lo > 0.5:
        mid = (lo + hi) / 2
        if len(wrap(s, fname, size, mid)) <= n:
            hi = mid
        else:
            lo = mid
    out = wrap(s, fname, size, hi)
    assert len(out) == 1 or all(len(ln.split(" ")) >= 2 for ln in out), out   # tek kelimelik satir yok
    assert " ".join(out) == s, (out, s)                                        # metin birebir
    return out


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def t(x, y, s, size, cls, fill=WHITE, anchor="start", extra=""):
    a = f' text-anchor="{anchor}"' if anchor != "start" else ""
    return (f'<text class="{cls}" x="{x:.2f}" y="{y:.2f}" font-size="{size}" fill="{fill}"{a}{extra}>'
            f"{esc(s)}</text>")


def text_block(lines, x, y, size, lh, cls, fill):
    out = [f'<text class="{cls}" x="{x:.2f}" y="{y:.2f}" font-size="{size}" fill="{fill}">']
    for i, ln in enumerate(lines):
        out.append(f'<tspan x="{x:.2f}" dy="{0 if i == 0 else lh:.2f}">{esc(ln)}</tspan>')
    out.append("</text>")
    return "".join(out)


# --- Ortak parcalar -------------------------------------------------------------
def logo():
    """Beyaz logo, kurallardaki konumda: sol alt, x ~105 -> 470, y ~945 -> 1054."""
    svg = (LOGO_DIR / "metkon-logo-beyaz.svg").read_text()
    inner = re.sub(r"^.*?<svg[^>]*>", "", svg, flags=re.S)
    inner = re.sub(r"</svg>\s*$", "", inner.strip())
    s = 0.95
    tx, ty = 112 - 7.5 * s, 963 - 18 * s
    return f'<g id="logo-beyaz" transform="translate({tx:.2f} {ty:.2f}) scale({s})">{inner}</g>'


def frame(pts):
    d = "M" + " L".join(f"{x:g} {y:g}" for x, y in pts)
    return (f'<path class="cerceve" d="{d}" fill="none" stroke="{RED}" stroke-width="{LINE_W}" '
            f'stroke-linejoin="miter" stroke-linecap="butt"/>')


L_FRAME = [(M, FRAME_B), (FRAME_R, FRAME_B), (FRAME_R, 0)]


def kicker(s, y=170, size=30):
    return t(TX, y, s, size, "stencil", RED)


# Foto islemi: ayni lacivert zemin + ayni kenar maskesi + ayni soldan saga gradyan (hepsinde ayni)
GRAD_STOPS = [(0, 0.94), (0.42, 0.9), (0.6, 0.62), (0.76, 0.22), (0.9, 0)]


def defs_common(k):
    st = "".join(f'<stop offset="{o}" stop-color="{NAVY}" stop-opacity="{a}"/>' for o, a in GRAD_STOPS)
    return (f'<linearGradient id="k{k}-lacivert" x1="0" y1="0" x2="1" y2="0">{st}</linearGradient>'
            f'<linearGradient id="k{k}-alt" x1="0" y1="0" x2="0" y2="1">'
            f'<stop offset="0.78" stop-color="{NAVY}" stop-opacity="0"/>'
            f'<stop offset="1" stop-color="{NAVY}" stop-opacity="0.75"/></linearGradient>'
            f'<linearGradient id="k{k}-fx" x1="0" y1="0" x2="1" y2="0">'
            '<stop offset="0" stop-color="#fff" stop-opacity="0"/>'
            '<stop offset="0.28" stop-color="#fff" stop-opacity="1"/></linearGradient>'
            f'<linearGradient id="k{k}-fy" x1="0" y1="0" x2="0" y2="1">'
            '<stop offset="0" stop-color="#fff" stop-opacity="0"/>'
            '<stop offset="0.2" stop-color="#fff" stop-opacity="1"/>'
            '<stop offset="0.85" stop-color="#fff" stop-opacity="1"/>'
            '<stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>')


def photo(k, href, dx, dy, sc):
    """Fotograf: lacivert zemin ustunde, sol (ve gerekirse ust/alt) kenari yumusatilmis."""
    w = 1080 * sc
    s = [f'<rect width="1080" height="1080" fill="{NAVY}"/>']
    fy = dy > 0 or dy + w < 1080
    s.append(f'<mask id="k{k}-maske-y" maskContentUnits="userSpaceOnUse">'
             f'<rect x="{dx}" y="{dy}" width="{w}" height="{w}" fill="url(#k{k}-fy)"/></mask>' if fy else "")
    s.append(f'<mask id="k{k}-maske" maskContentUnits="userSpaceOnUse">'
             f'<rect x="{dx}" y="{dy}" width="{w}" height="{w}" fill="url(#k{k}-fx)"'
             + (f' mask="url(#k{k}-maske-y)"' if fy else "") + '/></mask>')
    s.append(f'<image href="{href}" x="{dx}" y="{dy}" width="{w}" height="{w}" '
             f'preserveAspectRatio="none" mask="url(#k{k}-maske)"/>')
    s.append(f'<rect width="1080" height="1080" fill="url(#k{k}-lacivert)"/>')
    s.append(f'<rect width="1080" height="1080" fill="url(#k{k}-alt)"/>')
    return s


# --- Ikonlar (72 x 72 kutu, 2.5 pt cizgi, beyaz + kirmizi vurgu) ---------------------
IW = 2.5
G = (f'fill="none" stroke="{WHITE}" stroke-width="{IW}" stroke-linecap="round" stroke-linejoin="round"')
R_ = (f'fill="none" stroke="{RED}" stroke-width="{IW}" stroke-linecap="round" stroke-linejoin="round"')


def ic_ai():
    # mikroskop goruntusu (daire icinde tane sinirlari) + kirmizi tarama/segmentasyon karesi
    return (f'<circle cx="34" cy="38" r="30" {G}/>'
            f'<path d="M10 26 L24 30 L30 18 M24 30 L22 46 L8 50 M22 46 L38 52 L44 66 M38 52 L48 36 L62 40 '
            f'M48 36 L42 22 L30 18 M42 22 L52 10" {G}/>'
            f'<path d="M30 30 h-6 v6 M50 30 h6 v6 M30 60 h-6 v-6 M50 60 h6 v-6" {R_}/>'
            f'<path d="M26 45 H54" {R_} stroke-dasharray="3 4"/>')


def ic_cycle():
    # kayitli yontem: belge + etrafinda iki parcali dongu oku (biri kirmizi)
    import math
    cx, cy, r = 36, 36, 30

    def pt(a):
        a = math.radians(a)
        return cx + r * math.cos(a), cy + r * math.sin(a)

    def arc(a0, a1, st):
        (x0, y0), (x1, y1) = pt(a0), pt(a1)
        return f'<path d="M{x0:.2f} {y0:.2f} A{r} {r} 0 0 1 {x1:.2f} {y1:.2f}" {st}/>'

    def head(a, st):
        # ok ucu: yay sonunda, teget yonune bakan acik V
        x, y = pt(a)
        t = math.radians(a + 90)
        n = math.radians(a)
        L = 9
        bx, by = x - L * math.cos(t), y - L * math.sin(t)
        p1 = (bx + 6 * math.cos(n), by + 6 * math.sin(n))
        p2 = (bx - 6 * math.cos(n), by - 6 * math.sin(n))
        return f'<path d="M{p1[0]:.2f} {p1[1]:.2f} L{x:.2f} {y:.2f} L{p2[0]:.2f} {p2[1]:.2f}" {st}/>'

    return (f'<rect x="25" y="22" width="22" height="28" rx="2" {G}/>'
            f'<path d="M30 30 H42 M30 36 H42 M30 42 H37" {G}/>'
            + arc(200, 330, R_) + head(330, R_) + arc(20, 150, G) + head(150, G))


def ic_trace():
    # numune kalibi + barkod etiketi
    return (f'<ellipse cx="28" cy="24" rx="22" ry="8" {G}/>'
            f'<path d="M6 24 V50 A22 8 0 0 0 50 50 V24" {G}/>'
            f'<rect x="34" y="38" width="34" height="28" rx="3" fill="{NAVY}" stroke="{RED}" '
            f'stroke-width="{IW}" stroke-linejoin="round"/>'
            f'<path d="M40 44 V60 M44.5 44 V60 M48 44 V60 M53 44 V60 M57 44 V60 M62 44 V60" '
            f'fill="none" stroke="{RED}" stroke-width="2"/>')


def ic_laminate():
    # lamine sac yigini (izometrik), ustte kirmizi sac
    out = []
    for i, yy in enumerate((52, 42, 32, 22)):
        st = R_ if i == 3 else G
        out.append(f'<path d="M6 {yy} L36 {yy - 12} L66 {yy} L36 {yy + 12} Z" {st}/>' if i == 3 else
                   f'<path d="M6 {yy} L36 {yy + 12} L66 {yy}" {st}/>')
    out.append(f'<path d="M6 22 V52 M66 22 V52" {G}/>')
    return "".join(out)


def ic_pcb():
    # paket kesiti: ustte cip, katmanli alt tas, yariya kesilmis via (kaplamali duvarlar),
    # kirmizi kesit cizgisi (A-A gosterimi gibi uclari kisa capali)
    lay = "".join(f'<path d="M6 {y} H29 M43 {y} H66" {G}/>' for y in (35, 46))
    return (f'<rect x="16" y="8" width="40" height="10" rx="1.5" {G}/>'
            f'<rect x="6" y="24" width="60" height="34" rx="1.5" {G}/>' + lay +
            f'<path d="M29 24 V58 M43 24 V58" {G}/>'
            f'<path d="M24 24 H48 M24 58 H48" {G}/>'
            f'<path d="M36 2 V70" {R_} stroke-dasharray="5 3.5"/>'
            f'<path d="M30 2 H42 M30 70 H42" {R_}/>')


def ic_am():
    # eklemeli uretim: taban plakasi, katman katman yukselen parca, kirmizi lazer
    lay = "".join(f'<path d="M{20.3 - (y - 26) * 0.0 + (60 - y) * 0.235:.2f} {y} H{51.7 + (y - 60) * 0.235 + 0:.2f}" {G}/>'
                  for y in (34, 42, 50))
    return (f'<path d="M6 60 H66 V66 H6 Z" {G}/>'
            f'<path d="M14 60 L22 26 H50 L58 60" {G}/>' + lay +
            f'<path d="M30 3 H42 L39 11 H33 Z" {R_}/>'
            f'<path d="M36 11 V20" {R_} stroke-dasharray="3 2.5"/>'
            f'<path d="M30 26 H42" stroke="{RED}" stroke-width="3.5" stroke-linecap="round"/>')


def ic_chem():
    # sise (balon joje) + damla + kirmizi kalkan ve onay
    return (f'<path d="M20 6 H34 M23 6 V24 L8 54 A6 6 0 0 0 13 62 H38" {G}/>'
            f'<path d="M31 6 V24 L36 34" {G}/>'
            f'<path d="M14 46 H30" {G}/>'
            f'<path d="M50 4 C50 4 44 12 44 16 A6 6 0 0 0 56 16 C56 12 50 4 50 4 Z" {G}/>'
            f'<path d="M52 30 L68 36 V48 C68 58 60 64 52 68 C44 64 36 58 36 48 V36 Z" fill="{NAVY}" '
            f'stroke="{RED}" stroke-width="{IW}" stroke-linejoin="round"/>'
            f'<path d="M45 48 L50 54 L60 42" {R_}/>')


def icon(fn, x, y, size=72):
    s = size / 72
    return f'<g class="ikon" transform="translate({x:.2f} {y:.2f}) scale({s:.4f})">{fn()}</g>'


# --- Icerik (brief.md, birebir) -----------------------------------------------------------
TRENDS = [
    ("01", "AI image analysis moves from pilot to validated routine",
     "The question is no longer whether it works, but whether results survive an audit.", ic_ai),
    ("02", "Automation becomes a knowledge-retention strategy",
     "Stored methods let a new technician match a veteran’s results.", ic_cycle),
    ("03", "Defense ramp-up puts throughput and traceability first",
     "Sample preparation is often the hidden bottleneck.", ic_trace),
    ("04", "Grid and data center demand brings electrical steel and copper into focus",
     "Soft, coated and laminated materials need low-damage prep.", ic_laminate),
    ("05", "Electronics and advanced packaging cross-sections move onshore",
     "A good mechanical cross-section is still the fastest first step.", ic_pcb),
    ("06", "Additive manufacturing qualification gets formal",
     "Metallography becomes ground truth for monitoring and CT.", ic_am),
    ("07", "Safer chemistry becomes a buying criterion",
     "Labs now ask what is behind the method, not just the result.", ic_chem),
]

# Foto yerlesimi: (dx, dy, olcek). Sol taraf zaten bos; nesneler metin sutununun disina kaydirildi.
PHOTO = {1: ("k1-mikroskop.jpg", 180, 0, 1.0),
         2: ("k2-numune-sirasi.jpg", 285, 20, 1.0),
         3: ("k3-pcb-kesit.jpg", 300, 150, 0.9),
         4: ("k4-laptop-r1.jpg", 300, 120, 0.9)}  # k4: sag alttaki numuneler yerel rotusla silindi}


def bg(k):
    f, dx, dy, sc = PHOTO[k]
    return photo(k, f, dx, dy, sc)


def kare1():
    s = bg(1)
    s.append(kicker("NEW ON THE BLOG", 160, 30))
    hs, lh = 82, 90
    lines = [[("7", RED), (" metallography", WHITE)], [("trends to watch", WHITE)],
             [("in ", WHITE), ("2027", RED)]]
    for ln in lines:
        assert text_w("".join(p for p, _ in ln), F_STENCIL, hs) < 600
    y0 = 160 + 36 + hs * CAP
    tx = ['<text class="stencil" font-size="%d">' % hs]
    for i, ln in enumerate(lines):
        tx.append(f'<tspan x="{TX}" y="{y0 + i * lh:.2f}">' +
                  "".join(f'<tspan fill="{c}">{esc(p)}</tspan>' for p, c in ln) + "</tspan>")
    tx.append("</text>")
    s.append("".join(tx))
    # kirmizi dikey blok: sol kenara yapisik, basligin buyuk harf yuksekliginden son satirin tabanina
    top, bot = y0 - hs * CAP - 4, y0 + 2 * lh + 4
    s.append(f'<rect class="kirmizi-blok" x="0" y="{top:.2f}" width="40" height="{bot - top:.2f}" fill="{RED}"/>')
    y = bot + 84
    s.append(t(TX, y, "THE BIG PICTURE", 26, "stencil", RED))
    bl = wrap_dengeli("2027 is shaped by pressure on labs, not by new instruments.", F_BOLD, 34, 560)
    y += 52
    s.append(text_block(bl, TX, y, 34, 42, "bold", WHITE))
    y += 42 * (len(bl) - 1) + 50
    ll = wrap_dengeli("More parts to qualify. Fewer experienced technicians. Tighter audits. "
                      "Labs need results that are fast, repeatable and defensible.", F_LIGHT, 28, 560)
    s.append(text_block(ll, TX, y, 28, 38, "light", WHITE).replace('fill="#FFFFFF">', f'fill="#FFFFFF" fill-opacity="{DESC_OP}">', 1))
    last = y + 38 * (len(ll) - 1)
    assert last < FRAME_B - 40, last
    s.append(frame(L_FRAME))
    s.append(logo())
    s += swipe()
    return s


def swipe():
    """Sag alt: "Swipe" + vektor ok (Mic 32'de → yok), cercevenin altinda."""
    ax1 = 1016
    ax0 = ax1 - 46
    return [t(ax0 - 14, 1010, "Swipe", 26, "bold", WHITE, "end"),
            f'<path d="M{ax0} 1001 H{ax1} M{ax1 - 11} 990 L{ax1} 1001 L{ax1 - 11} 1012" fill="none" '
            f'stroke="{RED}" stroke-width="3.5" stroke-linecap="round" stroke-linejoin="round"/>']


def wrap_sutun(s_, fname, size, maxw):
    """Sutun genisliginde greedy kirilim; son satir tek kelimeyse onceki satirdan kelime indirilir."""
    lines = [ln.split(" ") for ln in wrap(s_, fname, size, maxw)]
    while len(lines) > 1 and len(lines[-1]) < 2 and len(lines[-2]) > 2:
        lines[-1].insert(0, lines[-2].pop())
    # tek harfli kelime ("a", "A") satir sonunda kalmaz
    for i in range(len(lines) - 1):
        if len(lines[i][-1]) == 1 and lines[i][-1].isalpha() and len(lines[i]) > 2:
            lines[i + 1].insert(0, lines[i].pop())
    lines = [ln for ln in lines if ln]
    out = [" ".join(ln) for ln in lines]
    assert all(text_w(ln, fname, size) <= maxw + 0.01 for ln in out), out  # (indirilen kelime tasarsa hata)
    assert len(out) == 1 or all(len(ln.split(" ")) >= 2 for ln in out), out   # yetim kelime yok
    assert " ".join(out) == s_, (out, s_)
    return out


COL_X = 214             # metin sutunu (basliklar ve aciklamalar ayni genislikte)
BD = 9                  # baslik ile aciklama arasi ek bosluk
DESC_OP = 0.85          # aciklama: %85 opak beyaz
# kare: (baslik pt, satir araligi, aciklama pt, satir araligi, sutun genisligi, ayirici sonu, ust, satir boslugu)
TREND_AYAR = {2: (34, 38, 27, 32, 520, COL_X + 520, 206, 27),
              3: (35, 41, 29, 35, 456, 680, 212, None)}


def trend_rows(k, items, y_bot):
    ts, tlh, ds, dlh, colw, div_end, y_top, gap = TREND_AYAR[k]
    blocks = []
    for num, head, desc, fn in items:
        hl = wrap_sutun(head, F_BOLD, ts, colw)
        dl = wrap_sutun(desc, F_LIGHT, ds, colw)
        # ilk satir buyuk harf ustunden son aciklama satirinin alt payina kadar
        h = ts * CAP + tlh * (len(hl) - 1) + BD + dlh * len(dl) + ds * 0.25
        h = max(h, 2 + 24 + 72 - 0)      # numara + ikon sutunu
        blocks.append((num, hl, dl, fn, h))
    total = sum(b[4] for b in blocks)
    if gap is None:                     # bos alani esit dagit
        gap = min((y_bot - y_top - total) / (len(blocks) - 1), 90)
    out, y = [], y_top
    for i, (num, hl, dl, fn, h) in enumerate(blocks):
        if i:
            out.append(f'<path d="M{TX} {y - gap / 2:.2f} H{div_end}" stroke="{WHITE}" '
                       f'stroke-opacity="0.22" stroke-width="1"/>')
        base = y + ts * CAP
        out.append(t(TX, base + 2, num, 38, "stencil", RED))
        out.append(icon(fn, TX, base + 24, 72))
        out.append(text_block(hl, COL_X, base, ts, tlh, "bold", WHITE))
        out.append(text_block(dl, COL_X, base + tlh * (len(hl) - 1) + BD + dlh, ds, dlh, "light", WHITE)
                   .replace('fill="#FFFFFF">', f'fill="#FFFFFF" fill-opacity="{DESC_OP}">', 1))
        y += h + gap
    end = y - gap
    print(f"K{k}: satir boslugu {gap:.1f} pt, icerik sonu y {end:.1f}")
    return out, end


def kare_trend(k, items, label):
    s = bg(k)
    s.append(kicker(label, 160, 30))
    rows, end = trend_rows(k, items, 880)
    s += rows
    assert end < FRAME_B - 30, end
    s.append(frame(L_FRAME))
    s.append(logo())
    s += swipe()
    return s


def kare2():
    return kare_trend(2, TRENDS[:4], "2027 TRENDS · 01–04")


def kare3():
    return kare_trend(3, TRENDS[4:], "2027 TRENDS · 05–07")


# --- K4: kapanis + QR rozeti ---------------------------------------------------------
BX0, BX1, BY0, BY1 = 726, 1012, 836, 1020


def qr_path(x, y, size):
    q = segno.make(QR_URL, error="m")
    m = q.matrix
    n = len(m)
    u = size / n
    d = []
    for r, row in enumerate(m):
        c = 0
        while c < n:
            if row[c]:
                c0 = c
                while c < n and row[c]:
                    c += 1
                d.append(f"M{x + c0 * u:.3f} {y + r * u:.3f}h{(c - c0) * u:.3f}v{u:.3f}h{-(c - c0) * u:.3f}z")
            else:
                c += 1
    return f'<path class="qr" d="{"".join(d)}" fill="#000000"/>', q.version, n


def badge():
    w, h = BX1 - BX0, BY1 - BY0
    s = [f'<g id="scan-here-rozeti"><rect x="{BX0}" y="{BY0}" width="{w}" height="{h}" rx="16" fill="{RED}"/>']
    sq = h - 28                       # beyaz kare
    qx, qy = BX1 - 14 - sq, BY0 + 14
    s.append(f'<rect x="{qx}" y="{qy}" width="{sq}" height="{sq}" rx="8" fill="{WHITE}"/>')
    qp, ver, n = qr_path(qx + 11, qy + 11, sq - 22)
    s.append(qp)
    lx = BX0 + 16
    for i, word in enumerate(("SCAN", "HERE", ">>>")):
        s.append(t(lx, BY0 + 64 + i * 44, word, 34, "stencil", WHITE))
    assert lx + text_w("SCAN", F_STENCIL, 34) < qx - 8
    s.append("</g>")
    return s


def kare4():
    s = bg(4)
    s.append(kicker("READ THE FULL ARTICLE", 160, 30))
    hs, lh = 62, 70
    hl = wrap_dengeli("Get the 2027 lab planning checklist, actions for each trend and FAQs.", F_STENCIL, hs, 600)
    y = 160 + 34 + hs * CAP
    s.append(text_block(hl, TX, y, hs, lh, "stencil", WHITE))
    top = y - hs * CAP - 4
    bot = y + lh * (len(hl) - 1) + 4
    s.append(f'<rect class="kirmizi-blok" x="0" y="{top:.2f}" width="40" height="{bot - top:.2f}" fill="{RED}"/>')
    y = bot + 96
    s.append(f'<path d="M{TX} {y - 15} H{TX + 44}" stroke="{RED}" stroke-width="{LINE_W}"/>')
    s.append(t(TX + 62, y, "metkon.com/blog", 46, "bold", WHITE))
    # L cerceve rozetin icine girer: yatay cizgi rozetin solunda biter, dikey rozetin ustunden cikar
    s.append(frame([(M, FRAME_B), (BX0, FRAME_B)]))
    s.append(frame([(FRAME_R, BY0), (FRAME_R, 0)]))
    s += badge()
    s.append(logo())
    return s


KARELER = (kare1, kare2, kare3, kare4)


def page(k, body):
    return (f'<section class="kare" id="kare-{k}"><svg xmlns="http://www.w3.org/2000/svg" '
            f'xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 1080 1080" width="1440" height="1440">'
            f'<defs>{defs_common(k)}</defs>' + "".join(body) + "</svg></section>")


def main():
    rel = lambda f: Path("../../../musteriler/metkon/varliklar/fonts") / f
    head = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<title>Metkon · 7 metallography trends to watch in 2027</title>
<style>
@font-face {{ font-family: "Mic32Stencil"; src: url("{rel(F_STENCIL)}"); font-weight: 700; }}
@font-face {{ font-family: "Mic32Rounded"; src: url("{rel(F_BOLD)}"); font-weight: 700; }}
@font-face {{ font-family: "Mic32Rounded"; src: url("{rel(F_LIGHT)}"); font-weight: 300; }}
@page {{ size: 1440px 1440px; margin: 0; }}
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
    pages = [page(k, fn()) for k, fn in enumerate(KARELER, start=1)]
    html = (head + "<!-- 4 bagimsiz kare, her biri 1080 x 1080 pt. Birimler pt. Uretim: uret.sh -->\n"
            + "".join(pages) + "\n</body></html>\n")
    (HERE / "carousel.html").write_text(html)
    print("carousel.html yazildi")


if __name__ == "__main__":
    main()
