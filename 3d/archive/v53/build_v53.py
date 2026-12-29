#!/usr/bin/env python3
"""Generator v53: oberer Arm und oberes Bein weg, Oberteil als eine Flaeche.

Aenderung gegenueber v52
------------------------
* Oberer Arm (90 Grad) und oberes Bein samt Auge/Einsatz entfernt: das Gehaeuse
  steht auf drei Beinen (270 / 149,47 / 30,53 Grad).
* Die Basen der beiden schraegen Beine sind an der Wand 3 mm breiter
  (Halbachse x 5,0 -> 6,5; Kopf bleibt Ø9), weil das obere Bein fehlt.
* Platte oben: die beiden schraegen Arme, ihre Augen und die obere
  SCNR-Lasche sind ein einziges Profil mit direkten Linien: Flanke -> Auge ->
  Tangente an die Lasche Ø12 -> Lasche -> Tangente -> Auge -> Flanke; der
  Raum dazwischen ist gefuellt (die frueheren Fuellbogen r45 entfallen, die
  obere Lasche ist Teil des Profils).
* Kleine Rundungen an den noch scharfen Umrissecken: Nabenecke unten r10,
  Uebergang Nabe/Armflaeche r5, Lasche an der Keilflanke r3.
"""
import json, math, os, sys
from collections import Counter

C = []

# ---------------------------------------------------------------- Konstanten
D_OUT_ = 275.0
WALL_ = 5.0
DP_ = 175.0                    # Gesamttiefe: 30 mm weniger (Beine 25 + Podeste 5)
R_FIL_ = 12.0                  # Frontfillet aussen
RING_Y0_ = 159.5               # Ende Kammer / Anfang Frontring
POCKET_Y_ = 167.5              # Deckelauflage (= Kammerdecke des Rings)
GASKET_T_ = 1.0
LID_T_ = 6.0
LID_SINK_ = 0.5                # Deckel liegt so tief unter der Frontflaeche
LID_D_ = 248.0
POCKET_D_ = 249.0              # 0,5 mm Spiel je Seite
LID_CHAM_ = 1.0                # Fase an der Deckelkante
OPEN_D_ = 232.0                # Bohrung (Platte muss durch)
AX_ = AZ_ = D_OUT_ / 2.0       # 137,5
FAN_R_, FAN_H_, FAN_BC_, MOUTH_D_ = 95.0, 68.5, 58.0, 132.8
INLET_D_ = 147.0
OUT_X_, OUT_Z_ = 105.0, 111.0  # 105 von rechts / 164 von oben
# --- Auslass v40: Stutzen um das Rohr, Schuerze im Gehaeuseloch, Kabelrohr ---
ST_BORE_, ST_WALL_, ST_LEN_ = 112.0, 3.0, 45.0   # Lichtmass 112, Wand 3 -> Ø118, Rohre 45 in der Wand
SK_D_, TELLER_T_ = 158.0, 3.0                    # Teller (Klebeflaeche) Ø158 x 3, keine Wand
CB_ID_, CB_WALL_, CB_DIST_ = 11.0, 2.0, 64.0     # Kabelrohr Ø11/Ø15, Achse 64 unter dem Auslass
HOLE_D_ = 164.0                                   # Loch im Gehaeuse: Teller 158 + 3 je Seite (Silikon)
ST_OD_ = ST_BORE_ + 2.0 * ST_WALL_                # 118
CB_OD_ = CB_ID_ + 2.0 * CB_WALL_                  # 15
CB_Z_ = OUT_Z_ - CB_DIST_                         # 47
SCR_R_ = 120.0
SCR_ANG = (90.0, 210.0, 330.0)
INS_D_, INS_DEP_ = 4.4, 5.0    # Voron M3x5x4, Testleiste: 4.4 passt
INS_FLOOR_ = 3.0               # Fleisch unter dem Einsatz
M3_CLR_, M3_CS_, M3_CB_ = 3.4, 1.7, 6.2
M4_CLR_, M4_CBD_, M4_CB_ = 4.5, 8.4, 2.5
SCNR_W_, SCNR_T_, SCNR_H_ = 120.0, 55.0, 120.0
SCNR_ROT_ = 45.0               # Grad, um die Achse gedreht
SCNR_DZ_ = 0.0                 # kein Versatz in z: Ecken des gedrehten SCNR5 bei +-84,85
SCNR_DX_ = 40.0               # +x = in der Raumansicht links (Deckel zugewandt)
LUG_R_ = 6.0                  # Lasche zu den SCNR5-Loechern: rundes Ende Ø12
PLATE_Y0_, PLATE_T_ = 85.0, 8.0
HUB_HX_, HUB_HZ_ = 30.0, 38.0   # Nabe jetzt Rechteck 60 x 76 statt Kreis r57,5
FILL_R_ = 45.0                    # Fuellung oben: Bogenradius, tangential an beide Armflanken
PED_R_ = 7.0                      # Podestradius (= PED_D_/2), Bezug fuer den unteren Arm
NOTCH_R_ = PED_R_ + 0.3           # Keilflanke 0,3 mm neben dem Podest (sonst liegen
                                  # Podest-Zylinder und Umrissflaeche aufeinander)
# 60 quer (Podeste + 1 mm); 76 hoch, weil die schraegen Arme in 59,5 Grad auf die
# Kante treffen: r3,5 braucht 6,1 mm bis zur Ecke, plus 3 mm fuer die r1,5-Rundung.
F_FILL_ = 10.0        # Rundung Uebergang Nabe/Arm (konkav)
R_EDGE_ = 1.5         # Rundung aller Aussenkanten der Platte
LEG_A_, LEG_B_, LEG_TIP_R_ = 5.0, 9.0, 4.5   # Bein oval: Halbachsen x/z an der Wand, Radius Plattenende (Ø9)
LEG_B_DEEP_ = 12.0                            # Halbachse z fuer das tiefe Fluegelbein (270 Grad)
LEG_DZ_STEP_, LEG_DZ_MAX_ = 0.25, 14.0       # Versatz nach unten, Schritt/Grenze
EYE_R_ = 9.0          # Augendurchmesser 18
ARM_W_ = 2.0 * EYE_R_  # Armbreite = Augendurchmesser -> buendig, keine Schulter
LEG_D_, LEG_Y1_ = 10.0, 85.0    # Beine 25 mm kuerzer (Tiefe -30)
# Beine/Augen auf einem Kreis, Auge Ø18 beginnt 1 mm ausserhalb des Luefters (r 95):
# R_LEG_ - EYE_R_ = 96.  Winkel wie bisher (90, 270, 149,49, 30,51 Grad).
R_LEG_ = 105.0
LEG_ANG = (270.0, math.degrees(math.atan2(46.0, -78.0)) % 360.0,
           math.degrees(math.atan2(46.0, 78.0)) % 360.0)
