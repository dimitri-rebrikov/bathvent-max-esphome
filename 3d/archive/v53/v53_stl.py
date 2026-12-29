#!/usr/bin/env python3
"""v44: zwei STL-Saetze aus denselben CAD-Koerpern + Drucklage-Pruefung.

  montiert/  = CAD-Koordinaten (Montagelage)
  druck/     = Drucklage, je Teil die richtige Flaeche auf dem Bett (zmin = 0)

Zusaetzlich zur v33-Pruefung (Volumen, Kanten, bbox):
  * Auflageflaeche auf dem Bett (Dreiecke bei z = 0)
  * Ueberhangflaechen der Drucklage: nach unten zeigende Dreiecke flacher als
    45 Grad, deren Punkt 0,5 mm darunter NICHT im Koerper liegt. Das ist die
    Flaeche, die ohne Stuetze haengt.
"""
import json, os, struct
import numpy as np

D = "/home/ubuntu/3d-print-misc/badlueftung-r2e190"
SRC = f"{D}/sc/v53stl"
DST = f"{D}/v53stl_out"
PART = ("Gehaeuse", "Deckel", "Platte", "Stutzen")
PLACE = ("Luefter", "SCNR5")

VOL = {"Gehaeuse": 1174.78, "Deckel": 187.73, "Platte": 115.39, "Stutzen": 80.6,
       "Luefter": 1665.05, "SCNR5": 792.0}
BED = (350.0, 350.0, 345.0)          # Sovol SV08


def rot_x(a):
    c, s = np.cos(a), np.sin(a)
    return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])


R90 = rot_x(np.pi / 2)      # (x,y,z) -> (x,-z,y): +Y der CAD-Achse wird Druck-Z
RM90 = rot_x(-np.pi / 2)    # (x,y,z) -> (x,z,-y)
# (Matrix, Verschiebung) je Teil; Verschiebung so, dass die Bodenne auf z=0 liegt
# und der Grundriss im positiven Oktanten steht.
DRUCK = {
    "Gehaeuse": (R90, np.array([0.0, 275.0, 0.0])),
    "Deckel": (R90, np.array([17.5, 257.5, -168.5])),
    "Platte": (R90, np.array([-50.5, 239.5, -85.0])),
    "Stutzen": (RM90, np.array([-26.0, -32.0, 3.0])),  # Teller auf dem Bett, Rohre stehen nach oben
}


def read_stl(path):
    with open(path, "rb") as f:
        f.read(80)
        n = struct.unpack("<I", f.read(4))[0]
        data = np.frombuffer(f.read(n * 50), dtype=np.uint8)
    return data.reshape(n, 50)[:, 12:48].copy().view("<f4").reshape(n, 3, 3).astype(np.float64)


def write_stl(path, tri):
    with open(path, "wb") as f:
        f.write(b"solid v44".ljust(80, b" "))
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
    q = np.round(t, 3)
    e = np.concatenate([q[:, [0, 1]], q[:, [1, 2]], q[:, [2, 0]]])
    und = {}
    for a, b in e:
        k, kr = (tuple(a), tuple(b)), (tuple(b), tuple(a))
        key = min(k, kr)
        und[key] = und.get(key, 0) + 1
    bad = sum(1 for c in und.values() if c != 2)
    return vol, lo, hi, bad


def inside(p, V0, V1, V2, d):
    """Strahlen-Paritaetstest, non-axis-aligned Richtung d."""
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
    """(Bettauflage, Flaeche flacher als 44 Grad, Flaeche 44..46 Grad, Stueckzahl)."""
    n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
    area = 0.5 * np.linalg.norm(n, axis=1)
    nz = n[:, 2] / np.maximum(np.linalg.norm(n, axis=1), 1e-12)
    onbed = np.abs(t[:, :, 2]).max(1) < 1e-3
    cand = (nz < -0.6947) & ~onbed          # flacher als 46 Grad gegen die Waagerechte
    V0, V1, V2 = t[:, 0], t[:, 1], t[:, 2]
    d = np.array([0.5773, 0.5774, 0.5773])
    d = d / np.linalg.norm(d)
    flat = limit = 0.0
    pieces = 0
    for i in np.nonzero(cand)[0]:
        c = t[i].mean(0) + np.array([0.0, 0.0, -0.5])
        if inside(c, V0, V1, V2, d):
            continue
        if abs(nz[i]) > 0.7193:             # flacher als 44 Grad
            flat += area[i]
            pieces += 1
        else:
            limit += area[i]
    return area[onbed].sum(), flat, limit, pieces


def place(t, m, off):
    return t @ m.T + off


os.makedirs(f"{DST}/montiert", exist_ok=True)
os.makedirs(f"{DST}/druck", exist_ok=True)
rep = {}
for p in PART + PLACE:
    t = read_stl(f"{SRC}/{p}.stl")
    write_stl(f"{DST}/montiert/{p}.stl", t)
    rep[p] = {"montiert": analyse(t)}
for p in PART:
    t = read_stl(f"{SRC}/{p}.stl")
    m, off = DRUCK[p]
    td = place(t, m, off)
    write_stl(f"{DST}/druck/{p}.stl", td)
    bed, flat, limit, pieces = overhang(td)
    rep[p]["druck"] = analyse(td)
    rep[p]["overhang"] = (bed, flat, limit, pieces)

print(f"{'Teil':10s} {'Soll':>9s} {'mont.':>9s} {'druck':>9s} {'Kant':>5s} "
      f"{'Grundriss':>13s} {'zmin':>5s} {'Bett':>9s} {'<44Grad':>8s} {'44-46':>7s}")
ok = True
ALLOW = {}   # Platte: Aussenkanten r1,5 -> unten ein 1,5-mm-Kranz als Ueberhang
for p in PART:
    v0 = VOL[p]
    vm = rep[p]["montiert"][0]
    vd, lo, hi, bad = rep[p]["druck"]
    bed, free, limit, pieces = rep[p]["overhang"]
    fx, fy, fz = hi[0] - lo[0], hi[1] - lo[1], hi[2] - lo[2]
    fit = max(fx, fy) <= BED[0] and min(fx, fy) <= BED[1] and fz <= BED[2]
    good = abs(vm - v0) < 0.01 * v0 and abs(vd - v0) < 0.01 * v0 and bad == 0 \
        and abs(lo[2]) < 0.01 and fit and free <= ALLOW.get(p, 250.0)
    ok &= good
    print(f"{p:10s} {v0:9.2f} {vm:9.2f} {vd:9.2f} {bad:5d} {fx:6.1f} x {fy:5.1f} "
          f"{lo[2]:5.2f} {bed:9.0f} {free:8.0f} {limit:7.0f}" + ("" if good else "   <-- FEHLER"))
for p in PLACE:
    v, lo, hi, bad = rep[p]["montiert"]
    print(f"{p:10s} {VOL[p]:9.2f} {v:9.2f} {'-':>9s} {bad:5d} "
          f"{hi[0]-lo[0]:6.1f} x {hi[1]-lo[1]:5.1f}")

rep["_bed"] = BED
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
print("  <44Grad = wirklich ungestuetzt und zu flach; 44-46 = an der Grenze (45-Grad-Kegel)")
print("alles in Ordnung" if ok else "FEHLER - siehe oben")
