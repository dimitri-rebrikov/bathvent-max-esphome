
#!/usr/bin/env python3
"""Bemaßte Skizze badlueftung_v3 Container (CAD-Masse, y = Tiefe ab Wand) - SolidCraft 0.78.0."""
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
    d.text((x + 10, (y0 + y1) / 2 - 10), text, fill=col, font=fs)

def ext(x0, y0, x1, y1, col=GRAY):
    d.line([(x0, y0), (x1, y1)], fill=col, width=1)

# ================================================================ VORDERANSICHT (x, z)
S = 3.6
OX, OZ = 230, 170
P = lambda x, z: (OX + (x - 210) * S, OZ + (219 - z) * S)

def xl(z):
    xm = 210.0
    if z < 17.0:
        xm = 216 - math.sqrt(max(0, 36 - (17 - z) ** 2))
    elif z > 213.0:
        xm = 216 - math.sqrt(max(0, 36 - (z - 213) ** 2))
    arc = 115 + math.sqrt(max(0, 115 ** 2 - (z - 115) ** 2))
    return max(xm, arc) if abs(z - 115) < 64.807 else xm

def xr(z):
    if z < 36.0:
        return 250 + math.sqrt(max(0, 625 - (36 - z) ** 2))
    if z > 194.0:
        return 250 + math.sqrt(max(0, 625 - (z - 194) ** 2))
    return 275.0

zs = [11, 13, 15, 17, 50.19] + [50.19 + (179.81 - 50.19) * k / 30 for k in range(1, 30)] + [179.81, 190, 205, 213, 215.5, 217.5, 219]
d.line([P(*p) for p in [(xl(z), z) for z in zs] + [(xr(z), z) for z in [219, 217, 214, 209, 202, 194, 115, 36, 30, 24, 17, 14, 12, 11]]], fill=BLACK, width=4)

def xl_in(z):
    if abs(z - 115) < 57.0:
        return max(213.0, 118 + math.sqrt(max(0, 115 ** 2 - (z - 115) ** 2)))
    return 213.0
zin = [14 + k * (216 - 14) / 80 for k in range(81)]
d.line([P(xl_in(z), z) for z in zin], fill=GRAY, width=1)
d.line([P(272, 14), P(272, 216)], fill=GRAY, width=1)
d.line([P(213, 14), P(272, 14)], fill=GRAY, width=1)
d.line([P(213, 216), P(272, 216)], fill=GRAY, width=1)
d.line([P(115, 11), P(115, 219)], fill=GRAY, width=1)
d.line([P(210, 115), P(285, 115)], fill=GRAY, width=1)
d.text((P(116, 217)[0] + 6, P(116, 217)[1] + 20), "Luefterachse (115|115)", fill=GRAY, font=f15)

# runde Eck-Nocken D14 + Einsatz D4,4
for lb, (sx_, sz_, rr_) in zip("ABCD", [(216.0, 17.0, 5.9), (216.0, 213.0, 5.9), (263.44, 22.56, 5.8), (263.44, 207.44, 5.8)]):
    c = P(sx_, sz_)
    r = rr_ * S
    d.ellipse([c[0] - r, c[1] - r, c[0] + r, c[1] + r], outline=GREEN, width=2)
    rb = 2.2 * S
    d.ellipse([c[0] - rb, c[1] - rb, c[0] + rb, c[1] + rb], outline=GREEN, width=2)
    d.text((c[0] + r + 4, c[1] - 9), f"{lb} {sx_:g}|{sz_:g}", fill=GREEN, font=f15)

for (sx_, sz_) in ((242.5, 19), (242.5, 211)):
    c = P(sx_, sz_)
    d.ellipse([c[0] - 6, c[1] - 6, c[0] + 6, c[1] + 6], outline=RED, width=2)
d.text((P(236, 32)[0] - 130, P(236, 32)[1] + 4), "M3 Senkkopf (Podest)", fill=RED, font=f15)

for zc in (165, 155):
    xw = xl(zc)
    c = P(xw + 1.5, zc)
    d.ellipse([c[0] - 3 * S, c[1] - 3 * S, c[0] + 3 * S, c[1] + 3 * S], outline=BLUE, width=2)
