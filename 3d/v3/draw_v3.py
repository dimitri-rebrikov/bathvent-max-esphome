
#!/usr/bin/env python3
"""Bemaßte Skizze badlueftung_v3 Container (CAD-Masse, y = Tiefe ab Wand) - Stand SolidCraft 0.78.0."""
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
S = 4.3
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
outline = [(xl(z), z) for z in zs] + [(xr(z), z) for z in [219, 217, 214, 209, 202, 194, 115, 36, 30, 24, 17, 14, 12, 11]]
d.line([P(*p) for p in outline], fill=BLACK, width=4)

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

# Eck-Nocken 18x18 (am Profil geklippt), Bohrungen
for (p0, p1) in [((212.5, 13.5), (230.5, 31.5)), ((212.5, 198.5), (230.5, 216.5)),
                 ((254.5, 13.5), (272.5, 31.5)), ((254.5, 198.5), (272.5, 216.5))]:
    d.rectangle([P(*p0)[0], P(*p1)[1], P(*p1)[0], P(*p0)[1]], outline=GREEN, width=2)
for lb, (sx_, sz_) in zip("ABCD", [(217.4, 18.4), (217.4, 211.6), (263.0, 23.0), (263.0, 207.0)]):
    c = P(sx_, sz_)
    d.ellipse([c[0] - 5, c[1] - 5, c[0] + 5, c[1] + 5], outline=GREEN, width=2)
    d.text((c[0] + 8, c[1] - 9), f"{lb} {sx_:g}|{sz_:g}", fill=GREEN, font=f15)

for (sx_, sz_) in ((242.5, 19), (242.5, 211)):
    c = P(sx_, sz_)
    d.ellipse([c[0] - 6, c[1] - 6, c[0] + 6, c[1] + 6], outline=RED, width=2)
d.text((P(236, 30)[0] - 130, P(236, 30)[1] + 4), "M3 Senkkopf (Podest)", fill=RED, font=f15)

# 2x Kabel D6 im Muldenbereich
for zc in (165, 155):
    xw = xl(zc)
    c = P(xw + 1.5, zc)
    d.ellipse([c[0] - 3 * S, c[1] - 3 * S, c[0] + 3 * S, c[1] + 3 * S], outline=BLUE, width=2)
d.text((P(222, 160)[0] - 90, P(222, 160)[1] - 78), "2x Kabel D6 (y=19, z=165 und 155)", fill=BLUE, font=f15)

# AHT-Kasten (Frontansicht: x 190..211, z 11..47)
d.rectangle([P(190, 11)[0], P(190, 47)[1], P(211, 11)[0], P(211, 47)[1]], outline=BLACK, width=2)
d.text((P(190, 11)[0] + 36, P(190, 11)[1] + 22), "AHT-Zelt (x 190..211, z 11..47)", fill=BLACK, font=f15)

# Masse
ext(OX, P(210, 219)[1], OX, OZ - 78)
hdim(P(210, 219)[0], P(275, 219)[0], OZ - 78, "65")
vdim(OX - 62, P(210, 219)[1], P(210, 11)[1], "208 (z 11..219)")
ext(P(275, 219)[0], P(275, 219)[1], P(275, 219)[0] + 55, OZ - 78)
vdim(P(275, 219)[0] + 92, P(275, 219)[1], P(275, 11)[1], "3")
d.text((P(275, 219)[0] + 58, P(275, 219)[1] - 95), "Wand 3\nDeckel 3\n(y 70..73)", fill=DIM, font=f15)
d.text((P(238, 170)[0], P(238, 170)[1]), "Mulde r 115 um (115|115):\n= 20 mm Abstand zum Luefter,\ndurchgehend y 10..70 (kein Boden)", fill=RED, font=f15)
d.line([P(224, 154), P(222, 162)], fill=RED, width=1)
d.text((P(222, 60)[0], P(222, 60)[1]), "Wand 3", fill=DIM, font=f15)
d.text((OX - 30, OZ - 150), "VORDERANSICHT (x Breite, z Hoehe)   Mund im Gehaeuse: 260 x 210 (z 10..220)", fill=BLACK, font=fb20)

# ================================================================ SEITENANSICHT (y, z)
S2 = 4.3
OX2, OZ2 = 700, 170
Q = lambda y, z: (OX2 + (y - 10) * S2, OZ2 + (219 - z) * S2)
d.line([Q(10, 11), Q(10, 219), Q(70, 219), Q(70, 73), Q(73, 73), Q(73, 11), Q(10, 11)], fill=BLACK, width=4)
d.line([Q(70, 11), Q(70, 219)], fill=RED, width=2)
d.text((Q(71.2, 205)[0], Q(71.2, 205)[1] + 10), "Deckel\n3 dick", fill=RED, font=f15)
tent_out = [(10, 11), (28, 29), (10, 47)]
tent_in = [(12.7, 16.53), (25.17, 29), (12.7, 41.47)]
d.line([Q(y, z) for y, z in tent_out + [tent_out[0]]], fill=BLACK, width=3)
d.line([Q(y, z) for y, z in tent_in + [tent_in[0]]], fill=GREEN, width=2)
d.text((Q(29, 34)[0] + 10, Q(29, 34)[1]), "AHT-Kasten = Zelt (45 Grad,\nSpitze y=28 bei z=29)", fill=GREEN, font=f15)
hdim(Q(10, 219)[0], Q(70, 219)[0], OZ2 - 78, "Tiefe 60 (y 10..70)")
vdim(OX2 - 45, OZ2, Q(10, 11)[1], "208")
hdim(Q(10, 11)[0], Q(28, 11)[0], Q(10, 11)[1] + 55, "y 28", col=GREEN)
hdim(Q(70, 11)[0], Q(73, 11)[0], Q(70, 11)[1] + 95, "3", col=RED)
# Nocke im Schnitt (y 54..70, 45-Grad-Ruecken)
d.line([Q(54, 18), Q(70, 18), Q(70, 30), Q(54, 30)], fill=GREEN, width=1)
d.line([Q(54, 30), Q(70, 18)], fill=GREEN, width=1)
d.text((OX2 - 30, OZ2 - 150), "SEITENANSICHT (y Tiefe, z Hoehe)", fill=BLACK, font=fb20)

