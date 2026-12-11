#!/usr/bin/env python3
"""Metkon Yeni Yil 2027 carousel: carousel.html uretir.

Tasarim tek bir 4320 x 1080 pt panoramik tuval olarak kurgulanir; her oge bir kareye
aittir. Panoramik kirmizi cizgi global koordinatlarda tanimlanir ve kare sinirlarinda
(x = 1080, 2160, 3240) birebir bolunur. Birimler pt (SVG viewBox 0 0 1080 1080).

Kullanim:  python3 build.py   ->  carousel.html
"""
import math
import random
import re
from pathlib import Path

import numpy as np
from fontTools.ttLib import TTFont
from scipy.spatial import Voronoi

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
FONTS = ROOT / "musteriler/metkon/varliklar/fonts"
LOGO_DIR = ROOT / "musteriler/metkon/varliklar"

# --- Marka degerleri (musteriler/metkon/kurallar.md) -------------------------
RED = "#F20000"
BLACK = "#1D1D1B"
WHITE = "#FFFFFF"
DARK = "#0E0F12"      # Kare 1: siyaha yakin
LIGHT = "#FFFFFF"     # Kare 2: beyaz
NAVY = "#0B1A3A"      # Kare 3: lacivert (ilk lacivert is)
GRAY_WM = "#ECECEC"   # Kare 2: acik gri kure filigrani
LINE_W = 8            # cerceve cizgisi kalinligi
M = 64                # sol kenar boslugu
FRAME_R = 991         # cerceve sag x
FRAME_T = 107         # cerceve ust y
FRAME_B = 927         # cerceve alt y
TOP_Y = 107           # K1-K2 yatay panoramik cizgi y (= cerceve ust kenari FRAME_T)
# Kapak (numune susu v2, 18 px saga kaydirilmis): kurdele dalin uzerinden halka yapar; halkanin
# tepesi y ~170 px. Cizgi, halkanin sag omzunda (y 198 px -> 107 pt; kurdele burada x 1551-1596 px)
# kurdelenin ALTINDAN baslar (x 1558 px -> 841 pt), kurdelenin arkasindan cikip ignelerin
# onunden kesintisiz devam eder.
KURDELE_X0, KURDELE_X1 = 841, 875  # X0: cizgi baslangici (kurdelenin altinda)
IMG_S = 1080 / 2000   # kaynak px -> pt

# --- Font olcumu (satir kirmak icin) -----------------------------------------
_fonts = {}


def font(name):
    if name not in _fonts:
        t = TTFont(FONTS / name)
        _fonts[name] = (t.getBestCmap(), t["hmtx"], t["head"].unitsPerEm)
    return _fonts[name]


F_STENCIL = "Mic32NewStencil-Bold.otf"
F_BOLD = "Mic_32_New_Rounded_W00_Bold.ttf"
F_LIGHT = "Mic_32_New_Rounded_W00_Light.ttf"


def text_w(s, fname, size):
    cm, hm, upm = font(fname)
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


def text_block(lines, x, y, size, lh, cls, fill, extra=""):
    """Cok satirli SVG metni. y = ilk satirin taban cizgisi."""
    out = [f'<text class="{cls}" x="{x}" y="{y:.2f}" font-size="{size}" fill="{fill}" {extra}>']
    for i, ln in enumerate(lines):
        dy = 0 if i == 0 else lh
        out.append(f'<tspan x="{x}" dy="{dy:.2f}">{esc(ln)}</tspan>')
    out.append("</text>")
    return "".join(out)


# --- Logo ---------------------------------------------------------------------
def logo(variant):
    """Logo, kurallardaki konumda: sol alt, icerik ~x 112 -> 458, y 963 -> 1053."""
    svg = (LOGO_DIR / f"metkon-logo-{variant}.svg").read_text()
    inner = re.sub(r"^.*?<svg[^>]*>", "", svg, flags=re.S)
    inner = re.sub(r"</svg>\s*$", "", inner.strip())
    s = 0.95
    tx, ty = 112 - 7.5 * s, 963 - 18 * s
    return (f'<g id="logo-{variant}" transform="translate({tx:.2f} {ty:.2f}) scale({s})">'
            f"{inner}</g>")


