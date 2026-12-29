#!/usr/bin/env python3
"""Bemasste Zeichnung v53 (ohne oberes Bein, Oberteil gefüllt, Ecken gerundet).

Blatt 2700 x 1740:
  Reihe 1  Raumseite (Front, gespiegelt) | Wandseite (Rueckansicht)
  Reihe 2  Schnitt A-A (senkrecht durch die Luefterachse, x = 137,5)
           Schnitt B-B (waagerecht durch die Auslassachse, z = 111)
           Mass-Tabelle

Alle Masse stammen aus denselben Konstanten wie build_v53.py.
"""
import math

# ---------------------------------------------------------------- Masse (== build_v53.py)
D_OUT, WALL, DP = 275.0, 5.0, 175.0
R_FIL = 12.0
RING_Y0, POCKET_Y = 159.5, 167.5
GASKET_T, LID_T, LID_SINK = 1.0, 6.0, 0.5
LID_D, POCKET_D, OPEN_D = 248.0, 249.0, 232.0
AX = AZ = D_OUT / 2
FAN_R, FAN_H, MOUTH_D = 95.0, 68.5, 132.8
INLET_D = 147.0
OUT_X, OUT_Z = 105.0, 111.0
ST_BORE, ST_WALL, ST_LEN = 112.0, 3.0, 45.0
SK_D, TELLER_T = 158.0, 3.0
CB_ID, CB_WALL, CB_DIST = 11.0, 2.0, 64.0
HOLE_D = 164.0
ST_OD = ST_BORE + 2 * ST_WALL      # 118
CB_OD = CB_ID + 2 * CB_WALL        # 15
CB_Z = OUT_Z - CB_DIST             # 47
SCR_R, SCR_ANG, M3_CB = 120.0, (90.0, 210.0, 330.0), 6.2
INS_D = 4.4
SCNR_W, SCNR_T = 120.0, 55.0
SCNR_DZ = 0.0
PLATE_Y0, PLATE_T, EYE_R = 85.0, 8.0, 9.0
HUB_HX, HUB_HZ, LUG_R, SCNR_DX = 30.0, 38.0, 6.0, 40.0
FILL_R, NOTCH_R = 45.0, 7.3
PED_R = 7.0
FAN_OFF = 58.0 / 2.0 / math.sqrt(2.0)
FANHOLE = [(AX + FAN_OFF, AZ + FAN_OFF), (AX - FAN_OFF, AZ + FAN_OFF),
           (AX - FAN_OFF, AZ - FAN_OFF), (AX + FAN_OFF, AZ - FAN_OFF)]
F_FILL, R_EDGE = 10.0, 1.5
ARM_W = 2.0 * EYE_R          # Armbreite = Augendurchmesser (buendig)
PED_H = 3.0
LEG_D = 10.0
LEG_A, LEG_B, LEG_TIP = 5.0, 9.0, 4.5
OUT_X, OUT_Z, HOLE_D = 105.0, 111.0, 164.0
R_LEG = 105.0
LEG_ANG = (270.0, math.degrees(math.atan2(46.0, -78.0)) % 360.0,
           math.degrees(math.atan2(46.0, 78.0)) % 360.0)
LEG_A0 = [5.0, 6.5, 6.5]          # Basis-Halbachse x: die schraegen Beine 3 mm breiter
LEGS = [(AX + R_LEG * math.cos(math.radians(a)), AZ + R_LEG * math.sin(math.radians(a)))
        for a in LEG_ANG]
LEG_Y1 = 85.0
def _ell_clear_hole(lx, lz, dz, b, n=360):
    best = 1e9
    for i in range(n):
        t = 2.0 * math.pi * i / n
        best = min(best, math.hypot(lx + LEG_A * math.cos(t) - OUT_X,
                                    lz + dz + b * math.sin(t) - OUT_Z) - HOLE_D / 2.0)
    return best
LEG_B_DEEP = 12.0
LEG_BS, LEG_DZ = [], []
for _i, (_lx, _lz) in enumerate(LEGS):
    _b, _dz = LEG_B, 0.0
    if _ell_clear_hole(_lx, _lz, _dz, _b) < 0.5:
        _b = LEG_B_DEEP
        while _dz > -14.0 and _ell_clear_hole(_lx, _lz, _dz, _b) < 0.5:
            _dz -= 0.25
    LEG_BS.append(_b); LEG_DZ.append(_dz)

R_OUT, R_IN = D_OUT / 2, D_OUT / 2 - WALL
R_OPEN, R_LID, R_POCKET = OPEN_D / 2, LID_D / 2, POCKET_D / 2
SCNR_CX = AX + SCNR_DX
SCNR_SCR = [(SCNR_CX, AZ + 68.0), (SCNR_CX, AZ - 68.0)]
CONE_H = R_IN - R_OPEN
CONE_Y0 = RING_Y0 - CONE_H
RING_T = DP - RING_Y0
POCKET_DEP = DP - POCKET_Y
LID_Y0 = POCKET_Y + GASKET_T
LID_Y1 = LID_Y0 + LID_T
PLATE_Y1 = PLATE_Y0 + PLATE_T
FAN_Y0 = LEG_Y1 + PLATE_T + PED_H
FAN_Y1 = FAN_Y0 + FAN_H
SCNR_Y0 = PLATE_Y0 - SCNR_T
SCNR_CORNER = SCNR_W / math.sqrt(2.0)
ARMS = [(math.degrees(math.atan2(lz - AZ, lx - AX)) % 360.0, lx, lz) for lx, lz in LEGS]

LW, FS, FSS, S = 2.0, 20, 16, 2.2
S2 = 1.7
DASH = 'stroke-dasharray="12,8"'
HID = 'stroke-dasharray="7,6"'
GRAY, MID = "#8a8a8a", "#c9c9c9"

out = []
_cid = [0]
def add(s): out.append(s)

def line(x1, y1, x2, y2, w=LW, dash="", col="#111"):
    d = f" {dash}" if dash else ""
    add(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{col}" '
        f'stroke-width="{w}" stroke-linecap="round"{d}/>')

