#!/usr/bin/env python3
"""Mikroyapidan tane sinirlarini gercekten cikarir (OpenCV):
gri -> Hessian cizgi guclendirme -> adaptif esik -> morfoloji -> iskelet (Zhang-Suen) -> kopru -> watershed
-> cv2.findContours + approxPolyDP ile vektor poligonlar. Cikti: analiz.json (kaynak px koordinatlari).
Yapay zeka yok, kredi yok. Kullanim: python3 analiz.py
"""
import json
from pathlib import Path

import cv2
import numpy as np

HERE = Path(__file__).resolve().parent
SRC = HERE / "mikroyapi-ferrit.jpg"


def zhang_suen(img):
    """Ikili goruntuyu (0/1) 1 px iskelete inceltir (vektorel numpy Zhang-Suen)."""
    im = (img > 0).astype(np.uint8)
    im = np.pad(im, 1)
    while True:
        changed = False
        for step in (0, 1):
            P = im
            p2 = P[:-2, 1:-1]; p3 = P[:-2, 2:]; p4 = P[1:-1, 2:]; p5 = P[2:, 2:]
            p6 = P[2:, 1:-1]; p7 = P[2:, :-2]; p8 = P[1:-1, :-2]; p9 = P[:-2, :-2]
            c = P[1:-1, 1:-1]
            nb = [p2, p3, p4, p5, p6, p7, p8, p9]
            B = sum(n.astype(np.int16) for n in nb)
            seq = nb + [p2]
            A = sum(((seq[i] == 0) & (seq[i + 1] == 1)).astype(np.int16) for i in range(8))
            if step == 0:
                m = (p2 * p4 * p6 == 0) & (p4 * p6 * p8 == 0)
            else:
                m = (p2 * p4 * p8 == 0) & (p2 * p6 * p8 == 0)
            rem = (c == 1) & (B >= 2) & (B <= 6) & (A == 1) & m
            if rem.any():
                changed = True
                im[1:-1, 1:-1][rem] = 0
        if not changed:
            break
    return im[1:-1, 1:-1]


RIDGE_C = 6
NB8 = [(-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1)]


def endpoints(sk):
    k = cv2.filter2D(sk.astype(np.uint8), -1, np.ones((3, 3), np.float32), borderType=cv2.BORDER_CONSTANT)
    return np.argwhere((sk == 1) & (k == 2))


def bridge_gaps(sk, maxlen=70, back=12):
    """Kopuk sinirlari kapat: her uc noktasindan, dalin yonunde ilerleyip
    maxlen px icinde baska bir sinira degerse aradaki boslugu dogru parcasiyla doldur."""
    H, W = sk.shape
    out = sk.copy()
    n = 0
    for y0, x0 in endpoints(sk):
        trail = [(y0, x0)]
        seen = {(y0, x0)}
        cy, cx = y0, x0
        for _ in range(back):
            nxt = [(cy + dy, cx + dx) for dy, dx in NB8
                   if 0 <= cy + dy < H and 0 <= cx + dx < W and sk[cy + dy, cx + dx] and (cy + dy, cx + dx) not in seen]
            if not nxt:
                break
            cy, cx = nxt[0]
            seen.add((cy, cx)); trail.append((cy, cx))
        if len(trail) < 6:
            continue
        vy, vx = y0 - trail[-1][0], x0 - trail[-1][1]
        L = np.hypot(vy, vx)
        vy, vx = vy / L, vx / L
        own = np.array(trail)
        for t in range(2, maxlen):
            py, px = int(round(y0 + vy * t)), int(round(x0 + vx * t))
            if not (0 <= py < H and 0 <= px < W):
                break
            hit = False
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    qy, qx = py + dy, px + dx
                    if 0 <= qy < H and 0 <= qx < W and sk[qy, qx] and np.min(np.abs(own - (qy, qx)).sum(1)) > 3:
                        hit = True
            if hit:
                cv2.line(out, (int(x0), int(y0)), (px, py), 1, 1)
                n += 1
                break
    return out, n


def prune(sk, it):
    skb = sk.copy()
    for _ in range(it):
        e = endpoints(skb)
        e = e[(e[:, 0] > 0) & (e[:, 1] > 0) & (e[:, 0] < skb.shape[0] - 1) & (e[:, 1] < skb.shape[1] - 1)]
        if not len(e):
            break
        skb[e[:, 0], e[:, 1]] = 0
    return skb


