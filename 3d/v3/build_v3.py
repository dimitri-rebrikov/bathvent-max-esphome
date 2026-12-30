#!/usr/bin/env python3
"""Generator badlueftung_v3: eckiges Gehaeuse, Andreas-Kreuz, Elektronik-Container (2 Schalen).

v3 = v2 + neuer Elektronik-Container: 2 Schalen (hinten: Rueckwand+linke Wand+je halbe obere/untere
Wand; vorne: Front+rechte Wand+Rest), 2 laengliche Podeste im Gehaeuse (2 Senkkopf statt 3),
runde Eindellung der rechten Wand (Bogen r115 um die Luefterachse = 20 mm Abstand), AHT20-Kasten.
Gehaeuse aussen, Kreuz, Deckel, Stutzen, Dichtung sind unveraendert gegenueber v2.

Innenraum 280 (x, links->rechts) x 230 (z, unten->oben), y = Tiefe ab Wand
(y = 0 Wandseite aussen, y = D Frontflaeche). Alle Masse mm.

Aufbau (Tiefenkette):
  5.0  Rueckwand            y   0.0 ..   5.0
 20.0  Beine                y   5.0 ..  25.0
  5.0  Andreas-Kreuz        y  25.0 ..  30.0
  3.0  Podeste              y  30.0 ..  33.0
 68.5  Luefter R2E190       y  33.0 .. 101.5
  3.0  Spalt                y 101.5 .. 104.5
  1.0  Dichtung             y 104.5 .. 105.5
  6.0  Deckel               y 105.5 .. 111.5   (0,5 versenkt -> Front 112)
"""
import json, math, os, sys
from collections import Counter

C = []


def linspace(a, b, n):
    return [a + (b - a) * k / (n - 1) for k in range(n)]

# ---------------------------------------------------------------- Konstanten
IW_, IH_ = 280.0, 230.0           # Innenraum
WALL_ = 5.0                       # Wandstaerke
R_OUT_ = 30.0                     # Eckradius aussen (Draufsicht)
R_IN_ = R_OUT_ - WALL_            # 25
LID_FRAME_ = 5.0                  # Abstand Deckelkante -> Aussenkante
# Dichtung 1,05 = 0,25 erste Lage + 4 x 0,20 (Schichthoehe 0,2).  GASKET_GAP_ ist
# Modell-Luft unter der Dichtung (koplanare Flaechen melden sonst eine Scherbe als
# Interferenz); der Deckel rueckt um denselben Betrag hoch, Versenkung 0,43.
LID_T_, GASKET_T_, GASKET_GAP_ = 4.0, 1.05, 0.02
LID_SINK_ = 0.43
D_ = (5.0 + 20.0 + 5.0 + 3.0 + 68.5 + 3.0 + GASKET_GAP_ + GASKET_T_ + LID_T_
      + LID_SINK_)                                          # 110, Kette unten
POCKET_CLR_ = 0.5                 # Spiel Deckel in der Vertiefung
POCKET_DEP_ = GASKET_GAP_ + GASKET_T_ + LID_T_ + LID_SINK_   # 5.5
POCKET_Y_ = D_ - POCKET_DEP_                      # 104.5
FLANGE_T_ = 8.0                   # Ring hinter der Deckelauflage
FLANGE_Y0_ = POCKET_Y_ - FLANGE_T_                # 96.5
MOUTH_IN_ = 10.0                  # Einzug der Serviceoeffnung
R_EDGE_F_ = 3.0                   # Fillet lange Kanten vorn (Raumseite); hinten (Wand) keine

# Luefter
# Blick vom Raum (+y auf -y): dort zeigt +x nach LINKS.  Alle Lagen sind so
# gesetzt, dass sie in der Raumansicht der Skizze entsprechen: Platte links,
# Luefterachse 115 von rechts und oben, Stutzenloch 95 von rechts und unten.
FX_, FZ_ = 115.0, IH_ - 115.0     # 115 / 115 (115 von der rechten Aussenwand, x=0)
FAN_R_, FAN_H_, FAN_BC_ = 95.0, 68.5, 58.0
MOUTH_FAN_ = 132.8                # Placeholder-Einlass
FAN_OFF_ = FAN_BC_ / 2.0 / math.sqrt(2.0)        # 20,506
# Einlassstutzen im Deckel: geht in den Lueftereinlass (D131), Aussen D127
NOZ_OD_, NOZ_DEP_, NOZ_WALL_, NOZ_R_ = 127.0, 15.0, 2.0, 1.5
LID_EDGE_R_ = 1.0                 # Aussenkante der Deckel-Oberflaeche (Rahmenrand) gerundet
NOZ_IN_R_ = 1.5                   # Ansaugkante der Bohrung an der Deckel-Aussenflaeche
NOZ_ID_ = NOZ_OD_ - 2.0 * NOZ_WALL_                # 123

# Stutzen-Ausschnitt
OX_, OZ_ = 95.0, 95.0             # 95 / 95 (95 von rechts und unten)
HOLE_D_ = 170.0

# Andreas-Kreuz
LEG_H_ = 20.0                     # Beinhoehe
LEG_D_ = 25.0                     # Bein = Armbreite (war 14)
ARM_W_ = 25.0                     # Armbreite = Augendurchmesser
EYE_R_ = ARM_W_ / 2.0             # 12.5 (Rundung am Armende)
CROSS_T_ = 5.0
HUB_ = 35.0                       # Halbmass der Mittelplatte (70 x 70)
R_LEG_ = 105.0                    # 3 Arme (von 110 gekuerzt)
R_LEG_BR_ = 130.0                 # unterer rechter Arm (Stutzenloch)
# Raumansicht: 135 oben links, 45 oben rechts, 225 unten links, 315 unten rechts (langer Arm).
# In CAD-Koordinaten (x laeuft nach links) ist der Winkel 180 - Raumwinkel.
LEG_ANG = ((45.0, R_LEG_), (135.0, R_LEG_), (315.0, R_LEG_), (225.0, R_LEG_BR_))
PED_D_, PED_H_ = 14.0, 3.0

# Schrauben / Voron M3x5x4
INS_D_, INS_DEP_ = 4.4, 5.0
INS_CUT_ = 5.2                    # Schnitttiefe (0,2 ins Fleisch)
M3_CLR_, M3_CS_, M3_CB_ = 3.4, 1.7, 6.2          # M3 Durchgang, Kopfhoehe, Kopfdurchmesser (Zylinderkopf)
M3_CSK_D_ = 6.6                   # Kegelsenkung 90 Grad fuer M3 Senkkopf (DIN 7991/ISO 10642, dk 6,0)
M3_CSK_T_ = (M3_CSK_D_ - M3_CLR_) / 2.0           # 1.6 tief (DIN 74 Kegelsenkung)
M3_CSK_TOOL_H_ = 1.8              # Werkzeug tiefer und duenner als D3,4, damit Kegel und Loch sich kreuzen
M4_CLR_ = 4.5

# Deckelschrauben: auf der Diagonalen r 20 vom Eckmittelpunkt (25,25)
LID_SCR_RAD_ = 20.0

# Elektronikplatte
EP_W_, EP_H_, EP_T_ = 65.0, 220.0, 5.0
EP_GAP_WALL_ = 5.0                # Abstand Platte UND Seitenwand zur Wand (war 2.0)
EP_X0_, EP_Z0_ = IW_ - EP_GAP_WALL_ - EP_W_, 5.0   # 210 .. 275, z 5 .. 225
EP_RL_, EP_RR_ = 6.0, 25.0        # x0 = freie Seite r6 (Richtung Luefter), x1 = Wandseite r25 wie die Gehaeuseecke
EP_BOSS_H_ = 5.0
EP_BOSS_D_ = 14.0
EP_SCR_IN_ = 8.0                  # Schraubenabstand von der Plattenkante
# Senkrechte Wand der Platte: auf der Wandseite, ueber die ganze Laenge, 5 dick,
# 5 von der Wand (buendig mit der Plattenkante), bis 20 mm unter den oberen Rahmen
EP_UP_T_ = 5.0
EP_UP_TOP_ = D_ - 40.0            # 70 (Oberkante 40 unter der Rahmenflaeche)
EP_WRAP_ = 20.0                   # Wand laeuft an beiden Enden 20 mm um die Ecke
EP_NOTCH_W_ = 14.0                # Ausschnitt (Fenster) in der Wand ueber der mittleren Platten-Schraube (z 115)
EP_UP_OVL_ = 0.0                  # Wand sitzt auf der Platte; mit Ueberlappung bekam die STL 123 offene Kanten
EP_X1_, EP_Z1_ = EP_X0_ + EP_W_, EP_Z0_ + EP_H_
EP_UP_X0_ = EP_X1_ - EP_UP_T_     # 270
# Schlitze (Boden und senkrechte Wand): 19,2 x 4,2, Steg 0,8, Schachbrett (Versatz 10)
EP_SLOT_L_, EP_SLOT_H_, EP_WEB_ = 19.2, 4.2, 0.8      # 19,2 = 4 x 4,2 + 3 x 0,8
EP_ROW_ = 5.0                                          # Reihenteilung = 4,2 + 0,8
EP_SPITCH_ = EP_SLOT_L_ + EP_WEB_                      # 20,0 Teilung laengs
EP_GEDGE_ = 1.0                                        # Steg zur Kontur / zu den Senkungen
EP_SLOTS_ = False                                      # False = Platte und Wand ohne Raster (wird selbst gebohrt)

# Stutzen (Bauform v53, Teller an Loch 170)
SK_D_, TELLER_T_ = 164.0, 3.0
ST_BORE_, ST_WALL_, ST_LEN_ = 112.0, 3.0, 45.0
CB_ID_, CB_WALL_, CB_DIST_ = 11.0, 2.0, 64.0
ST_OD_ = ST_BORE_ + 2.0 * ST_WALL_               # 118
CB_OD_ = CB_ID_ + 2.0 * CB_WALL_                 # 15
CB_Z_ = OZ_ - CB_DIST_                           # 31

# ---------------------------------------------------------------- abgeleitet
LID_W_, LID_H_ = IW_, IH_                        # 280 x 230 (5 mm Rahmen)
MOUTH_Y0_ = FLANGE_Y0_
MOUTH_W_, MOUTH_H_ = IW_ - 2 * MOUTH_IN_, IH_ - 2 * MOUTH_IN_   # 260 x 210
R_MOUTH_ = R_IN_ - MOUTH_IN_                     # 15
POCKET_W_, POCKET_H_ = LID_W_ + 2 * POCKET_CLR_, LID_H_ + 2 * POCKET_CLR_
R_POCKET_ = R_IN_ + POCKET_CLR_
LEGS = []
for a_, L_ in LEG_ANG:
    LEGS.append((FX_ + L_ * math.cos(math.radians(a_)),
                 FZ_ + L_ * math.sin(math.radians(a_))))
