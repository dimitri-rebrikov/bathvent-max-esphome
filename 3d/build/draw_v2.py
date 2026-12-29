#!/usr/bin/env python3
"""badlueftung_v2: Zeichnungsblatt (Draufsicht Raumseite + Tiefenkette)."""
import math
from PIL import Image, ImageDraw, ImageFont

import os as _os
BASE = _os.path.dirname(_os.path.abspath(__file__))
if _os.path.basename(BASE) == "build":
    BASE = _os.path.dirname(BASE)
F = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
f14, f16, f20, f26 = (ImageFont.truetype(F, n) for n in (14, 16, 20, 26))
fb20 = ImageFont.truetype(FB, 20)
fb26 = ImageFont.truetype(FB, 26)

# --- Masse (wie build_v2.py) ---
IW, IH, WALL = 280.0, 230.0, 5.0
R_IN, R_OUT, R_MOUTH = 25.0, 30.0, 15.0
FX, FZ, FAN_D = 165.0, 115.0, 190.0
OX, OZ, HOLE_D = 185.0, 95.0, 170.0
PL_X0, PL_X1, PL_Z0, PL_Z1 = 5.0, 70.0, 5.0, 225.0
PL_R_WALL, PL_R_FREE = 25.0, 6.0     # linke (Wand-) Ecken r25, rechte r6
LEGS = [(90.75, 189.25), (239.25, 189.25), (90.75, 40.75), (256.92, 23.08)]
LEGD = [105.0, 105.0, 105.0, 130.0]
EYE_R = 12.5
LIDSCR = [(10.86, 10.86), (269.14, 10.86), (269.14, 219.14), (10.86, 219.14)]
PLSCR = [(59.0, 13.0), (59.0, 217.0), (10.0, 115.0)]   # 3 Schrauben WIE GEDRUCKT (Gehaeuse 28.12.)
D = 110.0

W, H = 2100, 1520
img = Image.new("RGB", (W, H), "white")
d = ImageDraw.Draw(img)
S = 3.0
X0, Y0 = 150, 190


def P(x, z):
    # Zeichnung in Raumansicht-Koordinaten: x von links, z von unten (0..230 innen)
    return X0 + (x + WALL) * S, Y0 + (IH + WALL - z) * S


def rrect(x0, z0, x1, z1, r, **kw):
    a, b = P(x0, z1)
    c, e = P(x1, z0)
    x0p, x1p = sorted((a, c))
    y0p, y1p = sorted((b, e))
    d.rounded_rectangle([x0p, y0p, x1p, y1p], radius=r * S, **kw)


def circle(cx, cz, dia, **kw):
    a, b = P(cx - dia / 2, cz + dia / 2)
    c, e = P(cx + dia / 2, cz - dia / 2)
    x0p, x1p = sorted((a, c))
    y0p, y1p = sorted((b, e))
    d.ellipse([x0p, y0p, x1p, y1p], **kw)


def cross_pt(cx, cz, r=6):
    a, b = P(cx - r, cz + r)
    c, e = P(cx + r, cz - r)
    d.line([a, (a + c) / 2, (b + e) / 2], fill="black") if False else None
    d.line([((a + c) / 2, b), ((a + c) / 2, e)], fill="black", width=1)
    d.line([(a, (b + e) / 2), (c, (b + e) / 2)], fill="black", width=1)


def arrow(x, y, ang, L=9, col="black"):
    for da in (2.6, -2.6):
        d.line([(x, y), (x + L * math.cos(ang + da), y + L * math.sin(ang + da))], fill=col, width=1)


def dim_h(x0, x1, z, txt, up=True):
    a = P(x0, z)
    b = P(x1, z)
    yy = a[1]
    if a[0] > b[0]:
        a, b = b, a
    d.line([a, b], fill="#1a4f9c", width=1)
    arrow(a[0], yy, math.pi)
    arrow(b[0], yy, 0.0)
    t = d.textlength(txt, font=f20)
    ty = yy - 24 if up else yy + 6
    d.rectangle([(a[0] + b[0]) / 2 - t / 2 - 4, ty, (a[0] + b[0]) / 2 + t / 2 + 4, ty + 22], fill="white")
    d.text(((a[0] + b[0]) / 2 - t / 2, ty), txt, fill="#1a4f9c", font=f20)