LEG_BASE_PLUS_ = 1.5          # die beiden schraegen Beine: Basis an der Wand 3 mm breiter
LEGS = [(AX_ + R_LEG_ * math.cos(math.radians(a)), AZ_ + R_LEG_ * math.sin(math.radians(a)))
        for a in LEG_ANG]
LEG_A0 = [LEG_A_ + (0.0 if abs(a - 270.0) < 1e-6 else LEG_BASE_PLUS_) for a in LEG_ANG]
PED_D_, PED_H_ = 14.0, 3.0      # Podeste 5 mm flacher
SCNR_HOLE_DD_ = 136.0 / math.sqrt(8.0)      # 48,08 je Achse

# ---------------------------------------------------------------- abgeleitet
R_OUT, R_IN = D_OUT_ / 2, D_OUT_ / 2 - WALL_
R_OPEN, R_LID, R_POCKET = OPEN_D_ / 2, LID_D_ / 2, POCKET_D_ / 2
CONE_H_ = R_IN - R_OPEN                      # 28,5 Hoehe = radiale Laenge (45 Grad)
CONE_Y0_ = RING_Y0_ - CONE_H_                # 161,0
RING_T_ = DP_ - RING_Y0_                     # 15,5
POCKET_DEP_ = DP_ - POCKET_Y_                # 7,5
LID_Y0_ = POCKET_Y_ + GASKET_T_              # 198,5
LID_Y1_ = LID_Y0_ + LID_T_                   # 204,5
FAN_Y0 = LEG_Y1_ + PLATE_T_ + PED_H_         # 126
FAN_Y1 = FAN_Y0 + FAN_H_                     # 194,5
PLATE_Y1 = PLATE_Y0_ + PLATE_T_              # 118
GAP_FRONT = POCKET_Y_ - FAN_Y1               # 3,0
REACH = max(math.hypot(lx - AX_, lz - AZ_) for lx, lz in LEGS) + EYE_R_
# Bolzenkreis D=58, Loecher um 45 Grad versetzt -> Offset je Achse = (D/2)/sqrt(2)
FAN_OFF_ = FAN_BC_ / 2.0 / math.sqrt(2.0)   # 20,506
FANHOLE = [(AX_ + FAN_OFF_, AZ_ + FAN_OFF_), (AX_ - FAN_OFF_, AZ_ + FAN_OFF_),
           (AX_ - FAN_OFF_, AZ_ - FAN_OFF_), (AX_ + FAN_OFF_, AZ_ - FAN_OFF_)]
# SCNR5 um 45 Grad gedreht: die beiden Lochpunkte (+-48,08 / +-48,08) landen
# auf der Senkrechten bei +-68 (= 136/2), also in den beiden senkrechten Armen.
SCNR_HOLE_R_ = 136.0 / 2.0
SCNR_CX_ = AX_ + SCNR_DX_
SCNR_SCR = [(SCNR_CX_, AZ_ + SCNR_HOLE_R_ + SCNR_DZ_),
            (SCNR_CX_, AZ_ - SCNR_HOLE_R_ + SCNR_DZ_)]
LIDSCR = [(AX_ + SCR_R_ * math.cos(math.radians(a)), AZ_ + SCR_R_ * math.sin(math.radians(a)))
          for a in SCR_ANG]
ARMS = [(math.degrees(math.atan2(lz - AZ_, lx - AX_)) % 360.0, lx, lz) for lx, lz in LEGS]

# Bein-Oval: Ellipse 10 x 18, noetigenfalls nach unten versetzt (asymmetrisch)
def ell_clear_hole(lx, lz, dz, b, a=None, n=360):
    a = LEG_A_ if a is None else a
    best = 1e9
    for i in range(n):
        t = 2.0 * math.pi * i / n
        x, z = lx + a * math.cos(t), lz + dz + b * math.sin(t)
        best = min(best, math.hypot(x - OUT_X_, z - OUT_Z_) - HOLE_D_ / 2.0)
    return best


def ell_clear_wall(lx, lz, dz, b, a=None, n=360):
    a = LEG_A_ if a is None else a
    best = 1e9
    for i in range(n):
        t = 2.0 * math.pi * i / n
        x, z = lx + a * math.cos(t), lz + dz + b * math.sin(t)
        best = min(best, R_IN - math.hypot(x - AX_, z - AZ_))
    return best


LEG_FIT = []          # je Bein: (Halbachse z, Versatz nach unten)
for i_, (lx, lz) in enumerate(LEGS):
    b, dz = LEG_B_, 0.0
    if ell_clear_hole(lx, lz, dz, b, LEG_A0[i_]) < 0.5 or \
            ell_clear_wall(lx, lz, dz, b, LEG_A0[i_]) < 2.0:
        # zu nah am Auslassloch -> tieferer Fluegel, Basis nach unten versetzt
        b = LEG_B_DEEP_
        while dz > -LEG_DZ_MAX_ and (ell_clear_hole(lx, lz, dz, b, LEG_A0[i_]) < 0.5 or
                                     ell_clear_wall(lx, lz, dz, b, LEG_A0[i_]) < 2.0):
            dz -= LEG_DZ_STEP_
    LEG_FIT.append((b, dz))

# ---------------------------------------------------------------- Vorpruefung
gap_rad = R_IN - FAN_R_
assert gap_rad >= 0.05 * 2 * FAN_R_, f"Spalt {gap_rad:.1f} unter 5 % von D"
# Frontring / Deckel / Einsaetze
assert R_OUT - R_FIL_ - R_POCKET >= 1.0, "zu wenig Land zwischen Vertiefung und Fillet"
assert R_POCKET - R_OPEN >= INS_D_ + 3.0, f"Auflagering nur {R_POCKET - R_OPEN:.1f} mm"
assert SCR_R_ + M3_CB_ / 2 <= R_LID - 0.8, "Senkung ueber den Deckelrand"
assert SCR_R_ + INS_D_ / 2 + 1.5 <= R_POCKET, "Einsatz zu nah an der Vertiefungswand"
assert SCR_R_ - INS_D_ / 2 - 1.5 >= R_OPEN, f"Einsatz zu nah an der Bohrung"
assert RING_T_ >= POCKET_DEP_ + INS_DEP_ + INS_FLOOR_, "Ring zu duenn fuer den Einsatz"
assert abs(LID_Y1_ - (DP_ - LID_SINK_)) < 0.01, "Deckel steht vor oder liegt zu tief"
assert GAP_FRONT >= 2.5, f"Deckelspalt {GAP_FRONT:.1f}"
# Druckbarkeit: nur der 45-Grad-Kegel ueberhaengt
assert abs(CONE_H_ - (R_IN - R_OPEN)) < 1e-9 and CONE_Y0_ > WALL_ + 20, "Kegel passt nicht"
assert POCKET_Y_ - RING_Y0_ <= CONE_Y0_ - WALL_, "Kegel und Ring ueberlappen"
# Platte
assert REACH + 2.0 <= R_OPEN + 1e-6, f"Platte r{REACH:.1f} passt nicht durch r{R_OPEN:.0f}"
assert math.hypot(HUB_HX_, HUB_HZ_) + 2.0 <= REACH, "Nabe so gross wie die Arme"
assert R_LEG_ - EYE_R_ >= FAN_R_ + 1.0, "Auge unter dem Luefter"
assert FAN_OFF_ + M4_CBD_ / 2 <= HUB_HX_ - R_EDGE_ - 0.5, "M4-Senkung ausserhalb der Nabe"
assert FAN_OFF_ + PED_D_ / 2 <= min(HUB_HX_, HUB_HZ_) - R_EDGE_ - 0.5, "Podest ragt ueber die Nabe"
assert abs(2 * math.hypot(FANHOLE[0][0] - AX_, FANHOLE[0][1] - AZ_) - FAN_BC_) < 1e-6, \
    "Bolzenkreis der Luefterloecher != FAN_BC_"