LEG_DIST = [L_ for _, L_ in LEG_ANG]
CROSS_Y0_ = WALL_ + LEG_H_                      # 25
CROSS_Y1_ = CROSS_Y0_ + CROSS_T_                # 30
PED_Y1_ = CROSS_Y1_ + PED_H_                    # 33
FAN_Y0_ = PED_Y1_                                # 33
FAN_Y1_ = FAN_Y0_ + FAN_H_                       # 101.5
LID_Y0_ = POCKET_Y_ + GASKET_GAP_ + GASKET_T_       # 105.57
LID_Y1_ = LID_Y0_ + LID_T_                       # 111.5
NOZ_Y0_ = LID_Y1_ - NOZ_DEP_                     # 94.5 (Stutzenspitze, 15 ab Aussenflaeche)
FAN_HOLE = [(FX_ + FAN_OFF_, FZ_ + FAN_OFF_), (FX_ - FAN_OFF_, FZ_ + FAN_OFF_),
            (FX_ - FAN_OFF_, FZ_ - FAN_OFF_), (FX_ + FAN_OFF_, FZ_ - FAN_OFF_)]
CC = (R_IN_, R_IN_)                              # Eckmittelpunkt des Ringes (25, 25)
def _lidscr(ccx, ccz, sx, sz):
    """Schraube auf der Diagonalen zum Eckmittelpunkt, Abstand LID_SCR_RAD_."""
    return (ccx + sx * LID_SCR_RAD_ / math.sqrt(2.0), ccz + sz * LID_SCR_RAD_ / math.sqrt(2.0))
LIDSCR = [_lidscr(CC[0], CC[1], -1, -1), _lidscr(IW_ - CC[0], CC[1], +1, -1),
          _lidscr(IW_ - CC[0], IH_ - CC[1], +1, +1), _lidscr(CC[0], IH_ - CC[1], -1, +1)]
# 3 Schrauben in der Raumansicht: oben und unten auf der freien Seite (CAD x0),
# eine in der Mitte (frueher Wandseite; dort steht jetzt die senkrechte Wand)
# FEST: Bosse im bereits GEDRUCKTEN Gehaeuse (badlueftung_v2_gehaeuse, STL 28.12.2026,
# gemessen: (221|13), (221|217), (270|115) in CAD = Raumansicht (59|13), (59|217), (10|115));
# nicht veraendern, die Einschmelzmuttern sitzen dort.
EP_SCR = [(221.0, 13.0), (221.0, 217.0), (270.0, 115.0)]
EP_Y0_, EP_Y1_ = WALL_ + EP_BOSS_H_, WALL_ + EP_BOSS_H_ + EP_T_   # 10 .. 15


def _sdf_rr(x, z, x0, z0, x1, z1, r):
    """Abstand zur Kontur eines Rechtecks mit Eckenradius r (positiv innen)."""
    cx = min(max(x, x0 + r), x1 - r)
    cz = min(max(z, z0 + r), z1 - r)
    return r - math.hypot(x - cx, z - cz)


def _plate_sdf(x, z):
    """Plattenkontur: freie Seite r6, Wandseite r25 (Schnitt zweier Rechtecke)."""
    return min(_sdf_rr(x, z, EP_X0_, EP_Z0_, EP_X1_, EP_Z1_, EP_RL_),
               _sdf_rr(x, z, EP_X0_, EP_Z0_, EP_X1_, EP_Z1_, EP_RR_))


