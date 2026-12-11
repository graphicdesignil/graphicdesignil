#!/usr/bin/env python3
"""Metkon urun carousel'i: IMAGIN GRANO 200. 5 bagimsiz kare, lacivert zemin (#0B1A3A).

Kural (musteriler/metkon/kurallar.md, imza oge 2 IPTAL): kareler arasi dolasan cizgi YOK. Her kare kendi
8 pt #F20000 L cercevesiyle tamamlanir; panoramik dosya uretilmez.

Konsept "yazilim taneleri goruyor": analiz.py mikroyapi fotografindaki tane sinirlarini OpenCV ile
cikarir (adaptif esik -> morfoloji -> iskelet -> watershed -> findContours/approxPolyDP). Buradaki
kirmizi yollar o poligonlardir; fotografla ayni koordinat donusumuyle bindirilir, birebir ortusur.
Birimler pt (SVG viewBox 0 0 1080 1080). Kullanim: python3 analiz.py && python3 build.py -> carousel.html
"""
import json
import math
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from ortak import (CAP, DESC_OP, F_BOLD, F_LIGHT, F_STENCIL, FRAME_B, FRAME_R, L_FRAME, LINE_W, M, NAVY,  # noqa
                   RED, TX, WHITE, badge, esc, frame, kicker, logo, swipe, t, text_block, text_w, wrap_dengeli)

SRC = HERE / "mikroyapi-ferrit.jpg"
CROPS = HERE / "kirpimlar"
A = json.loads((HERE / "analiz.json").read_text())
GRAINS = A["grains"]
SINIR = cv2.imread(str(HERE / "sinirlar.png"), 0)
_src = Image.open(SRC).convert("RGB")
PX_PER_PT = 2000 / 1080

_uid = [0]


def uid(p):
    _uid[0] += 1
    return f"{p}{_uid[0]}"


# --- Gorunum: kaynak px dikdortgeni -> hedef pt dikdortgeni ---------------------------------
class View:
    def __init__(self, name, src, dst):
        assert src[0] >= 0 and src[1] >= 0 and src[0] + src[2] <= A["W"] and src[1] + src[3] <= A["H"], (name, src)
        """src = (sx, sy, sw, sh) kaynak px; dst = (dx, dy, dw) pt. En-boy orani src'den."""
        self.name = name
        self.sx, self.sy, self.sw, self.sh = src
        self.dx, self.dy, self.dw = dst
        self.k = self.dw / self.sw
        self.dh = self.sh * self.k

    def P(self, x, y):
        return self.dx + (x - self.sx) * self.k, self.dy + (y - self.sy) * self.k

    def image(self, extra=""):
        CROPS.mkdir(exist_ok=True)
        f = CROPS / f"{self.name}.jpg"
        w = min(int(round(self.dw * PX_PER_PT * 1.15)), self.sw)
        h = int(round(w * self.sh / self.sw))
        _src.crop((self.sx, self.sy, self.sx + self.sw, self.sy + self.sh)).resize((w, h), Image.LANCZOS) \
            .save(f, quality=90, optimize=True)
        return (f'<image href="kirpimlar/{f.name}" x="{self.dx:.2f}" y="{self.dy:.2f}" width="{self.dw:.2f}" '
                f'height="{self.dh:.2f}" preserveAspectRatio="none"{extra}/>')

    def grains(self, margin=0):
        x0, y0, x1, y1 = self.sx - margin, self.sy - margin, self.sx + self.sw + margin, self.sy + self.sh + margin
        out = []
        for g in GRAINS:
            bx, by, bw, bh = g["bbox"]
            if bx < x1 and bx + bw > x0 and by < y1 and by + bh > y0:
                out.append(g)
        return out

    def poly_d(self, g):
        return "M" + " L".join("%.1f %.1f" % self.P(x, y) for x, y in g["pts"]) + "Z"

    def boundaries(self, stroke=RED, width=2.2, opacity=1.0, extra=""):
        d = "".join(self.poly_d(g) for g in self.grains(20))
        op = f' stroke-opacity="{opacity}"' if opacity < 1 else ""
        return (f'<path class="tane-sinirlari" d="{d}" fill="none" stroke="{stroke}" stroke-width="{width}"{op} '
                f'stroke-linejoin="round"{extra}/>')

    def rect_clip(self, rx=0):
        cid = uid("clip")
        return cid, (f'<clipPath id="{cid}"><rect x="{self.dx:.2f}" y="{self.dy:.2f}" width="{self.dw:.2f}" '
                     f'height="{self.dh:.2f}" rx="{rx}"/></clipPath>')