# --- Imza oge: logodaki kureden turetilen nokta deseni ------------------------
def sphere_dots(cx, cy, R, fill, opacity, step=13, rmax=0.075, ellipses=False, tilt=-18):
    """Noktali kure. Isik normaline gore kuculen noktalar (ortografik izdusum)."""
    out = [f'<g fill="{fill}" fill-opacity="{opacity}">']
    t = math.radians(tilt)
    for lat in range(-84, 85, step):
        n = max(1, round(360 / step * math.cos(math.radians(lat))))
        for j in range(n):
            lon = 360 * j / n + (step / 2 if (lat // step) % 2 else 0)
            la, lo = math.radians(lat), math.radians(lon)
            x, y, z = math.cos(la) * math.sin(lo), math.sin(la), math.cos(la) * math.cos(lo)
            # x ekseni etrafinda hafif egim
            y, z = y * math.cos(t) - z * math.sin(t), y * math.sin(t) + z * math.cos(t)
            if z <= (0.25 if ellipses else 0.08):
                continue
            px, py = cx + R * x, cy - R * y
            r = R * rmax * (0.35 + 0.65 * z)
            if ellipses:
                ang = math.degrees(math.atan2(-y, x))
                out.append(f'<ellipse cx="{px:.1f}" cy="{py:.1f}" rx="{r * z:.1f}" ry="{r:.1f}" '
                           f'transform="rotate({ang:.1f} {px:.1f} {py:.1f})"/>')
            else:
                out.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="{r * z ** 0.5:.1f}"/>')
    out.append("</g>")
    return "".join(out)


# --- Cizgisel metal tane yapisi (Voronoi) -------------------------------------
def grain_paths(x0, y0, x1, y1, seed=2027):
    rng = random.Random(seed)
    pts = []
    # soldan saga incelen tane boyutu: iri taneden ince taneye (bir numunenin hikayesi)
    attempts = 0
    while len(pts) < 230 and attempts < 200000:
        attempts += 1
        x = rng.uniform(x0 - 60, x1 + 60)
        y = rng.uniform(y0 - 60, y1 + 60)
        f = min(max((x - x0) / (x1 - x0), 0), 1)
        d = 78 - 52 * f  # min tane mesafesi
        if all((x - px) ** 2 + (y - py) ** 2 > (d * (0.9 + 0.2 * rng.random())) ** 2 for px, py in pts):
            pts.append((x, y))
    P = np.array(pts)
    # Lloyd gevsetmesi icin cizgiler yeterince dogal; dogrudan Voronoi
    vor = Voronoi(P)
    segs = []
    for (a, b) in vor.ridge_vertices:
        if a < 0 or b < 0:
            continue
        (ax, ay), (bx, by) = vor.vertices[a], vor.vertices[b]
        if max(ax, bx) < x0 - 80 or min(ax, bx) > x1 + 80 or max(ay, by) < y0 - 80 or min(ay, by) > y1 + 80:
            continue
        segs.append(f"M{ax:.1f} {ay:.1f}L{bx:.1f} {by:.1f}")
    return "".join(segs)


# --- Panoramik cizgi ------------------------------------------------------------
# Global yol (4320 x 1080): K1 -> K2 -> K3 kirmizi. Renk, K3'un son kosesinde (dikeyden
# yataya donus, x=991 y=107) beyaza doner: kirmizi dikey kosenin dis kenarinda (y=103) biter,
# beyaz yatay kosenin dis kenarindan (x=995) baslar. Beyaz cizgi K4'te cerceveyi kapatir.
H = LINE_W / 2


def pano_tanim(varyant):
    """(kare parcalari, global yollar). Yalnizca K1'deki baslangic noktasi varyanta gore degisir."""
    x0 = KURDELE_X0 if varyant == "A" else M
    parts = [
        # (kare, renk, yerel noktalar)
        (1, RED, [(x0, TOP_Y), (1080, TOP_Y)]),
        (2, RED, [(0, TOP_Y), (FRAME_R, TOP_Y), (FRAME_R, FRAME_B), (1080, FRAME_B)]),
        (3, RED, [(0, FRAME_B), (FRAME_R, FRAME_B), (FRAME_R, FRAME_T - H)]),
        (3, WHITE, [(FRAME_R + H, FRAME_T), (1080, FRAME_T)]),
        (4, WHITE, [(0, FRAME_T), (FRAME_R, FRAME_T), (FRAME_R, FRAME_B), (M, FRAME_B)]),
    ]
    glob = [
        (RED, [(x0, TOP_Y), (1080 + FRAME_R, TOP_Y), (1080 + FRAME_R, FRAME_B),
               (2160 + FRAME_R, FRAME_B), (2160 + FRAME_R, FRAME_T - H)]),
        (WHITE, [(2160 + FRAME_R + H, FRAME_T), (3240 + FRAME_R, FRAME_T), (3240 + FRAME_R, FRAME_B),
                 (3240 + M, FRAME_B)]),
    ]
    return parts, glob


PANO, PANO_GLOBAL = pano_tanim("A")
MODE = {"panoramik": False, "varyant": "A"}


def _path(col, pts, pid=""):
    d = "M" + " L".join(f"{x:g} {y:g}" for x, y in pts)
    idattr = f' id="{pid}"' if pid else ""
    return (f'<path class="panorama-cizgi"{idattr} d="{d}" fill="none" stroke="{col}" '
            f'stroke-width="{LINE_W}" stroke-linejoin="miter" stroke-linecap="butt"/>')


def kurdele_golge():
    """A: cizginin kurdeleden ciktigi ilk kisma hafif golge (vektor; saga dogru solar).
    Cizgiden ONCE cizilir."""
    if MODE["varyant"] != "A":
        return ""
    x0 = KURDELE_X0
    return (f'<g id="kurdele-golge"><path d="M{x0} {TOP_Y + 3} L{x0 + 150} {TOP_Y + 3}" fill="none" '
            f'stroke="url(#kurdele-golge-gr)" stroke-width="11" stroke-linecap="butt"/></g>')


def kurdele_gecis():
    """A varyanti: kurdele -> cizgi gecisi. Cizgilerden SONRA cizilir.
    1) Saten tonu: ilk ~60 pt'te kurdelenin golgeli kirmizisindan #F20000'a gecen ust parca
       ve ust kenarda solan ince bir parlama (saten isigi).
    2) On katman: yalnizca kurdele, temiz kenarli alfa maskesi (gorsel_hazirla.py, ON_CROP);
       cizgi kurdelenin arkasindan cikar, ignelerin onunden kesintisiz devam eder."""
    if MODE["varyant"] != "A":
        return ""
    x0 = KURDELE_X0
    saten = (f'<path d="M{x0} {TOP_Y} L{x0 + 64} {TOP_Y}" fill="none" stroke="url(#kurdele-saten-gr)" '
             f'stroke-width="{LINE_W}" stroke-linecap="butt"/>'
             f'<path d="M{x0} {TOP_Y - 2.6} L{x0 + 56} {TOP_Y - 2.6}" fill="none" '
             f'stroke="url(#kurdele-parlama-gr)" stroke-width="1.3" stroke-linecap="butt"/>')
    gx0, gy0, gx1, gy1 = 1518, 150, 1660, 250  # = gorsel_hazirla.ON_CROP
    on = (f'<image href="kapak-numune-susu-on-katman.png" x="{gx0 * IMG_S:.2f}" y="{gy0 * IMG_S:.2f}" '
          f'width="{(gx1 - gx0) * IMG_S:.2f}" height="{(gy1 - gy0) * IMG_S:.2f}"/>')
    return f'<g id="kurdele-gecis">{saten}</g><g id="kurdele-on-katman">{on}</g>'


def pano_line(k):
    if MODE["panoramik"]:
        return ""  # panoramik dosyada cizgi en ustte, butun olarak cizilir
    out = "".join(_path(col, pts) for kk, col, pts in PANO if kk == k)
    if k == 1:
        out = kurdele_golge() + out + kurdele_gecis()
    return out


def check_pano():
    """Kare sinirlarinda cizgi gecislerinin birebir hizali oldugunu ve kare parcalarinin
    global yolla ayni oldugunu dogrula."""
    for k in (1, 2, 3):
        a = [(c, p) for kk, c, p in PANO if kk == k and p[-1][0] == 1080]
        b = [(c, p) for kk, c, p in PANO if kk == k + 1 and p[0][0] == 0]
        assert len(a) == 1 and len(b) == 1, k
        assert a[0][0] == b[0][0] and a[0][1][-1][1] == b[0][1][0][1], (k, a, b)
    # kare parcalari -> global koordinat; sinirdaki ara noktalar atilinca global yolu vermeli
    for col, gpts in PANO_GLOBAL:
        pts = []
        for kk, c, p in PANO:
            if c != col:
                continue
            for x, y in p:
                g = (x + 1080 * (kk - 1), y)
                if not pts or pts[-1] != g:
                    pts.append(g)
        pts = [q for q in pts if q[0] % 1080 != 0 or q in gpts]
        assert pts == gpts, (col, pts, gpts)


def label(text, size=40):
    """Ust kenara yapisik kirmizi etiket (#metkondictionary etiketiyle ayni sistem)."""
    w = text_w(text, F_STENCIL, size) + 2 * 30
    return (f'<g class="etiket"><rect x="{M}" y="0" width="{w:.1f}" height="79" fill="{RED}"/>'
            f'<text class="stencil" x="{M + 30}" y="55" font-size="{size}" fill="{WHITE}">{esc(text)}</text></g>')


# --- Kareler ------------------------------------------------------------------
def kare1():
    return kare1_A() if MODE["varyant"] == "A" else kare1_B()


def kapak_gorsel(href):
    # Kapak gorseli katmani: gorseli degistirmek icin yalnizca href degisir.
    return (f'<g id="kapak-gorsel"><image href="{href}" x="0" y="0" width="1080" height="1080" '
            f'preserveAspectRatio="xMidYMid slice"/></g>')


def kare1_A():
    """Numune susu: kurdele panoramik cizgiye donusur. 2027 iki satir, soldaki siyah boslukta."""
    s = []
    s.append(f'<rect width="1080" height="1080" fill="{DARK}"/>')
    s.append(kapak_gorsel("kapak-numune-susu-v2-duzeltilmis.jpg"))
    s.append('<rect id="kapak-karartma" width="1080" height="1080" fill="url(#kapak-gradyan)"/>')
    s.append(label("SEASON\u2019S GREETINGS"))
    size, lh = 380, 300
    cap = 0.676 * size
    b1 = 180 + cap
    b2 = b1 + lh
    s.append(f'<rect class="kirmizi-blok" x="0" y="{b1 - cap:.1f}" width="40" height="{b2 - b1 + cap:.1f}" fill="{RED}"/>')
    s.append(text_block(["20", "27"], M + 34, b1, size, lh, "stencil", WHITE, 'letter-spacing="-6"'))
    # 60 pt: susun sol kenarina (~560 pt) carpmadan sigar
    s.append(f'<text class="light" x="{M + 40}" y="{b2 + 92:.1f}" font-size="60" fill="{WHITE}">Happy New Year</text>')
    s.append(pano_line(1))
    s.append(logo("beyaz"))
    return s


def kare1_B():
    """Dendrit: 2027 sol ustte; kristalin dallari rakamlarin onune gecer (maskeli on katman)."""
    s = []
    s.append(f'<rect width="1080" height="1080" fill="{DARK}"/>')
    s.append(kapak_gorsel("kapak-dendrit.jpg"))
    s.append('<rect id="kapak-karartma" width="1080" height="1080" fill="url(#kapak-gradyan)"/>')
    s.append('<rect id="kapak-karartma-alt" x="0" y="820" width="1080" height="260" fill="url(#kapak-gradyan-alt)"/>')
    s.append(label("SEASON\u2019S GREETINGS"))
    size, base = 400, 500
    cap = 0.676 * size
    s.append(f'<rect class="kirmizi-blok" x="0" y="{base - cap:.1f}" width="40" height="{cap:.1f}" fill="{RED}"/>')
    s.append(f'<text class="stencil" x="{M + 34}" y="{base}" font-size="{size}" fill="{WHITE}" '
             f'letter-spacing="-6">2027</text>')
    # On katman: kristal dallari (alfa maskeli, ayni gorselden; gorsel_hazirla.py)
    x0, y0, x1, y1 = 360, 360, 2000, 1500
    s.append(f'<g id="dendrit-on-katman"><image href="kapak-dendrit-on-katman.png" x="{x0 * IMG_S:.2f}" '
             f'y="{y0 * IMG_S:.2f}" width="{(x1 - x0) * IMG_S:.2f}" height="{(y1 - y0) * IMG_S:.2f}"/></g>')
    s.append(f'<text class="light" x="{M + 40}" y="{base + 96}" font-size="67" fill="{WHITE}">Happy New Year</text>')
    s.append(pano_line(1))
    s.append(logo("beyaz"))
    return s


def kare2():
    s = []
    s.append(f'<rect width="1080" height="1080" fill="{LIGHT}"/>')
    s.append(sphere_dots(1130, 20, 400, GRAY_WM, 1, step=14, rmax=0.085, ellipses=True, tilt=-28))
    s.append(label("LOOKING BACK"))
    x = M + 40
    maxw = 720  # ~700 pt satir; 720 ile "beyond." tek basina kalmiyor
    y = 200
    s.append(text_block(["Every specimen", "tells a story."], x, y, 67, 72, "stencil", BLACK))
    y += 72 + 78
    body = ("In 2026, labs around the world trusted us with theirs: from steel and castings "
            "to electronics, additive parts and beyond.")
    bl = wrap(body, F_LIGHT, 29, maxw)
    s.append(text_block(bl, x, y, 29, 39, "light", BLACK))
    y += 39 * (len(bl) - 1) + 62
    thanks = ("Thank you to our customers, distributors and partners for another year of "
              "true and excellent samples.")
    tl = wrap(thanks, F_BOLD, 29, maxw - 30)
    # vurgu: kirmizi kisa dikey cizgi + kalin metin
    s.append(f'<rect x="{x}" y="{y - 26}" width="6" height="{39 * (len(tl) - 1) + 34}" fill="{RED}"/>')
    s.append(text_block(tl, x + 28, y, 29, 39, "bold", BLACK))
    # Tane yapisi seridi: kirmizi cizginin altinda, sag cerceveye kadar
    gx0, gy0, gx1, gy1 = 0, 590, FRAME_R - LINE_W / 2, FRAME_B
    s.append(f'<clipPath id="tane-kirpma"><rect x="{gx0}" y="{gy0}" width="{gx1 - gx0}" height="{gy1 - gy0}"/></clipPath>')
    # ust kenarda yumusak gecis: taneler beyaz zeminden yavasca belirir
    s.append(f'<linearGradient id="tane-solma" gradientUnits="userSpaceOnUse" x1="0" y1="{gy0}" x2="0" y2="{gy0 + 130}">'
             '<stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#fff" stop-opacity="1"/></linearGradient>'
             f'<mask id="tane-maske" maskUnits="userSpaceOnUse" x="{gx0}" y="{gy0}" width="{gx1 - gx0}" height="{gy1 - gy0}">'
             f'<rect x="{gx0}" y="{gy0}" width="{gx1 - gx0}" height="{gy1 - gy0}" fill="url(#tane-solma)"/></mask>')
    s.append(f'<g id="tane-yapisi" clip-path="url(#tane-kirpma)" mask="url(#tane-maske)">'
             f'<rect x="{gx0}" y="{gy0}" width="{gx1 - gx0}" height="{gy1 - gy0}" fill="{WHITE}"/>'
             f'<path d="{grain_paths(gx0, gy0, gx1, gy1)}" fill="none" stroke="{BLACK}" stroke-width="1.6" '
             f'stroke-linecap="round"/></g>')
    s.append(pano_line(2))
    s.append(logo("renkli"))
    return s


def kare3():
    s = []
    s.append(f'<rect width="1080" height="1080" fill="{NAVY}"/>')
    s.append(label("OUR WISHES FOR YOUR LAB IN 2027"))
    wishes = [
        ("Scratch-free surfaces", "on the first pass."),
        ("Sharp edges", "and perfectly retained coatings."),
        ("Repeatable results", "whoever is at the machine."),
        ("Shorter queues", "and audits that pass smoothly."),
    ]
    s.append(sphere_dots(1000, 520, 360, WHITE, 0.07, step=13, rmax=0.08))
    cx, r = M + 40 + 42, 42
    top, pitch = 222, 180
    centers = [top + i * pitch for i in range(4)]
    # dikey baglanti cizgisi: 01'den baslar, panoramik alt cizgiye baglanir
    s.append(f'<line x1="{cx}" y1="{centers[0]}" x2="{cx}" y2="{FRAME_B}" stroke="{RED}" stroke-width="{LINE_W}"/>')
    tx = cx + r + 46
    for i, (c, (a, b)) in enumerate(zip(centers, wishes)):
        s.append(f'<circle cx="{cx}" cy="{c}" r="{r}" fill="{RED}"/>')
        s.append(f'<text class="stencil" x="{cx}" y="{c + 13.5}" font-size="38" fill="{WHITE}" '
                 f'text-anchor="middle">{i + 1:02d}</text>')
        s.append(f'<text class="bold" x="{tx}" y="{c - 4}" font-size="35" fill="{WHITE}">{esc(a)}</text>')
        s.append(f'<text class="light" x="{tx}" y="{c + 38}" font-size="29" fill="{WHITE}">{esc(b)}</text>')
    s.append(pano_line(3))
    s.append(logo("beyaz"))
    return s


def kare4():
    s = []
    s.append(f'<rect width="1080" height="1080" fill="{RED}"/>')
    # nokta deseni beyaz cercevenin ic kenarina kirpilir, cizgiyle cakismaz
    s.append(f'<clipPath id="k4-cerceve-ici"><rect x="0" y="{FRAME_T + H + 6}" '
             f'width="{FRAME_R - H - 6}" height="{FRAME_B - FRAME_T - LINE_W - 12}"/></clipPath>')
    s.append('<g id="k4-nokta-deseni" clip-path="url(#k4-cerceve-ici)">'
             + sphere_dots(1010, 760, 270, WHITE, 0.2, step=13, rmax=0.08) + '</g>')
    x = M + 40
    s.append(f'<text class="stencil" x="{x}" y="466" font-size="110" fill="{WHITE}">Happy New Year</text>')
    s.append(text_block(["from all of us", "at Metkon"], x, 566, 67, 76, "stencil", WHITE))
    s.append(pano_line(4))
    s.append(logo("beyaz"))
    s.append(f'<text class="bold" x="{FRAME_R}" y="1044" font-size="29" fill="{WHITE}" '
             f'text-anchor="end">metkon.com</text>')
    return s


def page(k, body, defs=""):
    return (f'<section class="kare" id="kare-{k}"><svg xmlns="http://www.w3.org/2000/svg" '
            f'viewBox="0 0 1080 1080" width="1440" height="1440">{defs}' + "".join(body) + "</svg></section>")


def main():
    global PANO, PANO_GLOBAL
    rel = lambda f: Path("../../../musteriler/metkon/varliklar/fonts") / f
    defs1 = ('<defs>'
             # metin okunurlugu icin karartma: soldan saga
             '<linearGradient id="kapak-gradyan" x1="0" y1="0" x2="1" y2="0">'
             f'<stop offset="0" stop-color="{DARK}" stop-opacity="0.75"/>'
             f'<stop offset="0.45" stop-color="{DARK}" stop-opacity="0.35"/>'
             f'<stop offset="0.7" stop-color="{DARK}" stop-opacity="0"/></linearGradient>'
             # B: logonun okunmasi icin alttan karartma
             '<linearGradient id="kapak-gradyan-alt" x1="0" y1="0" x2="0" y2="1">'
             f'<stop offset="0" stop-color="{DARK}" stop-opacity="0"/>'
             f'<stop offset="0.6" stop-color="{DARK}" stop-opacity="0.8"/>'
             f'<stop offset="1" stop-color="{DARK}" stop-opacity="0.9"/></linearGradient>'
             # A: kurdele -> cizgi gecisi (golge, saten tonu, parlama)
             f'<linearGradient id="kurdele-golge-gr" gradientUnits="userSpaceOnUse" x1="{KURDELE_X0}" y1="0" '
             f'x2="{KURDELE_X0 + 150}" y2="0"><stop offset="0" stop-color="#000" stop-opacity="0.5"/>'
             '<stop offset="1" stop-color="#000" stop-opacity="0"/></linearGradient>'
             f'<linearGradient id="kurdele-saten-gr" gradientUnits="userSpaceOnUse" x1="{KURDELE_X0}" y1="0" '
             f'x2="{KURDELE_X0 + 64}" y2="0"><stop offset="0" stop-color="#A3070B"/>'
             '<stop offset="0.35" stop-color="#C9060A"/>'
             f'<stop offset="1" stop-color="{RED}"/></linearGradient>'
             f'<linearGradient id="kurdele-parlama-gr" gradientUnits="userSpaceOnUse" x1="{KURDELE_X0}" y1="0" '
             f'x2="{KURDELE_X0 + 56}" y2="0"><stop offset="0" stop-color="#fff" stop-opacity="0.45"/>'
             '<stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'
             '</defs>')
    head = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<title>Metkon · New Year 2027 carousel</title>
<style>
@font-face {{ font-family: "Mic32Stencil"; src: url("{rel("Mic32NewStencil-Bold-TT.ttf")}"); font-weight: 700; }}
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
    for varyant, ek in (("A", ""),):  # B seti kaldirildi
        MODE["varyant"] = varyant
        PANO, PANO_GLOBAL = pano_tanim(varyant)
        check_pano()
        # 1) 4 sayfalik dosya: her kare ayri sayfa, cizgi kare sinirlarinda bolunmus
        MODE["panoramik"] = False
        html = (head.replace("PAGEW PAGEH", "1440px 1440px")
                + f"<!-- Varyant {varyant}. 4320 x 1080 pt panoramik tuval, 4 kareye bolunmus. Birimler pt. Uretim: uret.sh -->\n"
                + page(1, kare1(), defs1) + page(2, kare2()) + page(3, kare3()) + page(4, kare4())
                + "\n</body></html>\n")
        # 2) Tek sayfalik panoramik dosya (4320 x 1080 pt): cizgi iki butun yol olarak en ustte
        MODE["panoramik"] = True
        groups = []
        for k, fn in enumerate((kare1, kare2, kare3, kare4), start=1):
            groups.append(f'<g id="kare-{k}" transform="translate({1080 * (k - 1)} 0)" '
                          f'clip-path="url(#kare-kirp)">' + "".join(fn()) + "</g>")
        line = (f'{kurdele_golge()}<g id="panoramik-cizgi">'
                f'{_path(PANO_GLOBAL[0][0], PANO_GLOBAL[0][1], "cizgi-kirmizi")}'
                f'{_path(PANO_GLOBAL[1][0], PANO_GLOBAL[1][1], "cizgi-beyaz")}</g>{kurdele_gecis()}')
        pano = (head.replace("PAGEW PAGEH", "5760px 1440px")
                + f"<!-- Varyant {varyant}. Tek parca 4320 x 1080 pt panoramik tuval. Birimler pt. Uretim: uret.sh -->\n"
                + '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 4320 1080" width="5760" height="1440">'
                + defs1.replace("</defs>", '<clipPath id="kare-kirp"><rect width="1080" height="1080"/></clipPath></defs>')
                + "".join(groups) + line + "</svg>\n</body></html>\n")
        MODE["panoramik"] = False
        (HERE / f"carousel{ek}.html").write_text(html)
        (HERE / f"carousel{ek}-panoramik.html").write_text(pano)
        print(f"carousel{ek}.html + carousel{ek}-panoramik.html yazildi")
    MODE["varyant"] = "A"
    PANO, PANO_GLOBAL = pano_tanim("A")

if __name__ == "__main__":
    main()
