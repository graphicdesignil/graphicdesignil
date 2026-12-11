#!/usr/bin/env python3
"""Ortak parcalar (metkon-blog-trends-2027/build.py'den uyarlandi): olculer, font olcumu, metin,
logo, L cerceve, Swipe oku, SCAN HERE QR rozeti (segno, vektor)."""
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
TX = 106
FRAME_R = 991
FRAME_B = 927
CAP = 0.676
DESC_OP = 0.85
QR_URL = "https://www.metkon.com/products/microscopy-image-analysis/image-analysis-software/imagin-grano-200/"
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

def swipe():
    """Sag alt: "Swipe" + vektor ok (Mic 32'de → yok), cercevenin altinda."""
    ax1 = 1016
    ax0 = ax1 - 46
    return [t(ax0 - 14, 1010, "Swipe", 26, "bold", WHITE, "end"),
            f'<path d="M{ax0} 1001 H{ax1} M{ax1 - 11} 990 L{ax1} 1001 L{ax1 - 11} 1012" fill="none" '
            f'stroke="{RED}" stroke-width="3.5" stroke-linecap="round" stroke-linejoin="round"/>']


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

