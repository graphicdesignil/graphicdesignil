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
PANO_Y = 610          # K1-K2 yatay panoramik cizgi y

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
# Global yol (4320 x 1080): K1 -> K2 -> K3 kirmizi, K4'te beyaza doner ve cerceveyi kapatir.
PANO = [
    # (kare, renk, yerel noktalar)
    (1, RED, [(M, PANO_Y), (1080, PANO_Y)]),
    (2, RED, [(0, PANO_Y), (FRAME_R, PANO_Y), (FRAME_R, FRAME_B), (1080, FRAME_B)]),
    (3, RED, [(0, FRAME_B), (FRAME_R, FRAME_B), (FRAME_R, FRAME_T), (1080, FRAME_T)]),
    (4, WHITE, [(0, FRAME_T), (FRAME_R, FRAME_T), (FRAME_R, FRAME_B), (M, FRAME_B)]),
]


def pano_line(k):
    out = []
    for kk, col, pts in PANO:
        if kk == k:
            d = "M" + " L".join(f"{x} {y}" for x, y in pts)
            out.append(f'<path class="panorama-cizgi" d="{d}" fill="none" stroke="{col}" '
                       f'stroke-width="{LINE_W}" stroke-linejoin="miter" stroke-linecap="butt"/>')
    return "".join(out)


def check_pano():
    """Kare sinirlarinda cizgi gecislerinin birebir hizali oldugunu dogrula."""
    for (k1, _, a), (k2, _, b) in zip(PANO, PANO[1:]):
        ex, ey = a[-1]
        sx, sy = b[0]
        assert ex == 1080 and sx == 0 and ey == sy, (k1, k2, a[-1], b[0])


def label(text, size=40):
    """Ust kenara yapisik kirmizi etiket (#metkondictionary etiketiyle ayni sistem)."""
    w = text_w(text, F_STENCIL, size) + 2 * 30
    return (f'<g class="etiket"><rect x="{M}" y="0" width="{w:.1f}" height="79" fill="{RED}"/>'
            f'<text class="stencil" x="{M + 30}" y="55" font-size="{size}" fill="{WHITE}">{esc(text)}</text></g>')


# --- Kareler ------------------------------------------------------------------
def kare1():
    s = []
    s.append(f'<rect width="1080" height="1080" fill="{DARK}"/>')
    # Kapak gorseli katmani. Dendrit fotografi gelince asagidaki <use> satirini su satirla degistirin:
    # <image href="kapak-dendrit.jpg" x="0" y="0" width="1080" height="1080" preserveAspectRatio="xMidYMid slice"/>
    s.append('<g id="kapak-gorsel"><use href="#yer-tutucu-nokta-deseni"/></g>')
    # Fotograf geldiginde metin okunurlugu icin karartma (duz zeminde gorunmez)
    s.append('<rect id="kapak-karartma" width="1080" height="1080" fill="url(#kapak-gradyan)"/>')
    s.append(label("SEASON’S GREETINGS"))
    # Kirmizi dikey blok: "2027" ile ayni hizada
    size = 400
    base = 440
    cap = 0.676 * size
    s.append(f'<rect class="kirmizi-blok" x="0" y="{base - cap:.1f}" width="40" height="{cap:.1f}" fill="{RED}"/>')
    s.append(f'<text class="stencil" x="{M + 34}" y="{base}" font-size="{size}" fill="{WHITE}" '
             f'letter-spacing="-6">2027</text>')
    s.append(f'<text class="light" x="{M + 40}" y="{base + 100}" font-size="67" fill="{WHITE}">Happy New Year</text>')
    s.append(pano_line(1))
    s.append(logo("beyaz"))
    return s


