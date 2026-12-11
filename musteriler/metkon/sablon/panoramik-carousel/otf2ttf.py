#!/usr/bin/env python3
"""Mic32NewStencil-Bold.otf (CFF) -> TrueType kopya (yalnizca PDF uretimi icin).

Chromium/Skia, CFF tabanli OTF fontlari PDF'e Type 3 olarak gomer; Illustrator Type 3
metni duzenlenebilir font olarak taniyamaz. TrueType kopyasi CID TrueType olarak gomulur
ve PostScript adi (Mic32NewStencil-Bold) korunur; Illustrator acarken kurulu fontla eslestirir.
Cikti, lisans geregi git'e girmeyen varliklar/fonts/ klasorune yazilir (.gitignore: *.ttf).
"""
from pathlib import Path
from fontTools.ttLib import TTFont, newTable
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.ttGlyphPen import TTGlyphPen

FONTS = Path(__file__).resolve().parents[3] / "musteriler/metkon/varliklar/fonts"
SRC = FONTS / "Mic32NewStencil-Bold.otf"
DST = FONTS / "Mic32NewStencil-Bold-TT.ttf"


def main():
    if DST.exists() and DST.stat().st_mtime > SRC.stat().st_mtime:
        return
    f = TTFont(SRC)
    gs = f.getGlyphSet()
    order = f.getGlyphOrder()
    glyf = newTable("glyf"); glyf.glyphOrder = order; glyf.glyphs = {}
    for name in order:
        pen = TTGlyphPen(gs)
        gs[name].draw(Cu2QuPen(pen, max_err=1.0, reverse_direction=True))
        glyf[name] = pen.glyph()
    f["glyf"] = glyf
    f["loca"] = newTable("loca")
    del f["CFF "]
    if "VORG" in f:
        del f["VORG"]
    maxp = newTable("maxp"); maxp.tableVersion = 0x00010000
    for a in ("maxZones", "maxTwilightPoints", "maxStorage", "maxFunctionDefs", "maxInstructionDefs",
              "maxStackElements", "maxSizeOfInstructions", "maxComponentElements"):
        setattr(maxp, a, 0)
    maxp.maxZones = 1
    f["maxp"] = maxp
    post = f["post"]; post.formatType = 2.0; post.extraNames = []; post.mapping = {}
    post.glyphOrder = order
    f.sfntVersion = "\x00\x01\x00\x00"
    f["head"].glyphDataFormat = 0
    f.save(DST)
    print("TrueType kopya:", DST.name)


if __name__ == "__main__":
    main()