def main():
    bgr = cv2.imread(str(SRC))
    g = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)
    H, W = g.shape
    g = cv2.GaussianBlur(g, (5, 5), 0)
    # 0) cizgi (ridge) guclendirme: Hessian'in buyuk ozdegeri, sigma 2 px. Ince koyu sinirlari,
    #    soluk olanlar dahil, sureklilik bozulmadan one cikarir; tane ici dokuyu bastirir.
    gf = cv2.GaussianBlur(cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY).astype(np.float32), (0, 0), 2.0)
    xx = cv2.Sobel(gf, cv2.CV_32F, 2, 0, ksize=5)
    yy = cv2.Sobel(gf, cv2.CV_32F, 0, 2, ksize=5)
    xy = cv2.Sobel(gf, cv2.CV_32F, 1, 1, ksize=5)
    ridge = np.clip((xx + yy) / 2 + np.sqrt(((xx - yy) / 2) ** 2 + xy ** 2), 0, None)
    ridge = (ridge / np.percentile(ridge, 99.5) * 255).clip(0, 255).astype(np.uint8)
    # 1) adaptif esik: cizgi tepkisi yerel ortalamanin belirgin ustunde olan pikseller
    th = cv2.adaptiveThreshold(ridge, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 41, -RIDGE_C)
    # 2) morfoloji: tek piksel gurultuyu ac, ince kopukluklari kapat, kucuk lekeleri (por, kir) at
    th = cv2.morphologyEx(th, cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(th, 8)
    keep = (np.maximum(st[:, 2], st[:, 3]) > 40) & (st[:, 4] > 120)
    keep[0] = False
    th = np.where(keep[lab], 255, 0).astype(np.uint8)
    th = cv2.morphologyEx(th, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3)))
    # 3) iskelet (Zhang-Suen), kisa dallari buda, kopukluklari kopruyle kapat, tekrar buda
    sk = zhang_suen(th)
    sk = prune(sk, 6)
    sk, nb = bridge_gaps(sk)
    sk = zhang_suen(sk)
    skb = sk.copy()
    skb[0, :] = skb[-1, :] = skb[:, 0] = skb[:, -1] = 1
    skb = prune(skb, 60)
    # 4) taneler: iskeletin tersindeki bolgeler; kalan kopukluklar icin isaretcili watershed
    inv = (skb == 0).astype(np.uint8)
    dist = cv2.distanceTransform(inv, cv2.DIST_L2, 5)
    n, mk = cv2.connectedComponents((dist > 6).astype(np.uint8), connectivity=4)
    mk = mk.astype(np.int32)
    elev = cv2.cvtColor(g, cv2.COLOR_GRAY2BGR)
    elev[skb == 1] = 0
    mk0 = mk.copy()                          # isaretciler; birlestirme = ayni etikete esleme
    gi = g.astype(np.int16)
    # yerel arka plan (31 px medyan) ile 2 px icindeki en koyu deger arasindaki fark = sinirin gercek kontrasti
    kontrast = cv2.medianBlur(g, 31).astype(np.int16) - cv2.erode(g, np.ones((5, 5), np.uint8)).astype(np.int16)

    def ws(markers):
        m = markers.copy()
        cv2.watershed(elev, m)
        return m

    def serit_filtresi(markers):
        """Cok kucuk ya da cok ince bolgelerin isaretcisini sil (komsusuna katilir)."""
        m = ws(markers)
        lab0 = np.where(m > 0, m, 0)
        ar = np.bincount(lab0.ravel(), minlength=n).astype(float)
        per = np.bincount(lab0[:, :-1][m[:, :-1] != m[:, 1:]].ravel(), minlength=n) + \
            np.bincount(lab0[:-1, :][m[:-1, :] != m[1:, :]].ravel(), minlength=n)
        comp = 4 * np.pi * ar / np.maximum(per.astype(float), 1) ** 2
        present = ar > 0
        bad = present & ((ar < 900) | ((ar < 6000) & (comp < 0.22)))
        bad[0] = False
        return np.where(bad[markers], 0, markers).astype(np.int32), int(bad.sum())

    def sahte_sinirlar(markers, esik=12, minlen=25):
        """Her sinir parcasini (iki tane arasi) dogrula; altinda gercek koyu cizgi yoksa iki taneyi birlestir."""
        m = ws(markers)
        H_, W_ = m.shape
        P = np.pad(m, 1, constant_values=-1)
        neigh = [P[1 + dy:1 + dy + H_, 1 + dx:1 + dx + W_] for dy, dx in NB8]
        big = 1 << 30
        lo = np.min([np.where(q > 0, q, big) for q in neigh], axis=0)
        hi = np.max([np.where(q > 0, q, -1) for q in neigh], axis=0)
        sel = (m == -1) & (lo < big) & (hi > 0) & (lo != hi)
        sel[0, :] = sel[-1, :] = sel[:, 0] = sel[:, -1] = False
        a_, b_ = lo[sel].astype(np.int64), hi[sel].astype(np.int64)
        c_ = kontrast[sel]
        key = a_ * (n + 1) + b_
        order = np.argsort(key)
        key, c_ = key[order], c_[order]
        uk, idx, cnt = np.unique(key, return_index=True, return_counts=True)
        parent = np.arange(n)

        def find(x):
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x
        merged = 0
        for k_, i0, cn in zip(uk, idx, cnt):
            if cn <= minlen:
                continue
            if np.median(c_[i0:i0 + cn]) < esik:
                ra, rb = find(int(k_ // (n + 1))), find(int(k_ % (n + 1)))
                if ra != rb:
                    parent[max(ra, rb)] = min(ra, rb)
                    merged += 1
        root = np.array([find(i) for i in range(n)])
        root[0] = 0
        return root[markers].astype(np.int32), merged

    mk, nbad = serit_filtresi(mk0)
    mk, nsahte = sahte_sinirlar(mk)
    mk, nbad2 = serit_filtresi(mk)
    mk, nsahte2 = sahte_sinirlar(mk)
    print(f"atilan serit/kirinti: {nbad}+{nbad2}, kontrastsiz (sahte) sinir birlestirildi: {nsahte}+{nsahte2}")
    mk = ws(mk)
    lab = np.where(mk > 0, mk, 0).astype(np.int32)
    areas = np.bincount(lab.ravel(), minlength=n)
    from scipy.ndimage import find_objects
    grains = []
    for i, sl in enumerate(find_objects(lab), start=1):
        if sl is None or areas[i] < 150:
            continue
        y, x = sl[0].start, sl[1].start
        h, w = sl[0].stop - y, sl[1].stop - x
        m = np.pad((lab[sl] == i).astype(np.uint8), 1)
        cs, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
        c = max(cs, key=cv2.contourArea)
        ap = cv2.approxPolyDP(c, 1.6, True).reshape(-1, 2) + [x - 1, y - 1]
        mm = cv2.moments(c)
        cx, cy = mm["m10"] / mm["m00"] + x - 1, mm["m01"] / mm["m00"] + y - 1
        edge = x <= 3 or y <= 3 or x + w >= W - 3 or y + h >= H - 3
        grains.append({"pts": ap.tolist(), "area": int(areas[i]), "c": [round(cx, 1), round(cy, 1)],
                       "bbox": [int(x), int(y), int(w), int(h)], "edge": bool(edge)})
    sinir = (mk == -1).astype(np.uint8)
    sinir[0, :] = sinir[-1, :] = sinir[:, 0] = sinir[:, -1] = 0
    cv2.imwrite(str(HERE / "sinirlar.png"), sinir * 255)
    print("kopru:", nb)
    # 5) uclu noktalar (iskelette >=3 komsu)
    sk2 = sinir.copy(); sk2[0, :] = sk2[-1, :] = sk2[:, 0] = sk2[:, -1] = 0
    k = cv2.filter2D(sk2.astype(np.uint8), -1, np.ones((3, 3), np.float32), borderType=cv2.BORDER_CONSTANT)
    jy, jx = np.where((sk2 == 1) & (k >= 4))
    pts = np.stack([jx, jy], 1).astype(np.float32)
    junc = []
    if len(pts):
        # yakin noktalari birlestir
        used = np.zeros(len(pts), bool)
        for i in range(len(pts)):
            if used[i]:
                continue
            d = np.hypot(*(pts - pts[i]).T)
            grp = d < 12
            used |= grp
            junc.append([round(float(v), 1) for v in pts[grp].mean(0)])
    cv2.imwrite(str(HERE / "iskelet.png"), (sk2 * 255).astype(np.uint8))
    out = {"W": W, "H": H, "grains": grains, "junctions": junc}
    (HERE / "analiz.json").write_text(json.dumps(out))
    print(f"taneler: {len(grains)} (kenar: {sum(g['edge'] for g in grains)}), uclu nokta: {len(junc)}")
    # kontrol bindirmesi
    dbg = bgr.copy()
    for gr in grains:
        cv2.polylines(dbg, [np.array(gr["pts"], np.int32)], True, (0, 0, 242), 3)
    cv2.imwrite("/tmp/claude-0/s/973580552328/scratchpad/dbg.jpg", cv2.resize(dbg, (1024, 1024)))
    cv2.imwrite("/tmp/claude-0/s/973580552328/scratchpad/dbg_crop.jpg", dbg[600:1200, 600:1200])


if __name__ == "__main__":
    main()