def kare2():
    s = []
    s.append(f'<rect width="1080" height="1080" fill="{LIGHT}"/>')
    s.append(sphere_dots(1010, 90, 470, GRAY_WM, 1, step=14, rmax=0.085, ellipses=True, tilt=-28))
    s.append(label("LOOKING BACK"))
    x = M + 40
    maxw = 860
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
    gx0, gy0, gx1, gy1 = 0, PANO_Y + LINE_W / 2, FRAME_R - LINE_W / 2, FRAME_B
    s.append(f'<clipPath id="tane-kirpma"><rect x="{gx0}" y="{gy0}" width="{gx1 - gx0}" height="{gy1 - gy0}"/></clipPath>')
    s.append(f'<g id="tane-yapisi" clip-path="url(#tane-kirpma)">'
             f'<rect x="{gx0}" y="{gy0}" width="{gx1 - gx0}" height="{gy1 - gy0}" fill="{WHITE}"/>'
             f'<path d="{grain_paths(gx0, gy0, gx1, gy1)}" fill="none" stroke="{BLACK}" stroke-width="1.6" '
             f'stroke-linecap="round"/>'
             f'<line x1="{gx0}" y1="{gy1 - 0.8}" x2="{gx1}" y2="{gy1 - 0.8}" stroke="{BLACK}" stroke-width="1.6"/></g>')
    s.append(pano_line(2))
    s.append(logo("renkli"))
    return s


def kare3():
    s = []
    s.append(f'<rect width="1080" height="1080" fill="{NAVY}"/>')
    s.append(label("OUR WISHES FOR YOUR LAB IN 2027"))
    wishes = [
        ("Scratch-free surfaces", "— on the first pass."),
        ("Sharp edges", "— and perfectly retained coatings."),
        ("Repeatable results", "— whoever is at the machine."),
        ("Shorter queues", "— and audits that pass smoothly."),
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
    s.append(sphere_dots(1070, 720, 260, WHITE, 0.2, step=13, rmax=0.08))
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
    check_pano()
    rel = lambda f: Path("../../../musteriler/metkon/varliklar/fonts") / f
    defs1 = ('<defs>'
             f'<g id="yer-tutucu-nokta-deseni">{sphere_dots(1060, 770, 330, WHITE, 0.5, step=13, rmax=0.08)}</g>'
             '<linearGradient id="kapak-gradyan" x1="0" y1="0" x2="1" y2="0">'
             f'<stop offset="0" stop-color="{DARK}" stop-opacity="0.85"/>'
             f'<stop offset="0.6" stop-color="{DARK}" stop-opacity="0.35"/>'
             f'<stop offset="1" stop-color="{DARK}" stop-opacity="0"/></linearGradient>'
             '</defs>')
    html = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<title>Metkon · New Year 2027 carousel</title>
<style>
@font-face {{ font-family: "Mic32Stencil"; src: url("{rel("Mic32NewStencil-Bold-TT.ttf")}"); font-weight: 700; }}
@font-face {{ font-family: "Mic32Rounded"; src: url("{rel(F_BOLD)}"); font-weight: 700; }}
@font-face {{ font-family: "Mic32Rounded"; src: url("{rel(F_LIGHT)}"); font-weight: 300; }}
@page {{ size: 1440px 1440px; margin: 0; }}
html, body {{ margin: 0; padding: 0; background: #888; }}
.kare {{ width: 1440px; height: 1440px; overflow: hidden; break-after: page; }}
.kare:last-child {{ break-after: auto; }}
.kare svg {{ display: block; }}
body.serit {{ display: flex; width: 5760px; }}
.stencil {{ font-family: "Mic32Stencil"; font-weight: 700; }}
.bold {{ font-family: "Mic32Rounded"; font-weight: 700; }}
.light {{ font-family: "Mic32Rounded"; font-weight: 300; }}
text {{ font-kerning: normal; }}
</style></head>
<body>
<!-- 4320 x 1080 pt panoramik tuval, 4 kareye bolunmus. Birimler pt. Uretim: build.py + render.js -->
{page(1, kare1(), defs1)}
{page(2, kare2())}
{page(3, kare3())}
{page(4, kare4())}
</body></html>
"""
    (HERE / "carousel.html").write_text(html)
    print("carousel.html yazildi")


if __name__ == "__main__":
    main()