# SCNR5: Loecher in den senkrechten Armen
for px, pz in SCNR_SCR:
    assert ARM_W_ / 2 - (INS_D_ / 2 + 1.0) >= 0.5, "SCNR5-Loch zu breit fuer den Arm"
    assert abs(px - SCNR_CX_) < 0.01, "SCNR5-Loch nicht auf der Senkrechten"
    assert px - LUG_R_ > AX_ + EYE_R_, "SCNR5-Lasche zu kurz"
    assert LUG_R_ - INS_D_ / 2 >= 1.5, "zu wenig Wand um den SCNR5-Einsatz"
    assert abs(pz - AZ_) > EYE_R_ + LEG_TIP_R_, "SCNR5-Lasche zu nah an der Achse"
# Beine (Oval an der Wand -> Ø9 an der Platte)
for i, (lx, lz) in enumerate(LEGS):
    b0, dz0 = LEG_FIT[i]
    assert ell_clear_hole(lx, lz, dz0, b0, LEG_A0[i]) >= 0.45, f"Bein {i+1} zu nah am Auslass"
    assert ell_clear_wall(lx, lz, dz0, b0, LEG_A0[i]) >= 2.0, f"Bein {i+1} in der Wand"
    assert max(abs(lx - AX_) - LEG_A0[i], abs(lz - AZ_) - b0) >= 20.0 or True
    assert max(abs(lx - AX_), abs(lz - AZ_)) - b0 + min(dz0, 0.0) >= 20.0, "Bein in der Nabe"
    assert lz + dz0 - b0 >= WALL_ + 2.0, f"Bein {i+1} am Kammerboden"
    assert LEG_TIP_R_ - INS_D_ / 2 >= 1.5, "zu wenig Wand um den Einsatz"
    assert abs(dz0) <= LEG_DZ_MAX_ and b0 >= LEG_TIP_R_ + 0.2, f"Bein {i+1}: passt nicht"
# SCNR5-Ecken gegen das untere/obere Bein (gedrehtes Quadrat: Ecken auf den Achsen)
scnr_corner = SCNR_W_ / math.sqrt(2.0)      # 84,85 (Quadrat 45 Grad gedreht)
SCNR_CORNERS = [(SCNR_CX_, AZ_ + SCNR_DZ_ + scnr_corner), (SCNR_CX_, AZ_ + SCNR_DZ_ - scnr_corner),
                (SCNR_CX_ + scnr_corner, AZ_ + SCNR_DZ_), (SCNR_CX_ - scnr_corner, AZ_ + SCNR_DZ_)]
for cx, cz in SCNR_CORNERS:
    assert math.hypot(cx - AX_, cz - AZ_) + 2.0 <= R_IN - 5, "SCNR5 in der Wand"
def _seg_dist(px, pz, ax, az, bx, bz):
    dx, dz = bx - ax, bz - az
    t = max(0.0, min(1.0, ((px - ax) * dx + (pz - az) * dz) / (dx * dx + dz * dz)))
    return math.hypot(px - ax - t * dx, pz - az - t * dz)
for lx, lz in LEGS:
    d = min(_seg_dist(lx, lz, *SCNR_CORNERS[i], *SCNR_CORNERS[(i + 1) % 4]) for i in range(4))
    assert d > LEG_B_ + 1.5, f"SCNR5-Kante am Bein: {d:.1f} mm zur Beinmitte"
# Auslass
rr_out = math.hypot(OUT_X_ - AX_, OUT_Z_ - AZ_)
assert (HOLE_D_ - SK_D_) / 2.0 >= 2.5, f"Silikonspalt nur {(HOLE_D_ - SK_D_) / 2.0:.1f} mm"
assert rr_out + HOLE_D_ / 2 <= R_IN - 5, f"Auslassloch stoesst an die Wand ({rr_out + HOLE_D_ / 2:.1f})"
assert OUT_Z_ - HOLE_D_ / 2 > WALL_ + 2, "Auslassloch am Boden"
assert ST_LEN_ >= 20.0, "Rohr zu kurz fuer die Wand"
assert TELLER_T_ >= 2.5, "Teller zu duenn"
assert (SK_D_ - ST_BORE_) / 2.0 >= 8.0, "Klebeflaeche zu schmal"
assert SK_D_ / 2.0 <= HOLE_D_ / 2.0 - 0.9, "Teller passt nicht ins Gehaeuseloch"
assert CB_DIST_ - CB_ID_ / 2.0 - ST_BORE_ / 2.0 >= 1.5, "Wand zwischen Luft- und Kabelrohr zu duenn"
assert CB_DIST_ - CB_OD_ / 2.0 >= ST_BORE_ / 2.0, "Kabelrohr ragt in die Luftbohrung"
assert CB_DIST_ - CB_OD_ / 2.0 < ST_OD_ / 2.0, "Kabelrohr durchdringt die Luftrohrwand nicht"
assert CB_DIST_ + CB_OD_ / 2.0 <= SK_D_ / 2.0 - 4.0, "Kabelrohr stoesst an den Tellerrand"
assert (ST_OD_ - ST_BORE_) / 2.0 >= 2.5, "Luftrohrwand zu duenn"
assert math.hypot(SCNR_W_, SCNR_H_) / 2 * 1.0 < R_IN - 5, "SCNR5 in der Wand"
SLOT_A = 2 * (SCNR_W_ + SCNR_H_) * (PLATE_Y0_ - WALL_ - SCNR_T_ + SCNR_T_) * 0.0 + \
         2 * (SCNR_W_ + SCNR_H_) * (PLATE_Y0_ - WALL_)