def dim_v(z0, z1, x, txt, left=True):
    a = P(x, z1)
    b = P(x, z0)
    if a[1] > b[1]:
        a, b = b, a
    xx = a[0]
    d.line([a, b], fill="#1a4f9c", width=1)
    arrow(xx, a[1], math.pi / 2)
    arrow(xx, b[1], -math.pi / 2)
    t = d.textlength(txt, font=f20)
    tx = xx - t - 12 if left else xx + 12
    d.rectangle([tx - 3, (a[1] + b[1]) / 2 - 12, tx + t + 3, (a[1] + b[1]) / 2 + 12], fill="white")
    d.text((tx, (a[1] + b[1]) / 2 - 12), txt, fill="#1a4f9c", font=f20)


def leader(px, pz, tx, ty, txt, font=None, col="black"):
    font = font or f16
    a = P(px, pz)
    d.line([a, (tx, ty)], fill=col, width=1)
    d.ellipse([a[0] - 3, a[1] - 3, a[0] + 3, a[1] + 3], outline=col)
    w = d.textlength(txt, font=font)
    d.text((tx + (6 if tx >= a[0] else -w - 6), ty - 10), txt, fill=col, font=font)


# ---- Rahmen ----
d.text((60, 40), "badlueftung_v2  -  Gehaeuse 290 x 240 x 110, Wand 5, innen 280 x 230",
       fill="black", font=fb26)
d.text((60, 74), "Draufsicht Raumseite (Deckel abgenommen), Masse in mm  -  Stand 28.12.2026",
       fill="black", font=f16)
# Ausschnitt: Aussehen wie CAD-Raumseite: von aussen (y+) nach innen gesehen,
# d.h. x laeuft hier von links nach rechts wie von der Raumseite gesehen.
# Gezeichnet wird in CAD-Koordinaten (x=0 innen links, z=0 innen unten).

rrect(-WALL, -WALL, IW + WALL, IH + WALL, R_OUT, outline="black", width=3)
rrect(0, 0, IW, IH, R_IN, outline="black", width=2)
rrect(10, 10, IW - 10, IH - 10, R_MOUTH, outline="#888888", width=1)
circle(FX, FZ, FAN_D, outline="#c00000", width=3)
circle(FX, FZ, 127.0, outline="#c00000", width=1)     # Einlassstutzen aussen
circle(FX, FZ, 123.0, outline="#c00000", width=1)     # Stutzenbohrung
circle(OX, OZ, HOLE_D, outline="#0a7a2f", width=3)
# Platte: Wandseite (Raum-links) r25, freie Seite r6
_pp = []
for (x0p, z0p, w_, h_, rr0, rr1) in [(PL_X0, PL_Z0, PL_X1 - PL_X0, PL_Z1 - PL_Z0, PL_R_WALL, PL_R_FREE)]:
    _pp = []
    def _arc_pts(cx, cz, r, a0, a1, n=16):
        return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * k / n)),
                 cz + r * math.sin(math.radians(a0 + (a1 - a0) * k / n))) for k in range(n + 1)]
    _pp += [(x0p + rr0, z0p)]
    _pp += [(x0p + w_ - rr1, z0p)]
    _pp += _arc_pts(x0p + w_ - rr1, z0p + rr1, rr1, -90, 0)
    _pp += [(x0p + w_, z0p + h_ - rr1)]
    _pp += _arc_pts(x0p + w_ - rr1, z0p + h_ - rr1, rr1, 0, 90)
    _pp += [(x0p + rr0, z0p + h_)]
    _pp += _arc_pts(x0p + rr0, z0p + h_ - rr0, rr0, 90, 180)
    _pp += [(x0p, z0p + rr0)]
    _pp += _arc_pts(x0p + rr0, z0p + rr0, rr0, 180, 270)
    d.line([P(px_, pz_) for px_, pz_ in _pp + [_pp[0]]], fill="#1a4f9c", width=2)
for sx, sz in PLSCR:
    circle(sx, sz, 3.4, outline="#1a4f9c", width=2)
# kein Lochraster mehr: Boden und Wand sind voll und werden selbst gebohrt
# senkrechte Wand (Seitenwand) an der Wandseite: Streifen x 5..10 (Raumansicht)
_ua = math.degrees(math.acos((PL_X0 + 5.0 - (PL_X0 + PL_R_WALL)) / PL_R_WALL))  # 36,87
_u = []
for k in range(17):
    _a = math.radians(180.0 + _ua * k / 16.0)
    _u.append((PL_X0 + PL_R_WALL + PL_R_WALL * math.cos(_a), PL_Z0 + PL_R_WALL + PL_R_WALL * math.sin(_a)))
