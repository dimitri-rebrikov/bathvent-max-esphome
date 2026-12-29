badlueftung_v2  -  Stand 28.12.2026 (2. Fassung nach den Anmerkungen)

Basis: badlueftung v53 (in archiv_v53/), gleicher Einbauort, gleicher Luefter
R2E190-RA26-05.  Alles mit SolidCraft 0.30.1 (build/build_v2.py).

Masse (mm)
  Gehaeuse aussen 290 x 240 x 110, Wand 5, innen 280 x 230
  Ecken Draufsicht r30 aussen / r25 innen, lange Kanten r3 nur vorn (Raumseite),
      Wandseite (y = 0) scharf, kein Fillet
  Deckel 280 x 230 x 4, 0,43 versenkt, Ecken r25, Rahmen 5, Dichtung 1,05
      Einlassstutzen (neu): aussen D127 (= 131 - 4), Bohrung D123 (Wand 2),
      15 tief ab Deckel-Aussenflaeche (y 94,57 .. 109,57)
      Auslasskante: Innenkante (D123) r1,5 gerundet, Aussenkante (D127) scharf
      Deckelschrauben M3 Senkkopf 90 Grad: Kegelsenkung D6,6 x 1,6 (DIN 74), Kopf sits buendig
      Deckel-Aussenkante (Rahmenrand) rundum r1 gerundet
      Ansaugkante aussen (Bohrung D123 an der Deckel-Aussenflaeche) r1,5 gerundet
      Uebergang Stutzen -> Deckel-Innenflaeche scharf
      geht in den Lueftereinlass D131 (2 mm Luft je Seite), 7 mm im Lueftermund
      Pocket 281 x 231, Tiefe 5,5, 0,5 Luft je Seite
  Luefterachse 115 von rechts und 115 von oben (Luefter D190, 20 Luft zu rechts/oben/unten)
  Stutzenloch D170, Achse 95 von rechts und 95 von unten
  Andreas-Kreuz 5 dick: Mittelplatte 70 x 70, Arme 25 breit, Enden r12,5,
      Augen r105 an 135/45/225 Grad (von 110 gekuerzt), unterer rechter Arm r130
      Kehlen r6 an den 8 Uebergaengen Arm/Mittelplatte
      4x M4 auf Bolzenkreis 58 (nicht versenkt), Podeste D14 x 3,
      4x M3 Armbefestigung von vorn (nicht mehr versenkt)
  4 Beine D25 x 20 (war D14), Voron M3 oben im Bein
  Elektronikplatte 65 x 220 x 5, 5 mm von der Wand und 5 von oben/unten
      (Raumansicht x 5..70, war 2..67); Wand-Ecken r25 wie die Gehaeuseecke, freie Ecken r6
      Seitenwand 5 dick, 5 von der Wand, 55 hoch (y 15..70, 40 unter dem oberen Rahmen),
      laeuft an beiden Enden 20 mm um die Ecke (U-foermig, folgt der Plattenkontur r25),
      Fenster 14 mm ueber der mittleren Schraube (Schraube sonst nicht zugaenglich)
      OHNE Lochraster: Boden und Wand sind voll; Loecher (D4,2 passt M3-Einsatz,
      M4-Mutter mit Schraube, Kabelbinder) bohrt Dimitri selbst nach Bedarf
      3 Schrauben FEST wie im GEDRUCKTEN Gehaeuse (28.12.): Raumansicht (59|13), (59|217),
        (10|115) = CAD (221|13), (221|217), (270|115); M3 Senkkopf 90 Grad D6,6
      5-mm-Podeste mit Voron M3; Loecher fuer SCNR-Teile nicht im Modell
  Stutzen: Teller D164 x 3 (3 Spalt im Loch D170), Luftrohr D118/112, Kabelrohr D15/11

Tiefenkette (110): 5 Rueckwand + 20 Beine + 5 Kreuz + 3 Podeste + 68,5 Luefter
                  + 3 Spalt + 0,02 Modell-Luft + 1,05 Dichtung + 4 Deckel + 0,43 versenkt

