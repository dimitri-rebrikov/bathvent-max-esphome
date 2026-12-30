
#!/usr/bin/env python3
"""Bemaßte Skizze badlueftung_v3 Container (CAD-Masse, y = Tiefe ab Wand)."""
import math
from PIL import Image, ImageDraw, ImageFont

W, H = 2200, 1700
img = Image.new("RGB", (W, H), "white")
d = ImageDraw.Draw(img)
F = lambda s: ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", s)
FB = lambda s: ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", s)
f15, f17, fb20, fb24 = F(16), F(18), FB(21), FB(25)
BLACK, DIM, BLUE, RED, GREEN, GRAY = (20, 20, 20), (0, 90, 170), (20, 60, 180), (190, 30, 30), (0, 110, 60), (120, 120, 120)

def hdim(x0, x1, y, text, col=DIM, fs=f15):
    d.line([(x0, y), (x1, y)], fill=col, width=2)
    for xx in (x0, x1):
        d.line([(xx, y - 8), (xx, y + 8)], fill=col, width=2)
    tw = d.textlength(text, font=fs)
    d.text(((x0 + x1) / 2 - tw / 2, y - 24), text, fill=col, font=fs)

def vdim(x, y0, y1, text, col=DIM, fs=f15):
    d.line([(x, y0), (x, y1)], fill=col, width=2)
    for yy in (y0, y1):
        d.line([(x - 8, yy), (x + 8, yy)], fill=col, width=2)
    tw = d.textlength(text, font=fs)
    d.text((x + 10, (y0 + y1) / 2 - 10), text, fill=col, font=fs)

def ext(x0, y0, x1, y1, col=GRAY):
    d.line([(x0, y0), (x1, y1)], fill=col, width=1)

# ================================================================ VORDERANSICHT (x, z)
S = 4.2
OX, OZ = 230, 170
P = lambda x, z: (OX + (x - 210) * S, OZ + (220 - z) * S)

def xl(z):
    xm = 210.0
    if z < 11.0:
        xm = 216 - math.sqrt(max(0, 36 - (11 - z) ** 2))
    elif z > 214.0:
        xm = 216 - math.sqrt(max(0, 36 - (z - 214) ** 2))
    arc = 115 + math.sqrt(max(0, 115 ** 2 - (z - 115) ** 2))
    return max(xm, arc) if abs(z - 115) < 64.807 else xm

def xr(z):
    if z < 30.0:
        return 250 + math.sqrt(max(0, 625 - (30 - z) ** 2))
    if z > 195.0:
        return 250 + math.sqrt(max(0, 625 - (z - 195) ** 2))
    return 275.0

zs = [5, 7, 9, 11, 50.19] + [50.19 + (179.81 - 50.19) * k / 30 for k in range(1, 30)] + [179.81, 190, 205, 214, 217, 220]
outline = [(xl(z), z) for z in zs] + [(xr(z), z) for z in [220, 218, 215, 210, 203, 195, 115, 30, 25, 18, 12, 8, 6, 5]]
d.line([P(*p) for p in outline], fill=BLACK, width=4)

def xl_in(z):
    if abs(z - 115) < 57.0:
        return max(213.0, 118 + math.sqrt(max(0, 115 ** 2 - (z - 115) ** 2)))
    return 213.0
zin = [8 + k * (217 - 8) / 80 for k in range(81)]
d.line([P(xl_in(z), z) for z in zin], fill=GRAY, width=1)
d.line([P(272, 8), P(272, 217)], fill=GRAY, width=1)
d.line([P(213, 8), P(272, 8)], fill=GRAY, width=1)
d.line([P(213, 217), P(272, 217)], fill=GRAY, width=1)

# Luefterachse + Muldenbogen
d.line([P(115, 5), P(115, 220)], fill=GRAY, width=1)
d.line([P(210, 115), P(285, 115)], fill=GRAY, width=1)
d.text((P(116, 218)[0] + 6, P(116, 218)[1] + 20), "Luefterachse (115|115)", fill=GRAY, font=f15)

# Eck-Vorsprunge
for (p0, p1) in [((213, 16), (231, 34)), ((213, 199), (231, 217)), ((254, 8), (272, 26)), ((254, 199), (272, 217))]:
    d.rectangle([P(*p0)[0], P(*p1)[1], P(*p1)[0], P(*p0)[1]], outline=GREEN, width=2)
for label, (sx_, sz_) in zip(["A", "B", "C", "D"], [(219, 22), (219, 211), (266, 14), (266, 211)]):
    c = P(sx_, sz_)
    d.ellipse([c[0] - 5, c[1] - 5, c[0] + 5, c[1] + 5], outline=GREEN, width=2)
    d.text((c[0] + 8, c[1] - 9), f"{label} {sx_}|{sz_}", fill=GREEN, font=f15)