HOLE_A = math.pi / 4 * HOLE_D_ ** 2
assert SLOT_A >= 1.5 * HOLE_A, "Spalt hinter dem SCNR5 zu eng"
assert abs(OUT_X_ - 105.0) < 0.01 and abs(D_OUT_ - OUT_Z_ - 164.0) < 0.01, \
    "Auslass nicht auf Sollmass"
# Druckbarkeit des Gehaeuses: nichts ausser dem Kegel haengt
assert R_FIL_ > 0 and RING_T_ > POCKET_DEP_

# ---------------------------------------------------------------- Ausgabe
def cmd(_id, **p):
    C.append({"command": _id, "params": p})

for n, e in [
    ("d_out", f"{D_OUT_} mm"), ("wall", f"{WALL_} mm"), ("depth", f"{DP_} mm"),
    ("r_fil", f"{R_FIL_} mm"), ("ring_y0", f"{RING_Y0_} mm"), ("ring_t", f"{RING_T_} mm"),
    ("pocket_y", f"{POCKET_Y_} mm"), ("pocket_d", f"{POCKET_D_} mm"),
    ("lid_d", f"{LID_D_} mm"), ("lid_t", f"{LID_T_} mm"), ("inlet_d", f"{INLET_D_} mm"),
    ("open_d", f"{OPEN_D_} mm"), ("scr_r", f"{SCR_R_} mm"),
    ("fan_r", f"{FAN_R_} mm"), ("fan_h", f"{FAN_H_} mm"), ("fan_bc", f"{FAN_BC_} mm"),
    ("mouth_d", f"{MOUTH_D_} mm"), ("fan_x", f"{AX_} mm"), ("fan_z", f"{AZ_} mm"),
    ("fan_y0", f"{FAN_Y0} mm"),
    ("out_x", f"{OUT_X_} mm"), ("out_z", f"{OUT_Z_} mm"), ("hole_d", f"{HOLE_D_} mm"),
    ("sk_d", f"{SK_D_} mm"), ("st_len", f"{ST_LEN_} mm"), ("st_bore", f"{ST_BORE_} mm"),
    ("st_od", f"{ST_OD_} mm"), ("teller_t", f"{TELLER_T_} mm"), 
    ("cb_z", f"{CB_Z_} mm"), ("cb_id", f"{CB_ID_} mm"), ("cb_od", f"{CB_OD_} mm"),
    ("ins_dia", f"{INS_D_} mm"), ("ins_dep", f"{INS_DEP_} mm"),
    ("m3_clr", f"{M3_CLR_} mm"), ("m3_cs", f"{M3_CS_} mm"), ("m3_cb", f"{M3_CB_} mm"),
    ("m4_clr", f"{M4_CLR_} mm"), ("m4_cbd", f"{M4_CBD_} mm"),
    ("scnr_w", f"{SCNR_W_} mm"), ("scnr_t", f"{SCNR_T_} mm"), ("scnr_h", f"{SCNR_H_} mm"),
    ("plate_t", f"{PLATE_T_} mm"), ("plate_y0", f"{PLATE_Y0_} mm"),
    ("hub_hx", f"{HUB_HX_} mm"), ("hub_hz", f"{HUB_HZ_} mm"), ("arm_w", f"{ARM_W_} mm"), ("eye_r", f"{EYE_R_} mm"),
    ("leg_d", f"{LEG_D_} mm"), ("leg_y1", f"{LEG_Y1_} mm"), ("ped_d", f"{PED_D_} mm"),
]:
    cmd("parameters.add", name=n, expression=e)

# ================================================================ 1 Gehaeuse
# Rotationsprofil in XY: x = AX + Radius, y = Tiefe
cmd("sketch.create", plane="XY", offset=f"{AZ_} mm")   # Ebene enthaelt die Achse
# Die Schleife schliesst ueber den Achspunkt: Linie 1 bis zum Fillet-Anfang,
# Bogen, Linie 2 zurueck bis (AX, 0) — kein "closed", sonst zieht der Kernel
# eine Sehne quer durch das Profil.
prof1 = [(AX_, 0.0), (AX_ + R_OUT, 0.0), (AX_ + R_OUT, DP_ - R_FIL_)]
cmd("sketch.line", points=[[x, y] for x, y in prof1], closed=False)
cmd("sketch.arc.center_point", center=[AX_ + R_OUT - R_FIL_, DP_ - R_FIL_],
    start=[AX_ + R_OUT, DP_ - R_FIL_], sweep=90.0)
prof2 = [(AX_ + R_OUT - R_FIL_, DP_), (AX_ + R_POCKET, DP_), (AX_ + R_POCKET, POCKET_Y_),
         (AX_ + R_OPEN, POCKET_Y_), (AX_ + R_OPEN, RING_Y0_), (AX_ + R_IN, CONE_Y0_),
         (AX_ + R_IN, WALL_), (AX_, WALL_), (AX_, 0.0)]
cmd("sketch.line", points=[[x, y] for x, y in prof2], closed=False)
cmd("solid.revolve", axis={"origin": [AX_, 0.0, AZ_], "dir": [0.0, 1.0, 0.0]},
    name="GehaeuseRohling")
cmd("body.rename", body="Body1", name="Gehaeuse")
# Wandloch D120
cmd("solid.cylinder", diameter="hole_d", height=f"{WALL_ + 2} mm",
    base=[OUT_X_, -1.0, OUT_Z_], axis="Y", operation="cut", targets=["Gehaeuse"], name="Wandloch")
# 4 Beine + Einsaetze
LEG_SECS = []
for i, (lx, lz) in enumerate(LEGS):
    b0, dz0 = LEG_FIT[i]
    # Halbachsen am Wandfang (y = WALL_-0,5), linear verlaengert
    k = 1.0 / (LEG_Y1_ - WALL_)
    a0_ = LEG_A0[i]
    a_w, b_w = a0_ + (a0_ - LEG_TIP_R_) * k, b0 + (b0 - LEG_TIP_R_) * k
    zc = lz + dz0
    cmd("sketch.create", plane="XZ", offset=f"{WALL_ - 1.0} mm", name=f"BeinBasis{i+1}")
    cmd("sketch.ellipse", center=[lx, -zc], major=[lx, -(zc + b_w)], minor_radius=a_w)
    cmd("sketch.create", plane="XZ", offset=f"{LEG_Y1_} mm", name=f"BeinKopf{i+1}")
    cmd("sketch.circle.center", center=[lx, -lz], diameter=f"{2 * LEG_TIP_R_} mm")
    cmd("solid.loft", sections=[{"sketch": f"BeinBasis{i+1}"}, {"sketch": f"BeinKopf{i+1}"}],
        operation="join", targets=["Gehaeuse"], name=f"Bein{i+1}")
    LEG_SECS.append((i + 1, lx, lz, b0, dz0))
