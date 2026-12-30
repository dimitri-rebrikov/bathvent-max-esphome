#!/usr/bin/env python3
"""badlueftung_v3: zwei STL-Saetze aus denselben CAD-Koerpern + Drucklage-Pruefung.

  stl/montiert/  = CAD-Koordinaten (Montagelage), inkl. Platzhalter Luefter
  stl/druck/     = Drucklage je Teil (zmin = 0), nur die Druckteile

Geprueft je Teil: Volumen gegen eval, Kanteninzidenz (jede Kante 2x),
Grundriss gegen das Bett (SV08 350x350, CR-5 300x225), Auflageflaeche bei
z = 0 und die ungestuetzte Ueberhangflaeche (< 44 Grad).
"""
import json, os, struct
import numpy as np

D = os.path.dirname(os.path.abspath(__file__))
if not os.path.isdir(f"{D}/sc_stl"):      # im Git-Repo liegt das Skript unter 3d/v3/
    D = os.path.dirname(D)
SRC = f"{D}/sc_stl"
DST = f"{D}/stl"
PART = ("Gehaeuse", "Deckel", "Kreuz", "Stutzen", "Dichtung", "KontGehaeuse", "KontDeckel")
PLACE = ("Luefter",)
BED = (350.0, 350.0, 345.0)          # Sovol SV08
BED_SMALL = (300.0, 225.0, 380.0)    # Creality CR-5 Pro H


def rot_x(a):
    c, s = np.cos(a), np.sin(a)
    return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])


R90 = rot_x(np.pi / 2)      # (x,y,z) -> (x,-z,y): +Y der CAD-Achse wird Druck-Z
RM90 = rot_x(-np.pi / 2)    # (x,y,z) -> (x,z,-y)
# Drucklage: Rueckwand unten (Gehaeuse), flache Seite unten (Deckel, Kreuz,
# Platte), Teller unten (Stutzen).  Verschiebung so, dass zmin = 0 und der
# Grundriss im positiven Oktanten steht.
DRUCK = {
    "Gehaeuse": R90,       # Rueckwand (y=0) auf dem Bett
    "Deckel": RM90,        # wie v2
    "Kreuz": R90,          # Plattenrueckseite (y=25) unten
    "Stutzen": RM90,       # Teller (y=0) unten, Rohre oben
    "Dichtung": RM90,      # flach, 1 mm
    "KontGehaeuse": R90,   # Rueckwand (y=10) auf dem Bett, +y = Druckrichtung
    "KontDeckel": R90,     # Plattenrueckseite (y=70) unten, Senkungen oben
}


def _fit(td):
    """In den positiven Oktanten schieben: min x, y, z = 0."""
    lo = td.reshape(-1, 3).min(0)
    return td - lo


def read_stl(path):
    with open(path, "rb") as f:
        f.read(80)
        n = struct.unpack("<I", f.read(4))[0]
        d = np.frombuffer(f.read(n * 50), dtype=np.uint8).reshape(n, 50)[:, 12:48].copy()
        return d.view("<f4").reshape(n, 3, 3).astype(np.float64)


def write_stl(path, tri):
    with open(path, "wb") as f:
        f.write(b"solid badlueftung_v3".ljust(80, b" "))
        f.write(struct.pack("<I", len(tri)))
        for t in tri:
            f.write(struct.pack("<3f", 0, 0, 0))
            for v in t:
                f.write(struct.pack("<3f", *[float(x) for x in v]))
            f.write(struct.pack("<H", 0))


def analyse(t):
    v0, v1, v2 = t[:, 0], t[:, 1], t[:, 2]
    vol = np.einsum("ij,ij->i", v0, np.cross(v1, v2)).sum() / 6.0 / 1000.0
    lo, hi = t.reshape(-1, 3).min(0), t.reshape(-1, 3).max(0)
    q = np.round(t, 4)
    e = np.concatenate([q[:, [0, 1]], q[:, [1, 2]], q[:, [2, 0]]])
    und = {}
    for a, b in e:
        k, kr = (tuple(a), tuple(b)), (tuple(b), tuple(a))
        key = min(k, kr)
        und[key] = und.get(key, 0) + 1
    bad = sum(1 for c in und.values() if c != 2)
    return vol, lo, hi, bad


def inside(p, V0, V1, V2, d):
    e1, e2 = V1 - V0, V2 - V0
    h = np.cross(d, e2)
    a = np.einsum("ij,ij->i", e1, h)
    ok = np.abs(a) > 1e-12
    f = np.zeros_like(a)
    f[ok] = 1.0 / a[ok]
    s = p - V0
    u = f * np.einsum("ij,ij->i", s, h)
    qq = np.cross(s, e1)
    v = f * np.einsum("j,ij->i", d, qq)
    tt = f * np.einsum("ij,ij->i", e2, qq)
    hit = ok & (u >= 0) & (v >= 0) & (u + v <= 1) & (tt > 1e-9)
    return bool(hit.sum() % 2)