for k in range(17):
    _a = math.radians(180.0 - _ua + _ua * k / 16.0)
    _u.append((PL_X0 + PL_R_WALL + PL_R_WALL * math.cos(_a), PL_Z1 - PL_R_WALL + PL_R_WALL * math.sin(_a)))
d.line([P(px_, pz_) for px_, pz_ in _u], fill="#0b6b2e", width=3)
d.line([P(PL_X0 + 5.0, PL_Z0 + 15.0), P(PL_X0 + 5.0, PL_Z1 - 15.0)], fill="#0b6b2e", width=3)
# Wand laeuft 20 mm um beide Ecken (kurze Kanten)
d.line([P(PL_X0 + 2.5, PL_Z0 + 2.5), P(PL_X0 + 24.0, PL_Z0 + 2.5)], fill="#0b6b2e", width=3)
d.line([P(PL_X0 + 2.5, PL_Z1 - 2.5), P(PL_X0 + 24.0, PL_Z1 - 2.5)], fill="#0b6b2e", width=3)
# Fenster ueber der mittleren Schraube
d.line([P(PL_X0 + 5.0, 115.0 - 7.0), P(PL_X0 + 5.0, 115.0 + 7.0)], fill="white", width=5)
for lx, lz in LEGS:
    circle(lx, lz, 14.0, outline="black", width=2)
    circle(lx, lz, 25.0, outline="#555555", width=1)
    cross_pt(lx, lz)
# Kreuz: Arme als Linien von der Mitte (165,115) zu den Augen
for (lx, lz) in LEGS:
    a = P(FX, FZ)
    b = P(lx, lz)
    d.line([a, b], fill="#c00000", width=1)
rrect(FX - 35, FZ - 35, FX + 35, FZ + 35, 3, outline="#c00000", width=1)
for sx, sz in LIDSCR:
    circle(sx, sz, 4.4, outline="#7a3f00", width=2)
# Mittelpunkt Fan
a = P(FX, FZ)
d.line([(a[0] - 14, a[1]), (a[0] + 14, a[1])], fill="#c00000", width=1)
d.line([(a[0], a[1] - 14), (a[0], a[1] + 14)], fill="#c00000", width=1)

# ---- Masse ----
dim_h(-WALL, IW + WALL, IH + WALL + 13, "290")
dim_h(0, IW, -WALL - 13, "280")
dim_v(-WALL, IH + WALL, IW + WALL + 16, "240", left=False)
dim_v(0, IH, -WALL - 16, "230")
dim_h(FX, IW, IH + 6, "115", up=True)          # Achse -> rechte Innenwand
dim_h(FX, 95, 0 - 0, "115", up=False) if False else None
dim_v(FZ, IH, FX, "115", left=False)           # Achse -> obere Innenwand
dim_h(OX, IW, OZ - 0, "95", up=False)          # Oeffnung -> rechte Wand
dim_v(0, OZ, OX, "95", left=False)             # Oeffnung -> untere Wand
dim_h(PL_X0, PL_X1, PL_Z1 + 12, "65")
dim_v(PL_Z0, PL_Z1, PL_X0 - 14, "220", left=False)
dim_h(0, LEGS[0][0], LEGS[0][1] + 20, "r105", up=True)

leader(FX + FAN_D / 2 * math.cos(0.6), FZ + FAN_D / 2 * math.sin(0.6), 1000, 470,
       "Luefter D190 (Achse 165/115, 115 von rechts und oben)", col="#c00000")
leader(OX + HOLE_D / 2 * math.cos(-0.5), OZ + HOLE_D / 2 * math.sin(-0.5), 1080, 800,
       "Stutzenloch D170 (Achse 185/95, 95 von rechts und unten)", col="#0a7a2f")
leader(PL_X1 - 10, PL_Z1 - 20, 1080, 240, "Elektronikplatte 65 x 220 x 5", col="#1a4f9c")
leader(LEGS[1][0] + 8, LEGS[1][1] - 4, 1080, 330, "Bein D25 x 20, Auge r105 (3x) / r130", col="black")
leader(LIDSCR[2][0] - 2, LIDSCR[2][1] - 2, 1080, 1040, "Deckelschraube M3 Senkkopf, 90 Grad D6,6 (Diagonale, r20)",
       col="#7a3f00")
d.text((1080, 1064), "Deckel: Einlassstutzen D127 (Bohrung D123), 15 tief ab Aussenflaeche,",
       fill="#c00000", font=f16)