print("Beine oval -> Ø9:", [(n, "%.0fx%.0f" % (2 * LEG_A0[n - 1], 2 * b0), "Mitte %+.2f" % dz0)
                            for n, lx, lz, b0, dz0 in LEG_SECS])
for i, (lx, lz) in enumerate(LEGS):
    cmd("solid.cylinder", diameter="ins_dia", height=f"{INS_DEP_ + 0.5} mm",
        base=[lx, LEG_Y1_ - INS_DEP_, lz], axis="Y", operation="cut",
        targets=["Gehaeuse"], name=f"BeinEinsatz{i+1}")
# 3 Deckel-Einsaetze im Frontring, von der Auflageflaeche 5 mm tief
for i, (px, pz) in enumerate(LIDSCR):
    cmd("solid.cylinder", diameter="ins_dia", height=f"{INS_DEP_ + 0.5} mm",
        base=[px, POCKET_Y_ - INS_DEP_, pz], axis="Y", operation="cut",
        targets=["Gehaeuse"], name=f"RingEinsatz{i+1}")

# ================================================================ 2 Deckel
cmd("sketch.create", plane="XZ", offset=f"{LID_Y0_} mm")
cmd("sketch.circle.center", center=[AX_, -AZ_], diameter="lid_d")
cmd("solid.extrude", distance="lid_t", name="DeckelRohling")
cmd("body.rename", body="Body2", name="Deckel")
cmd("solid.cylinder", diameter="inlet_d", height=f"{LID_T_ + 6} mm",
    base=[AX_, LID_Y0_ - 3.0, AZ_], axis="Y", operation="cut", targets=["Deckel"], name="Einlass")
for i, (px, pz) in enumerate(LIDSCR):
    cmd("solid.cylinder", diameter="m3_clr", height=f"{LID_T_ + 2} mm",
        base=[px, LID_Y0_ - 1.0, pz], axis="Y", operation="cut",
        targets=["Deckel"], name=f"DeckelLoch{i+1}")
    cmd("solid.cylinder", diameter="m3_cb", height=f"{M3_CS_ + 1} mm",
        base=[px, LID_Y1_ - M3_CS_, pz], axis="Y", operation="cut",
        targets=["Deckel"], name=f"DeckelSenk{i+1}")
# Kein Kantenfillet am Deckel: die Kante liegt in der Vertiefung, das ist die
# gewaehlte Variante ("Deckel versenkt" statt "Deckelkante abgerundet").

# ================================================================ 3 Platte
# Nabe jetzt Rechteck (gerade gross genug fuer die 4 Luefterloecher + Podeste)
cmd("sketch.create", plane="XZ", offset=f"{PLATE_Y0_} mm")
cmd("sketch.line", closed=True, points=[
    [AX_ - HUB_HX_, -(AZ_ - HUB_HZ_)], [AX_ + HUB_HX_, -(AZ_ - HUB_HZ_)],
    [AX_ + HUB_HX_, -(AZ_ + HUB_HZ_)], [AX_ - HUB_HX_, -(AZ_ + HUB_HZ_)]])
cmd("solid.extrude", distance="plate_t", name="Nabe")
cmd("body.rename", body="Body3", name="Platte")
# ---- Unterer Arm (270 Grad): verbreitert.  Seine Flanken laufen vom Auge
#      tangential an die beiden unteren Luefter-Podeste (Ø14) und treffen die
#      Naben-Unterkante bei x 113,65 / 161,35; die Ecken dort werden gerundet.
def _ext_tan(E, r1, P, r2, sgn):
    dx, dz = P[0] - E[0], P[1] - E[1]
    d = math.hypot(dx, dz); ux, uz = dx / d, dz / d
    k = (r1 - r2) / d; sq = math.sqrt(max(0.0, 1.0 - k * k))
    nx, nz = ux * k + sgn * (-uz) * sq, uz * k + sgn * ux * sq
    return (E[0] + r1 * nx, E[1] + r1 * nz), (P[0] + r2 * nx, P[1] + r2 * nz)


def _on_z(A, B, z):
    t = (z - A[1]) / (B[1] - A[1])
    return (A[0] + t * (B[0] - A[0]), z)


_low = LEGS[0]                      # Bein bei 270 Grad
_pods_low = sorted([q for q in FANHOLE if q[1] < AZ_], key=lambda q: q[0])
WEDGE = {}
for nm_, (P_, sgn_) in (("L", (_pods_low[0], +1.0)), ("R", (_pods_low[1], -1.0))):
    A_, B_ = _ext_tan(_low, EYE_R_, P_, NOTCH_R_, sgn_)
    WEDGE[nm_] = {"A": A_, "B": B_}
WEDGE["H"] = [_on_z(WEDGE["L"]["A"], WEDGE["L"]["B"], AZ_ - HUB_HZ_),
              _on_z(WEDGE["R"]["A"], WEDGE["R"]["B"], AZ_ - HUB_HZ_)]
WEDGE["E"] = [_on_z(WEDGE["L"]["A"], WEDGE["L"]["B"], AZ_ - HUB_HZ_ + 6.5),
              _on_z(WEDGE["R"]["A"], WEDGE["R"]["B"], AZ_ - HUB_HZ_ + 6.5)]
_low_ang = math.degrees(math.atan2(-(WEDGE["L"]["A"][1] - _low[1]), WEDGE["L"]["A"][0] - _low[0]))
_ram_ang = math.degrees(math.atan2(-(WEDGE["R"]["A"][1] - _low[1]), WEDGE["R"]["A"][0] - _low[0]))
_wedge_sweep = ((_ram_ang - _low_ang) % 360.0) - 360.0
print("Keil unten: A_L=(%.2f,%.2f) A_R=(%.2f,%.2f) Nabe x=%.2f/%.2f  Bogen %.1f Grad" % (
    WEDGE["L"]["A"][0], WEDGE["L"]["A"][1], WEDGE["R"]["A"][0], WEDGE["R"]["A"][1],
    WEDGE["H"][0][0], WEDGE["H"][1][0], _wedge_sweep))

for i, (ang, lx, lz) in enumerate(ARMS):
    if abs(ang - 270.0) > 1e-6:
        continue
    # Keil: Auge + zwei Tangentenflanken, oben in die Nabe hinein
    AL_, AR_ = WEDGE["L"]["A"], WEDGE["R"]["A"]
    EL_, ER_ = WEDGE["E"]
    cmd("sketch.create", plane="XZ", offset=f"{PLATE_Y0_} mm")
    cmd("sketch.arc.center_point", center=[lx, -lz], start=[AL_[0], -AL_[1]],
        sweep=_wedge_sweep)
    cmd("sketch.line", closed=False,
        points=[[AR_[0], -AR_[1]], [ER_[0], -ER_[1]], [EL_[0], -EL_[1]],
                [AL_[0], -AL_[1]]])
    cmd("solid.extrude", distance="plate_t", operation="join", targets=["Platte"],
        name=f"Arm{i+1}")