def overhang(t):
    """Ueberhangflaechen in Drucklage: <44 Grad = ungestuetzt, 44-46 = Grenze.
    Schneller Support-Test: vertikale Saeule unter dem Dreiecksschwerpunkt (Spatial Hash)."""
    n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
    area = 0.5 * np.linalg.norm(n, axis=1)
    nn = np.maximum(np.linalg.norm(n, axis=1), 1e-12)
    nz = n[:, 2] / nn
    onbed = np.abs(t[:, :, 2]).max(1) < 1e-3
    cand = np.nonzero((nz < -0.6947) & ~onbed)[0]
    c = t[cand].mean(1) - np.array([0.0, 0.0, 0.5])          # 0,5 mm unter der Flaeche
    # Spatial Hash: welche Dreiecke liegen in derselben (x,y)-Zelle wie der Punkt?
    cell = 4.0
    key = lambda xy: np.floor(xy / cell).astype(np.int64)
    txc = t.mean(1)
    tkey = np.stack([np.floor(txc[:, 0] / cell), np.floor(txc[:, 1] / cell)], 1).astype(np.int64)
    from collections import defaultdict
    grid = defaultdict(list)
    for i, k in enumerate(map(tuple, tkey)):
        grid[k].append(i)
    flat = limit = 0.0
    pieces = 0
    for j, idx in enumerate(cand):
        kx, ky = key(c[j, :2])
        tris = []
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                tris += grid.get((kx + dx, ky + dy), [])
        if not tris:
            continue
        sub = t[np.array(tris)]
        if inside(c[j], sub[:, 0], sub[:, 1], sub[:, 2], np.array([0.0, 0.0, 1.0])):
            continue
        if abs(nz[idx]) > 0.7193:
            flat += area[idx]
            pieces += 1
        else:
            limit += area[idx]
    return area[onbed].sum(), flat, limit, pieces


def place(t, m, off):
    return t @ m.T + off


os.makedirs(f"{DST}/montiert", exist_ok=True)
os.makedirs(f"{DST}/druck", exist_ok=True)
rep = {}
for p in PART + PLACE:
    t = read_stl(f"{SRC}/{p}.stl")
    write_stl(f"{DST}/montiert/badlueftung_v3_{p.lower()}.stl", t)
    rep[p] = {"montiert": analyse(t)}
for p in PART:
    t = read_stl(f"{SRC}/{p}.stl")
    m = DRUCK[p]
    td = _fit(t @ m.T)
    write_stl(f"{DST}/druck/badlueftung_v3_{p.lower()}.stl", td)
    bed, flat, limit, pieces = overhang(td)
    rep[p]["druck"] = analyse(td)
    rep[p]["overhang"] = (bed, flat, limit, pieces)

ev = json.load(open(f"{D}/eval.json" if os.path.exists(f"{D}/eval.json") else f"{D}/build/eval.json"))
evvol = {b["name"]: b["volume_mm3"] / 1000.0 for b in ev["bodies"]}
print(f"{'Teil':10s} {'eval':>9s} {'mont.':>9s} {'druck':>9s} {'Kant':>5s} "
      f"{'Grundriss':>13s} {'Hoehe':>6s} {'zmin':>5s} {'Bett':>9s} {'<44Grad':>8s} {'44-46':>7s}")
ok = True
for p in PART:
    v0 = evvol[p]
    vm = rep[p]["montiert"][0]
    vd, lo, hi, bad = rep[p]["druck"]
    bed, free, limit, pieces = rep[p]["overhang"]
    fx, fy, fz = hi[0] - lo[0], hi[1] - lo[1], hi[2] - lo[2]
    fit = max(fx, fy) <= BED[0] and min(fx, fy) <= BED[1] and fz <= BED[2]
    fit_small = max(fx, fy) <= BED_SMALL[0] and min(fx, fy) <= BED_SMALL[1] and fz <= BED_SMALL[2]
    good = abs(vm - v0) < 0.005 * v0 and abs(vd - v0) < 0.005 * v0 and bad == 0 \
        and abs(lo[2]) < 0.01 and fit
    ok &= good
    print(f"{p:10s} {v0:9.2f} {vm:9.2f} {vd:9.2f} {bad:5d} {fx:6.1f} x {fy:5.1f} "
          f"{fz:6.1f} {lo[2]:5.2f} {bed:9.0f} {free:8.0f} {limit:7.0f}"
          + ("" if good else "   <-- FEHLER") + ("" if fit_small else "  (nur SV08)"))
for p in PLACE:
    v, lo, hi, bad = rep[p]["montiert"]
    print(f"{p:10s} {evvol[p]:9.2f} {v:9.2f} {'-':>9s} {bad:5d} "
          f"{hi[0]-lo[0]:6.1f} x {hi[1]-lo[1]:5.1f}")

rep["_bed"] = BED
rep["_eval"] = evvol


def _plain(o):
    if isinstance(o, (np.floating, np.integer)):
        return float(o)
    if isinstance(o, (np.ndarray, list, tuple)):
        return [_plain(x) for x in o]
    if isinstance(o, dict):
        return {k: _plain(v) for k, v in o.items()}
    return o


json.dump(_plain(rep), open(f"{DST}/report.json", "w"), indent=1)
print("\nUeberhang in Drucklage (0,5 mm unter der Flaeche ist Luft):")
print("  <44Grad = ungestuetzt und zu flach; 44-46 = an der Grenze")
print("alles in Ordnung" if ok else "FEHLER - siehe oben")