def dim(v, a, extra=""):
    return (f'<rect x="{v.dx:.2f}" y="{v.dy:.2f}" width="{v.dw:.2f}" height="{v.dh:.2f}" fill="{NAVY}" '
            f'fill-opacity="{a}"{extra}/>')


def junctions(v):
    out = []
    for x, y in A["junctions"]:
        if v.sx < x < v.sx + v.sw and v.sy < y < v.sy + v.sh:
            out.append(v.P(x, y))
    return out


def reticle(cx, cy, r, skip=()):
    """Ince beyaz halka + olcek cizgileri (rakamsiz). skip: atlanacak aci araliklari (derece)."""
    rr = r + 16
    ticks = []
    for i in range(0, 360, 5):
        if any(a0 <= i <= a1 for a0, a1 in skip):
            continue
        a = math.radians(i)
        L = 14 if i % 30 == 0 else 7
        ticks.append(f"M{cx + rr * math.cos(a):.1f} {cy + rr * math.sin(a):.1f} "
                     f"L{cx + (rr + L) * math.cos(a):.1f} {cy + (rr + L) * math.sin(a):.1f}")
    return (f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{WHITE}" stroke-width="2"/>'
            f'<path d="{" ".join(ticks)}" stroke="{WHITE}" stroke-opacity="0.55" stroke-width="1.6"/>')


