# 3D-Teile der Badlüftung (SolidCraft-Modell `badlueftung_v2`)

Parametrisches CAD (SolidCraft 0.30.1) für das Gehäuse der Badlüftung mit dem
ebm-papst **R2E190-RA26-05**: Gehäuse, Deckel mit Einlassstutzen, Andreas-Kreuz,
Elektronikplatte, Wandstutzen, Dichtung.

Quelle/Arbeitsstand: `build/build_v2.py` erzeugt `build/build_v2.json` (Kommandoliste),
SolidCraft baut daraus `cad/badlueftung_v2.sc` (+ `.step`). Zeichnung: `zeichnung_v2.png`.
Alle Maße in mm, Koordinaten wie im Generator (x CAD, z CAD, y = Tiefe ab Wand).

## Was ist schon gedruckt (Fakten, nicht mehr änderbar)

| Teil | Stand | Maßgeblich |
|---|---|---|
| Gehäuse | **gedruckt 28./29.12.2026** (`gehaeuse_petg_250_3w25.gcode`) | Einschmelzmutter-Löcher für die Elektronikplatte liegen bei Raumansicht **(59\|13), (59\|217), (10\|115)** = CAD (221\|13), (221\|217), (270\|115) |
| Kreuz | gedruckt 29.12. | – |
| Deckel (mit Stutzen) | gedruckt 29.12. | – |
| Elektronikplatte | offen | siehe unten |
| Dichtung (TPU) | offen | 279,8 × 229,8 × 1,05 |

Die gedruckte Gehäuse-STL liegt unter `archive/2026-12-28_gedruckt/` (Dreiecksvergleich
mit dem Nachbau: 30.300 von 30.322 Dreiecken identisch, Rest Tessellierung am Deckelrand).
Die drei Mutter-Positionen stehen in `build/build_v2.py` als `EP_SCR` **hart verdrahtet** –
sie dürfen nicht aus der Plattenkante umgerechnet werden, sonst passt die Platte nicht
mehr auf das gedruckte Gehäuse.

## Elektronikplatte (aktueller Stand)

- 65 × 220 × 5, 5 mm von der Wand (Raumansicht x 5…70), Wandseite r25, freie Seite r6.
- Senkrechte Wand an der Wandseite: 5 dick, 55 hoch (y 15…70), läuft an beiden Enden
  20 mm um die Ecke (U-förmig, folgt der Plattenkontur r25).
- 3 Schrauben M3 Senkkopf 90° Ø6,6 auf den Mutter-Positionen des gedruckten Gehäuses;
  die mittlere sitzt am Wandfuß → die Wand hat dort ein **Fenster 14 mm** (z 115 ± 7),
  sonst kommt keine Schraube von oben durch.
- Kein Lochraster: Löcher zum Befestigen der Elektronik werden nach Bedarf selbst gebohrt
  (Ø4,2 passt M3-Einsatz, M4-Schraube mit Mutter, Kabelbinder).
- Volumen 132,23 cm³ (eval) / 132,22 cm³ (STL), 0 offene Kanten.

## Bauen

```bash
python3 build/build_v2.py                     # -> build/build_v2.json + Handvolumen zur Kontrolle
solidcraft-cli run build/build_v2.json --save cad/badlueftung_v2.sc --results --out cad/badlueftung_v2.step
solidcraft-cli eval --in cad/badlueftung_v2.sc --json-out eval.json
solidcraft-cli run build/export.json --in cad/badlueftung_v2.sc   # -> sc_stl/<Körper>.stl
python3 build/v2_stl.py                        # -> stl/montiert, stl/druck + Prüftabelle (Kanten, Überhang)
python3 build/draw_v2.py                       # -> zeichnung_v2.png
```

`v2_stl.py` prüft je Teil: offene Kanten (muss 0 sein), Volumen eval gegen STL,
Grundriss/Höhe, Auflagefläche, ungestützte Überhänge (<44°). Ausgabe muss
„alles in Ordnung“ sein.

**Achtung Werkzeugkette:** `python3` ist hier der Hermes-Interpreter (3.14, ohne numpy/PIL) –
für `v2_stl.py`/`draw_v2.py` `/usr/bin/python3` nehmen. `sc_stl/` und `eval.json` sind
Zwischenergebnisse und gehören nicht ins Repo (siehe `.gitignore` in `3d/`).

## Ordner

```
3d/
  cad/     badlueftung_v2.sc, badlueftung_v2.step
  build/   build_v2.py, build_v2.json, draw_v2.py, v2_stl.py, export.json, query.json, README_v2.txt
  stl/druck/      Drucklage je Teil (zmin = 0), ohne Platzhalter
  stl/montiert/   Montagelage (CAD), inkl. Lüfter-Platzhalter
  archive/2026-12-28_gedruckt/   gedruckte Gehäuse-STL, Grundriss-Schablone, NOTE.md
  archive/v53/                   alte runde Fassung (275×275): Generator, .sc/.step, STL, Zeichnung, Previews
  zeichnung_v2.png
```

Die alte runde Fassung **v53** (275 × 275) ist `archive/v53/` (Kopie von
`\\files.frbk.de\hermes_exchange\3d\badlueftung\archiv_v53`). Sie wurde **nicht** gedruckt:
das Gehäuse brach bei ~88 g ab (Stromausfall), danach wurde auf v2 umgebaut.
v53-Preview-Bilder liegen in `archive/v53/preview/`.

## Regeln (aus Fehlern gelernt)

- Vor jeder Änderung an einem Teil, das schon gedruckt ist (oder gedruckt wird):
  Stand ins Repo committen. Gedruckte Maße sind Fakten.
- Nach jeder Modelländerung die ganze Kette bauen (Generator → SolidCraft → Export →
  `v2_stl.py` prüfen → Zeichnung) und erst dann „fertig“ sagen; der Share allein ist
  kein Beleg, dort können alte STL liegen bleiben.
- Boolean-Fallen in SolidCraft (hier teuer bezahlt): Wand mit Überlappung in die Platte
  verkleben erzeugte offene Kanten in der Platten-STL (45–123); Senkkegel nach dem
  Verkleben schnitten in die Wand-Aussparung. Jetzt: Senkungen auf der nackten Platte,
  Wand ohne Überlapp (EP_UP_OVL_ = 0) aufsetzen, zuletzt verkleben.