def circ(cx, cy, r, w=LW, dash="", col="#111", fill="none"):
    d = f" {dash}" if dash else ""
    add(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="{fill}" stroke="{col}" '
        f'stroke-width="{w}"{d}/>')

def poly(pts, w=LW, dash="", col="#111", fill="none", hatch=False, hgap=9):
    d = f" {dash}" if dash else ""
    p = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    add(f'<polygon points="{p}" fill="{fill}" stroke="{col}" stroke-width="{w}"{d}/>')
    if hatch:
        _cid[0] += 1
        cid = f"c{_cid[0]}"
        add(f'<clipPath id="{cid}"><polygon points="{p}"/></clipPath>')
        xs = [x for x, _ in pts]; ys = [y for _, y in pts]
        span = (max(xs) - min(xs)) + (max(ys) - min(ys))
        n = int(span / hgap) + 2
        x0, y0 = min(xs) - (max(ys) - min(ys)), max(ys)
        for i in range(n):
            xx = x0 + i * hgap
            add(f'<line x1="{xx:.1f}" y1="{y0:.1f}" x2="{xx + span:.1f}" y2="{y0 - span:.1f}" '
                f'stroke="#c4c4c4" stroke-width="1.1" clip-path="url(#{cid})"/>')

def rect(x, y, w_, h_, **kw):
    poly([(x, y), (x + w_, y), (x + w_, y + h_), (x, y + h_)], **kw)

def text(x, y, s, size=FS, anchor="middle", col="#111", weight="normal", rot=0):
    tr = f' transform="rotate({rot} {x:.1f} {y:.1f})"' if rot else ""
    add(f'<text x="{x:.1f}" y="{y:.1f}" font-family="DejaVu Sans" font-size="{size}" '
        f'text-anchor="{anchor}" fill="{col}" font-weight="{weight}"{tr}>{s}</text>')

def arrow(x, y, ang, L=10):
    a = ang + math.pi
    p = [(x, y), (x + L * math.cos(a - math.radians(22)), y + L * math.sin(a - math.radians(22))),
         (x + L * math.cos(a + math.radians(22)), y + L * math.sin(a + math.radians(22)))]
    add('<polygon points="' + " ".join(f"{a1:.1f},{b1:.1f}" for a1, b1 in p) + '" fill="#111" stroke="none"/>')

def hdim(x1, x2, y, label, size=FS, extend=None, small=False, dy=-9):
    line(x1, y, x2, y, w=1.5)
    for xx, ang in ((x1, math.pi), (x2, 0)) if small else ((x1, 0), (x2, math.pi)):
        arrow(xx, y, ang)
    text((x1 + x2) / 2, y + dy, label, size)
    if extend:
        line(extend[0], extend[1], x1, y, w=0.9, col=MID)
        line(extend[2], extend[3], x2, y, w=0.9, col=MID)

def vdim(y1, y2, x, label, size=FS, left=True, extend=None):
    line(x, y1, x, y2, w=1.5)
    arrow(x, y1, -math.pi / 2); arrow(x, y2, math.pi / 2)
    tx = x - 8 if left else x + 8
    text(tx, (y1 + y2) / 2 + size * 0.34, label, size, anchor="end" if left else "start",
         rot=-90 if (y2 - y1) < 3.2 * size else 0)
    if extend:
        line(extend[0], y1, x - 5 if left else x + 5, y1, w=0.9, col=MID)
        line(extend[2], y2, x - 5 if left else x + 5, y2, w=0.9, col=MID)