# ================================================================ DRAUFSICHT (x, y)
S3 = 4.3
OX3, OY3 = 1290, 200
T = lambda x, y: (OX3 + (x - 210) * S3, OY3 + (y - 10) * S3)
d.rectangle([T(210, 10)[0], T(210, 10)[1], T(275, 73)[0], T(275, 73)[1]], outline=BLACK, width=3)
d.rectangle([T(210, 70)[0], T(210, 73)[1], T(275, 70)[0], T(275, 73)[1]], outline=RED, width=1)
d.rectangle([T(213, 13)[0], T(213, 13)[1], T(272, 65)[0], T(272, 65)[1]], outline=GRAY, width=1)
d.rectangle([T(190, 10)[0], T(190, 10)[1], T(210, 28)[0], T(210, 28)[1]], outline=BLACK, width=2)
d.text((T(190, 30)[0] - 20, T(190, 30)[1] + 14), "AHT-Zelt\nbis y=28", fill=BLACK, font=f15)
d.text((T(216, 44)[0], T(216, 44)[1]), "Mulde durchgehend (y 10..70)", fill=RED, font=f15)
hdim(T(210, 73)[0], T(275, 73)[0], OY3 - 78, "65")
ext(T(213, 10)[0], T(213, 10)[1], OX3 - 62, OY3 - 80)
vdim(OX3 - 62, T(213, 10)[1], T(213, 73)[1], "60 + 3")
d.text((OX3 - 30, OY3 - 150), "DRAUFSICHT (x Breite, y Tiefe)", fill=BLACK, font=fb20)

# ================================================================ Textblock
tx, ty = 60, 1185
lines = [
    ("Container v3 - alle Masse mm, CAD-Koordinaten (y = Tiefe ab Wand; Raumansicht: x gespiegelt)   [SolidCraft 0.78.0]", fb24, BLACK),
    ("Aussen 65 breit (x 210..275) x 208 hoch (z 11..219) x 60 tief (y 10..70) + Deckel 3 (y 70..73); Waende/Rueckwand 3.", f17, BLACK),
    ("Hoehe 208: Mund im Gehaeuse ist 260 x 210 (z 10..220) -> 1 mm Luft, von oben durch den Mund absenkbar, dann 5 mm nach links unter den Rahmen schieben.", f17, BLACK),
    ("Mulde: Scheibe r 115 um die Luefterachse (115|115), durchgehend y 10..70 (kein Boden), Wand 3 folgt dem Bogen (20 mm Abstand).", f17, BLACK),
    ("4 Eck-Nocken 18 x 18 (am Profil geklippt), nur y 54..70, Ruecken aus zwei 45-Grad-Schnitten -> druckt ohne Stuetze; Front y=70 buendig, nie ueber die Aussenwand.", f17, BLACK),
    ("Deckelschrauben M3 Senkkopf (D3,4 / Senkung D6,6) in Einsatz D4,4x5 bei (x|z):  A 217,4|18,4   B 217,4|211,6   C 263|23   D 263|207", f17, BLACK),
    ("Container am Gehaeuse: 2x M3 Senkkopf durch die Rueckwand bei 242,5|19 und 242,5|211 in 2 Podeste 65 x 14 x 5 (volle Containerbreite).", f17, BLACK),
    ("Gehaeuse neu: 2 Luesterklemmen-Podeste 20 x 30 (lange Kante vertikal, 5 hoch, Einsatz mittig) auf der Rueckwand bei CAD 193|120 = Raum 87|110", f17, BLACK),
    ("   (unter dem linken oberen Kreuzbein) und CAD 100|200 = Raum 180|30 (rechts oben davon); Lage ausserhalb des Stutzenlochs D170 (Kreis um CAD 95|95).", f17, BLACK),
    ("Kabel: 2x D6 in der rechten Wand bei y=19, z=165 und z=155 (1 cm tiefer) im Muldenbereich; das grosse D11 ist entfallen.", f17, BLACK),
    ("AHT-Kasten: Zelt aus Dreieck (y,z) (10|11)-(28|29)-(10|47), x 190..211, innen (12,7|16,5)-(25,2|29)-(12,7|41,5); Zufahrt Fenster in der rechten Wand;", f17, BLACK),
    ("   Breakout 16,5 x 10,5 steht hochkant (z 23,75..34,25), Kontakte nach hinten, Sensor voraus; Loecher D2 in beiden Dachseiten, Stirnwand und Boden.", f17, BLACK),
    ("Druck: liegend auf der Rueckwand (y=10 auf dem Bett, +y = Druckrichtung): Waende und Nocken-Stirn senkrecht, Nocken-Ruecken und Zelt 45 Grad -> keine Stuetzen.", f17, BLACK),
]
for i, (t, fo, c) in enumerate(lines):
    d.text((tx, ty + i * 32), t, fill=c, font=fo)

img.save("zeichnung_v3.png")
print("zeichnung_v3.png", img.size)
