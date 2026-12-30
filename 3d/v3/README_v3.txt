badlueftung v3  (Stand 30.12.2026, SolidCraft 0.78.0, alle Netze 0 offene Kanten)
=====================================================================================

Ablage
  Git (Quelle):  ~/work/bathvent-max-esphome/3d/v3/   (build_v3.py/.json, draw_v3.py, v3_stl.py, STL)
  Share (Kopie): \\files.frbk.de\hermes_exchange\3d\badlueftung\stl\v3\druck|montiert
                 preview\v3_*.png, zeichnung_v3.png

STL-Saetze (v3)
  stl/v3/druck/     Drucklage je Teil (zmin = 0), nur Druckteile
  stl/v3/montiert/  Montagelage (CAD-Koordinaten), inkl. Platzhalter Luefter

  Datei                              Werkstoff   Drucklage
  badlueftung_v3_gehaeuse.stl        PETG        liegend, Rueckwand auf dem Bett (y=0)
  badlueftung_v3_deckel.stl          PETG        flach, wie v2
  badlueftung_v3_kreuz.stl           PETG        Plattenrueckseite unten
  badlueftung_v3_stutzen.stl         PETG        Teller unten, Rohre oben
  badlueftung_v3_dichtung.stl        TPU         flach (1,05 mm = 0,25 + 4x0,20)
  badlueftung_v3_kontgehaeuse.stl    PETG        liegend, Rueckwand (y=10) auf dem Bett, +y = Druckrichtung
  badlueftung_v3_kontdeckel.stl      PETG        flach, Rueckseite (y=70) unten, Senkungen oben
  badlueftung_v3_luefter.stl         --          nur montiert (R2E190 gekauft)

Was ist neu gegenueber v2
  - Gehaeuse: 3 runde Bosse -> 2 laengliche Podeste 65 x 14 x 5 (Mitte 242,5|19 und 242,5|211)
    fuer die 2 Senkkopfschrauben durch die Container-Rueckwand.
  - Neuer Elektronik-Container (KontGehaeuse + KontDeckel) statt Elektronikplatte:
      65 breit (x 210..275) x 208 hoch (z 11..219) x 60 tief (y 10..70) + Deckel 3 mm vorn (y 70..73),
      Waende 3 mm, Mulde r 115 um die Luefterachse (115|115) durchgehend, Boden z 11..14.
      Deckel vorn mit 4 Senkkopf M3 (90 Grad) auf den 4 Eck-Vorspruengen.
      AHT20-Kasten (Zelt, Wand 1,5) an der rechten Wand auf Hoehe der unteren Wand:
      x 190..216,5, y 10..26,75, z 11..19,5; Zugang vom Container durch Fenster in der rechten Wand;
      je 4 Loecher D2 pro Seite. Breakout 16,5 x 10,5 liegt flach.
      Kabelloeffnungen: 2x D6 in der rechten Wand, y=19, z=165 und z=155.
      2 Senkkopf M3 von innen durch die Rueckwand in die Gehaeuse-Podeste (242,5|19) und (242,5|211).
  - Eck-Vorspruenge: Plattform kreisrund, oben buendig y=70 (D 11,8 frei / 11,6 Wand-Ecke),
    darunter 45-Grad-Fase die auf 0 in die Eckwaende / den Eckbogen auslaeuft
    (kein Balkon, keine Saeule, keine Wandverstaerkung).
      A 216|17   B 216|213   C 263,44|22,56   D 263,44|207,44   (Deckelschrauben M3 Senkkopf)
  - Alle Verschraubungen: Voronoi M3 Einschmelzmutter (Bohrung D 4,4 x 5,0).

Druck
  - Keine Stuetzen: Gehaeuse liegend auf der Rueckwand, Container liegend auf der Rueckwand
    (y=10 auf dem Bett, +y = Druckrichtung); Eck-Fasen 45 Grad, AHT-Zelt 45 Grad.
  - Container: 85 x 208 mm Grundriss, 60 mm hoch (passt auf SV08 und CR-5).
  - Deckel-Einsatzpunkte: A 216|17, B 216|213, C 263,44|22,56, D 263,44|207,44 (CAD).
  - Raumansicht: x_raum = 280 - x_cad, z_raum = 230 - z_cad.

Montage
  1. Gehaeuse an die Wand (Kreuz/Stutzen wie v2, Dichtung + Deckel wie v2).
  2. Container von oben durch den Mund (260 x 210) absenken, 5 mm nach links schieben,
     2 Senkkopf M3 von innen durch die Rueckwand in die Podeste (242,5|19)/(242,5|211).
  3. 4 Einschmelzmuttern in die Eck-Vorspruenge (A..D), KontDeckel von vorn mit 4 Senkkopf M3.
  4. AHT20-Breakout vom Containerinneren durch das Fenster in den AHT-Kasten schieben
     (Kontakte nach hinten +x, Sensor voraus -x), Kabel durch die 2 D6-Loecher.
  5. Luesterklemmen-Podeste im Gehaeuse: CAD 140|200 (20x30) = Raum 140|30 und
     CAD 203|120 (30x20, gedreht) = Raum 77|110.

Platz im Container (fuer Bauteile)
  Innenraum 59 breit (x 213..272) x 57 tief (y 13..70) x 202 hoch (z 14..216).
  Muldenwand: in der Mitte (z ~87..143) nur ~42 mm breit, in den Randzonen (z 14..88 und 143..216)
  46..59 mm. Trafo 45 x 45 x 55 passt hochkant (55 in z) in einer Randzone, z.B.
  CAD x 227..272, y 15..60, z 29..84 (Raum x 8..53, z 146..201) - eng, 1..5 mm Luft.

Volumen (SolidCraft eval): Gehaeuse 925,83 / KontGehaeuse 125,52 / KontDeckel 34,35 cm3