# Rueckwand-Schrauben
for (sx_, sz_) in ((242.5, 13), (242.5, 212)):
    c = P(sx_, sz_)
    d.ellipse([c[0] - 6, c[1] - 6, c[0] + 6, c[1] + 6], outline=RED, width=2)
d.text((P(236, 26)[0] - 125, P(236, 26)[1] + 4), "M3 Senkkopf\n(Podest)", fill=RED, font=f15)
# Kabelloecher
for (zc, dd) in ((196, 11), (165, 6)):
    xw = xl(zc) if 50 < zc < 180 else 210.0
    c = P(xw + 1.5, zc)
    d.ellipse([c[0] - dd * S / 2, c[1] - dd * S / 2, c[0] + dd * S / 2, c[1] + dd * S / 2], outline=BLUE, width=2)
d.text((P(208, 197)[0] - 155, P(208, 197)[1] - 46), "Kabel D11 (y=22, z=196)", fill=BLUE, font=f15)
d.text((P(215, 162)[0] - 60, P(215, 162)[1] - 62), "Kabel D6 (y=19, z=165)\nim Muldenbereich", fill=BLUE, font=f15)
# AHT-Kasten Frontansicht
d.rectangle([P(190, 5)[0], P(190, 16)[1], P(211, 5)[0], P(211, 16)[1]], outline=BLACK, width=2)
d.text((P(190, 5)[0] + 40, P(190, 5)[1] + 22), "AHT-Kasten (x 190..211, z 5..16)", fill=BLACK, font=f15)

# Masse
ext(OX, P(210, 220)[1], OX, OZ - 78)
hdim(P(210, 220)[0], P(275, 220)[0], OZ - 78, "65")
vdim(OX - 62, P(210, 220)[1], P(210, 5)[1], "215 (z 5..220)")
ext(P(275, 220)[0] + 0, P(275, 220)[1], P(275, 220)[0] + 55, OZ - 78)
vdim(P(275, 220)[0] + 92, P(275, 220)[1], P(275, 5)[1], "3")
d.text((P(275, 220)[0] + 60, P(275, 220)[1] - 95), "Wand 3\nDeckel 3\n(y 70..73)", fill=DIM, font=f15)
d.text((P(238, 168)[0], P(238, 168)[1]), "Mulde r 115 um (115|115):\n= 20 mm Abstand zum Luefter,\ndurchgehend y 9..72 (kein Boden)", fill=RED, font=f15)
d.line([P(224, 152), P(222, 160)], fill=RED, width=1)
d.text((P(222, 60)[0], P(222, 60)[1]), "Wand 3", fill=DIM, font=f15)
d.text((OX - 30, OZ - 150), "VORDERANSICHT (x Breite, z Hoehe)", fill=BLACK, font=fb20)

# ================================================================ SEITENANSICHT (y, z)
S2 = 4.2
OX2, OZ2 = 700, 170
Q = lambda y, z: (OX2 + (y - 10) * S2, OZ2 + (220 - z) * S2)
d.line([Q(10, 5), Q(10, 220), Q(70, 220), Q(70, 73), Q(73, 73), Q(73, 5), Q(10, 5)], fill=BLACK, width=4)
d.line([Q(70, 5), Q(70, 220)], fill=RED, width=2)
d.text((Q(71.2, 205)[0], Q(71.2, 205)[1] + 10), "Deckel\n3 dick", fill=RED, font=f15)
tent_out = [(10, 5), (25, 5), (30.5, 10.5), (25, 16), (10, 16)]
tent_in = [(12.5, 7.7), (24, 7.7), (26.6, 10.4), (23.3, 14.3), (12.5, 14.3)]
d.line([Q(y, z) for y, z in tent_out + [tent_out[0]]], fill=BLACK, width=3)
d.line([Q(y, z) for y, z in tent_in + [tent_in[0]]], fill=GREEN, width=2)
d.text((Q(24, 24)[0] + 10, Q(24, 24)[1]), "AHT-Kasten: Zeltdach 45 Grad\nbis y=30,5 (Druckrichtung +y)", fill=GREEN, font=f15)
hdim(Q(10, 220)[0], Q(70, 220)[0], OZ2 - 78, "Tiefe 60 (y 10..70)")
vdim(OX2 - 45, OZ2, Q(10, 5)[1], "215")
hdim(Q(10, 5)[0], Q(30.5, 5)[0], Q(10, 5)[1] + 55, "20,5", col=GREEN)
hdim(Q(70, 5)[0], Q(73, 5)[0], Q(70, 5)[1] + 95, "3", col=RED)
d.text((OX2 - 30, OZ2 - 150), "SEITENANSICHT (y Tiefe, z Hoehe)", fill=BLACK, font=fb20)