d.text((P(222, 160)[0] - 90, P(222, 160)[1] - 78), "2x Kabel D6 (y=19, z=165 und 155)", fill=BLUE, font=f15)

# AHT-Kasten unter dem Boden (Frontansicht: x 214..237, z 2,5..11,5)
d.rectangle([P(190, 11)[0], P(216.5, 19.5)[1], P(216.5, 11)[0], P(190, 19.5)[1]], outline=BLACK, width=2)
d.text((P(190, 11)[0] - 10, P(190, 11)[1] + 14), "AHT-Kasten x 190..216,5 (7 mm in den Container), z 11..19,5, y 10..26,75", fill=BLACK, font=f15)

ext(OX, P(210, 219)[1], OX, OZ - 78)
hdim(P(210, 219)[0], P(275, 219)[0], OZ - 78, "65")
vdim(OX - 62, P(210, 219)[1], P(210, 11)[1], "208 (z 11..219)")
vdim(OX - 130, P(210, 11)[1], P(210, 2.5)[1], "8,5") if False else None
d.text((P(275, 219)[0] + 58, P(275, 219)[1] - 95), "Wand 3\nDeckel 3\n(y 70..73)", fill=DIM, font=f15)
d.text((P(238, 170)[0], P(238, 170)[1]), "Mulde r 115 um (115|115):\n= 20 mm Abstand zum Luefter,\ndurchgehend y 10..70 (kein Boden)", fill=RED, font=f15)
d.line([P(224, 154), P(222, 162)], fill=RED, width=1)
d.text((P(222, 60)[0], P(222, 60)[1]), "Wand 3", fill=DIM, font=f15)
d.text((OX - 30, OZ - 150), "VORDERANSICHT (x Breite, z Hoehe)   Mund im Gehaeuse: 260 x 210 (z 10..220)", fill=BLACK, font=fb20)

# ================================================================ SEITENANSICHT (y, z)
S2 = 3.6
OX2, OZ2 = 760, 170
Q = lambda y, z: (OX2 + (y - 10) * S2, OZ2 + (219 - z) * S2)
d.line([Q(10, 11), Q(10, 219), Q(70, 219), Q(70, 73), Q(73, 73), Q(73, 11), Q(10, 11)], fill=BLACK, width=4)
d.line([Q(70, 11), Q(70, 219)], fill=RED, width=2)
d.text((Q(71.2, 205)[0], Q(71.2, 205)[1] + 10), "Deckel\n3 dick", fill=RED, font=f15)
# AHT-Kasten (Zeltprofil in y,z) unter dem Boden
outer = [(10, 11.0), (22.5, 11.0), (26.75, 15.25), (22.5, 19.5), (10, 19.5)]
inner = [(11.5, 12.5), (22.5, 12.5), (25.25, 15.25), (22.5, 18.0), (11.5, 18.0)]
d.line([Q(y, z) for y, z in outer + [outer[0]]], fill=BLACK, width=3)
d.line([Q(y, z) for y, z in inner + [inner[0]]], fill=GREEN, width=2)
d.text((Q(27.5, 15.25)[0] + 10, Q(27.5, 15.25)[1] - 8), "AHT-Kasten: Zelt, Wand 1,5\nSpitze y=26,75 bei z=15,25", fill=GREEN, font=f15)
hdim(Q(10, 219)[0], Q(70, 219)[0], OZ2 - 78, "Tiefe 60 (y 10..70)")
vdim(OX2 - 45, OZ2, Q(10, 11)[1], "208")
vdim(OX2 - 75, Q(10, 19.5)[1], Q(10, 11)[1], "8,5")
hdim(Q(70, 11)[0], Q(73, 11)[0], Q(70, 11)[1] + 95, "3", col=RED)
d.text((OX2 - 30, OZ2 - 150), "SEITENANSICHT (y Tiefe, z Hoehe)", fill=BLACK, font=fb20)