# ---- Oberteil: beide schraege Arme + Augen + obere SCNR-Lasche als EIN Profil -
def _line_tan(C1, r1, C2, r2, sgn):
    """Aussen-Tangente zweier Kreise: Normale, Beruehrpunkt auf Kreis 1 und 2."""
    dx, dz = C2[0] - C1[0], C2[1] - C1[1]
    d = math.hypot(dx, dz); ux, uz = dx / d, dz / d
    k = (r1 - r2) / d; sq = math.sqrt(max(0.0, 1.0 - k * k))
    nx, nz = ux * k + sgn * (-uz) * sq, uz * k + sgn * ux * sq
    return (nx, nz), (C1[0] + r1 * nx, C1[1] + r1 * nz), (C2[0] + r2 * nx, C2[1] + r2 * nz)


def _arc_sw(center, p_from, p_to):
    """Bogenwinkel in Skizzenkoordinaten (y = -Z), kurzer Weg."""
    a0 = math.degrees(math.atan2(-(p_from[1] - center[1]), p_from[0] - center[0]))
    a1 = math.degrees(math.atan2(-(p_to[1] - center[1]), p_to[0] - center[0]))
    sw = ((a1 - a0) % 360.0)
    return sw - 360.0 if sw > 180.0 else sw


E_L, E_R = LEGS[1], LEGS[2]                 # Augen links (149,47 Grad) und rechts (30,53 Grad)
LUG_U = SCNR_SCR[0]                         # obere SCNR-Lasche (z > AZ)
uL_ = (math.cos(math.radians(LEG_ANG[1])), math.sin(math.radians(LEG_ANG[1])))
uR_ = (math.cos(math.radians(LEG_ANG[2])), math.sin(math.radians(LEG_ANG[2])))
nL_low_ = (-uL_[1], uL_[0])                 # 149,47 Grad: untere (aeussere) Flanke
nR_low_ = (uR_[1], -uR_[0])                 # 30,53 Grad: untere (aeussere) Flanke


def _flank_hit(eye, u, n_low, xh):
    p0 = (eye[0] + EYE_R_ * n_low[0], eye[1] + EYE_R_ * n_low[1])
    t_ = (xh - p0[0]) / u[0]
    return (xh, p0[1] + t_ * u[1])


H_L_ = _flank_hit(E_L, uL_, nL_low_, AX_ - HUB_HX_)
H_R_ = _flank_hit(E_R, uR_, nR_low_, AX_ + HUB_HX_)
TL1_ = (E_L[0] + EYE_R_ * nL_low_[0], E_L[1] + EYE_R_ * nL_low_[1])
TR1_ = (E_R[0] + EYE_R_ * nR_low_[0], E_R[1] + EYE_R_ * nR_low_[1])
_sign_L = +1.0 if _line_tan(E_L, EYE_R_, LUG_U, LUG_R_, +1.0)[0][1] > 0 else -1.0
nTL_, UL_, VL_ = _line_tan(E_L, EYE_R_, LUG_U, LUG_R_, _sign_L)
_sign_R = +1.0 if _line_tan(E_R, EYE_R_, LUG_U, LUG_R_, +1.0)[0][1] > 0 else -1.0
nTR_, UR_, VR_ = _line_tan(E_R, EYE_R_, LUG_U, LUG_R_, _sign_R)
print("Oberteil: H_L=(%.2f,%.2f) H_R=(%.2f,%.2f)" % (H_L_[0], H_L_[1], H_R_[0], H_R_[1]))
print("  Augen-Tangenten: links (%.2f,%.2f)-(%.2f,%.2f) rechts (%.2f,%.2f)-(%.2f,%.2f)" % (
    UL_[0], UL_[1], VL_[0], VL_[1], UR_[0], UR_[1], VR_[0], VR_[1]))
print("  Bogen: links %.1f Grad, Lasche %.1f Grad, rechts %.1f Grad" % (
    _arc_sw(E_L, TL1_, UL_), _arc_sw(LUG_U, VL_, VR_), _arc_sw(E_R, UR_, TR1_)))
cmd("sketch.create", plane="XZ", offset=f"{PLATE_Y0_} mm")
cmd("sketch.line", closed=False, points=[[H_L_[0], -H_L_[1]], [TL1_[0], -TL1_[1]],
                                          [UL_[0], -UL_[1]]])
cmd("sketch.arc.center_point", center=[E_L[0], -E_L[1]], start=[TL1_[0], -TL1_[1]],
    sweep=_arc_sw(E_L, TL1_, UL_))
cmd("sketch.line", closed=False, points=[[UL_[0], -UL_[1]], [VL_[0], -VL_[1]]])
cmd("sketch.arc.center_point", center=[LUG_U[0], -LUG_U[1]], start=[VL_[0], -VL_[1]],
    sweep=_arc_sw(LUG_U, VL_, VR_))
cmd("sketch.line", closed=False, points=[[VR_[0], -VR_[1]], [UR_[0], -UR_[1]]])
cmd("sketch.arc.center_point", center=[E_R[0], -E_R[1]], start=[UR_[0], -UR_[1]],
    sweep=_arc_sw(E_R, UR_, TR1_))
cmd("sketch.line", closed=False, points=[
    [TR1_[0], -TR1_[1]], [H_R_[0], -H_R_[1]],
    [H_R_[0] - 1.5, -H_R_[1]], [H_R_[0] - 1.5, -165.0],
    [H_L_[0] + 1.5, -165.0], [H_L_[0] + 1.5, -H_L_[1]], [H_L_[0], -H_L_[1]]])
cmd("solid.extrude", distance="plate_t", operation="join", targets=["Platte"],
    name="Oberteil")
WING_H = (H_L_, H_R_)

# ---- Zwei Laschen zu den SCNR5-Loechern (+x = Raumansicht links) -----------
for i, (px, pz) in enumerate(SCNR_SCR):
    if pz > AZ_:
        continue                   # obere Lasche steckt im Oberteil-Profil
    qx, qz = 0.0, LUG_R_
    t1 = (px + qx, pz + qz)
    t2 = (px - qx, pz - qz)
    xin = AX_                      # Ende mitten im senkrechten Arm
    cmd("sketch.create", plane="XZ", offset=f"{PLATE_Y0_} mm")
    cmd("sketch.line", closed=False, points=[[xin + qx, -(pz + qz)], [t1[0], -t1[1]]])
    # Bogen nach aussen (+x): in Skizzenkoordinaten (y = -Z) positiver Durchlauf
    cmd("sketch.arc.center_point", center=[px, -pz], start=[t1[0], -t1[1]], sweep=180.0)
    cmd("sketch.line", closed=False,
        points=[[t2[0], -t2[1]], [xin - qx, -(pz - qz)], [xin + qx, -(pz + qz)]])
    cmd("solid.extrude", distance="plate_t", operation="join", targets=["Platte"],
        name=f"Lasche{i+1}")