def leader(px, py, tx, ty, label, size=FS, anchor="start"):
    ex = tx - (36 if anchor == "start" else -36 if anchor == "end" else 0)
    line(px, py, ex, ty, w=1.4); line(ex, ty, tx, ty, w=1.4)
    add(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="2.8" fill="#111"/>')
    text(tx, ty - 8, label, size, anchor=anchor)

def tick(cx, cy, r=8):
    line(cx - r, cy, cx + r, cy, w=1.0, col=GRAY); line(cx, cy - r, cx, cy + r, w=1.0, col=GRAY)

def _sq_exit(ux, uz, ox, oz):
    best = None
    for ax, sign, h in ((0, 1.0, HUB_HX), (0, -1.0, HUB_HX), (1, 1.0, HUB_HZ), (1, -1.0, HUB_HZ)):
        d = (ux, uz)[ax]; o = (ox, oz)[ax]
        if abs(d) < 1e-12: continue
        sd = (sign * h - o) / d
        if sd <= 1e-9: continue
        px_, pz_ = ox + sd * ux, oz + sd * uz
        if abs(px_) <= HUB_HX + 1e-6 and abs(pz_) <= HUB_HZ + 1e-6:
            if best is None or sd < best: best = sd
    return best


def _ext_tan(E, r1, P, r2, sgn):
    dx, dz = P[0] - E[0], P[1] - E[1]
    d = math.hypot(dx, dz); ux, uz = dx / d, dz / d
    k = (r1 - r2) / d; sq = math.sqrt(max(0.0, 1.0 - k * k))
    nx, nz = ux * k + sgn * (-uz) * sq, uz * k + sgn * ux * sq
    return (E[0] + r1 * nx, E[1] + r1 * nz), (P[0] + r2 * nx, P[1] + r2 * nz)


def _fill_geo(angA, sideA, angB, sideB, R):
    def fl(ang, side):
        i = [round(x, 2) for x, _, _ in ARMS].index(round(ang, 2))
        ex, ez = LEGS[i]
        ux, uz = math.cos(math.radians(ang)), math.sin(math.radians(ang))
        nx, nz = -uz, ux
        return ((ex + side * EYE_R * nx, ez + side * EYE_R * nz), (ux, uz), (side * nx, side * nz))
    PA, dA, nAo = fl(angA, sideA)
    PB, dB, nBo = fl(angB, sideB)
    t = ((PB[0] - PA[0]) * dB[1] - (PB[1] - PA[1]) * dB[0]) / (dA[0] * dB[1] - dA[1] * dB[0])
    P = (PA[0] + t * dA[0], PA[1] + t * dA[1])
    nAi, nBi = (-nAo[0], -nAo[1]), (-nBo[0], -nBo[1])
    bx, bz = -(nAi[0] + nBi[0]), -(nAi[1] + nBi[1])
    L = math.hypot(bx, bz); bx, bz = bx / L, bz / L
    wedge = math.pi - math.acos(max(-1.0, min(1.0, nAi[0] * nBi[0] + nAi[1] * nBi[1])))
    C = (P[0] + R / math.sin(wedge / 2.0) * bx, P[1] + R / math.sin(wedge / 2.0) * bz)

    def pr(P0, d):
        tt = (C[0] - P0[0]) * d[0] + (C[1] - P0[1]) * d[1]
        return (P0[0] + tt * d[0], P0[1] + tt * d[1])
    return P, pr(PA, dA), pr(PB, dB), C


def plate_pieces():
    """Umriss v53: Nabe (untere Ecken weggeschnitten), Keil bis an die
    Naben-Seitenkanten, Oberteil als EINE Flaeche (beide schraege Augen und die
    obere SCNR-Lasche mit Geraden verbunden), untere Lasche."""
    out = []
    E = LEGS[0]                                   # Bein bei 270 Grad
    lowp = sorted([q for q in FANHOLE if q[1] < AZ], key=lambda q: q[0])
    AL, BL = _ext_tan(E, EYE_R, lowp[0], NOTCH_R, +1.0)
    AR, BR = _ext_tan(E, EYE_R, lowp[1], NOTCH_R, -1.0)

    def cross_side(A, B, xside):
        tt = (xside - A[0]) / (B[0] - A[0])
        return (xside, A[1] + tt * (B[1] - A[1]))
    XL = cross_side(AL, BL, AX - HUB_HX)
    XR = cross_side(AR, BR, AX + HUB_HX)
    # Keil: Auge + Flanken bis XL/XR
    a0 = math.atan2(AL[1] - E[1], AL[0] - E[0])
    a1 = math.atan2(AR[1] - E[1], AR[0] - E[0])
    wedge_pts = [(E[0] + EYE_R * math.cos(a0 + (a1 - a0) * k / 24.0),
                  E[1] + EYE_R * math.sin(a0 + (a1 - a0) * k / 24.0)) for k in range(25)]
    out.append(wedge_pts + [XR, XL, AL])
    # Oberteil: untere Flanken der beiden schraegen Arme, Augen, Lasche
    EL_, ER_ = LEGS[1], LEGS[2]
    LUG_U = SCNR_SCR[0]
    uL = (math.cos(math.radians(LEG_ANG[1])), math.sin(math.radians(LEG_ANG[1])))
    uR = (math.cos(math.radians(LEG_ANG[2])), math.sin(math.radians(LEG_ANG[2])))
    nLl = (-uL[1], uL[0])
    nRl = (uR[1], -uR[0])

    def hit(eye, u, n, xh):
        p0 = (eye[0] + EYE_R * n[0], eye[1] + EYE_R * n[1])
        return (xh, p0[1] + (xh - p0[0]) / u[0] * u[1])

    def tan(C1, r1, C2, r2):
        dx, dz = C2[0] - C1[0], C2[1] - C1[1]
        d = math.hypot(dx, dz); ux, uz = dx / d, dz / d
        k_ = (r1 - r2) / d; sq = math.sqrt(max(0.0, 1.0 - k_ * k_))
        outs = []
        for sgn in (+1.0, -1.0):
            nx, nz = ux * k_ + sgn * (-uz) * sq, uz * k_ + sgn * ux * sq
            outs.append(((nx, nz), (C1[0] + r1 * nx, C1[1] + r1 * nz), (C2[0] + r2 * nx, C2[1] + r2 * nz)))
        return max(outs, key=lambda o: o[0][1])

    nTL, UL, VL = tan(EL_, EYE_R, LUG_U, LUG_R)
    nTR, UR, VR = tan(ER_, EYE_R, LUG_U, LUG_R)
    TL1 = (EL_[0] + EYE_R * nLl[0], EL_[1] + EYE_R * nLl[1])
    TR1 = (ER_[0] + EYE_R * nRl[0], ER_[1] + EYE_R * nRl[1])
    HL = hit(EL_, uL, nLl, AX - HUB_HX)
    HR = hit(ER_, uR, nRl, AX + HUB_HX)

    def arc(center, pf, pt, n=20):
        a0_ = math.atan2(pf[1] - center[1], pf[0] - center[0])
        a1_ = math.atan2(pt[1] - center[1], pt[0] - center[0])
        dd = (a1_ - a0_ + math.pi) % (2 * math.pi) - math.pi
        return [(center[0] + math.hypot(pf[0] - center[0], pf[1] - center[1]) * math.cos(a0_ + dd * k / n),
                 center[1] + math.hypot(pf[0] - center[0], pf[1] - center[1]) * math.sin(a0_ + dd * k / n))
                for k in range(n + 1)]
    pts = [HL, TL1] + arc(EL_, TL1, UL)[1:] + [VL] + arc(LUG_U, VL, VR)[1:] + [VR] + arc(ER_, UR, TR1)[1:] + [TR1, HR]
    out.append(pts)
    # untere Lasche (die obere steckt im Oberteil)
    for px, pz in SCNR_SCR:
        if pz > AZ:
            continue
        tt = (pz - AL[1]) / (AR[1] - AL[1])
        xin = AL[0] + tt * (AR[0] - AL[0])
        pts = [(xin, pz + LUG_R), (px, pz + LUG_R)]
        for k in range(1, 12):
            a = math.pi / 2 - math.pi * k / 12
            pts.append((px + LUG_R * math.cos(a), pz + LUG_R * math.sin(a)))
        pts += [(px, pz - LUG_R), (xin, pz - LUG_R)]
        out.append(pts)
    out.append([(AX - HUB_HX, AZ - HUB_HZ), (AX - HUB_HX, XL[1]), (AX - HUB_HX, AZ + HUB_HZ),
                (AX + HUB_HX, AZ + HUB_HZ), (AX + HUB_HX, XR[1]), (AX + HUB_HX, AZ - HUB_HZ),
                (AX - HUB_HX, AZ - HUB_HZ)])
    return out


# ---------------------------------------------------------------- Blatt
Wp, Hp = 2700, 1860
add(f'<svg xmlns="http://www.w3.org/2000/svg" width="{Wp}" height="{Hp}" viewBox="0 0 {Wp} {Hp}">')
add(f'<rect width="{Wp}" height="{Hp}" fill="#ffffff"/>')
text(56, 60, "Bad-Abluftgehäuse ebm-papst R2E190-RA26-05 — rund D275, Deckel Ø248, Öffnung Ø232, Auslass um das Rohr",
     32, anchor="start", weight="bold")
text(56, 94, "v53  ·  Tiefe 175 · kein oberes Bein, Oberteil der Platte als eine Fläche (beide Augen + SCNR-Lasche mit Geraden verbunden), Keil bis Naben-Seiten, Ecken r10/r5/r3", 18,
     anchor="start", col=GRAY)
line(40, 114, Wp - 40, 114, w=1.4, col=MID)

# ================================================================ 1 Raumseite
ox1, oy1 = 110, 740
PM1 = lambda x, z: (ox1 + (D_OUT - x) * S, oy1 - z * S)     # gespiegelt: rechts = x 0

text(ox1 + D_OUT / 2 * S, 158, "Raumseite (Front)", 24, weight="bold")
text(ox1 + D_OUT / 2 * S, 182, "Blick auf den Deckel · Lage gespiegelt (rechts = Gehäusekante x 0)", FSS, col=GRAY)
c1x, c1y = PM1(AX, AZ)
circ(c1x, c1y, D_OUT / 2 * S)                       # Aussenkante
circ(c1x, c1y, (R_OUT - R_FIL) * S, dash='stroke-dasharray="3,6"', col=MID)   # Fillet-Anfang
circ(c1x, c1y, R_POCKET * S, dash=DASH, col=GRAY)   # Vertiefung
circ(c1x, c1y, R_LID * S)                           # Deckel
circ(c1x, c1y, INLET_D / 2 * S)                     # Einlass
circ(c1x, c1y, R_OPEN * S, dash=HID, col=MID)       # Bohrung
circ(c1x, c1y, FAN_R * S, dash=HID, col=MID)        # Luefter
circ(c1x, c1y, SCR_R * S, dash='stroke-dasharray="3,7"', col=MID)
# Seestern-Platte
for pc in plate_pieces():
    pts = [PM1(X, Z) for X, Z in pc]
    poly(pts, w=1.2, dash=HID, col=MID)
for a in SCR_ANG:
    p = PM1(AX + SCR_R * math.cos(math.radians(a)), AZ + SCR_R * math.sin(math.radians(a)))
    circ(*p, M3_CB / 2 * S)
    tick(*p, 9)
for lx, lz in LEGS:
    poly([PM1(lx + LEG_A0[LEGS.index((lx, lz))] * math.cos(t / 16 * 2 * math.pi), lz + LEG_DZ[LEGS.index((lx, lz))] + LEG_BS[LEGS.index((lx, lz))] * math.sin(t / 16 * 2 * math.pi)) for t in range(17)], w=1.2, dash=HID, col=MID)
# SCNR5 gedreht
sq = [(SCNR_CX, AZ + SCNR_DZ + SCNR_CORNER), (SCNR_CX + SCNR_CORNER, AZ + SCNR_DZ),
      (SCNR_CX, AZ + SCNR_DZ - SCNR_CORNER), (SCNR_CX - SCNR_CORNER, AZ + SCNR_DZ)]
poly([PM1(X, Z) for X, Z in sq], w=1.2, dash=HID, col=MID)
o = PM1(OUT_X, OUT_Z)
circ(*o, HOLE_D / 2 * S, w=1.2, dash=HID, col=MID)
line(c1x, c1y - D_OUT / 2 * S - 22, c1x, c1y + D_OUT / 2 * S + 22, w=0.9,
     dash='stroke-dasharray="20,6,4,6"', col=MID)
line(c1x - D_OUT / 2 * S - 22, c1y, c1x + D_OUT / 2 * S + 22, c1y, w=0.9,
     dash='stroke-dasharray="20,6,4,6"', col=MID)
leader(c1x - D_OUT / 2 * S * .707, c1y + D_OUT / 2 * S * .707, 46, 872, "Ø275")
leader(c1x - INLET_D / 2 * S * .70, c1y - INLET_D / 2 * S * .72, 46, 210, "Ø147 Einlass")
leader(c1x + R_LID * S * .52, c1y - R_LID * S * .86, 735, 206, "Deckel Ø248 (0,5 versenkt)")
leader(c1x + R_POCKET * S * .63, c1y - R_POCKET * S * .78, 735, 250, "Vertiefung Ø249")
leader(c1x + SCR_R * S * .5, c1y - SCR_R * S * .86, 735, 296, "Ø240 · 3× M3")
leader(c1x + FAN_R * S * .42, c1y - FAN_R * S * .91, 735, 342, "Lüfter Ø190")
leader(c1x + HUB_HX * S * .9, c1y + HUB_HZ * S * .8, 735, 690, "Nabe 60×76")
leader(c1x + (R_OUT - R_FIL) * S * .80, c1y + (R_OUT - R_FIL) * S * .60, 735, 736, "Fillet r12")
vdim(PM1(0, D_OUT)[1], o[1], 118, "164")
hdim(o[0], PM1(0, 0)[0], 800, "105", extend=(o[0] + 4, o[1] + 6, PM1(0, 0)[0] + 4, oy1))

# ================================================================ 2 Wandseite
ox2, oy2 = 950, 740
PM2 = lambda x, z: (ox2 + x * S, oy2 - z * S)

text(ox2 + D_OUT / 2 * S, 158, "Wandseite (Rückansicht)", 24, weight="bold")
text(ox2 + D_OUT / 2 * S, 182, "Klebefläche an der Badezimmerwand · Blick von der Wand in das Gehäuse", FSS, col=GRAY)
c2x, c2y = PM2(AX, AZ)
circ(c2x, c2y, D_OUT / 2 * S)
circ(c2x, c2y, R_IN * S, dash=DASH, col=GRAY)
o2 = PM2(OUT_X, OUT_Z)
circ(*o2, HOLE_D / 2 * S)                                   # Loch im Gehäuse Ø160
circ(*o2, SK_D / 2 * S)                                   # Teller Ø158 (im Loch sichtbar)
circ(*o2, ST_BORE / 2 * S, w=1.1, dash='stroke-dasharray="5,5"', col=GRAY)
circ(*o2, ST_OD / 2 * S, w=1.2, dash=HID, col=MID)          # Luftrohr Ø118 (in der Wand)
o2c = PM2(OUT_X, CB_Z)
circ(*o2c, CB_OD / 2 * S, w=1.2, dash=HID, col=MID)         # Kabelrohr Ø15 / Ø11
circ(*o2c, CB_ID / 2 * S, w=1.1, dash='stroke-dasharray="5,5"', col=GRAY)
# Seestern-Platte (durch die Rueckwand gesehen)
for pc in plate_pieces():
    poly([PM2(X, Z) for X, Z in pc], w=1.2, dash=HID, col=MID)
for lx, lz in LEGS:
    poly([PM2(lx + LEG_A0[LEGS.index((lx, lz))] * math.cos(t / 16 * 2 * math.pi), lz + LEG_DZ[LEGS.index((lx, lz))] + LEG_BS[LEGS.index((lx, lz))] * math.sin(t / 16 * 2 * math.pi)) for t in range(17)], w=1.2, dash=HID, col=MID)
leader(c2x - D_OUT / 2 * S * .707, c2y + D_OUT / 2 * S * .707, 900, 872, "Ø275", anchor="end")
leader(o2[0] + HOLE_D / 2 * S * .68, o2[1] - HOLE_D / 2 * S * .73, 1570, 206, "Loch im Gehäuse Ø164 · 3 mm Spalt")
leader(o2[0] + SK_D / 2 * S * .42, o2[1] - SK_D / 2 * S * .91, 1570, 252, "Teller Ø158 · 3 dick")
leader(o2[0] + ST_OD / 2 * S * .8, o2[1] + ST_OD / 2 * S * .6, 1570, 790, "Luftrohr Ø118 / Ø112")
leader(o2c[0] + CB_OD / 2 * S * .9, o2c[1] - CB_OD / 2 * S * .5, 1520, 836, "Kabelrohr Ø15 / Ø11 · 64")
p_leg = PM2(LEGS[2][0], LEGS[2][1])
leader(p_leg[0] - 6, p_leg[1] - 8, 1570, 320, "Beine: schräge 13×18 → Ø9 · unten 10×24")
p_eye = PM2(LEGS[0][0], LEGS[0][1])
leader(p_eye[0] + 4, p_eye[1] + 4, 1570, 690, "Auge Ø18 · M3")
leader(PM2(AX, AZ + 60)[0], PM2(AX, AZ + 60)[1], 1570, 740, "Arm 18 breit = Auge")
hdim(PM2(0, 0)[0], o2[0], 800, "170", extend=(oy2, o2[1] + 6, o2[0], o2[1] + 6))
hdim(o2[0], PM2(D_OUT, 0)[0], 872, "105", extend=(o2[0], o2[1] + 6, PM2(D_OUT, 0)[0], oy2))
vdim(PM2(0, D_OUT)[1], o2[1], 996, "164")

# ================================================================ 3 Schnitt A-A
sx0, sy0 = 200, 1580
PA = lambda y, z: (sx0 + y * S2, sy0 - z * S2)
text(sx0, 906, "Schnitt A-A", 22, anchor="start", weight="bold")
text(sx0, 930, "senkrecht durch die Lüfterachse, x = 137,5 · Blick nach +X", 16, anchor="start", col="#444")
HP = dict(hatch=True, fill="#f7f7f7")

# Rueckwand mit Auslassloch (Loch z 51..171)
z_lo, z_hi = OUT_Z - HOLE_D / 2, OUT_Z + HOLE_D / 2
poly([PA(0, 0), PA(WALL, 0), PA(WALL, z_lo), PA(0, z_lo)], **HP)
poly([PA(0, z_hi), PA(WALL, z_hi), PA(WALL, D_OUT), PA(0, D_OUT)], **HP)
# Rohrwand unten/oben, innen bis zur Kegelunterkante
poly([PA(0, 0), PA(CONE_Y0, 0), PA(CONE_Y0, WALL), PA(0, WALL)], hgap=6, **HP)
poly([PA(0, D_OUT - WALL), PA(CONE_Y0, D_OUT - WALL), PA(CONE_Y0, D_OUT), PA(0, D_OUT)], hgap=6, **HP)
# Kegel unter dem Frontring (45 Grad, 161 -> 189,5)
poly([PA(CONE_Y0, 0), PA(RING_Y0, 0), PA(RING_Y0, AZ - R_OPEN), PA(CONE_Y0, AZ - R_IN)],
     hgap=6, **HP)
poly([PA(CONE_Y0, AZ + R_IN), PA(RING_Y0, AZ + R_OPEN), PA(RING_Y0, D_OUT), PA(CONE_Y0, D_OUT)],
     hgap=6, **HP)
# Frontring mit Fillet und Deckelvertiefung
ring_out = [(RING_Y0, 0), (RING_Y0, AZ - R_OPEN), (POCKET_Y, AZ - R_OPEN),
            (POCKET_Y, AZ - R_POCKET), (DP, AZ - R_POCKET), (DP, AZ - (R_OUT - R_FIL)),
            (DP - R_FIL, AZ - R_OUT), (RING_Y0, AZ - R_OUT)]
poly([PA(y, z) for y, z in ring_out], hgap=6, **HP)
add(f'<path d="M {PA(DP, AZ - (R_OUT - R_FIL))[0]:.1f} {PA(DP, AZ - (R_OUT - R_FIL))[1]:.1f} '
    f'A {R_FIL * S2:.1f} {R_FIL * S2:.1f} 0 0 0 {PA(DP - R_FIL, AZ - R_OUT)[0]:.1f} '
    f'{PA(DP - R_FIL, AZ - R_OUT)[1]:.1f}" fill="none" stroke="#111" stroke-width="{LW}"/>')
poly([PA(RING_Y0, AZ + R_OPEN), PA(POCKET_Y, AZ + R_OPEN), PA(POCKET_Y, AZ + R_POCKET),
      PA(DP, AZ + R_POCKET), PA(DP, AZ + (R_OUT - R_FIL)), PA(DP - R_FIL, AZ + R_OUT),
      PA(RING_Y0, AZ + R_OUT), PA(RING_Y0, AZ + 0)], hgap=6, **HP)
add(f'<path d="M {PA(DP, AZ + (R_OUT - R_FIL))[0]:.1f} {PA(DP, AZ + (R_OUT - R_FIL))[1]:.1f} '
    f'A {R_FIL * S2:.1f} {R_FIL * S2:.1f} 0 0 1 {PA(DP - R_FIL, AZ + R_OUT)[0]:.1f} '
    f'{PA(DP - R_FIL, AZ + R_OUT)[1]:.1f}" fill="none" stroke="#111" stroke-width="{LW}"/>')
line(*PA(DP - R_FIL, AZ - R_OUT), *PA(RING_Y0, AZ - R_OUT))
line(*PA(DP - R_FIL, AZ + R_OUT), *PA(RING_Y0, AZ + R_OUT))
# Deckel mit Einlass (liegt 0,5 unter der Front)
for lo, hi in ((AZ - R_LID, AZ - INLET_D / 2), (AZ + INLET_D / 2, AZ + R_LID)):
    poly([PA(LID_Y0, lo), PA(LID_Y1, lo), PA(LID_Y1, hi), PA(LID_Y0, hi)], hgap=6, **HP)
# Deckelschraube bei 90 Grad
sy = PA(0, AZ + SCR_R)[1]
line(*PA(LID_Y0, AZ + SCR_R - INS_D / 2), *PA(LID_Y1, AZ + SCR_R - INS_D / 2), w=1.2)
line(*PA(LID_Y0, AZ + SCR_R + INS_D / 2), *PA(LID_Y1, AZ + SCR_R + INS_D / 2), w=1.2)
poly([PA(POCKET_Y - 5, AZ + SCR_R - INS_D / 2), PA(POCKET_Y, AZ + SCR_R - INS_D / 2),
      PA(POCKET_Y, AZ + SCR_R + INS_D / 2), PA(POCKET_Y - 5, AZ + SCR_R + INS_D / 2)], w=0, fill="#fff")
# Stutzen v40: Schuerze Ø158/Ø152, Luftrohr Ø118/Ø112, Boden 3 an der Wand.
# (Schnitt x = 137,5 liegt 32,5 neben der Auslassachse; wie bisher in voller
# Breite geschnitten gezeichnet.  Kabelrohr 64 unter der Achse: nicht in dieser Ebene.)
for sgn in (-1, 1):
    pts = [(-ST_LEN, ST_BORE / 2), (-ST_LEN, ST_OD / 2), (0.0, ST_OD / 2), (0.0, SK_D / 2),
           (TELLER_T, SK_D / 2), (TELLER_T, ST_BORE / 2)]
    poly([PA(y, AZ + sgn * r) for y, r in pts], hgap=5, **HP)
# Beine bei x = 137,5: oval an der Wand, konisch auf Ø9 (oben 18, unten 10,8)
for k in (0,):
    zax = AZ - R_LEG
    zc = zax + LEG_DZ[k]
    poly([PA(WALL, zc - LEG_B), PA(LEG_Y1, zax - LEG_TIP), PA(LEG_Y1, zax + LEG_TIP),
          PA(WALL, zc + LEG_B)], hgap=6, **HP)
# Platte (Nabe + senkrechte Arme bis zu den Augen)
poly([PA(PLATE_Y0, AZ - 114), PA(PLATE_Y1, AZ - 114), PA(PLATE_Y1, AZ + 70.5),
      PA(PLATE_Y0, AZ + 70.5)], hgap=5, **HP)
# SCNR5 (gedreht: Schnitt durch zwei Ecken)
_c_a = SCNR_CORNER - abs(SCNR_DX)
poly([PA(SCNR_Y0, AZ - _c_a), PA(PLATE_Y0, AZ - _c_a),
      PA(PLATE_Y0, AZ + _c_a), PA(SCNR_Y0, AZ + _c_a)], dash=HID, col=GRAY)
text(PA(SCNR_Y0 + 6, AZ)[0], PA(0, AZ - 12)[1], "SCNR5", FSS, col=GRAY, rot=90)
# Luefter mit Mund
poly([PA(FAN_Y0, AZ - FAN_R), PA(FAN_Y1, AZ - FAN_R), PA(FAN_Y1, AZ + FAN_R),
      PA(FAN_Y0, AZ + FAN_R)], dash=HID, col=GRAY)
poly([PA(FAN_Y1 - 20, AZ - MOUTH_D / 2), PA(FAN_Y1, AZ - MOUTH_D / 2),
      PA(FAN_Y1, AZ + MOUTH_D / 2), PA(FAN_Y1 - 20, AZ + MOUTH_D / 2)], w=1.2, dash=HID, col=MID)
text(PA(FAN_Y0 + 34, AZ)[0], PA(0, AZ + 12)[1], "Lüfter", FSS, col=GRAY, rot=90)
line(*PA(FAN_Y0, AZ), *PA(FAN_Y1, AZ), w=0.9, dash='stroke-dasharray="18,6,4,6"', col=MID)
# Tiefenkette (zwei Zeilen, damit sich die Zahlen nicht draengen)
yb2 = sy0 + 100
for y1, y2, lab in ((0, WALL, "5"), (WALL, PLATE_Y0, "80"), (PLATE_Y0, PLATE_Y1, "8"),
                    (PLATE_Y1, FAN_Y0, "3"), (FAN_Y0, FAN_Y1, "68,5"), (FAN_Y1, DP, "10,5")):
    hdim(PA(y1, 0)[0], PA(y2, 0)[0], yb2, lab, size=FSS, small=(y2 - y1) * S2 < 40, dy=-12)
yb3 = sy0 + 160
for i, (y1, y2, lab) in enumerate(((0, CONE_Y0, "143"), (CONE_Y0, RING_Y0, "16,5"),
                                  (RING_Y0, DP, "15,5"))):
    hdim(PA(y1, 0)[0], PA(y2, 0)[0], yb3, lab, size=FSS, small=(y2 - y1) * S2 < 40,
         dy=(-13 if i % 2 == 0 else 22))
text(PA(0, 0)[0], yb3 + 54, "Kette 1 = 175 Gesamttiefe · 10,5 = 3 Spalt + 1 Dichtung + 6 Deckel + 0,5 versenkt",
     FSS, col=GRAY, anchor="start")
vdim(PA(0, 0)[1], PA(0, D_OUT)[1], 138, "275")
vdim(PA(0, AZ - FAN_R)[1], PA(0, AZ + FAN_R)[1], PA(DP, 0)[0] + 120, "190", size=FSS, left=False)
vdim(PA(0, AZ - R_LID)[1], PA(0, AZ + R_LID)[1], PA(DP, 0)[0] + 62, "248", size=FSS, left=False)
leader(PA(DP - R_FIL * .62, AZ + R_OUT - R_FIL * .22)[0], PA(DP - R_FIL * .62, AZ + R_OUT - R_FIL * .22)[1],
       PA(DP, 0)[0] + 240, PA(DP, AZ + 152)[1], "r12", FSS)
leader(PA(CONE_Y0 + CONE_H / 2, AZ + (R_OPEN + R_IN) / 2)[0],
       PA(CONE_Y0 + CONE_H / 2, AZ + (R_OPEN + R_IN) / 2)[1],
       PA(0, 0)[0] - 120, PA(CONE_Y0 + CONE_H / 2, AZ + (R_OPEN + R_IN) / 2 - 12)[1],
       "45°", FSS, anchor="end")
text(sx0, sy0 + 232, "Der Kegel unter dem Ring ist die einzige Fläche, die im Druck hängt —", FSS,
     anchor="start", col=GRAY)
text(sx0, sy0 + 252, "45° gegen die Waagerechte, druckbar ohne Stütze.", FSS, anchor="start", col=GRAY)

# ================================================================ 4 Schnitt B-B
bx0, by0 = 1010, 1580
PB = lambda y, x: (bx0 + y * S2, by0 - x * S2)
text(bx0, 906, "Schnitt B-B", 22, anchor="start", weight="bold")
text(bx0, 930, "waagerecht durch die Auslassachse, z = 111 · Blick nach −Z", 16, anchor="start", col="#444")
dz = AZ - OUT_Z                                  # 26,5 Abstand Schnittebene zur Achse
hw = lambda r: math.sqrt(max(r * r - dz * dz, 0.0))   # halbe Sehnenbreite
HO, HI = hw(R_OUT), hw(R_IN)                     # 134,9 / 129,8
HB, HR = hw(R_OPEN), hw(R_POCKET)                # 100,6 / 117,6
HL, HF, HH = hw(R_LID), hw(FAN_R), hw(HUB_HX)    # 117,0 / 91,2 / 24,0
print("B-B Sehnen:", round(HO,1), round(HI,1), round(HB,1), round(HR,1), round(HL,1))

def band(y1, y2, x1, x2, hg=6):
    poly([PB(y1, x1), PB(y2, x1), PB(y2, x2), PB(y1, x2)], hgap=hg, **HP)

band(0, WALL, AX - HO, OUT_X - HOLE_D / 2)                   # Rueckwand unten (Loch 160 voll)
band(0, WALL, OUT_X + HOLE_D / 2, AX + HO)                   # Rueckwand oben
band(WALL, CONE_Y0, HI, HO)                                  # Rohr
band(CONE_Y0, RING_Y0, HB, HO)                               # Kegel + Ring
band(RING_Y0, POCKET_Y, HB, HO)                              # Ring auf Bohrung
band(POCKET_Y, DP, HR, HO)                                   # Ring auf Vertiefung
band(LID_Y0, LID_Y1, 0, HL)                                  # Deckel
for sgn in (-1, 1):                                          # Stutzen: Schuerze + Luftrohr + Boden
    pts = [(-ST_LEN, ST_BORE / 2), (-ST_LEN, ST_OD / 2), (0.0, ST_OD / 2), (0.0, SK_D / 2),
           (TELLER_T, SK_D / 2), (TELLER_T, ST_BORE / 2)]
    poly([PB(y, OUT_X + sgn * r) for y, r in pts], hgap=5, **HP)
poly([PB(-ST_LEN, OUT_X - CB_OD / 2), PB(0, OUT_X - CB_OD / 2), PB(0, OUT_X + CB_OD / 2),
      PB(-ST_LEN, OUT_X + CB_OD / 2)], dash=HID, col=GRAY)   # Kabelrohr (64 unter der Ebene)
poly([PB(-ST_LEN, OUT_X - CB_ID / 2), PB(0, OUT_X - CB_ID / 2), PB(0, OUT_X + CB_ID / 2),
      PB(-ST_LEN, OUT_X + CB_ID / 2)], dash=HID, col=GRAY)
band(PLATE_Y0, PLATE_Y1, 0, HH)                              # Platte (Nabe)
poly([PB(PLATE_Y0, 0), PB(PLATE_Y1, 0), PB(PLATE_Y1, HH), PB(PLATE_Y0, HH)], w=0, fill="#fff")
band(PLATE_Y0, PLATE_Y1, 0, HH)
poly([PB(FAN_Y0, -HF), PB(FAN_Y1, -HF), PB(FAN_Y1, HF), PB(FAN_Y0, HF)], dash=HID, col=GRAY)
_b_c = SCNR_CORNER - dz
poly([PB(SCNR_Y0, SCNR_CX - _b_c), PB(PLATE_Y0, SCNR_CX - _b_c),
      PB(PLATE_Y0, SCNR_CX + _b_c), PB(SCNR_Y0, SCNR_CX + _b_c)], dash=HID, col=GRAY)
# Deckelschraube bei 330 Grad (x = 137,5 - 98,3)
xs = AX - SCR_R * math.cos(math.radians(30))
poly([PB(LID_Y0, xs - INS_D / 2), PB(LID_Y1, xs - INS_D / 2), PB(LID_Y1, xs + INS_D / 2),
      PB(LID_Y0, xs + INS_D / 2)], w=0, fill="#fff")
vdim(PB(0, OUT_X - ST_BORE / 2)[1], PB(0, OUT_X + ST_BORE / 2)[1], bx0 - 104, "Ø112", size=FSS)
vdim(PB(0, OUT_X - ST_OD / 2)[1], PB(0, OUT_X + ST_OD / 2)[1], bx0 - 136, "Ø118", size=FSS)
vdim(PB(0, OUT_X - SK_D / 2)[1], PB(0, OUT_X + SK_D / 2)[1], bx0 - 168, "Ø158", size=FSS)
vdim(PB(0, OUT_X - HOLE_D / 2)[1], PB(0, OUT_X + HOLE_D / 2)[1], PB(DP, 0)[0] + 52, "Ø164", size=FSS)
hdim(PB(-ST_LEN, 0)[0], PB(0, 0)[0], by0 + 56, "45", size=FSS)
hdim(PB(0, 0)[0], PB(TELLER_T, 0)[0], by0 + 86, "3", size=FSS, small=True)
# Hilfslinien der Sehnen
for xx in (HO, HI, HB, HR):
    for sgn in (-1, 1):
        line(*PB(0, sgn * xx), *PB(DP, sgn * xx), w=0.7,
             dash='stroke-dasharray="4,8"', col=MID)
text(bx0, by0 + 186, "Schnittebene z = 111 liegt 26,5 neben der Achse: die Wand erscheint als 5 breiter Streifen,",
     FSS, anchor="start", col=GRAY)
text(bx0, by0 + 206, "der Ring am Frontende als kompakter Block, die Kammer dazwischen als Hohlraum.", FSS,
     anchor="start", col=GRAY)

# ================================================================ Tabelle
tx, ty = 1790, 620
text(tx, ty - 22, "Maße und Lagen", 22, anchor="start", weight="bold")
rows = [
    ("Gehäuse", "Ø275 × 175", "Wand 5 · Kammer Ø265 · Frontring 15,5"),
    ("Frontfillet", "r12", "Aussenkante vorn, Übergang in die Frontfläche"),
    ("Deckel", "Ø248 × 6", "0,5 versenkt · Einlass Ø147 · Dichtung 1"),
    ("Deckelschrauben", "3× M3 auf Ø240", "90/210/330° · Einsatz Ø4,4 bei r120 · 1,8/2,3 Fleisch"),
    ("Auflagering", "8,5 breit", "r116…124,5 · Einsatz 5 tief, 3 Fleisch"),
    ("Öffnung", "Ø232", "Seestern r114 geht mit 2 mm Spalt durch"),
    ("Kegel", "45°, 143…159,5", "ohne Stütze druckbar · 179 cm³"),
    ("Bautiefe", "175", "5+80+8+3+68,5+3+1+6+0,5"),
    ("Lüfter", "Ø190 × 68,5", "Achse 137,5/137,5 · BC58 · 4× M4"),
    ("Platte", "Nabe 60×76", "Oberteil gefüllt (Augen + SCNR-Lasche, Geraden) · Keil · Lasche · 115 cm³"),
    ("Platte-Kanten", "r10 / r5 / r3", "Nabenecke r10 · Oberteil an Nabe r5 · Lasche an Keilflanke r3"),
    ("Beine", "oval → Ø9", "3 Beine · 270°: 10×24 (9,75 tiefer) · schräge 13×18 an der Wand · 80 hoch"),
    ("SCNR5", "120 × 120 × 55", "45° gedreht · Mitte x 177,5 (40 links in der Raumansicht) · M3 bei z ±68"),
    ("Auslass", "Achse 105 / 164", "Teller Ø158 × 3 · Ø112 um das 100er-Rohr"),
    ("Auslassloch", "Ø164", "Teller 158 · 3 mm Spalt · Rohre 45 in der Wand"),
    ("Silikonspalt", "3 mm rundum", "Teller Ø158 zu Loch Ø164, von innen verfüllen"),
    ("Kabelrohr", "Ø11 / Ø15", "64 unter Auslass · 2,5 gemeinsame Wand"),
    ("Lüfterspalt", "37,5 rundum", "19 % von D (Wand zu Laufrad)"),
]
for i, r in enumerate(rows):
    yy = ty + 6 + i * 24
    text(tx, yy, r[0], 17, anchor="start")
    text(tx + 190, yy, r[1], 17, anchor="start")
    text(tx + 400, yy, r[2], 13, anchor="start", col="#444")
    line(tx, yy + 9, tx + 950, yy + 9, w=0.8, col="#dddddd")
line(tx, ty - 2, tx + 950, ty - 2, w=1.4)
text(tx, ty + 462, "Wandseite: 105 von der rechten Gehäusekante, 164 von der Oberkante (Raumansicht).",
     15, anchor="start", col=GRAY)
text(tx, ty + 486, "Drucklage: Wandseite unten, offene Front oben — kein Dach, nur der 45°-Kegel.", 15,
     anchor="start", col=GRAY)

add("</svg>")
open("/home/ubuntu/3d-print-misc/badlueftung-r2e190/zeichnung_v53.svg", "w").write("\n".join(out))
print("SVG ok")