# ================================================================ DRAUFSICHT (x, y)
S3 = 4.2
OX3, OY3 = 1240, 200
T = lambda x, y: (OX3 + (x - 210) * S3, OY3 + (y - 10) * S3)
d.rectangle([T(210, 10)[0], T(210, 10)[1], T(275, 73)[0], T(275, 73)[1]], outline=BLACK, width=3)
d.rectangle([T(210, 70)[0], T(210, 73)[1], T(275, 70)[0], T(275, 73)[1]], outline=RED, width=1)
d.rectangle([T(213, 13)[0], T(213, 13)[1], T(272, 65)[0], T(272, 65)[1]], outline=GRAY, width=1)
d.rectangle([T(190, 10)[0], T(190, 10)[1], T(210, 30.5)[0], T(210, 30.5)[1]], outline=BLACK, width=2)
d.text((T(190, 32)[0] - 20, T(190, 32)[1] + 14), "AHT-Kasten\n20 lang", fill=BLACK, font=f15)
d.text((T(215, 44)[0], T(215, 44)[1]), "Mulde durchgehend (y 10..70)", fill=RED, font=f15)
hdim(T(210, 73)[0], T(275, 73)[0], OY3 - 78, "65")
ext(T(213, 10)[0], T(213, 10)[1], OX3 - 62, OY3 - 80)
vdim(OX3 - 62, T(213, 10)[1], T(213, 73)[1], "60 + 3")
d.text((OX3 - 30, OY3 - 150), "DRAUFSICHT (x Breite, y Tiefe)", fill=BLACK, font=fb20)
# Deckelschrauben in Draufsicht
for sx_, sz_ in [(219, 22), (219, 211), (266, 14), (266, 211)]:
    pass

# ================================================================ Textblock
tx, ty = 60, 1185
lines = [
    ("Container v3 - alle Masse mm, CAD-Koordinaten (y = Tiefe ab Wand; Raumansicht: x gespiegelt)", fb24, BLACK),
    ("Aussen 65 breit (x 210..275) x 215 hoch (z 5..220) x 60 tief (y 10..70) + Deckel 3 (y 70..73); Waende/Rueckwand 3.", f17, BLACK),
    ("Hoehe 215 = 5 mm kuerzer als die Innenkante des Deckelrahmens im Gehaeuse (z 225) -> von oben vertikal einsetzbar, danach links verschrauben.", f17, BLACK),
    ("Mulde: Scheibe r 115 um die Luefterachse (115|115), durchgehend y 9..72 (kein Boden), Wand 3 folgt dem Bogen (20 mm Abstand).", f17, BLACK),
    ("4 Eck-Vorsprunge 18 x 18, y 10..70, 0,5 in die Wand, nie ueber die Aussenwand; Front y=70 buendig = Deckelauflage.", f17, BLACK),
    ("Deckel: Platte auf der Frontkante, 4x M3 Senkkopf (D3,4 / Senkung D6,6) in Einsatz D4,4x5 bei (x|z):  A 219|22 (ueber AHT-Tuer), B 219|211, C 266|14, D 266|211.", f17, BLACK),
    ("Container am Gehaeuse: 2x M3 Senkkopf durch die Rueckwand bei 242,5|13 und 242,5|212 -> 2 laengliche Podeste im Gehaeuse, 65 x 14 x 5 (volle Containerbreite), Einsatz mittig.", f17, BLACK),
    ("Kabel: D11 bei y=22/z=196 (oben), D6 bei y=19/z=165 (im Muldenbereich, damit nichts an den Kreuzbeinen stoert).", f17, BLACK),
    ("AHT-Kasten (Teil des Containers): x 190..211, z 5..16, Zeltdach 45 Grad bis y=30,5; innen 18 x 11 x ca. 10..13; Fenster in der rechten Wand (z 8..14).", f17, BLACK),
    ("   Breakout 16,5 x 10,5 liegt flach, Kontakte nach hinten (+x), Sensor voraus (-x), wird von innen reingeschoben; Lueftungsloecher D2 in Dach, Waenden und Stirnwand.", f17, BLACK),
    ("Druck: liegend auf der Rueckwand (y=10 auf dem Bett, +y = Druckrichtung): Waende/Nocken senkrecht, Zeltdach 45 Grad -> keine Stuetzen.", f17, BLACK),
]
for i, (t, fo, c) in enumerate(lines):
    d.text((tx, ty + i * 32), t, fill=c, font=fo)

img.save("zeichnung_v3.png")
print("zeichnung_v3.png", img.size)