# ================================================================ DRAUFSICHT (x, y)
S3 = 4.0
OX3, OY3 = 1330, 200
T = lambda x, y: (OX3 + (x - 210) * S3, OY3 + (y - 10) * S3)
d.rectangle([T(210, 10)[0], T(210, 10)[1], T(275, 73)[0], T(275, 73)[1]], outline=BLACK, width=3)
d.rectangle([T(210, 70)[0], T(210, 70)[1], T(275, 73)[0], T(275, 73)[1]], outline=RED, width=1)
d.rectangle([T(213, 13)[0], T(213, 13)[1], T(272, 65)[0], T(272, 65)[1]], outline=GRAY, width=1)
d.text((T(215, 40)[0], T(215, 40)[1]), "Mulde durchgehend (y 10..70)", fill=RED, font=f15)
hdim(T(210, 73)[0], T(275, 73)[0], OY3 - 78, "65")
ext(T(213, 10)[0], T(213, 10)[1], OX3 - 62, OY3 - 80)
vdim(OX3 - 62, T(213, 10)[1], T(213, 73)[1], "60 + 3")
d.text((OX3 - 30, OY3 - 150), "DRAUFSICHT (x Breite, y Tiefe)", fill=BLACK, font=fb20)

# ================================================================ Textblock
tx, ty = 60, 1185
lines = [
    ("Container v3 - alle Masse mm, CAD-Koordinaten (y = Tiefe ab Wand; Raumansicht: x gespiegelt)   [SolidCraft 0.78.0]", fb24, BLACK),
    ("Aussen 65 breit (x 210..275) x 208 hoch (z 11..219) x 60 tief (y 10..70) + Deckel 3 (y 70..73); Waende/Rueckwand 3.", f17, BLACK),
    ("Hoehe 208: Mund im Gehaeuse 260 x 210 (z 10..220) -> 1 mm Luft; von oben absenken, dann 5 mm nach links schieben.", f17, BLACK),
    ("Mulde: Scheibe r 115 um die Luefterachse (115|115), durchgehend y 10..70, Wand 3 folgt dem Bogen (20 mm Abstand).", f17, BLACK),
    ("4 Eck-Schraubvorspruenge: Plattform kreisrund (Spiegel der Eckrundung), obere Flaeche buendig y=70, darunter 45-Grad-Fase", f17, BLACK),
    ("   die nach unten auf 0 in den Eckwaenden/Eckbogen auslaeuft (kein Balkon, keine Saeule, keine Wandverstaerkung)", f17, BLACK),
    ("   frei D 11,8 11,5 tief; Wand-Ecke D 11,6 11,4 tief (Fase = Kegel parallel r22); A 216|17  B 216|213  C 263,4|22,6  D 263,4|207,4", f17, BLACK),
    ("Container am Gehaeuse: 2x M3 Senkkopf durch die Rueckwand bei 242,5|19 und 242,5|211 in Podeste 65 x 14 x 5.", f17, BLACK),
    ("Gehaeuse-Podeste Luesterklemmen (20 x 30 x 5, Einsatz mittig): oben 20x30 CAD 140|200 = Raum 140|30;", f17, BLACK),
    ("   unten 30x20 (90 Grad gedreht) CAD 203|120 = Raum 77|110 (Podestkante x 218 ragt 8 mm unter den Container).", f17, BLACK),
    ("Kabel: 2x D6 in der rechten Wand bei y=19, z=165 und z=155 im Muldenbereich; grosses D11 entfallen.", f17, BLACK),
    ("AHT-Kasten an der rechten Wand auf Hoehe der unteren Wand, 7 mm in den Container gefahren (Eck-Spalt zu): x 190..216,5, y 10..26,75, z 11..19,5,", f17, BLACK),
    ("   Wand 1,5, Zeltprofil (10|11)-(22,5|11)-(26,75|15,25)-(22,5|19,5)-(10|19,5); Fenster in der rechten Wand (z 12,5..18), Innen bis x 217,5;", f17, BLACK),
    ("   Breakout 16,5 x 10,5 liegt flach (z 12,5..18); je Seite 4 Loecher D2 (Boden-/Deckelwand, 2 Dachseiten, Rueckwand, Stirnwand).", f17, BLACK),
    ("Druck: liegend auf der Rueckwand (y=10 auf dem Bett, +y = Druckrichtung); Nocken-Kegel 9,5 Grad Ueberhang, Zelt 45 Grad -> ohne Stuetzen.", f17, BLACK),
]
for i, (t, fo, c) in enumerate(lines):
    d.text((tx, ty + i * 32), t, fill=c, font=fo)

img.save("zeichnung_v3.png")
print("zeichnung_v3.png", img.size)