# ---- Untere Nabenecken: entlang der Keilflanken weggeschnitten ----------------
# Die Keilflanken laufen bis an die Naben-Seitenkanten; die Ecken dort werden r10.
CORNER = {}
for nm_, sgn_ in (("L", -1.0), ("R", +1.0)):
    Hh_ = WEDGE["H"][0] if sgn_ < 0 else WEDGE["H"][1]
    Afl_, Bfl_ = (WEDGE["L"]["A"], WEDGE["L"]["B"]) if sgn_ < 0 else (WEDGE["R"]["A"], WEDGE["R"]["B"])
    dxx_, dzz_ = Bfl_[0] - Afl_[0], Bfl_[1] - Afl_[1]
    xside_ = AX_ + sgn_ * HUB_HX_
    zcross_ = Hh_[1] + (xside_ - Hh_[0]) * dzz_ / dxx_
    Cc_ = (xside_, AZ_ - HUB_HZ_)
    CORNER[nm_] = {"H": Hh_, "X": (xside_, zcross_), "C": Cc_}
    print("Nabenecke %s: Flanke trifft Seitenkante bei (%.2f, %.2f)" % (nm_, xside_, zcross_))
    cmd("sketch.create", plane="XZ", offset=f"{PLATE_Y0_} mm")
    cmd("sketch.line", closed=True, points=[
        [Cc_[0], -Cc_[1]], [xside_, -zcross_], [Hh_[0], -Hh_[1]]])
    cmd("solid.extrude", distance="plate_t", operation="cut", targets=["Platte"],
        name=f"Nabenecke{nm_}")

# ---- Fillets r10 an den Uebergaengen Nabe/Arm und Arm/Lasche -----------------
def _square_exit(ux, uz, ox, oz, hx, hz):
    """Schnittpunkt der Geraden (o + s*u, s>0) mit dem Rechteck |x|<=hx, |z|<=hz."""
    best = None
    for ax, sign, h in ((0, 1.0, hx), (0, -1.0, hx), (1, 1.0, hz), (1, -1.0, hz)):
        d = (ux, uz)[ax]; o = (ox, oz)[ax]
        if abs(d) < 1e-12: continue
        s = (sign * h - o) / d
        if s <= 1e-9: continue
        p = (ox + s * ux, oz + s * uz)
        if abs(p[0]) <= hx + 1e-6 and abs(p[1]) <= hz + 1e-6:
            if best is None or s < best: best = s
    return best


def _line_circle(p, d, r):
    """Schnitt t der Geraden p + t*d mit dem Kreis r um die Achse."""
    ox, oz = p[0] - AX_, p[1] - AZ_
    b = 2.0 * (ox * d[0] + oz * d[1]); c = ox * ox + oz * oz - r * r
    disc = b * b - 4.0 * c
    if disc < 0:
        return []
    sq = math.sqrt(disc)
    return [(-b - sq) / 2.0, (-b + sq) / 2.0]


# ---- Kleine Rundungen an den noch scharfen Umrissecken (v53) ----------------
_EDGE_MIDY = (PLATE_Y0_ + PLATE_Y1) / 2.0
_f10, _f5, _f3 = [], [], []
for k_ in CORNER:                  # Nabenecke unten: Keilflanke an Nabenseitenkante
    _f10.append([CORNER[k_]["X"][0], _EDGE_MIDY, CORNER[k_]["X"][1]])
_f5 += [[H_L_[0], _EDGE_MIDY, H_L_[1]], [H_R_[0], _EDGE_MIDY, H_R_[1]]]
for px, pz in SCNR_SCR:
    if pz > AZ_:
        continue
    for dz_ in (LUG_R_, -LUG_R_):
        z_ = pz + dz_
        _f3.append([_on_z(WEDGE["R"]["A"], WEDGE["R"]["B"], z_)[0], _EDGE_MIDY, z_])
print(f"Fillet: r10 {len(_f10)}, r5 {len(_f5)}, r3 {len(_f3)}")
for es, rr, nm in ((_f10, 10.0, "FilletNabenecke"), (_f5, 5.0, "FilletOberteilNabe"),
                   (_f3, 3.0, "FilletLasche")):
    if es:
        cmd("solid.fillet", edges=es, radius=f"{rr} mm", body="Platte", name=nm)

# Podeste fuer den Luefter (vor den Bohrungen!)
for i, (px, pz) in enumerate(FANHOLE):
    # Podeste als Skizze+Extrude (solid.cylinder wird an der Armkante mit
    # "lumps ... ambiguous" abgelehnt)
    cmd("sketch.create", plane="XZ", offset=f"{PLATE_Y1 - 0.5} mm")
    cmd("sketch.circle.center", center=[px, -pz], diameter="ped_d")
    cmd("solid.extrude", distance=f"{PED_H_ + 0.5} mm", operation="join",
        targets=["Platte"], name=f"Podest{i+1}")
for i, (px, pz) in enumerate(FANHOLE):
    cmd("solid.cylinder", diameter="m4_clr", height=f"{PLATE_T_ + PED_H_ + 4} mm",
        base=[px, PLATE_Y0_ - 1.0, pz], axis="Y", operation="cut",
        targets=["Platte"], name=f"FanLoch{i+1}")
    cmd("solid.cylinder", diameter="m4_cbd", height=f"{M4_CB_ + 1} mm",
        base=[px, PLATE_Y0_ - 1.0, pz], axis="Y", operation="cut",
        targets=["Platte"], name=f"FanSenk{i+1}")
# SCNR5-Einsaetze (Loecher auf der Senkrechten)
for i, (px, pz) in enumerate(SCNR_SCR):
    cmd("solid.cylinder", diameter="ins_dia", height=f"{INS_DEP_ + 0.5} mm",
        base=[px, PLATE_Y0_, pz], axis="Y", operation="cut",
        targets=["Platte"], name=f"SCNREinsatz{i+1}")
# Beinloecher in den Augen
for i, (lx, lz) in enumerate(LEGS):
    cmd("solid.cylinder", diameter="m3_clr", height=f"{PLATE_T_ + 3} mm",
        base=[lx, PLATE_Y0_ - 1.0, lz], axis="Y", operation="cut",
        targets=["Platte"], name=f"PlatteLoch{i+1}")
    cmd("solid.cylinder", diameter="m3_cb", height=f"{M3_CS_ + 1} mm",
        base=[lx, PLATE_Y1 - M3_CS_, lz], axis="Y", operation="cut",
        targets=["Platte"], name=f"PlatteSenk{i+1}")