Aenderungen dieser Fassung
  0. Rueckkante an der Wand ohne Fillet (r4 entfernt)
  7. Deckel mit Einlassstutzen D127 x 15 (Vorgabe 131 - 4 = 127): Auslasskante innen r1,5,
     aussen scharf; Deckel-Aussenkante r1; Ansaugkante aussen r1,5
  9. Elektronikplatte 5 mm von der Wand, Seitenwand 5 dick ueber die ganze Laenge bis y 90,
     ohne Raster (Lochraster wieder entfernt: wird selbst gebohrt)
  8. Deckel- und Plattenschrauben von Zylinder-Senkung (D6,2 x 1,7 flach) auf Kegelsenkung
     90 Grad D6,6 x 1,6 fuer M3 Senkkopf (DIN 7991 dk 6,0 k 1,7 / ISO 10642 k 1,86) umgestellt
  1. Elektronikplatte: Wandseite r25, freie Ecken r6, 3 statt 4 Schrauben, 2 mm von der Wand
  2. Arme r110 -> r105 (3 Stueck), unterer rechter bleibt r130
  3. Beine D14 -> D25
  4. Arm-/Beinschrauben ohne Senkung
  5. Kehlen r6 an den Uebergaengen Arm/Mittelplatte
  6. Deckel 6 -> 4 mm, Gehaeusetiefe 112 -> 110
  Luft Deckel/Pocket: 0,5 je Seite.  Ueblich bei FDM: 0,2-0,3 je Seite gleitend,
  0,15-0,25 je Seite bei Deckeln; 0,5 bewusst, weil die Schrauben den Deckel legen
  und auf 280 mm Breite die Schwindung mitgeht.

Geprueft (eval/query, gemessen)
  6 Koerper geschlossen, 0 Warnungen, 15 Interferenzpaare count 0
  Gehaeuse 913,61  Deckel 215,76  Kreuz 64,60  Platte 132,23  Stutzen 85,15  Luefter 1665,05 cm3
  STL: 0 offene Kanten, Volumen = CAD; Drucklage SV08 350x350 (Gehaeuse/Deckel nicht CR-5)
  Drucklage Deckel: Aussenflaeche auf dem Bett, Stutzen zeigt nach oben (Hoehe 15);
  r1-Rand und Ansaugkante liegen am Bett (1.308 mm2 flacher Ueberhang in der ersten Lage)
  Ueberhang Gehaeuse: kein Ueberhang am Bett (Rueckkante scharf); Schraege 45,3 Grad, 13.108 mm2

Dateien
  badlueftung_v2.sc / .step / zeichnung_v2.png / build/ / stl/montiert / stl/druck / preview

Kommandokette
  cd build
  python3 build_v2.py
  solidcraft-cli run build_v2.json --save badlueftung_v2.sc --results --out badlueftung_v2.step
  solidcraft-cli eval --in badlueftung_v2.sc --json-out eval.json
  python3 v2_stl.py
  python3 draw_v2.py

DICHTUNG (TPU, zwischen Deckel und Frontring)
  Ring 279,8 x 229,8 aussen (r24,9), innen 260,6 x 210,6 (r15,3), 1,05 dick
    (= 0,25 erste Lage + 4 x 0,20 bei Schichthoehe 0,2; 5 Lagen)
    = 0,6 mm Luft zur Pocketwand, 0,3 mm Ueberdeckung der Mundkante, liegt voll auf dem Ring
  4 Loecher D3,6 auf den Deckelschrauben (LIDSCR, Diagonale r20 vom Eckmittelpunkt)
  Volumen 9,50 cm3; Drucklage flach, 1,05 mm hoch
  Passt in die Pocket: 5,5 tief (0,02 Modell-Luft + 1,05 Dichtung + 4,0 Deckel + 0,43 versenkt)