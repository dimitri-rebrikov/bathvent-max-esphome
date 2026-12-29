# v2-Gehäuse, GEDRUCKT (Sovol SV08, 28.12.2026 18:45 → 29.12.2026 früh)

Gedruckt aus `badlueftung_v2_gehaeuse.stl` dieses Standes (Datei hier:
`badlueftung_v2_gehaeuse_gedruckt.stl`, Kopie der geslicten STL `geh_v2.stl` vom 28.12. 16:53).

Datei auf dem Drucker: `badlueftung_v2_gehaeuse_petg_250_3w25.gcode` (3 Wände / 25 % Gyroid,
642,8 g, 550 Layer, 110 mm). Das v53-Gehäuse (rund) war vorher bei ~88 g abgebrochen
(Stromausfall) – es ist **nicht** gedruckt.

Einschmelzmutter-Löcher in diesem Gehäuse (gemessen aus der STL, Ø4,4 in Ø14-Podesten):

| CAD (x \| z) | Raumansicht (x von links \| z von oben) |
|---|---|
| 221 \| 13 | 59 \| 13 |
| 221 \| 217 | 59 \| 217 |
| 270 \| 115 | 10 \| 115 |

Diese drei Positionen sind für die Elektronikplatte **fest** (die Löcher im Gehäuse lassen
sich nicht mehr ändern). Im Generator `build/build_v2.py` stehen sie als `EP_SCR` hart
codiert, nicht aus der Plattenkante gerechnet.

Schablone (3 Schichten Bodenplatte, zum Anhalten an die Wand): `gehaeuse_boden_schablone.stl`.