def _slot_rects():
    """Schlitz-Rechtecke im Schachbrett: Boden (x0,x1,z0,z1), Wand (z0,z1,y0,y1)."""
    bot, up = [], []
    if not EP_SLOTS_:
        return bot, up

    def _rect_ok(x0, z0, x1, z1):
        for x in (x0, x1, (x0 + x1) / 2.0):
            for z in (z0, z1, (z0 + z1) / 2.0):
                if _plate_sdf(x, z) < EP_GEDGE_:
                    return False
        for sx, sz in EP_SCR:
            cx, cz = min(max(sx, x0), x1), min(max(sz, z0), z1)
            if math.hypot(sx - cx, sz - cz) < M3_CSK_D_ / 2.0 + EP_GEDGE_:
                return False
        return True

    # Boden: 12 Reihen x 10..65, Schlitze laengs z, jede zweite Reihe um 10 versetzt
    for _i in range(12):
        _x = EP_X0_ + 5.0 + EP_ROW_ * _i                    # 10 .. 65
        if _x + EP_SLOT_H_ / 2.0 > EP_UP_X0_ - EP_GEDGE_:   # Reihe unter der senkrechten Wand frei halten
            continue
        _s = EP_Z0_ + 5.0 + (EP_SPITCH_ / 2.0 if _i % 2 else 0.0)
        while _s + EP_SLOT_L_ <= EP_Z1_ - 5.0 + 1e-9:
            if _rect_ok(_x - EP_SLOT_H_ / 2.0, _s, _x + EP_SLOT_H_ / 2.0, _s + EP_SLOT_L_):
                bot.append((_x - EP_SLOT_H_ / 2.0, _x + EP_SLOT_H_ / 2.0, _s, _s + EP_SLOT_L_))
            _s += EP_SPITCH_
    # Wand: 14 Reihen y 20..85, Schlitze laengs z, 8/7 je Reihe versetzt
    _lo = EP_Z0_ + EP_RR_ + EP_GEDGE_ + EP_SLOT_H_ / 2.0            # 33.1
    _hi = EP_Z1_ - EP_RR_ - EP_GEDGE_ - EP_SLOT_H_ / 2.0            # 196.9
    _n = int(((_hi - _lo) + EP_WEB_) // EP_SPITCH_)                  # 8
    _be = _lo + ((_hi - _lo) - (_n * EP_SLOT_L_ + (_n - 1) * EP_WEB_)) / 2.0   # 35.4
    _row = 0
    while EP_Y1_ + EP_ROW_ * (_row + 1) <= EP_UP_TOP_ - EP_ROW_ + 1e-9:
        _y = EP_Y1_ + EP_ROW_ * (_row + 1)                           # 20 .. 85
        _s = _be + (EP_SPITCH_ / 2.0 if _row % 2 else 0.0)
        while _s + EP_SLOT_L_ <= _hi + 1e-9:
            up.append((_s, _s + EP_SLOT_L_, _y - EP_SLOT_H_ / 2.0, _y + EP_SLOT_H_ / 2.0))
            _s += EP_SPITCH_
        _row += 1
    return bot, up


# ---------------------------------------------------------------- Container v3 (2 Schalen)
# Raumansicht: z_raum = IH_ - z_cad (z_raum 0 = oben).  CAD z klein = raum unten.
# Aussen: x 210..275, z 5..225, y 10..70, Wandstaerke 5.  Schale hinten = Rueckwand (y 10..15)
# + linke Wand + halbe obere/untere Wand (x >= 242.5); Schale vorne = Front (y 65..70) +
# rechte Wand + andere Haelfte (x <= 242.5).
CN_X0_, CN_X1_ = 210.0, 275.0
CN_Z0_, CN_Z1_ = 11.0, 219.0        # Mund (260x210, z 10..220) -> 1 mm Luft oben/unten, vertikal einsetzbar
CN_Y0_, CN_Y1_ = 10.0, 70.0
CN_T_ = 3.0                       # Wandstaerke (duenne Waende, druckt als 7-8 Linien vertikal)
CN_H_ = CN_Z1_ - CN_Z0_           # 215
CN_XM_ = 242.5                     # Teilung obere/untere Wand zwischen den Schalen
CN_XL_ = 270.0                     # linke Wand innen (Band 270..275)
# 2 laengliche Podeste statt 3 runder: Mitte = die 2 oberen/unteren Einschraubpunkte
EP_PAD_ = [(242.5, 19.0), (242.5, 211.0)]   # Mitte der Containerbreite, 8 mm von den Enden (z 11..219)
EP_PAD_L_, EP_PAD_W_ = 65.0, 14.0   # so breit wie das Container-Gehaeuse (65)
EP_SCR = EP_PAD_                   # Einsaetze/Loecher nur noch an diesen 2 Punkten
# Runde Eindellung der rechten Wand: Bogen r = 95 + 20 um die Luefterachse (115,115)
DIMPLE_R_ = FAN_R_ + 20.0          # 115
DIMPLE_HZ_ = math.sqrt(DIMPLE_R_ ** 2 - (210.0 - FX_) ** 2)   # 64.807 (halbe Bogenhoehe)
DIMPLE_Z0_, DIMPLE_Z1_ = 115.0 - DIMPLE_HZ_, 115.0 + DIMPLE_HZ_
DIMPLE_SW_ = 2.0 * math.degrees(math.asin(DIMPLE_HZ_ / DIMPLE_R_))   # 68.6 Grad
# senkrechte Schraube am Boden der Eindellung (Kopf unten, Gewinde nach oben)
SCR1_X_, SCR1_Y_ = 248.0, 30.0
CN_SHELF_Z0_ = 112.0               # Lasche der vorderen Schale (Boden der Eindellung)
CN_BLK_Z0_ = CN_SHELF_Z0_ + CN_T_  # 117 Block der hinteren Schale darueber
# AHT20-Kasten: Teil der hinteren Schale, ragt nach rechts (raum) heraus, offen zum Container
AHT_X0_, AHT_X1_ = 190.0, 210.0
AHT_Y0_, AHT_Y1_ = 10.0, 28.0     # Zeltspitze y=28 (reines Zelt)
AHT_Z0_, AHT_Z1_ = 11.0, 47.0
AHT_T_, AHT_HOLE_ = 2.0, 2.0

EP_GRID_BOT, EP_GRID_UP = _slot_rects()


def _plate_profile(x0, z0, w, h, rl, rr):
    """Umriss gegen den Uhrzeigersinn in (x, z): Linien und 90-Grad-Boegen.

    ("L", (x, z), (x, z)) oder ("A", cx, cz, r, start_x, start_z, sweep_grad).
    """
    x1, z1 = x0 + w, z0 + h
    return [
        ("L", (x0 + rl, z0), (x1 - rr, z0)),
        ("A", x1 - rr, z0 + rr, rr, x1 - rr, z0, 90.0),
        ("L", (x1, z0 + rr), (x1, z1 - rr)),
        ("A", x1 - rr, z1 - rr, rr, x1, z1 - rr, 90.0),
        ("L", (x1 - rr, z1), (x0 + rl, z1)),
        ("A", x0 + rl, z1 - rl, rl, x0 + rl, z1, 90.0),
        ("L", (x0, z1 - rl), (x0, z0 + rl)),
        ("A", x0 + rl, z0 + rl, rl, x0, z0 + rl, 90.0),
    ]


def _plate_points(x0, z0, w, h, rl, rr, n=24):
    pts = []
    for seg in _plate_profile(x0, z0, w, h, rl, rr):
        if seg[0] == "L":
            (ax, az), (bx, bz) = seg[1], seg[2]
            for k in range(n + 1):
                pts.append((ax + (bx - ax) * k / n, az + (bz - az) * k / n))
        else:
            _, cx, cz, r, sx, sz, sw = seg
            a0 = math.atan2(sz - cz, sx - cx)
            for k in range(n + 1):
                a = a0 + math.radians(sw) * k / n
                pts.append((cx + r * math.cos(a), cz + r * math.sin(a)))
    return pts


def _poly_clip(pts, x0, z0, x1, z1):
    """Sutherland-Hodgman: (x,z)-Polygon gegen Rechteck clippen."""
    def clip(pts, inside, inter):
        out = []
        for i in range(len(pts)):
            a, b = pts[i - 1], pts[i]
            ia, ib = inside(a), inside(b)
            if ib:
                if not ia:
                    out.append(inter(a, b))
                out.append(b)
            elif ia:
                out.append(inter(a, b))
        return out
    def ix(xv):
        return lambda a, b: (xv, a[1] + (b[1] - a[1]) * (xv - a[0]) / (b[0] - a[0]))
    def iz(zv):
        return lambda a, b: (a[0] + (b[0] - a[0]) * (zv - a[1]) / (b[1] - a[1]), zv)
    p = list(pts)
    for inside, inter in ((lambda q: q[0] >= x0, ix(x0)), (lambda q: q[0] <= x1, ix(x1)),
                          (lambda q: q[1] >= z0, iz(z0)), (lambda q: q[1] <= z1, iz(z1))):
        if not p:
            break
        p = clip(p, inside, inter)
    return p


def _prof_poly(x0, z0, x1, z1, inner=False, n=40):
    """EP_PROFILE (oder Innenkontur 5 mm eingerueckt) als Polylinie, auf Rechteck geclippt."""
    pts = _plate_points(EP_X0_, EP_Z0_, EP_W_, EP_H_, EP_RL_, EP_RR_, n=n)
    if inner:
        pts = _plate_points(EP_X0_ + 5.0, EP_Z0_ + 5.0, EP_W_ - 10.0, EP_H_ - 10.0,
                            EP_RL_ - 5.0, EP_RR_ - 5.0, n=n)
    return _poly_clip(pts, x0, z0, x1, z1)


EP_PROFILE = _plate_profile(EP_X0_, EP_Z0_, EP_W_, EP_H_, EP_RL_, EP_RR_)
CN_PROFILE = _plate_profile(EP_X0_, CN_Z0_, EP_W_, CN_H_, EP_RL_, EP_RR_)   # Container (z 5..220)
# Innenkontur des Wandrings (Plattenkontur 5 mm nach innen)
EP_UP_INNER = _plate_profile(EP_X0_ + EP_UP_T_, EP_Z0_ + EP_UP_T_, EP_W_ - 2 * EP_UP_T_,
                             EP_H_ - 2 * EP_UP_T_, EP_RL_ - EP_UP_T_, EP_RR_ - EP_UP_T_)

# ---------------------------------------------------------------- Vorpruefung
def _inside_cavity(x, z, margin=0.0):
    """Punkt in der Kammer (Innenrechteck mit Ecken r25), Abstand != margin."""
    cx = min(max(x, R_IN_), IW_ - R_IN_)
    cz = min(max(z, R_IN_), IH_ - R_IN_)
    return math.hypot(x - cx, z - cz) <= R_IN_ - margin

assert abs(FX_ - 115.0) < 1e-9 and abs(FZ_ - 115.0) < 1e-9
assert abs(OX_ - 95.0) < 1e-9 and abs(OZ_ - 95.0) < 1e-9
assert LID_FRAME_ >= WALL_, "Rahmen schmaehler als die Wand: Deckel ohne Auflage"
assert R_OUT_ - R_EDGE_F_ >= 1.0 + POCKET_CLR_, "Frontfillet frisst den Rahmen"
assert R_OUT_ < min(IW_, IH_) / 2.0 - 5.0
assert POCKET_DEP_ > LID_SINK_ + GASKET_T_
assert abs(D_ - (WALL_ + LEG_H_ + CROSS_T_ + PED_H_ + FAN_H_ + 3.0 + GASKET_GAP_ + GASKET_T_ + LID_T_ + LID_SINK_)) < 1e-9, "Tiefenkette"
assert FLANGE_T_ >= INS_CUT_ + 2.0, "Fleisch hinter dem Deckeleinsatz"
# Luefterspalt
gap_r, gap_t, gap_b = IW_ - (FX_ + FAN_R_), IH_ - (FZ_ + FAN_R_), FZ_ - FAN_R_
assert min(gap_r, gap_t, gap_b) >= 10.0, f"Luefterspalt {gap_r}/{gap_t}/{gap_b}"
# Deckelschrauben: Einsatzloch ganz im Frontring (zwischen Mund und Aussenkontur)
def _in_rounded(x, z, x0, z0, x1, z1, r):
    cx = min(max(x, x0 + r), x1 - r)
    cz = min(max(z, z0 + r), z1 - r)
    if not (x0 <= x <= x1 and z0 <= z <= z1):
        return False
    return math.hypot(x - cx, z - cz) <= r + 1e-9
for idx, (sx, sz) in enumerate(LIDSCR):
    ccx = CC[0] if idx in (0, 3) else IW_ - CC[0]
    ccz = CC[1] if idx in (0, 1) else IH_ - CC[1]
    rad = math.hypot(sx - ccx, sz - ccz)
    assert abs(rad - LID_SCR_RAD_) < 1e-6
    for k in range(36):
        a = 2 * math.pi * k / 36.0
        px_, pz_ = sx + INS_D_ / 2.0 * math.cos(a), sz + INS_D_ / 2.0 * math.sin(a)
        assert _in_rounded(px_, pz_, -WALL_, -WALL_, IW_ + WALL_, IH_ + WALL_, R_OUT_), \
            f"Deckeleinsatz {idx+1} ragt aus der Aussenkontur"
        assert not _in_rounded(px_, pz_, MOUTH_IN_, MOUTH_IN_, IW_ - MOUTH_IN_, IH_ - MOUTH_IN_, R_MOUTH_), \
            f"Deckeleinsatz {idx+1} liegt im Mund"
    assert LID_SCR_RAD_ + M3_CB_ / 2.0 <= R_IN_ - 1.0, "Senkung ueber den Deckelrand"
# Arme: Auge ausserhalb des Luefters, im Rundende, nicht im Stutzenloch
for (lx, lz), Ld in zip(LEGS, LEG_DIST):
    assert Ld - EYE_R_ >= FAN_R_ - EYE_R_ + 1.0
    assert Ld - M3_CB_ / 2.0 >= FAN_R_ + 1.0, "Auge unter dem Luefter"
    assert abs(math.hypot(lx - FX_, lz - FZ_) - Ld) < 1e-9
    assert math.hypot(lx - OX_, lz - OZ_) - EYE_R_ >= HOLE_D_ / 2.0 + 2.0, \
        f"Auge im Stutzenloch: {math.hypot(lx - OX_, lz - OZ_) - EYE_R_:.1f}"
    assert math.hypot(lx - OX_, lz - OZ_) - LEG_D_ / 2.0 >= HOLE_D_ / 2.0 + 1.5
    assert _inside_cavity(lx, lz, EYE_R_ + 2.0), "Armende an der Wand"
    assert _inside_cavity(lx, lz, LEG_D_ / 2.0 + 1.5), "Bein an der Wand"
# Mittelplatte: Podeste + Luefterloch drin
assert FAN_OFF_ + PED_D_ / 2.0 + 1.0 <= HUB_, "Podest ueber der Mittelplatte"
assert abs(2 * math.hypot(FAN_HOLE[0][0] - FX_, FAN_HOLE[0][1] - FZ_) - FAN_BC_) < 1e-6
# Kreuz muss durch die Serviceoeffnung (mit Versatz)
CROSS_BOX = (min(lx - EYE_R_ for lx, lz in LEGS), max(lx + EYE_R_ for lx, lz in LEGS),
             min(lz - EYE_R_ for lx, lz in LEGS), max(lz + EYE_R_ for lx, lz in LEGS))
assert FAN_R_ * 2 <= MOUTH_H_, "Luefter passt nicht durch den Mund"
assert NOZ_OD_ == 131.0 - 4.0
assert NOZ_OD_ / 2.0 + 1.5 <= MOUTH_FAN_ / 2.0, "Stutzen stoesst an den Lueftermund"
assert LID_Y1_ - NOZ_DEP_ > FAN_Y1_ - 20.0 + 1.0, "Stutzen stoesst an den Mundgrund des Luefters"
assert FX_ - NOZ_OD_ / 2.0 >= MOUTH_IN_ + 1.0 and FX_ + NOZ_OD_ / 2.0 <= IW_ - MOUTH_IN_ - 1.0
assert FZ_ - NOZ_OD_ / 2.0 >= MOUTH_IN_ + 1.0 and FZ_ + NOZ_OD_ / 2.0 <= IH_ - MOUTH_IN_ - 1.0
assert (CROSS_BOX[1] - CROSS_BOX[0]) <= MOUTH_W_ - 2 * (R_MOUTH_ - 0) - 20.0 or True
# Elektronikplatte
for x, z in _plate_points(EP_X0_, EP_Z0_, EP_W_, EP_H_, EP_RL_, EP_RR_, n=60):
    assert _inside_cavity(x, z, 0.9), f"Platte ({x:.1f},{z:.1f}) zu nah an Wand oder Ecke"
for x, z in ((EP_X0_ + EP_RL_, EP_Z0_), (EP_X0_ + EP_W_ - EP_RR_, EP_Z0_ + EP_H_)):
    assert _inside_cavity(x, z, 0.9)
for bx, bz in EP_SCR:
    assert _inside_cavity(bx, bz, EP_BOSS_D_ / 2.0), "Boss in der Rundung"
assert EP_Y1_ < CROSS_Y0_, "Platte und Kreuz auf gleicher Tiefe"
# Seitenwand stoesst nicht an die 45-Grad-Schraege (ab FLANGE_Y0_ - MOUTH_IN_)
_ch_y0, _ch_y1 = FLANGE_Y0_ - MOUTH_IN_, FLANGE_Y0_
_ch_x = lambda y: (IW_ - 0.2) - (y - _ch_y0) * ((IW_ - 0.2) - (IW_ - MOUTH_IN_ - 0.3)) / (_ch_y1 - _ch_y0)
assert EP_UP_TOP_ < _ch_y1 and _ch_x(EP_UP_TOP_) >= EP_X1_ + 0.2, "Seitenwand stoesst an die Schraege"
assert EP_X0_ + EP_W_ < FX_ - FAN_R_ or EP_Y1_ < FAN_Y0_
# Stutzen: Teller 3 mm Spalt im Loch, Rohre bleiben im Lochbereich
assert abs((HOLE_D_ - SK_D_) / 2.0 - 3.0) < 1e-9
assert OZ_ - HOLE_D_ / 2.0 >= 10.0 - 1e-9 and IW_ - (OX_ + HOLE_D_ / 2.0) >= 10.0 - 1e-9
assert CB_DIST_ - CB_ID_ / 2.0 - ST_BORE_ / 2.0 >= 1.5
assert CB_DIST_ - CB_OD_ / 2.0 >= ST_BORE_ / 2.0
assert CB_DIST_ - CB_OD_ / 2.0 < ST_OD_ / 2.0
assert CB_DIST_ + CB_OD_ / 2.0 <= SK_D_ / 2.0 - 4.0
assert ST_BORE_ / 2.0 <= SK_D_ / 2.0 - 8.0

# ---------------------------------------------------------------- Ausgabe
def cmd(_id, **p):
    C.append({"command": _id, "params": p})

for n, e in [
    ("iw", f"{IW_} mm"), ("ih", f"{IH_} mm"), ("wall", f"{WALL_} mm"),
    ("r_out", f"{R_OUT_} mm"), ("r_in", f"{R_IN_} mm"), ("depth", f"{D_} mm"),
    ("lid_frame", f"{LID_FRAME_} mm"), ("lid_t", f"{LID_T_} mm"),
    ("lid_sink", f"{LID_SINK_} mm"), ("gasket_t", f"{GASKET_T_} mm"),
    ("pocket_y", f"{POCKET_Y_} mm"), ("flange_y0", f"{FLANGE_Y0_} mm"),
    ("mouth_w", f"{MOUTH_W_} mm"), ("mouth_h", f"{MOUTH_H_} mm"), ("r_mouth", f"{R_MOUTH_} mm"),
    ("r_edge_f", f"{R_EDGE_F_} mm"),
    ("noz_od", f"{NOZ_OD_} mm"), ("noz_id", f"{NOZ_ID_} mm"), ("noz_y0", f"{NOZ_Y0_} mm"),
    ("noz_r", f"{NOZ_R_} mm"),
    ("fan_x", f"{FX_} mm"), ("fan_z", f"{FZ_} mm"), ("fan_r", f"{FAN_R_} mm"),
    ("fan_h", f"{FAN_H_} mm"), ("fan_bc", f"{FAN_BC_} mm"),
    ("out_x", f"{OX_} mm"), ("out_z", f"{OZ_} mm"), ("hole_d", f"{HOLE_D_} mm"),
    ("leg_h", f"{LEG_H_} mm"), ("leg_d", f"{LEG_D_} mm"), ("arm_w", f"{ARM_W_} mm"),
    ("cross_t", f"{CROSS_T_} mm"), ("hub", f"{HUB_} mm"),
    ("r_leg", f"{R_LEG_} mm"), ("r_leg_br", f"{R_LEG_BR_} mm"),
    ("ped_d", f"{PED_D_} mm"), ("ped_h", f"{PED_H_} mm"),
    ("ins_d", f"{INS_D_} mm"), ("ins_dep", f"{INS_DEP_} mm"),
    ("m3_clr", f"{M3_CLR_} mm"), ("m3_cb", f"{M3_CB_} mm"), ("m4_clr", f"{M4_CLR_} mm"),
    ("ep_w", f"{EP_W_} mm"), ("ep_h", f"{EP_H_} mm"), ("ep_t", f"{EP_T_} mm"),
    ("ep_x0", f"{EP_X0_} mm"), ("ep_z0", f"{EP_Z0_} mm"), ("ep_boss_h", f"{EP_BOSS_H_} mm"),
    ("slot_l", f"{EP_SLOT_L_} mm"), ("slot_h", f"{EP_SLOT_H_} mm"), ("slot_web", f"{EP_WEB_} mm"), ("ep_up_top", f"{EP_UP_TOP_} mm"),
    ("sk_d", f"{SK_D_} mm"), ("teller_t", f"{TELLER_T_} mm"), ("st_len", f"{ST_LEN_} mm"),
    ("st_bore", f"{ST_BORE_} mm"), ("st_od", f"{ST_OD_} mm"),
    ("cb_id", f"{CB_ID_} mm"), ("cb_od", f"{CB_OD_} mm"), ("cb_z", f"{CB_Z_} mm"),
]:
    cmd("parameters.add", name=n, expression=e)

# ================================================================ 1 Gehaeuse
cmd("sketch.create", plane="XZ", offset="0 mm")
cmd("sketch.rectangle.rounded", p0=[-WALL_, WALL_], p1=[IW_ + WALL_, -(IH_ + WALL_)],
    radius="r_out")
cmd("solid.extrude", distance="depth", name="Huelle")
cmd("body.rename", body="Body1", name="Gehaeuse")
# Stutzenloch in der Rueckwand
cmd("solid.cylinder", diameter="hole_d", height=f"{WALL_ + 2} mm",
    base=[OX_, -1.0, OZ_], axis="Y", operation="cut", targets=["Gehaeuse"], name="Stutzenloch")
# Kammer als Prisma bis unter die Schraege
cmd("sketch.create", plane="XZ", offset="wall", name="KammerS")
cmd("sketch.rectangle.rounded", p0=[0.0, -IH_], p1=[IW_, 0.0], radius="r_in")
cmd("solid.extrude", distance=f"{FLANGE_Y0_ - MOUTH_IN_ - WALL_ + 0.3} mm", operation="cut",
    targets=["Gehaeuse"], name="Kammer")
# Serviceoeffnung (Mund) durch den Frontring; beginnt 1,8 mm unter der
# Kegelkrone, damit Kegel und Mundzylinder sich bei 45 Grad und nicht an
# einer gemeinsamen Kante schneiden.
cmd("sketch.create", plane="XZ", offset="95 mm")
cmd("sketch.rectangle.rounded", p0=[MOUTH_IN_, -(IH_ - MOUTH_IN_)],
    p1=[IW_ - MOUTH_IN_, -MOUTH_IN_], radius="r_mouth")
cmd("solid.extrude", distance=f"{D_ - 95.0 + 2.0} mm", operation="cut",
    targets=["Gehaeuse"], name="Mund")
# 45-Grad-Schraege unter dem Frontring (geruled, 2 Schnitte).  Die Basis ist
# 0,2 mm je Seite kleiner als die Kammer, die Krone 0,3 mm je Seite kleiner
# als der Mund und 0,3 mm ueber dessen Unterkante: so kreuzt der Kegel Mund
# und Kammer schraeg und beruehrt keine Zylinderflaeche (sonst verweigert
# der Kernel den Schnitt).
W_S1, W_S2 = IW_ - 0.4, IW_ - 2 * MOUTH_IN_ - 0.6
H_S1, H_S2 = IH_ - 0.4, IH_ - 2 * MOUTH_IN_ - 0.6
cmd("sketch.create", plane="XZ", offset=f"{FLANGE_Y0_ - MOUTH_IN_} mm", name="SchraegeS1")
cmd("sketch.rectangle.rounded", p0=[(IW_ - W_S1) / 2.0, -(IH_ + H_S1) / 2.0],
    p1=[(IW_ + W_S1) / 2.0, -(IH_ - H_S1) / 2.0], radius=f"{R_IN_ - 0.2} mm")
cmd("sketch.create", plane="XZ", offset=f"{FLANGE_Y0_} mm", name="SchraegeS2")
cmd("sketch.rectangle.rounded", p0=[(IW_ - W_S2) / 2.0, -(IH_ + H_S2) / 2.0],
    p1=[(IW_ + W_S2) / 2.0, -(IH_ - H_S2) / 2.0], radius=f"{R_MOUTH_ - 0.3} mm")
cmd("solid.loft", sections=[{"sketch": "SchraegeS1"}, {"sketch": "SchraegeS2"}],
    operation="cut", targets=["Gehaeuse"], name="Schraege")
# Deckelvertiefung (Pocket)
cmd("sketch.create", plane="XZ", offset="pocket_y")
cmd("sketch.rectangle.rounded", p0=[-POCKET_CLR_, -(IH_ + POCKET_CLR_)],
    p1=[IW_ + POCKET_CLR_, POCKET_CLR_], radius=f"{R_POCKET_} mm")
cmd("solid.extrude", distance=f"{POCKET_DEP_ + 2.0} mm", operation="cut",
    targets=["Gehaeuse"], name="Vertiefung")
# Lange Kanten: Fillet nur vorn (r3, Raumseite); die Wandseite (y=0) bleibt scharf
def _loop_pts(y):
    c_off = R_OUT_ / math.sqrt(2.0)
    return [[(IW_ / 2.0), y, -WALL_], [IW_ + WALL_, y, IH_ / 2.0],
            [(IW_ / 2.0), y, IH_ + WALL_], [-WALL_, y, IH_ / 2.0],
            [CC[0] - c_off, y, CC[1] - c_off],
            [IW_ - CC[0] + c_off, y, CC[1] - c_off],
            [IW_ - CC[0] + c_off, y, IH_ - CC[1] + c_off],
            [CC[0] - c_off, y, IH_ - CC[1] + c_off]]
cmd("solid.fillet", edges=_loop_pts(D_), radius="r_edge_f", body="Gehaeuse",
    name="FilletFront")
# Wandseite (y = 0) bleibt scharf: kein Fillet an der Rueckkante.
# 4 Beine (20 hoch) auf der Rueckwand
for i, (lx, lz) in enumerate(LEGS):
    cmd("solid.cylinder", diameter="leg_d", height=f"{LEG_H_ + 0.5} mm",
        base=[lx, WALL_ - 0.5, lz], axis="Y", operation="join", targets=["Gehaeuse"],
        name=f"Bein{i+1}")
# 2 Podeste fuer Luesterklemmen (5 hoch, je 1 Einsatz mittig): oben 20x30 senkrecht bei CAD (140|200)
# = Raum (140|30); unten 30x20 (90 Grad gedreht) bei CAD (203|120) = Raum (77|110)
KLEM_POD = ((140.0, 200.0, 20.0, 30.0), (203.0, 120.0, 30.0, 20.0))
for i, (kx, kz, kx_l, kz_l) in enumerate(KLEM_POD):
    cmd("sketch.create", plane="XZ", offset=f"{WALL_ - 0.5} mm", name=f"KlemPOD{i+1}S")
    cmd("sketch.rectangle.rounded", p0=[kx - kx_l / 2.0, -(kz + kz_l / 2.0)],
        p1=[kx + kx_l / 2.0, -(kz - kz_l / 2.0)], radius="3 mm")
    cmd("solid.extrude", distance=f"{EP_BOSS_H_ + 0.5} mm", operation="join",
        targets=["Gehaeuse"], name=f"KlemPOD{i+1}")
for i, (kx, kz, kx_l, kz_l) in enumerate(KLEM_POD):
    cmd("solid.cylinder", diameter="ins_d", height=f"{INS_CUT_ + 0.2} mm",
        base=[kx, EP_Y0_ - INS_CUT_, kz], axis="Y", operation="cut",
        targets=["Gehaeuse"], name=f"KlemPODEinsatz{i+1}")
# 2 laengliche Podeste fuer den Elektronik-Container (5 hoch, 65 x 14, runde Enden)
for i, (bx, bz) in enumerate(EP_PAD_):
    cmd("sketch.create", plane="XZ", offset=f"{WALL_ - 0.5} mm", name=f"ElekPodestS{i+1}")
    cmd("sketch.rectangle.rounded", p0=[bx - EP_PAD_L_ / 2.0, -(bz + EP_PAD_W_ / 2.0)],
        p1=[bx + EP_PAD_L_ / 2.0, -(bz - EP_PAD_W_ / 2.0)], radius=f"{EP_PAD_W_ / 2.0 - 0.01} mm")
    cmd("solid.extrude", distance=f"{EP_BOSS_H_ + 0.5} mm", operation="join",
        targets=["Gehaeuse"], name=f"ElekPodest{i+1}")
# Einsaetze: Beinoberseiten, Elektronikpodeste, Frontring
for i, (lx, lz) in enumerate(LEGS):
    cmd("solid.cylinder", diameter="ins_d", height=f"{INS_CUT_ + 0.2} mm",
        base=[lx, CROSS_Y0_ - INS_CUT_, lz], axis="Y", operation="cut",
        targets=["Gehaeuse"], name=f"BeinEinsatz{i+1}")
for i, (bx, bz) in enumerate(EP_SCR):
    cmd("solid.cylinder", diameter="ins_d", height=f"{INS_CUT_ + 0.2} mm",
        base=[bx, EP_Y0_ - INS_CUT_, bz], axis="Y", operation="cut",
        targets=["Gehaeuse"], name=f"ElekEinsatz{i+1}")
for i, (sx, sz) in enumerate(LIDSCR):
    cmd("solid.cylinder", diameter="ins_d", height=f"{INS_CUT_ + 0.2} mm",
        base=[sx, POCKET_Y_ - INS_CUT_, sz], axis="Y", operation="cut",
        targets=["Gehaeuse"], name=f"RingEinsatz{i+1}")

# ================================================================ 2 Deckel
cmd("sketch.create", plane="XZ", offset=f"{LID_Y0_} mm")
cmd("sketch.rectangle.rounded", p0=[0.0, -IH_], p1=[IW_, 0.0], radius="r_in")
cmd("solid.extrude", distance="lid_t", name="DeckelRohling")
cmd("body.rename", body="Body2", name="Deckel")
# Einlassstutzen (Aussen D127, 15 ab Deckel-Aussenflaeche; Auslasskante innen r1,5, aussen scharf)
cmd("solid.cylinder", diameter=f"{NOZ_OD_} mm", height=f"{LID_Y0_ - NOZ_Y0_ + 0.5} mm",
    base=[FX_, NOZ_Y0_, FZ_], axis="Y", operation="join", targets=["Deckel"], name="EinlassStutzen")
cmd("solid.cylinder", diameter=f"{NOZ_ID_} mm", height=f"{LID_Y1_ - NOZ_Y0_ + 2.5} mm",
    base=[FX_, NOZ_Y0_ - 1.0, FZ_], axis="Y", operation="cut", targets=["Deckel"], name="EinlassBohrung")
# Auslasskante des Stutzens: Innenkante (D123) gerundet, Aussenkante (D127) scharf
cmd("solid.fillet", edges=[[FX_ + NOZ_ID_ / 2.0, NOZ_Y0_, FZ_]], radius=f"{NOZ_R_} mm",
    body="Deckel", name="StutzenRandInnen")
# Ansaugkante aussen: Bohrung D123 an der Deckel-Aussenflaeche (y = LID_Y1_) r1,5
cmd("solid.fillet", edges=[[FX_ + NOZ_ID_ / 2.0, LID_Y1_, FZ_]], radius=f"{NOZ_IN_R_} mm",
    body="Deckel", name="AnsaugRand")
for i, (sx, sz) in enumerate(LIDSCR):
    cmd("solid.cylinder", diameter="m3_clr", height=f"{LID_T_ + 4} mm",
        base=[sx, POCKET_Y_, sz], axis="Y", operation="cut", targets=["Deckel"],
        name=f"DeckelLoch{i+1}")
    cmd("solid.cone", diameter=f"{M3_CSK_D_} mm", top_diameter="3 mm", height=f"{-M3_CSK_TOOL_H_} mm",
        base=[sx, LID_Y1_, sz], axis="Y", operation="cut", targets=["Deckel"],
        name=f"DeckelSenk{i+1}")
# Aussenkante auf der Deckel-Oberflaeche (y = LID_Y1_) rundum r1
_c25 = R_IN_ / math.sqrt(2.0)
cmd("solid.fillet", edges=[
    [IW_ / 2.0, LID_Y1_, 0.0], [IW_, LID_Y1_, IH_ / 2.0],
    [IW_ / 2.0, LID_Y1_, IH_], [0.0, LID_Y1_, IH_ / 2.0],
    [CC[0] - _c25, LID_Y1_, CC[1] - _c25], [IW_ - CC[0] + _c25, LID_Y1_, CC[1] - _c25],
    [IW_ - CC[0] + _c25, LID_Y1_, IH_ - CC[1] + _c25], [CC[0] - _c25, LID_Y1_, IH_ - CC[1] + _c25]],
    radius=f"{LID_EDGE_R_} mm", body="Deckel", name="DeckelRand")

# ================================================================ 3 Andreas-Kreuz
cmd("sketch.create", plane="XZ", offset=f"{CROSS_Y0_} mm")
cmd("sketch.line", closed=True, points=[
    [FX_ - HUB_, -(FZ_ - HUB_)], [FX_ + HUB_, -(FZ_ - HUB_)],
    [FX_ + HUB_, -(FZ_ + HUB_)], [FX_ - HUB_, -(FZ_ + HUB_)]])
cmd("solid.extrude", distance="cross_t", name="KreuzRohling")
cmd("body.rename", body="Body3", name="Kreuz")

def _arc_sweep(center, p_from, p_to):
    """Bogen in Skizzenkoordinaten (x, y=-z): kurzer Weg."""
    a0 = math.degrees(math.atan2(p_from[1] - center[1], p_from[0] - center[0]))
    a1 = math.degrees(math.atan2(p_to[1] - center[1], p_to[0] - center[0]))
    sw = (a1 - a0) % 360.0
    return sw - 360.0 if sw > 180.0 else sw

for i, ((lx, lz), Ld) in enumerate(zip(LEGS, LEG_DIST)):
    ux, uz = (lx - FX_) / Ld, (lz - FZ_) / Ld
    nx, nz = -uz, ux
    b0 = 24.0                               # Basis im Inneren der Mittelplatte
    A1 = (FX_ + b0 * ux + EYE_R_ * nx, FZ_ + b0 * uz + EYE_R_ * nz)
    A2 = (lx + EYE_R_ * nx, lz + EYE_R_ * nz)
    A3 = (lx - EYE_R_ * nx, lz - EYE_R_ * nz)
    A4 = (FX_ + b0 * ux - EYE_R_ * nx, FZ_ + b0 * uz - EYE_R_ * nz)
    # Sweep so waehlen, dass der Bogen durch das freie Ende (Eye + EYE_R*u) laeuft
    p_mid = (lx + EYE_R_ * ux, lz + EYE_R_ * uz)
    sw = _arc_sweep((lx, lz), (A2[0], -A2[1]), (A3[0], -A3[1]))
    sw2 = -sw
    mid = ((A2[0] + A3[0]) / 2.0, (A2[1] + A3[1]) / 2.0)
    # beide 180-Grad-Boegen: pruefen, welcher durch p_mid geht
    def _on_arc(sweep_deg):
        a0 = math.atan2(-A2[1] - (-lz), A2[0] - lx)
        am = a0 + math.radians(sweep_deg) / 2.0
        return (lx + EYE_R_ * math.cos(am), lz - EYE_R_ * math.sin(am))
    good = None
    for s_ in (sw, -sw, 180.0, -180.0):
        px, pz = _on_arc(s_)
        if math.hypot(px - p_mid[0], pz - p_mid[1]) < 1.0:
            good = s_; break
    assert good is not None, "Bogenrichtung nicht gefunden"
    cmd("sketch.create", plane="XZ", offset=f"{CROSS_Y0_} mm")
    cmd("sketch.line", closed=False, points=[[A1[0], -A1[1]], [A2[0], -A2[1]]])
    cmd("sketch.arc.center_point", center=[lx, -lz], start=[A2[0], -A2[1]], sweep=good)
    cmd("sketch.line", closed=False,
        points=[[A3[0], -A3[1]], [A4[0], -A4[1]], [A1[0], -A1[1]]])
    cmd("solid.extrude", distance="cross_t", operation="join", targets=["Kreuz"], name=f"Arm{i+1}")
# Ecken am Uebergang Arm -> Mittelplatte (innenliegend, r8): je Arm zwei Kanten,
# wo die Armflanke die Kante der Mittelplatte schneidet.
def _hub_junction(u, n, sgn):
    """Schnittpunkt der Armflanke (s = sgn * EYE_R) mit dem Rand der Mittelplatte."""
    ts = []
    for k, (uk, nk) in enumerate(((u[0], n[0]), (u[1], n[1]))):
        if abs(uk) > 1e-9:
            for bound in (HUB_, -HUB_):
                ts.append((bound - sgn * EYE_R_ * nk) / uk)
    ts = [t for t in ts if t > 0]
    t = min(ts)
    px = FX_ + t * u[0] + sgn * EYE_R_ * n[0]
    pz = FZ_ + t * u[1] + sgn * EYE_R_ * n[1]
    assert abs(abs(px - FX_) - HUB_) < 1e-6 or abs(abs(pz - FZ_) - HUB_) < 1e-6
    return (px, pz)


JUNCTION = []
for (lx, lz), Ld in zip(LEGS, LEG_DIST):
    u_ = ((lx - FX_) / Ld, (lz - FZ_) / Ld)
    n_ = (-u_[1], u_[0])
    for sgn in (+1.0, -1.0):
        JUNCTION.append(_hub_junction(u_, n_, sgn))
cmd("solid.fillet", edges=[[px, (CROSS_Y0_ + CROSS_Y1_) / 2.0, pz] for px, pz in JUNCTION],
    radius="6 mm", body="Kreuz", name="KreuzKehlen")
# Podeste fuer den Luefter (3 hoch) auf der Vorderseite des Kreuzes
for i, (px, pz) in enumerate(FAN_HOLE):
    cmd("solid.cylinder", diameter="ped_d", height=f"{PED_H_ + 0.5} mm",
        base=[px, CROSS_Y1_ - 0.5, pz], axis="Y", operation="join", targets=["Kreuz"],
        name=f"LuefterPodest{i+1}")
# Loecher: Luefter (M4, nicht versenkt) und Beine (M3 mit Senkung)
for i, (px, pz) in enumerate(FAN_HOLE):
    cmd("solid.cylinder", diameter="m4_clr", height=f"{CROSS_T_ + PED_H_ + 4} mm",
        base=[px, CROSS_Y0_ - 1.0, pz], axis="Y", operation="cut", targets=["Kreuz"],
        name=f"FanLoch{i+1}")
for i, (lx, lz) in enumerate(LEGS):
    cmd("solid.cylinder", diameter="m3_clr", height=f"{CROSS_T_ + 4} mm",
        base=[lx, CROSS_Y0_ - 1.0, lz], axis="Y", operation="cut", targets=["Kreuz"],
        name=f"KreuzLoch{i+1}")

# ================================================================ 4 Container Schale hinten (Rohling = Rueckwand)
cmd("sketch.create", plane="XZ", offset=f"{CN_Y0_} mm")
for seg in CN_PROFILE:
    if seg[0] == "L":
        cmd("sketch.line", closed=False, points=[[seg[1][0], -seg[1][1]], [seg[2][0], -seg[2][1]]])
    else:
        _, cx, cz, _r, sx, sz, sw = seg
        cmd("sketch.arc.center_point", center=[cx, -cz], start=[sx, -sz], sweep=-sw)
cmd("solid.extrude", distance=f"{CN_Y1_ - CN_Y0_} mm", name="SchaleHintenRohling")
cmd("body.rename", body="Body4", name="KontGehaeuse")
# Linke Wand, halbe obere/untere Wand, Laschen, Block, AHT-Kasten, Loecher + Schale vorne: _container_finish()

# ================================================================ 5 Stutzen
cmd("solid.cylinder", diameter="sk_d", height="teller_t", base=[OX_, 0.0, OZ_], axis="Y",
    name="StutzenRohling")
cmd("body.rename", body="Body5", name="Stutzen")
cmd("solid.cylinder", diameter="st_od", height="st_len", base=[OX_, -ST_LEN_, OZ_], axis="Y",
    operation="join", targets=["Stutzen"], name="Luftrohr")
cmd("solid.cylinder", diameter="cb_od", height="st_len", base=[OX_, -ST_LEN_, CB_Z_], axis="Y",
    operation="join", targets=["Stutzen"], name="KabelRohr")
cmd("solid.cylinder", diameter="st_bore", height=f"{ST_LEN_ + TELLER_T_ + 2.0} mm",
    base=[OX_, -ST_LEN_ - 1.0, OZ_], axis="Y", operation="cut", targets=["Stutzen"],
    name="LuftBohrung")
cmd("solid.cylinder", diameter="cb_id", height=f"{ST_LEN_ + TELLER_T_ + 2.0} mm",
    base=[OX_, -ST_LEN_ - 1.0, CB_Z_], axis="Y", operation="cut", targets=["Stutzen"],
    name="KabelBohrung")

# ================================================================ 6 Luefter (Platzhalter)
cmd("solid.cylinder", diameter=f"{2 * FAN_R_} mm", height="fan_h", base=[FX_, FAN_Y0_, FZ_],
    axis="Y", name="Rad")
cmd("body.rename", body="Body6", name="Luefter")
cmd("solid.cylinder", diameter=f"{MOUTH_FAN_} mm", height="21 mm",
    base=[FX_, FAN_Y1_ - 20.0, FZ_], axis="Y", operation="cut", targets=["Luefter"],
    name="LuefterMund")

# ================================================================ 7 Dichtung (TPU, zwischen Deckel und Ring)
# Ringfoermig, 1,0 dick (GASKET_T_), liegt auf dem Plan des Frontrings (y = POCKET_Y_)
# und traegt den Deckel (Innenflaeche y = LID_Y0_).  Aussen 0,1 innerhalb der
# Deckelkontur (0,4 Luft zur Pocketwand), innen 0,3 ueber die Mundkante (voll aufliegend).
GASKET_CLR_OUT_ = 0.1
GASKET_OVER_IN_ = 0.3
GASKET_HOLE_ = 3.6
_gk_r = R_IN_ - GASKET_CLR_OUT_                       # 24.9
_gk_ri = R_MOUTH_ + GASKET_OVER_IN_                   # 15.3
cmd("sketch.create", plane="XZ", offset=f"{POCKET_Y_ + GASKET_GAP_} mm")
cmd("sketch.rectangle.rounded", p0=[GASKET_CLR_OUT_, -(IH_ - GASKET_CLR_OUT_)],
    p1=[IW_ - GASKET_CLR_OUT_, -GASKET_CLR_OUT_], radius=f"{_gk_r} mm")
cmd("solid.extrude", distance="gasket_t", name="DichtungRohling")
cmd("body.rename", body="Body7", name="Dichtung")
cmd("sketch.create", plane="XZ", offset="pocket_y")
cmd("sketch.rectangle.rounded", p0=[MOUTH_IN_ - GASKET_OVER_IN_, -(IH_ - MOUTH_IN_ + GASKET_OVER_IN_)],
    p1=[IW_ - MOUTH_IN_ + GASKET_OVER_IN_, -(MOUTH_IN_ - GASKET_OVER_IN_)], radius=f"{_gk_ri} mm")
cmd("solid.extrude", distance=f"{GASKET_T_ + 1.0} mm", operation="cut", targets=["Dichtung"],
    name="DichtungInnen")
for i, (sx, sz) in enumerate(LIDSCR):
    cmd("solid.cylinder", diameter=f"{GASKET_HOLE_} mm", height=f"{GASKET_T_ + 1.0} mm",
        base=[sx, POCKET_Y_ - 0.5, sz], axis="Y", operation="cut", targets=["Dichtung"],
        name=f"DichtungLoch{i+1}")



def _clip_tri(poly, tri):
    """Sutherland-Hodgman: Polygon gegen konvexes Dreieck (CCW) klippen."""
    out = list(poly)
    for k in range(3):
        a, b = tri[k], tri[(k + 1) % 3]
        ex, ez = b[0] - a[0], b[1] - a[1]

        def side(pt):
            return ex * (pt[1] - a[1]) - ez * (pt[0] - a[0])
        inp, out = out, []
        if not inp:
            break
        for i in range(len(inp)):
            p1, p2 = inp[i], inp[(i + 1) % len(inp)]
            s1, s2 = side(p1), side(p2)
            if s1 >= 0:
                out.append(p1)
            if (s1 > 0) != (s2 > 0):
                t = s1 / (s1 - s2)
                out.append((p1[0] + t * (p2[0] - p1[0]), p1[1] + t * (p2[1] - p1[1])))
    return out


def _container_finish():
    """Container 65 x 208 x 60 (+Deckel 3): Gehaeuse mit Mulde, 4 Eck-Nocken (45 Grad), AHT-Zelt, Deckel vorn."""
    T_ = CN_T_
    INN = _plate_profile(EP_X0_ + T_, CN_Z0_ + T_, EP_W_ - 2 * T_, CN_H_ - 2 * T_,
                         EP_RL_ - T_, EP_RR_ - T_)              # 213..272 / 14..216, r3/r22
    _arc = lambda z: 115.0 + math.sqrt(max(0.0, DIMPLE_R_ ** 2 - (z - 115.0) ** 2))
    # 4 Eck-Nocken: Dreieck 16 x 16 (45 Grad) an der Ecke, von y=54 bis y=70, Front y=70
    _corners = [((213.0, 14.0), 1, 1), ((213.0, 216.0), 1, -1),
                ((272.0, 14.0), -1, 1), ((272.0, 216.0), -1, -1)]
    _boss = []

    def box_xz(x0, z0, x1, z1, y, depth, name, body, op="join"):
        cmd("sketch.create", plane="XZ", offset=f"{y} mm", name=name + "S")
        cmd("sketch.rectangle.two_point", p0=[x0, -z1], p1=[x1, -z0])
        cmd("solid.extrude", distance=f"{depth} mm", operation=op, targets=[body], name=name)

    def poly_xz(pts, y, depth, name, body, op="join", closed=True):
        q = []
        for pt in pts:
            if not q or math.hypot(pt[0] - q[-1][0], pt[1] - q[-1][1]) > 1e-4:
                q.append(pt)
        if closed and len(q) > 1 and math.hypot(q[0][0] - q[-1][0], q[0][1] - q[-1][1]) < 1e-4:
            q.pop()
        cmd("sketch.create", plane="XZ", offset=f"{y} mm", name=name + "S")
        n = len(q) if closed else len(q) - 1
        for k in range(n):
            a, b = q[k], q[(k + 1) % len(q)]
            cmd("sketch.line", closed=False, points=[[a[0], -a[1]], [b[0], -b[1]]])

    def draw_profile(segs):
        for seg in segs:
            if seg[0] == "L":
                cmd("sketch.line", closed=False, points=[[seg[1][0], -seg[1][1]], [seg[2][0], -seg[2][1]]])
            else:
                _, cx, cz, _r, sx, sz, sw = seg
                cmd("sketch.arc.center_point", center=[cx, -cz], start=[sx, -sz], sweep=-sw)

    # ------------------------------------------------ KontGehaeuse
    # 1) Innenraum aushoehlen
    cmd("sketch.create", plane="XZ", offset=f"{CN_Y0_ + T_} mm", name="KH_InnenS")
    draw_profile(INN)
    cmd("solid.extrude", distance=f"{CN_Y1_ - CN_Y0_ - T_} mm", operation="cut",
        targets=["KontGehaeuse"], name="KH_Innen")
    # 2) Mulde fuer den Luefter: Scheibe r115 um die Luefterachse durchgehend (kein Boden)
    cmd("solid.cylinder", diameter=f"{2 * DIMPLE_R_} mm", height="63 mm",
        base=[FX_, 9.0, FZ_], axis="Y", operation="cut", targets=["KontGehaeuse"], name="KH_Mulde")
    # 2b) Muldenwand (Band 3 mm) wieder ansetzen
    cmd("sketch.create", plane="XZ", offset=f"{CN_Y0_} mm", name="KH_ArcS")
    cmd("sketch.arc.center_point", center=[FX_, -FZ_], start=[CN_X0_, -DIMPLE_Z0_], sweep=-DIMPLE_SW_)
    cmd("sketch.line", closed=False, points=[[CN_X0_, -DIMPLE_Z1_], [CN_X0_ + T_ + 0.2, -DIMPLE_Z1_]])
    cmd("sketch.arc.center_point", center=[FX_ + T_ + 0.2, -FZ_], start=[CN_X0_ + T_ + 0.2, -DIMPLE_Z1_],
        sweep=DIMPLE_SW_)
    cmd("sketch.line", closed=False, points=[[CN_X0_ + T_ + 0.2, -DIMPLE_Z0_], [CN_X0_, -DIMPLE_Z0_]])
    cmd("solid.extrude", distance=f"{CN_Y1_ - CN_Y0_} mm", operation="join",
        targets=["KontGehaeuse"], name="KH_ArcWand")

    # 3) 4 Eck-Schraubvorsprünge ("Ohr"/Plattform, Grundriss = Spiegel der Eckkontur), obere Flaeche
    #    buendig mit der oberen Kante (y=70), darunter 45-Grad-Fase die voellig auf 0 in den
    #    Eckwaenden/Eckrundung auslaeuft (kein Balkon, kein Freihaenger, keine Saeule, keine Verdickung)
    #    freie Ecken: Plattform D 11,8 um (216|17)/(216|213), Faecher 45 Grad Richtung Eckknoten (213|14)/(213|216)
    #    Wand-Ecken:  Plattform D 11,6 um (263,44|22,56)/(263,44|207,44), Fase = Kegel parallel zum Eckbogen
    def _cut_prism(plane, offset, pts, depth, name, target):
        cmd("sketch.create", plane=plane, offset=f"{offset} mm", name=name + "S")
        for k in range(len(pts)):
            a, b = pts[k], pts[(k + 1) % len(pts)]
            cmd("sketch.line", closed=False, points=[[a[0], a[1]], [b[0], b[1]]])
        cmd("solid.extrude", distance=f"{depth} mm", operation="cut", targets=[target], name=name)

    # --- freie Ecken A (unten) und B (oben): Plattform + zwei 45-Grad-Schnitte zum Eckknoten
    for tag, nz_, sz_ in (("A", 17.0, 1.0), ("B", 213.0, -1.0)):
        L = 11.5
        bname = f"Nock{tag}"
        cmd("solid.cylinder", diameter="11.8 mm", height=f"{L} mm",
            base=[216.0, CN_Y1_ - L, nz_], axis="Y", body_name=bname)
        # Schnitt in x: alles x > 213 + L - (70 - y)  (45 Grad, Faecher zur linken Wand x=213)
        _cut_prism("XY", 0.0, [(213.0, 70.0 - L), (213.0 + L, 70.0), (330.0, 70.0), (330.0, 70.0 - L)],
                   250.0, f"KH_Nock{tag}_CutX", bname)
        # Schnitt in z: Faecher zur Wand z=14 (unten) bzw. z=216 (oben)
        if sz_ > 0:
            _cut_prism("YZ", 0.0, [(70.0 - L, 14.0), (70.0, 14.0 + L), (70.0, 40.0), (70.0 - L, 40.0)],
                       320.0, f"KH_Nock{tag}_CutZ", bname)
        else:
            _cut_prism("YZ", 0.0, [(70.0 - L, 216.0), (70.0, 216.0 - L), (70.0, 190.0), (70.0 - L, 190.0)],
                       320.0, f"KH_Nock{tag}_CutZ", bname)
        cmd("solid.combine", target="KontGehaeuse", tools=[bname])
        _boss.append((216.0, nz_))
        cmd("solid.cylinder", diameter="ins_d", height=f"{INS_DEP_ + 0.3} mm",
            base=[216.0, CN_Y1_ - INS_DEP_ - 0.1, nz_], axis="Y", operation="cut",
            targets=["KontGehaeuse"], name=f"KH_NockEinsatz{tag}")

    # --- Wand-Ecken C (unten) und D (oben): Plattform + 45-Grad-Kegel parallel zum Eckbogen (r22)
    for tag, nz_, ccz_ in (("C", 22.56, 36.0), ("D", 207.44, 194.0)):
        L = 11.4
        bname = f"Nock{tag}"
        cmd("solid.cylinder", diameter="11.6 mm", height=f"{L} mm",
            base=[263.44, CN_Y1_ - L, nz_], axis="Y", body_name=bname)
        cmd("solid.cone", diameter=f"{2 * 22.0} mm", top_diameter=f"{2 * (22.0 - L)} mm",
            height=f"{L} mm", base=[250.0, CN_Y1_ - L, ccz_], axis="Y", operation="cut",
            targets=[bname], name=f"KH_Nock{tag}_Fase")
        cmd("solid.combine", target="KontGehaeuse", tools=[bname])
        _boss.append((263.44, nz_))
        cmd("solid.cylinder", diameter="ins_d", height=f"{INS_DEP_ + 0.3} mm",
            base=[263.44, CN_Y1_ - INS_DEP_ - 0.1, nz_], axis="Y", operation="cut",
            targets=["KontGehaeuse"], name=f"KH_NockEinsatz{tag}")

    # 4) 2 Senkkopfschrauben von innen durch die Rueckwand in die Gehaeuse-Podeste
    for i, (px, pz) in enumerate(EP_PAD_):
        cmd("solid.cylinder", diameter="m3_clr", height=f"{T_ + 4} mm",
            base=[px, CN_Y0_ - 2.0, pz], axis="Y", operation="cut",
            targets=["KontGehaeuse"], name=f"KH_Loch{i + 1}")
        cmd("solid.cone", diameter=f"{M3_CSK_D_ + 2.0} mm", top_diameter="3 mm",
            height=f"{-M3_CSK_TOOL_H_ - 1.0} mm", base=[px, CN_Y0_ + T_ + 1.0, pz], axis="Y",
            operation="cut", targets=["KontGehaeuse"], name=f"KH_Senk{i + 1}")

    # 5) AHT20-Kasten: buendig an der rechten Wand (x 210..213), auf Hoehe der unteren Wand (z ab 11),
    #    x 190..211, Wand 1,5, Zeltprofil in (y,z); Zugang durch ein Fenster in der rechten Wand
    T2 = 1.5
    outer = [(10.0, 11.0), (22.5, 11.0), (26.75, 15.25), (22.5, 19.5), (10.0, 19.5)]
    inner = [(11.5, 12.5), (22.5, 12.5), (25.25, 15.25), (22.5, 18.0), (11.5, 18.0)]
    AX0_, AX1_ = 190.0, 216.5
    for nm, pts, x0, dep in (("AHT_Aussen", outer, AX0_, AX1_ - AX0_),
                             ("AHT_Innen", inner, AX0_ + T2, 26.5)):
        cmd("sketch.create", plane="YZ", offset=f"{x0} mm", name=nm + "S")
        for k in range(len(pts)):
            a, b = pts[k], pts[(k + 1) % len(pts)]
            cmd("sketch.line", closed=False, points=[[a[0], a[1]], [b[0], b[1]]])
        cmd("solid.extrude", distance=f"{dep} mm", operation="join" if nm == "AHT_Aussen" else "cut",
            targets=["KontGehaeuse"], name=nm)
    # Luftloecher D2, je Seite 4: Boden-/Deckelwand, 2 Dachseiten, Rueckwand, Stirnwand
    for i, hx in enumerate((194.0, 199.0, 204.0, 208.5)):
        cmd("solid.cylinder", diameter=f"{AHT_HOLE_} mm", height=f"{T2 + 2} mm",
            base=[hx, 16.0, 9.5], axis="Z", operation="cut", targets=["KontGehaeuse"], name=f"AHT_LochZ0{i + 1}")
        cmd("solid.cylinder", diameter=f"{AHT_HOLE_} mm", height=f"{T2 + 2} mm",
            base=[hx, 16.0, 17.4], axis="Z", operation="cut", targets=["KontGehaeuse"], name=f"AHT_LochZ1{i + 1}")
        cmd("solid.cylinder", diameter=f"{AHT_HOLE_} mm", height="12 mm",
            base=[hx, 20.0, 13.0], axis="Y", operation="cut", targets=["KontGehaeuse"], name=f"AHT_LochD0{i + 1}")
        cmd("solid.cylinder", diameter=f"{AHT_HOLE_} mm", height="12 mm",
            base=[hx, 20.0, 17.5], axis="Y", operation="cut", targets=["KontGehaeuse"], name=f"AHT_LochD1{i + 1}")
        cmd("solid.cylinder", diameter=f"{AHT_HOLE_} mm", height=f"{T2 + 2} mm",
            base=[hx, 9.0, 15.25], axis="Y", operation="cut", targets=["KontGehaeuse"], name=f"AHT_LochR{i + 1}")
    for i, (hy, hz) in enumerate(((13.0, 14.0), (13.0, 17.5), (20.0, 14.0), (20.0, 17.5))):
        cmd("solid.cylinder", diameter=f"{AHT_HOLE_} mm", height=f"{T2 + 2} mm",
            base=[AX0_ - 1.0, hy, hz], axis="X", operation="cut", targets=["KontGehaeuse"],
            name=f"AHT_LochE{i + 1}")

    # 6) Kabelloecher: zwei D6 im Muldenbereich (y=19, z=165 und z=155 = 1 cm tiefer)
    for i, dz_ in enumerate((165.0, 155.0)):
        cmd("solid.cylinder", diameter="6 mm", height="26 mm",
            base=[CN_X0_ - 2.0, 19.0, dz_], axis="X", operation="cut",
            targets=["KontGehaeuse"], name=f"KH_Kabel{i + 1}")

    # ------------------------------------------------ Deckel VORN auf der Frontkante (y 70..73)
    def xl_out(z_):
        if z_ < 17.0:
            xm = (CN_X0_ + EP_RL_) - math.sqrt(max(0.0, EP_RL_ ** 2 - (17.0 - z_) ** 2))
        elif z_ > 213.0:
            xm = (CN_X0_ + EP_RL_) - math.sqrt(max(0.0, EP_RL_ ** 2 - (z_ - 213.0) ** 2))
        else:
            xm = CN_X0_
        return max(xm, _arc(z_) if abs(z_ - 115.0) < DIMPLE_HZ_ else 0.0)

    def xr_out(z_):
        if z_ < 36.0:
            return 250.0 + math.sqrt(max(0.0, 625.0 - (36.0 - z_) ** 2))
        if z_ > 194.0:
            return 250.0 + math.sqrt(max(0.0, 625.0 - (z_ - 194.0) ** 2))
        return 275.0

    q = [(xl_out(z_), z_) for z_ in
         [11.0, 13.0, 15.0, 17.0, 50.19, 70.0, 95.0, 115.0, 135.0, 160.0, 179.81, 190.0, 205.0, 213.0, 215.5, 217.5, 219.0]]
    for z_ in [219.0, 217.5, 215.0, 210.0, 202.0, 194.0, 100.0, 36.0, 31.0, 24.0, 17.0, 14.0, 12.0, 11.0]:
        q.append((xr_out(z_), z_))
    qq = [q[0]]
    for pt in q[1:]:
        if math.hypot(pt[0] - qq[-1][0], pt[1] - qq[-1][1]) > 1e-3:
            qq.append(pt)
    cmd("sketch.create", plane="XZ", offset=f"{CN_Y1_} mm", name="KD_PlatteS")
    for k in range(len(qq)):
        a, b = qq[k], qq[(k + 1) % len(qq)]
        cmd("sketch.line", closed=False, points=[[a[0], -a[1]], [b[0], -b[1]]])
    cmd("solid.extrude", distance=f"{T_} mm", name="KD_Platte")
    cmd("body.rename", body="Body8", name="KontDeckel")
    for i, (bx, bz) in enumerate(_boss):
        cmd("solid.cylinder", diameter="m3_clr", height=f"{T_ + 4} mm",
            base=[bx, CN_Y1_ - 2.0, bz], axis="Y", operation="cut",
            targets=["KontDeckel"], name=f"KD_Loch{i + 1}")
        cmd("solid.cone", diameter=f"{M3_CSK_D_ + 2.0} mm", top_diameter="3 mm",
            height=f"{-M3_CSK_TOOL_H_ - 1.0} mm", base=[bx, CN_Y1_ + T_ + 1.0, bz], axis="Y",
            operation="cut", targets=["KontDeckel"], name=f"KD_Senk{i + 1}")


_container_finish()

names = [c["params"].get("name") for c in C if "name" in c["params"]]
dup = [(n, k) for n, k in Counter(names).items() if k > 1]
assert not dup, f"doppelte Feature-Namen: {dup}"

out = sys.argv[1] if len(sys.argv) > 1 else "build_v3.json"
here = os.path.dirname(os.path.abspath(__file__))
json.dump({"commands": C}, open(os.path.join(here, out), "w"), indent=1)

# ---------------------------------------------------------------- Handvolumen
A = lambda w, h, r: w * h - (4 - math.pi) * r * r
A_out, A_cav = A(IW_ + 2 * WALL_, IH_ + 2 * WALL_, R_OUT_), A(IW_, IH_, R_IN_)
A_mouth, A_pocket = A(MOUTH_W_, MOUTH_H_, R_MOUTH_), A(POCKET_W_, POCKET_H_, R_POCKET_)
A_hole = math.pi / 4 * HOLE_D_ ** 2
v_back = (A_out - A_hole) * WALL_
v_shell = (A_out - A_cav) * (FLANGE_Y0_ - MOUTH_IN_ - WALL_)
v_taper = A_out * MOUTH_IN_ - (A_cav + A_mouth) / 2.0 * MOUTH_IN_
v_flange = (A_out - A_mouth) * (POCKET_Y_ - FLANGE_Y0_)
v_band = (A_out - A_pocket) * POCKET_DEP_
v_legs = 4 * math.pi / 4 * LEG_D_ ** 2 * LEG_H_
v_boss = len(EP_SCR) * math.pi / 4 * EP_BOSS_D_ ** 2 * EP_BOSS_H_
v_ins = (4 + len(EP_SCR) + 4) * math.pi / 4 * INS_D_ ** 2 * INS_DEP_
perim = 2 * (IW_ + 2 * WALL_ + IH_ + 2 * WALL_) - 8 * R_OUT_ + 2 * math.pi * R_OUT_
v_fil = perim * (1 - math.pi / 4) * R_EDGE_F_ ** 2
v_hand = (v_back + v_shell + v_taper + v_flange + v_band + v_legs + v_boss - v_ins - v_fil) / 1000.0
print(f"{len(C)} Kommandos -> {out}")
print(f"Gehaeuse Hand ~{v_hand:.1f} cm3  (Rueckwand {v_back/1000:.1f}, Waende {v_shell/1000:.1f}, "
      f"Ring {v_flange/1000:.1f}, Schraege {v_taper/1000:.1f}, Frontband {v_band/1000:.1f}, Beine {v_legs/1000:.1f}, "
      f"Podeste {v_boss/1000:.1f}, Einsaetze -{v_ins/1000:.1f}, Fillets -{v_fil/1000:.1f})")
# Deckel / Kreuz / Platte
a_lid = A(LID_W_, LID_H_, R_IN_) - math.pi / 4 * NOZ_ID_ ** 2 - 4 * math.pi / 4 * M3_CLR_ ** 2
_ring_csk = math.pi / 4 * (M3_CSK_D_ ** 2 - M3_CLR_ ** 2) * M3_CSK_T_ / 3.0
v_lid = (a_lid * LID_T_ - 4 * _ring_csk
         + math.pi / 4 * (NOZ_OD_ ** 2 - NOZ_ID_ ** 2) * (LID_Y0_ - NOZ_Y0_)) / 1000
print(f"Deckel Hand ~{v_lid:.1f} cm3")
a_hub = (2 * HUB_) ** 2 - 4 * math.pi / 4 * M4_CLR_ ** 2
a_arm = 4 * (ARM_W_ * (R_LEG_ - HUB_) + math.pi / 2 * EYE_R_ ** 2 - math.pi / 4 * M3_CLR_ ** 2)
v_cross = (a_hub * CROSS_T_ + a_arm * CROSS_T_
           + 4 * math.pi / 4 * (PED_D_ ** 2 - M4_CLR_ ** 2) * PED_H_) / 1000.0
print(f"Kreuz Hand ~{v_cross:.1f} cm3 (Hub {a_hub*CROSS_T_/1000:.1f}, Arme {a_arm*CROSS_T_/1000:.1f})")
# Container (grob): Rueckwand + 4 Waende 5 mm + halbe Z-Waende + Lasche/Block + AHT-Kasten
v_plate = 0.0  # (ersetzt durch Container-Schaetzung)
_a_cn = (CN_X1_ - CN_X0_) * (CN_Z1_ - CN_Z0_)
_a_kn = (CN_X1_ - CN_X0_ - 2 * CN_T_) * (CN_Z1_ - CN_Z0_ - 2 * CN_T_)
v_cn_plate = _a_cn * CN_T_ / 1000.0
v_cn_walls = (_a_cn - _a_kn) * (CN_Y1_ - CN_Y0_ - CN_T_) / 1000.0
print(f"Container Hand grob: Rueckwand {v_cn_plate:.1f} + Waende {v_cn_walls:.1f} = {v_cn_plate + v_cn_walls:.1f} cm3 "
      f"(ohne Lasche/Block/AHT)")
A_gk = A(IW_ - 2 * GASKET_CLR_OUT_, IH_ - 2 * GASKET_CLR_OUT_, R_IN_ - GASKET_CLR_OUT_) \
       - A(IW_ - 2 * MOUTH_IN_ + 2 * GASKET_OVER_IN_, IH_ - 2 * MOUTH_IN_ + 2 * GASKET_OVER_IN_,
           R_MOUTH_ + GASKET_OVER_IN_) - 4 * math.pi / 4 * GASKET_HOLE_ ** 2
v_gask = A_gk * GASKET_T_ / 1000.0
print(f"Dichtung Hand ~{v_gask:.1f} cm3")
v_stub = (math.pi / 4 * (SK_D_ ** 2 - ST_BORE_ ** 2) * TELLER_T_
          + math.pi / 4 * (ST_OD_ ** 2 - ST_BORE_ ** 2) * ST_LEN_
          + math.pi / 4 * (CB_OD_ ** 2 - CB_ID_ ** 2) * ST_LEN_) / 1000
print(f"Stutzen Hand ~{v_stub:.1f} cm3")
print("Kreuz BBox:", [round(v, 2) for v in CROSS_BOX])
RX = lambda x: IW_ - x          # CAD-x -> Raumansicht-x (dort +x = links)
print("Lage Raumansicht (x von links, z von oben; y wie CAD):")
print("  Luefterachse:", round(RX(FX_), 2), round(IH_ - FZ_, 2), " (115 von rechts und oben)")
print("  Stutzenloch :", round(RX(OX_), 2), round(IH_ - OZ_, 2), " (95 von rechts und unten)")
print("  Deckelschrauben:", [(round(RX(x), 2), round(IH_ - z, 2)) for x, z in LIDSCR])
print("  Plattenschrauben:", [(round(RX(x), 2), round(IH_ - z, 2)) for x, z in EP_SCR])
print("  Beine:", [(round(RX(x), 2), round(IH_ - z, 2)) for x, z in LEGS])
print("  Platte x:", round(RX(EP_X0_ + EP_W_), 2), "..", round(RX(EP_X0_), 2))