# --- K1 kapak: mikroskop gorus alani, yarisi ham yarisi tespit katmani -----------------------
def kare1():
    s = [f'<rect width="1080" height="1080" fill="{NAVY}"/>']
    s.append(frame(L_FRAME))                       # daire cercevenin onune tasar (derinlik)
    cx, cy, r = 780, 610, 350
    src_side = 1420
    v = View("k1-gorus-alani", (20, 600, src_side, src_side), (cx - r, cy - r, 2 * r))
    clip = uid("daire")
    s.append(f'<clipPath id="{clip}"><circle cx="{cx}" cy="{cy}" r="{r}"/></clipPath>')
    # bolme: 45 derece capraz; ust-sol ham fotograf, alt-sag tespit katmani
    ang = math.radians(-50)                        # tarama cizgisinin yonu
    ux, uy = math.cos(ang), math.sin(ang)          # cizgi yonu
    nx, ny = -uy, ux                               # normal (alt-sag tarafa bakar)
    if nx + ny < 0:
        nx, ny = -nx, -ny
    big = 2000
    half = uid("yari")
    p = [(cx + ux * big, cy + uy * big), (cx - ux * big, cy - uy * big),
         (cx - ux * big + nx * big, cy - uy * big + ny * big), (cx + ux * big + nx * big, cy + uy * big + ny * big)]
    s.append(f'<clipPath id="{half}"><path d="M' + " L".join(f"{a:.1f} {b:.1f}" for a, b in p) + 'Z"/></clipPath>')
    s.append(f'<g id="mikroskop-gorus-alani" clip-path="url(#{clip})">')
    s.append(v.image())
    s.append(f'<g id="tespit-katmani" clip-path="url(#{half})">')
    s.append(dim(v, 0.78))
    s.append(v.boundaries(RED, 2.4))
    s.append("".join(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3.2" fill="{WHITE}"/>' for x, y in junctions(v)))
    s.append("</g>")
    # tarama cizgisi
    s.append(f'<path d="M{cx - ux * r:.1f} {cy - uy * r:.1f} L{cx + ux * r:.1f} {cy + uy * r:.1f}" '
             f'stroke="{WHITE}" stroke-width="3"/>')
    s.append("</g>")
    s.append(reticle(cx, cy, r, skip=[(165, 200)]))   # sol: alt baslikla cakismasin
    # tarama cizgisinin uclarinda kirmizi isaret
    for sg in (1, -1):
        ex, ey = cx + ux * (r + 40) * sg, cy + uy * (r + 40) * sg
        s.append(f'<circle cx="{ex:.1f}" cy="{ey:.1f}" r="7" fill="{RED}"/>')
        s.append(f'<path d="M{cx + ux * (r + 2) * sg:.1f} {cy + uy * (r + 2) * sg:.1f} L{ex:.1f} {ey:.1f}" '
                 f'stroke="{RED}" stroke-width="3"/>')
    # metin
    s.append(kicker("IMAGE ANALYSIS", 160, 30))
    hs, lh = 112, 112
    y0 = 160 + 40 + hs * CAP
    lines = [[("IMAGIN", WHITE)], [("GRANO", WHITE)], [("200", RED)]]
    tx = [f'<text class="stencil" font-size="{hs}">']
    for i, ln in enumerate(lines):
        tx.append(f'<tspan x="{TX}" y="{y0 + i * lh:.2f}">' +
                  "".join(f'<tspan fill="{c}">{esc(p_)}</tspan>' for p_, c in ln) + "</tspan>")
    tx.append("</text>")
    s.append("".join(tx))
    top, bot = y0 - hs * CAP - 4, y0 + 2 * lh + 4
    s.append(f'<rect class="kirmizi-blok" x="0" y="{top:.2f}" width="40" height="{bot - top:.2f}" fill="{RED}"/>')
    s.append(t(520, 1010, "Illustrative image.", 19, "light", WHITE, extra=' fill-opacity="0.7"'))
    sub = wrap_dengeli("Automatic grain size measurement", F_BOLD, 36, 300)
    s.append(text_block(sub, TX, bot + 70, 36, 44, "bold", WHITE))
    s.append(logo())
    s += swipe()
    return s


# --- K2 THE PROBLEM: bir mikrograf, iki elle sayim ---------------------------------------------
def marks_for(v, rng):
    pad = 14 / v.k + 40                              # isaret panel kenarina tasmasin
    gs = [g for g in v.grains() if v.sx + pad < g["c"][0] < v.sx + v.sw - pad and v.sy + pad < g["c"][1] < v.sy + v.sh - pad]
    a_set, b_set = [], []
    for g in gs:
        cx, cy = g["c"]
        bx, by, bw, bh = g["bbox"]
        cut = bx < v.sx or by < v.sy or bx + bw > v.sx + v.sw or by + bh > v.sy + v.sh
        small = g["area"] < 6000
        # operator 1: kesik kenar tanelerini ve kucuk taneleri atlar
        if not cut and not (small and rng.random() < 0.7) and rng.random() > 0.06:
            a_set.append((cx, cy))
        # operator 2: kenar tanelerini de sayar, bazi buyuk taneleri iki kez isaretler, bazilarini kacirir
        if rng.random() > 0.12:
            if g["area"] > 26000 and rng.random() < 0.5:
                b_set += [(cx - 40, cy - 20), (cx + 40, cy + 22)]
            else:
                b_set.append((cx, cy))
    return a_set, b_set


def kare2():
    s = [f'<rect width="1080" height="1080" fill="{NAVY}"/>']
    s.append(kicker("THE PROBLEM", 160, 30))
    hs, lh = 58, 66
    hl = wrap_dengeli("Counting grains by eye is slow and hard to repeat.", F_STENCIL, hs, 820)
    y = 160 + 38 + hs * CAP
    s.append(text_block(hl, TX, y, hs, lh, "stencil", WHITE))
    top, bot = y - hs * CAP - 4, y + lh * (len(hl) - 1) + 4
    s.append(f'<rect class="kirmizi-blok" x="0" y="{top:.2f}" width="40" height="{bot - top:.2f}" fill="{RED}"/>')
    y = bot + 74
    s.append(t(TX, y, "Two operators, one micrograph, two answers.", 34, "bold", WHITE))
    pl = wrap_dengeli("As audits tighten, labs need a grain size result they can trace and defend.", F_LIGHT, 29, 820)
    y += 48
    s.append(text_block(pl, TX, y, 29, 37, "light", WHITE)
             .replace('fill="#FFFFFF">', f'fill="#FFFFFF" fill-opacity="{DESC_OP}">', 1))
    y += 37 * (len(pl) - 1) + 44
    # ayni mikrograf iki kez: solda operator 1 (beyaz), sagda operator 2 (kirmizi); arada vektor "esit degil"
    gap = 56
    w = (955 - TX - gap) / 2
    hgt = 884 - y
    sw = 820
    src = (420, 1260, sw, int(sw * hgt / w))
    rng = np.random.default_rng(7)
    na = nb = 0
    for i in range(2):
        v = View(f"k2-mikrograf-{i + 1}", src, (TX + i * (w + gap), y, w))
        a_set, b_set = marks_for(v, rng) if i == 0 else (a_set, b_set)
        cid, cdef = v.rect_clip(12)
        s.append(cdef + f'<g clip-path="url(#{cid})">' + v.image() + dim(v, 0.12))
        if i == 0:                                      # operator 1: beyaz nokta, lacivert kontur
            s += [f'<circle cx="%.1f" cy="%.1f" r="9" fill="{WHITE}" stroke="{NAVY}" stroke-width="3"/>' % v.P(x, y_)
                  for x, y_ in a_set]
        else:                                           # operator 2: kirmizi nokta, beyaz kontur
            s += [f'<circle cx="%.1f" cy="%.1f" r="9" fill="{RED}" stroke="{WHITE}" stroke-width="2.5"/>' % v.P(x, y_)
                  for x, y_ in b_set]
        s.append("</g>")
    ex, ey = TX + w + gap / 2, y + hgt / 2
    s.append(f'<path d="M{ex - 16:.1f} {ey - 8:.1f} H{ex + 16:.1f} M{ex - 16:.1f} {ey + 8:.1f} H{ex + 16:.1f} '
             f'M{ex + 9:.1f} {ey - 20:.1f} L{ex - 9:.1f} {ey + 20:.1f}" stroke="{RED}" stroke-width="5" '
             f'stroke-linecap="round" fill="none"/>')
    print(f"K2: operator 1 isaret {len(a_set)}, operator 2 isaret {len(b_set)} (gorselde rakam yok)")
    s.append(frame(L_FRAME))
    s.append(logo())
    s += swipe()
    return s


def split_detect(v, lw):
    """Gorunumu capraz bol: sol-ust ham fotograf, sag-alt karartilmis + kirmizi sinirlar, arada beyaz cizgi."""
    x0, y0, x1, y1 = v.dx, v.dy, v.dx + v.dw, v.dy + v.dh
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    ang = math.radians(-50)
    ux, uy = math.cos(ang), math.sin(ang)
    big = 3000
    nx, ny = -uy, ux
    if nx + ny < 0:
        nx, ny = -nx, -ny
    cid = uid("yari")
    p = [(cx + ux * big, cy + uy * big), (cx - ux * big, cy - uy * big),
         (cx - ux * big + nx * big, cy - uy * big + ny * big), (cx + ux * big + nx * big, cy + uy * big + ny * big)]
    return (f'<clipPath id="{cid}"><path d="M' + " L".join(f"{a:.1f} {b:.1f}" for a, b in p) + 'Z"/></clipPath>'
            f'<g clip-path="url(#{cid})">{dim(v, 0.78)}{v.boundaries(RED, lw)}</g>'
            f'<path d="M{cx - ux * big:.1f} {cy - uy * big:.1f} L{cx + ux * big:.1f} {cy + uy * big:.1f}" '
            f'stroke="{WHITE}" stroke-width="2.5"/>')


def abrams(v, dimop, dot=6, sw=2.5, margin=30):
    """Abrams uc daire (cevreler 3:2:1) + OpenCV ile bulunan daire-sinir kesisimleri. Rakam yok."""
    out = [dim(v, dimop), v.boundaries(WHITE, 1.0, 0.35)]
    ccx, ccy = v.sx + v.sw / 2, v.sy + v.sh / 2
    R = v.sh / 2 - margin / v.k
    hits_all = []
    X, Y = v.P(ccx, ccy)
    for f in (1, 2 / 3, 1 / 3):
        rr = R * f
        out.append(f'<circle cx="{X:.1f}" cy="{Y:.1f}" r="{rr * v.k:.1f}" fill="none" stroke="{WHITE}" '
                   f'stroke-width="{sw}"/>')
        hits_all += circle_hits(ccx, ccy, rr)
    for hx, hy in hits_all:
        out.append(f'<circle cx="%.1f" cy="%.1f" r="{dot}" fill="{RED}" stroke="{WHITE}" stroke-width="1.4"/>'
                   % v.P(hx, hy))
    return "".join(out), len(hits_all)


# --- K3 HOW IT WORKS ---------------------------------------------------------------------------
def _mix(a, b, t_):
    ca = [int(a[i:i + 2], 16) for i in (1, 3, 5)]
    cb = [int(b[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x + (y - x) * t_):02X}" for x, y in zip(ca, cb))


# tek tonlu sirali rampa, kucukten buyuge: kirmizi -> lacivert (en buyuk taneler koyu ve sakin)
RAMP = [_mix(RED, NAVY, t_) for t_ in (0.0, 0.38, 0.62, 0.8)]


def area_fill(v):
    areas = np.array([g["area"] for g in v.grains() if not g["edge"]])   # siniflar gorunen tanelerden
    qs = np.quantile(areas, [0.25, 0.5, 0.75])
    out = []
    for g in v.grains(20):
        b = int(np.searchsorted(qs, g["area"]))
        out.append(f'<path d="{v.poly_d(g)}" fill="{RAMP[b]}" fill-opacity="0.92"/>')
    return "".join(out)


def kare3():
    s = [f'<rect width="1080" height="1080" fill="{NAVY}"/>']
    s.append(kicker("HOW IT WORKS", 160, 30))
    hs = 60
    y = 160 + 38 + hs * CAP
    assert text_w("Detect. Measure. Report.", F_STENCIL, hs) < 860
    s.append(t(TX, y, "Detect. Measure. Report.", hs, "stencil", WHITE))
    s.append(f'<rect class="kirmizi-blok" x="0" y="{y - hs * CAP - 4:.2f}" width="40" '
             f'height="{hs * CAP + 8:.2f}" fill="{RED}"/>')
    steps = [("01", "Grain boundaries are detected automatically"),
             ("02", "Grain size is calculated from the boundaries"),
             ("03", "Results follow the method of the standard")]
    y_top, rh, gap = 318, 176, 22
    px, pw = 600, 955 - 600
    src = (60, 1480, 900, int(900 * rh / pw))
    cr = 34
    ccx = TX + cr
    # adimlari baglayan dikey kirmizi cizgi
    s.append(f'<path d="M{ccx} {y_top + rh / 2:.1f} V{y_top + 2 * (rh + gap) + rh / 2:.1f}" stroke="{RED}" '
             f'stroke-width="4"/>')
    for i, (num, txt) in enumerate(steps):
        ry = y_top + i * (rh + gap)
        mid = ry + rh / 2
        s.append(f'<circle cx="{ccx}" cy="{mid:.1f}" r="{cr}" fill="{RED}"/>')
        s.append(t(ccx, mid + 34 * CAP / 2, num, 34, "stencil", WHITE, "middle"))
        tl = wrap_dengeli(txt, F_BOLD, 30, 330)
        th = 30 * CAP + 38 * (len(tl) - 1)
        s.append(text_block(tl, ccx + cr + 28, mid - th / 2 + 30 * CAP, 30, 38, "bold", WHITE))
        v = View(f"k3-panel-{i + 1}", src, (px, ry, pw))
        cid, cdef = v.rect_clip(10)
        s.append(cdef + f'<g clip-path="url(#{cid})">' + v.image())
        if i == 0:      # tespit: capraz bolunmus, sol ust ham / sag alt kirmizi sinirlar (kapaktaki gibi)
            s.append(split_detect(v, 2.0))
        elif i == 1:    # olcum: taneler alanina gore rampa ile
            s.append(dim(v, 0.72) + area_fill(v) + v.boundaries(WHITE, 1.4))
        else:           # standardin yontemi: kucuk Abrams uc daire + kesisim noktalari
            s.append(abrams(v, 0.55, dot=4.5, sw=2, margin=14)[0])
        s.append("</g>")
        if i < 2:   # paneller arasi kucuk kirmizi ok (asagi)
            ax, ay = px + pw / 2, ry + rh + gap / 2
            s.append(f'<path d="M{ax - 9:.1f} {ay - 5:.1f} L{ax:.1f} {ay + 5:.1f} L{ax + 9:.1f} {ay - 5:.1f}" '
                     f'fill="none" stroke="{RED}" stroke-width="3.5" stroke-linecap="round" stroke-linejoin="round"/>')
    s.append(frame(L_FRAME))
    s.append(logo())
    s += swipe()
    return s


# --- K4 TWO METHODS ----------------------------------------------------------------------------
def circle_hits(cx, cy, r):
    """Abrams dairesi ile tespit edilen sinir maskesinin kesisimleri (kaynak px)."""
    m = cv2.dilate(SINIR, np.ones((3, 3), np.uint8)) > 0
    n = int(2 * math.pi * r * 2)
    th = np.linspace(0, 2 * math.pi, n, endpoint=False)
    xs = np.clip(np.round(cx + r * np.cos(th)).astype(int), 0, m.shape[1] - 1)
    ys = np.clip(np.round(cy + r * np.sin(th)).astype(int), 0, m.shape[0] - 1)
    on = m[ys, xs]
    hits = []
    i = 0
    # baslangici bir "disarida" noktaya kaydir
    start = int(np.argmin(on)) if on.any() else 0
    on = np.roll(on, -start)
    th = np.roll(th, -start)
    while i < n:
        if on[i]:
            j = i
            while j < n and on[j]:
                j += 1
            tm = th[(i + j - 1) // 2] if j - i < n else 0
            p = (cx + r * math.cos(tm), cy + r * math.sin(tm))
            if not hits or math.dist(p, hits[-1]) > 30:       # ayni sinirin cift kesisimi tek sayilir
                hits.append(p)
            i = j
        else:
            i += 1
    if len(hits) > 1 and math.dist(hits[0], hits[-1]) <= 30:   # cember basi/sonu ayni nokta
        hits.pop()
    return hits


def kare4():
    s = [f'<rect width="1080" height="1080" fill="{NAVY}"/>']
    s.append(kicker("TWO METHODS", 160, 30))
    hs, lh = 58, 66
    hl = wrap_dengeli("Pick the one your spec calls for.", F_STENCIL, hs, 820)
    y = 160 + 38 + hs * CAP
    s.append(text_block(hl, TX, y, hs, lh, "stencil", WHITE))
    top, bot = y - hs * CAP - 4, y + lh * (len(hl) - 1) + 4
    s.append(f'<rect class="kirmizi-blok" x="0" y="{top:.2f}" width="40" height="{bot - top:.2f}" fill="{RED}"/>')
    cw, g_ = 410, 35
    cards = [("Intercept", "Counts intersections in each field, then calculates with the Abrams three-circle "
              "or linear method."),
             ("Area", "Measures the area of each grain and sorts grains into fractions.")]
    iy, ih = bot + 52, 370
    for i, (head, desc) in enumerate(cards):
        x = TX + i * (cw + g_)
        side = 1000
        src = (40, 1120, side, int(side * ih / cw))
        v = View(f"k4-{head.lower()}", src, (x, iy, cw))
        cid, cdef = v.rect_clip(12)
        s.append(cdef + f'<g clip-path="url(#{cid})">' + v.image())
        if i == 0:
            svg_, nh = abrams(v, 0.55)
            s.append(svg_)
            print(f"K4: Abrams 3 daire, kesisim noktasi {nh} (OpenCV, gorselde rakam yok)")
        else:
            s.append(dim(v, 0.72) + area_fill(v) + v.boundaries(WHITE, 1.4))
        s.append("</g>")
        ty = iy + ih + 56
        s.append(f'<rect x="{x}" y="{ty - 34 * CAP - 2:.1f}" width="6" height="{34 * CAP + 4:.1f}" fill="{RED}"/>')
        s.append(t(x + 20, ty, head, 34, "bold", WHITE))
        dl = wrap_dengeli(desc, F_LIGHT, 27, cw)
        s.append(text_block(dl, x, ty + 44, 27, 33, "light", WHITE)
                 .replace('fill="#FFFFFF">', f'fill="#FFFFFF" fill-opacity="{DESC_OP}">', 1))
        end = ty + 44 + 33 * (len(dl) - 1)
        print(f"K4 kart {head}: metin sonu y {end:.0f}")
        assert end < FRAME_B - 25, end
    s.append(frame(L_FRAME))
    s.append(logo())
    s += swipe()
    return s


# --- K5 STANDARDS + QR -------------------------------------------------------------------------
def pill(x, y, label, size=30):
    w = text_w(label, F_STENCIL, size) + 44
    h = 54
    return (f'<rect x="{x}" y="{y}" width="{w:.1f}" height="{h}" rx="{h / 2}" fill="none" stroke="{RED}" '
            f'stroke-width="3"/>' + t(x + w / 2, y + h / 2 + size * CAP / 2, label, size, "stencil", WHITE, "middle"),
            w)


def kare5():
    s = [f'<rect width="1080" height="1080" fill="{NAVY}"/>']
    s.append(kicker("STANDARDS", 160, 30))
    x = TX
    for lab in ("ASTM E112", "EN ISO 643"):
        p_, w = pill(x, 196, lab)
        s.append(p_)
        x += w + 18
    hs, lh = 62, 70
    hl = wrap_dengeli("Standards-based grain size, ready for your next audit.", F_STENCIL, hs, 840)
    y = 196 + 54 + 60 + hs * CAP
    s.append(text_block(hl, TX, y, hs, lh, "stencil", WHITE))
    top, bot = y - hs * CAP - 4, y + lh * (len(hl) - 1) + 4
    s.append(f'<rect class="kirmizi-blok" x="0" y="{top:.2f}" width="40" height="{bot - top:.2f}" fill="{RED}"/>')
    y = bot + 100
    s.append(f'<path d="M{TX} {y - 15} H{TX + 44}" stroke="{RED}" stroke-width="{LINE_W}"/>')
    s.append(t(TX + 62, y, "Request a demo", 46, "bold", WHITE))
    from ortak import BX0, BY0
    s.append(frame([(M, FRAME_B), (BX0, FRAME_B)]))
    s.append(frame([(FRAME_R, BY0), (FRAME_R, 0)]))
    # sag altta tam tespit katmanli gorus alani (kapaktaki merceğin "sonuc" hali); rozet onun onunde
    cx, cy, r = 830, 760, 290
    v = View("k5-gorus-alani", (900, 260, 1100, 1100), (cx - r, cy - r, 2 * r))
    clip = uid("daire")
    s.append(f'<clipPath id="{clip}"><circle cx="{cx}" cy="{cy}" r="{r}"/></clipPath>')
    s.append(f'<g clip-path="url(#{clip})">{v.image()}{dim(v, 0.78)}{v.boundaries(RED, 2.2)}'
             + "".join(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3" fill="{WHITE}"/>' for x, y in junctions(v)) + "</g>")
    s.append(reticle(cx, cy, r))
    s += badge()
    s.append(logo())
    return s


KARELER = (kare1, kare2, kare3, kare4, kare5)


def page(k, body):
    return (f'<section class="kare" id="kare-{k}"><svg xmlns="http://www.w3.org/2000/svg" '
            f'xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 1080 1080" width="1440" height="1440">'
            + "".join(body) + "</svg></section>")


def main():
    rel = lambda f: Path("../../../musteriler/metkon/varliklar/fonts") / f
    head = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<title>Metkon · IMAGIN GRANO 200</title>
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
    html = (head + "<!-- 5 bagimsiz kare, her biri 1080 x 1080 pt. Birimler pt. Uretim: uret.sh -->\n"
            + "".join(pages) + "\n</body></html>\n")
    (HERE / "carousel.html").write_text(html)
    print("carousel.html yazildi")


if __name__ == "__main__":
    main()