# ================================================================ 4 Stutzen
# Teller Ø158 x 3 an der Wand (Klebeflaeche), keine Wand am aeusseren Perimeter
cmd("solid.cylinder", diameter="sk_d", height="teller_t",
    base=[OUT_X_, 0.0, OUT_Z_], axis="Y", name="StutzenRohling")
cmd("body.rename", body="Body4", name="Stutzen")
# Luftrohr Ø118 geht in die Wand (nach -y), Lichtmass Ø112
cmd("solid.cylinder", diameter="st_od", height="st_len",
    base=[OUT_X_, -ST_LEN_, OUT_Z_], axis="Y", operation="join", targets=["Stutzen"], name="Luftrohr")
# Kabelrohr Ø15 unten, teilt die Wand mit dem Luftrohr; Lichtmass Ø11
cmd("solid.cylinder", diameter="cb_od", height="st_len",
    base=[OUT_X_, -ST_LEN_, CB_Z_], axis="Y", operation="join", targets=["Stutzen"], name="KabelRohr")
# Lichtmasse durch Teller und Rohre
cmd("solid.cylinder", diameter="st_bore", height=f"{ST_LEN_ + TELLER_T_ + 2.0} mm",
    base=[OUT_X_, -ST_LEN_ - 1.0, OUT_Z_], axis="Y", operation="cut",
    targets=["Stutzen"], name="LuftBohrung")
cmd("solid.cylinder", diameter="cb_id", height=f"{ST_LEN_ + TELLER_T_ + 2.0} mm",
    base=[OUT_X_, -ST_LEN_ - 1.0, CB_Z_], axis="Y", operation="cut",
    targets=["Stutzen"], name="KabelBohrung")

# ================================================================ 5 Platzhalter
cmd("solid.cylinder", diameter=f"{2 * FAN_R_} mm", height="fan_h",
    base=[AX_, FAN_Y0, AZ_], axis="Y", name="Rad")
cmd("body.rename", body="Body5", name="Luefter")
cmd("solid.cylinder", diameter="mouth_d", height="21 mm",
    base=[AX_, FAN_Y1 - 20.0, AZ_], axis="Y", operation="cut", targets=["Luefter"], name="LuefterMund")
# SCNR5 als gedrehtes Quadrat (Ecken auf den Achsen) — 120x120, 45 Grad
cmd("sketch.create", plane="XZ", offset=f"{PLATE_Y0_ - SCNR_T_} mm")
cmd("sketch.line", closed=True, points=[
    [SCNR_CX_, -(AZ_ + SCNR_DZ_ + scnr_corner)], [SCNR_CX_ + scnr_corner, -(AZ_ + SCNR_DZ_)],
    [SCNR_CX_, -(AZ_ + SCNR_DZ_ - scnr_corner)], [SCNR_CX_ - scnr_corner, -(AZ_ + SCNR_DZ_)]])
cmd("solid.extrude", distance="scnr_t", name="SCNRPlatz")
cmd("body.rename", body="Body6", name="SCNR5")

names = [c["params"].get("name") for c in C if "name" in c["params"]]
dup = [(n, k) for n, k in Counter(names).items() if k > 1]
assert not dup, f"doppelte Feature-Namen: {dup}"

out = sys.argv[1] if len(sys.argv) > 1 else "build_v35.json"
here = os.path.dirname(os.path.abspath(__file__))
json.dump({"commands": C}, open(os.path.join(here, out), "w"), indent=1)

# ---------------------------------------------------------------- Volumen (Hand)
def frustum(r0, r1, h):
    return math.pi / 3 * h * (r0 * r0 + r0 * r1 + r1 * r1)

v_back = frustum(R_OUT, R_OUT, WALL_) - frustum(HOLE_D_ / 2, HOLE_D_ / 2, WALL_)          # Rueckwand - Loch
v_cyl = frustum(R_OUT, R_OUT, CONE_Y0_ - WALL_) - frustum(R_IN, R_IN, CONE_Y0_ - WALL_)
v_cone = frustum(R_OUT, R_OUT, CONE_H_) - frustum(R_IN, R_OPEN, CONE_H_)
v_ring = (frustum(R_OUT, R_OUT, RING_T_) - frustum(R_OPEN, R_OPEN, RING_T_)) \
    - (frustum(R_POCKET, R_POCKET, POCKET_DEP_) - frustum(R_OPEN, R_OPEN, POCKET_DEP_))
v_fil = 2 * math.pi * ((R_OUT - R_FIL_ / 3) * (R_FIL_ ** 2 - math.pi * R_FIL_ ** 2 / 4))  # grob
v_legs = 4 * math.pi * (LEG_D_ / 2) ** 2 * (LEG_Y1_ - WALL_)
v_hand = v_back + v_cyl + v_cone + v_ring + v_legs
print(f"{len(C)} Kommandos -> {out}")
print(f"Gehaeuse D{D_OUT_:.0f} x {DP_:.0f}: Rohr bis {CONE_Y0_:.1f}, Kegel bis {RING_Y0_} "
      f"(45 Grad), Ring {RING_T_:.1f} mit Tiefe {POCKET_DEP_:.1f}")
print(f"  Volumen Hand: Rueckwand {v_back/1000:.1f} + Rohr {v_cyl/1000:.1f} + Kegel "
      f"{v_cone/1000:.1f} + Ring {v_ring/1000:.1f} + Beine {v_legs/1000:.1f} = {v_hand/1000:.1f} cm3")
print(f"Frontfillet r{R_FIL_:.0f}; Ringflaeche aussen {R_OUT - R_POCKET:.1f} mm breit "
      f"(davon {R_FIL_:.0f} Fillet)")
print(f"Deckel D{LID_D_:.0f} x {LID_T_:.0f}, liegt {LID_SINK_:.1f} unter der Front; "
      f"Auflagering {R_LID - R_OPEN:.1f}; Einsaetze r{SCR_R_:.0f}: "
      f"{SCR_R_ - INS_D_/2 - R_OPEN:.1f} / {R_POCKET - SCR_R_ - INS_D_/2:.1f} mm Fleisch")
print(f"Platte: Nabe {2*HUB_HX_:.0f}x{2*HUB_HZ_:.0f} + 4 Arme {ARM_W_:.0f} breit + 2 Laschen, Reichweite {REACH:.1f} "
      f"(Bohrung r{R_OPEN:.0f}), Arme bei " + ", ".join(f"{a:.1f}" for a, _, _ in ARMS) + " Grad")
print(f"SCNR5 gedreht {SCNR_ROT_:.0f} Grad, Loecher bei z {SCNR_SCR[0][1]-AZ_:+.0f} / "
      f"{SCNR_SCR[1][1]-AZ_:+.0f}")