d.text((1080, 1088), "  Auslasskante innen r1,5 / aussen scharf; Ansaugkante aussen r1,5; Deckelrand r1",
       fill="#c00000", font=f16)
d.text((1080, 1112), "grau gestrichelt: Mund 260 x 210 r15", fill="#666666", font=f16)
d.text((1080, 1138), "Kreuz: Mittelplatte 70 x 70, Arme 25 breit x 5 dick,", fill="#c00000", font=f16)
d.text((1080, 1162), "  4x M4 auf BC 58, 4x M3 (beide nicht versenkt), Podeste D14 x 3", fill="#c00000", font=f16)
d.text((1080, 1186), "  Kehlen an den 8 Uebergaengen Arm/Mittelplatte r6", fill="#c00000", font=f16)
d.text((1080, 1214), "Dichtung (TPU): Ring 279,8 x 229,8 x 1,05 (0,25 + 4x0,20), innen 260,6 x 210,6 r15,3,", fill="#0b6b2e", font=f16)
d.text((1080, 1238), "  4x Loch D3,6 auf den Deckelschrauben; liegt auf dem Ring, Deckel 0,43 versenkt", fill="#0b6b2e", font=f16)
d.text((1080, 1280), "Elektronikplatte: 65 x 220 x 5, 5 mm von der Wand, 3x M3 Senkkopf wie gedrucktes Gehaeuse,", fill="#1a4f9c", font=f16)
d.text((1080, 1304), "  Seitenwand 5 dick, 5 von der Wand, 55 hoch (y 15..70), laeuft beidseitig 20 mm um die Ecke,", fill="#1a4f9c", font=f16)
d.text((1080, 1328), "  Fenster 14 mm ueber der mittleren Schraube; Boden und Wand OHNE Raster", fill="#1a4f9c", font=f16)
d.text((1080, 1352), "  (Löcher werden nach Bedarf selbst gebohrt: D4,2 passt M3-Einsatz, M4-Mutter, Kabelbinder)", fill="#1a4f9c", font=f16)

# ---- Tiefenkette ----
BX, BY, BS = 150, 1070, 7.0
d.text((60, 1000), "Tiefenaufbau (y = 0 Wand aussen, y = 110 Deckelfront), Masse in mm",
       fill="black", font=fb20)
layers = [(0, 5, "Rueckwand 5", "#e8e8e8"), (5, 25, "Beine 20", "#dfe9f7"),
          (25, 30, "Kreuz 5", "#f7e2df"), (30, 33, "Podeste 3", "#f7e2df"),
          (33, 101.5, "Luefter 68,5", "#f2f2f2"), (101.5, 104.5, "Spalt 3", "#ffffff"),
          (104.5, 105.57, "Dichtung 1,05", "#fff3c4"), (105.57, 109.57, "Deckel 4", "#dfe9f7"),
          (109.57, 110, "0,43", "#ffffff")]
_row = 0
for y0, y1, nm, col in layers:
    d.rectangle([BX + y0 * BS, BY, BX + y1 * BS, BY + 70], fill=col, outline="black")
    wpx = (y1 - y0) * BS
    tw = d.textlength(nm, font=f16)
    if wpx >= tw + 4:
        d.text((BX + y0 * BS + 3, BY + 76), nm, fill="black", font=f16)
    else:
        cx0 = BX + (y0 + y1) / 2.0 * BS
        ty = BY - 22 - 22 * (_row % 2)
        d.line([(cx0, BY), (cx0, ty + 18)], fill="black", width=1)
        d.text((cx0 - tw / 2, ty), nm, fill="black", font=f16)
        _row += 1
# Kettenmasse
yy = BY + 130
d.line([(BX, yy), (BX + D * BS, yy)], fill="#1a4f9c", width=1)
for y0 in (0, 5, 25, 30, 33, 101.5, 104.5, 105.5, 109.5, 110):
    d.line([(BX + y0 * BS, yy - 6), (BX + y0 * BS, yy + 6)], fill="#1a4f9c", width=1)
d.text((BX, yy + 12), "0  5        25  30  33                                  101,5 104,5 105,57 109,57 110",
       fill="#1a4f9c", font=f16)
d.text((BX + D * BS + 20, BY + 24), "112", fill="#1a4f9c", font=fb26)

img.save(f"{BASE}/zeichnung_v2.png")
print("zeichnung_v2.png", img.size)