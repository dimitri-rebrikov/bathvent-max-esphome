# Verdrahtung — bathvent-max (Stufentrafo, Prioritätskette)

Alle 230-V-Verbindungen: 0,75 mm², Aderendhülsen, Lüsterklemmen. Arbeiten an
230 V nur durch Fachpersonal; vor dem Umbau allpolig abschalten.

## Übersicht

```
L ──[F1]──┬── K1 COM
          │   K1 NO ── L_sw ── Trafo L (Wickelkopf, 230 V) + K5 NO (230 V direkt)
          └── Netzteil 5 V L

N ──┬── Trafo N (Wickelanfang)
    ├── Lüfter U2 (schwarz)
    └── Netzteil 5 V N

PE ─── Lüfter PE (grün/gelb); Netzteil-Ausgang GND bleibt getrennt von PE.
```

## Prioritätskette mit 5 Relais — Windungskurzschluss ausgeschlossen

Fünf Relais genügen: K1 schaltet ein/aus, K5–K3 sind Beipass/Schaltstufe
(230/198/163 V), K2 wählt 66/105 V (NC = Beipass zur Kette, NO = eigene
Spannung auf den Lüfter). Der Lüfter hängt am COM von K5, die Kette läuft
nach unten durch den Block:

```
Lüfter U1 ── K5 COM
   K5 NO ── L_sw (230 V direkt)     K5 NC ── K4 COM
   K4 NO ── Anzapfung 1 (198 V)     K4 NC ── K3 COM
   K3 NO ── Anzapfung 2 (163 V)     K3 NC ── K2 COM
   K2 NO ── Anzapfung 3 (105 V)     K2 NC ── Anzapfung 4 (66 V)
```

Der Lüfter folgt immer **genau einem** Weg: das erste angezogene Relais in
Kettenreihenfolge **K5 → K4 → K3 → K2** gewinnt (mehrere Spulen gleichzeitig
sind unkritisch; es gilt dann die höhere Stufe: K5 = 230 V vor K4 = 198 V vor
K3 = 163 V vor K2 = 105 V). Sind alle Kettenrelais aus, läuft die Kette bis K2 NC durch
= 66 V. Zwei Anzapfungen können sich nie gleichzeitig verbinden; das macht die
Verdrahtung, nicht die Software. Der Umschalter trennt von selbst
(break-before-make) — keine Schaltpausen in der Software.

| Relais | GPIO (ULN INx) | COM | NC | NO | Rolle |
| :--- | :--- | :--- | :--- | :--- | :--- |
| K1 Master | GPIO25 / IN1 | nach F1 (L) | frei | `L_sw` | Ein/Aus (Primärseite) |
| K5 | GPIO33 / IN5 | Lüfter U1 | K4 COM (Beipass) | `L_sw` (230 V) | Beipass / 230 V |
| K4 | GPIO32 / IN4 | K5 NC | K3 COM (Beipass) | Anzapfung 1 (198 V) | Beipass / 198 V |
| K3 | GPIO27 / IN3 | K4 NC | K2 COM (Beipass) | Anzapfung 2 (163 V) | Beipass / 163 V |
| K2 | GPIO26 / IN2 | K3 NC | Anzapfung 4 (66 V) | Anzapfung 3 (105 V) | 66 V / 105 V |
| (K6) | GPIO13 / IN6 | — | — | — | frei, Reserve |

**Ein Relais pro Spannung:**

| Lüfter bekommt | angezogenes Kettenrelais |
| :--- | :--- |
| 66 V (Anzapfung 4) | keins — Kette läuft bis K2 NC durch |
| 105 V (Anzapfung 3) | K2 |
| 163 V (Anzapfung 2) | K3 |
| 198 V (Anzapfung 1) | K4 |
| 230 V direkt (`L_sw`) | K5 |

- **Software (aktuell)**: jedes Relais ist ein eigener Schalter (K1…K5), keine
  Stufen-Zuordnung, keine Regelung (`packages/io.yaml`).
- Aus = K1 offen (Spulen alle aus). Bei Spulenausfall fällt die Kette auf
  K2 NC = 66 V (niedrigste Stufe) — nie auf 230 V. 66 V ist geprüft: der
  Lüfter läuft an und läuft durch.
- 230 V ist die direkte Netzphase (`L_sw`), keine Anzapfung.

## Kompletter Schaltplan

![Kompletter Schaltplan](schematic.png)

Gleiche Namen = verbunden (N, PE, U1, Z, +5 V, GND, 3V3, GPIO14, OUT1…OUT5).
HF41F-Relais, Trafo und F1 als Symbol; Module (ESP32, ULN, Netzteil, AHT20, Optokoppler, Lüfter, Kondensator, Snubber) mit Foto.

## Relaisblock (5 × HF41F, mit Isolierband gebunden)

![Relaisblock, Kontaktseite von unten](relay-block-plan.png)

Die fünf Relais liegen mit der Kontaktseite nach unten im Block (je 28 × 5 mm,
5 Pins in einer Linie, Spulen-Ende links). Pinbelegung HF41F-1C (Hongfa,
Bottom View / KiCad-Footprint): **1, 2 = Spule** (Abstand 3,78 mm), **3 = NC,
4 = COM, 5 = NO** (Abstand jeweils 5,04 mm); Pinabstände vom linken Rand:
0,9 · 4,68 · 16,02 · 21,06 · 26,10 mm. Kontrolle stromlos: Durchgang 3–4
(NC–COM), kein Durchgang 4–5 (NO).

Reihenfolge im Block von oben: **K1, K5, K4, K3, K2** — Master oben, dann
absteigende Spannung (230 → 198 → 163 → 66/105 V). Die Kette läuft dabei
gerade nach unten durch die Blockreihen: K5 NC → K4 COM, K4 NC → K3 COM,
K3 NC → K2 COM, K2 NC = 66 V — alle Ketten-Drähte sind kurze Diagonalen
zwischen benachbarten Relais, keine Kreuzung. K1 (Master) und K5 (230 V)
liegen nebeneinander: beide NO (Pin 5) gehen auf `L_sw`, also sind ihre
Pin-5-Punkte mit einer kurzen **Brücke direkt am Modul** verbunden.

| Relais | COM | NC | NO |
| :--- | :--- | :--- | :--- |
| K1 Master | ← L (von F1) | frei | = `L_sw` (Brücke zu K5 NO) |
| K5 (230 V) | ← Lüfter U1 | → K4 COM | = `L_sw` (Brücke zu K1 NO) |
| K4 (198 V) | ← K5 NC | → K3 COM | → Anzapfung 1 (198 V) |
| K3 (163 V) | ← K4 NC | → K2 COM | → Anzapfung 2 (163 V) |
| K2 (66/105 V) | ← K3 NC | → Anzapfung 4 (66 V) | → Anzapfung 3 (105 V) |

- **Spulen**: Pin 2 (Spule 2) alle an +5 V (Lötstelle 13 der Lochrasterplatine),
  als senkrechte Leitung über die Pin-2-Punkte durchverbunden; Pin 1 (Spule 1)
  an den ULN-Ausgang: K1 = OUT1 (Lötstelle 6), K2 = OUT2 (7), K3 = OUT3 (8),
  K4 = OUT4 (9), K5 = OUT5 (10). Polarität der Spule egal.
- Drähte direkt an die Pins löten (kurze Litze), freie Pins isolieren.

## Trafo (Spender SCNR5)

Gemessen ohne Last (Klemmen gegen N): **Anzapfung 1 = 198 V, 2 = 163 V,
3 = 105 V, 4 = 66 V** — die Nummerierung läuft also von hoch nach niedrig.
Leerlaufspannung liegt über der Nennstufe (SCNR5: 70/110/140/170/230 V unter
Last); unter Last sinkt sie.

| Klemme | Anschluss |
| :--- | :--- |
| L | `L_sw` (nach K1) |
| N | N |
| 1 | K4 NO (198 V) |
| 2 | K3 NO (163 V) |
| 3 | K2 NO (105 V) |
| 4 | K2 NC (66 V) |

Spartrafo (keine Trennung). Typenschild des Spenders: Sacchetti Mario &
C. SNC, Cod. 5248000114, 16 VA 50 Hz. Daten und Belastungsgrenzen:
`docs/research.md`.

## Lüfter ebm-papst R2E190-RA26-05

| Ader | Farbe | Anschluss |
| :--- | :--- | :--- |
| U1 | blau | K5 COM (Ketteneingang), Snubber |
| U2 | schwarz | N, Snubber |
| Z | braun | Betriebskondensator **1,5 µF / 400 V AC** (MIFLEX MKSP-8) an U1 (blau) |
| PE | grün/gelb | PE |

Betriebskondensator zwischen U1 (blau) und Z (braun) — wie im Anschlussbild der
ebm-papst-Betriebsanleitung. Snubber MCR-P (0,1 µF + 100 Ω, 600 V AC) parallel
zum Motor U1–U2.

## Netzteil 5 V und Logik

| Verbindung | Von | Nach |
| :--- | :--- | :--- |
| 230 V Eingang | L (nach F1, Dauerphase) | Netzteil L (Modul: AC 50–277 V) |
| | N | Netzteil N |
| 5-V-Schiene | Netzteil VCC | ESP32 `5V`, ULN2803 COM, alle Spulen „+" |
| Masse | Netzteil GND | ESP32 `GND`, ULN2803 GND |
| 3,3 V | ESP32 `3V3` | AHT20 VIN, Optokoppler-Modul VCC |

- **ULN2803A**: IN1…IN5 ← GPIO25/26/27/32/33; IN6 (GPIO13) frei; OUT1…OUT5 →
  Spule „−" des jeweiligen Relais; COM → +5 V (Freilaufdioden intern);
  GND → GND. Eingänge sind 3,3-V-tauglich. Boardaufdruck: IO25, IO26, IO27,
  IO32, IO33.
- **Kein externer Pull-down**: Der ULN2803A hat ihn eingebaut — 2,7 kΩ in
  Reihe, 7,2 kΩ + 3 kΩ nach GND, offener Eingang liegt also über ≈ 10 kΩ an
  GND (ST-Datenblatt DocID1536 Rev 4, Bild 1). Damit bleiben die Relais beim
  Boot aus, solange die GPIOs hochohmig sind.
- **Rasterplatine**: der ULN2803A (DIP18; 1…8 = IN1…IN8, 9 = GND,
  10 = COM (+5 V), 11…18 = OUT8…OUT1), 5 LEDs mit 1 kΩ und **C1 100 nF**
  (Keramik ≥ 16 V) zwischen +5 V und GND: freie Spalte 17, Beine Reihe 4
  (+5 V) und Reihe 3 (GND), Gruppen per Draht (17,6)→(17,16) an +5 V und
  (17,1)→(17,0) an GND — Bestückung,
  Lötstellen und beide Ansichten: **`docs/stripboard-plan.png`**
  (SVG: `docs/stripboard-plan.svg`), Beschreibung unten.
- **Debug-LEDs (5×)**: je Kanal LED + 1 kΩ von der +5-V-Schiene (COM) auf
  OUTx — Anode an +5 V über den Widerstand, Kathode an OUT1…OUT5
  (Pins 18…14). Sie leuchtet, wenn der Kanal nach GND zieht, also bei
  angezogenem Relais (~2–3 mA zusätzlich zum Spulenstrom; ULN kann 500 mA).
  Nicht an die Eingänge legen: dort zeigt die LED nur das GPIO-Signal, nicht
  den Spulenstrom.
- I2C: SDA GPIO21, SCL GPIO22 (AHT20, 0x38), 100 kHz; Leitung ca. 15 cm →
  10 µF Keramik (C2, optional 100 nF parallel) direkt an AHT20 VIN–GND; GND als Rückweg dicht bei SDA/SCL
  führen (nicht mit VCC verdrillen), Abstand zu 230-V-/Spulendrähten.
- **Netzteil Shai3c 011012** (Amazon-Beschreibung): AC 50–277 V → 4,85–5,15 V,
  0–700 mA (ab 700 mA Konstantstrom), 3,5 W bei 80 %, 4 W max, 0,05 W
  Leerlauf, Schutz OV/OC/OT/Kurzschluss, Größe 23,5 × 18 × 15 mm, grüne LED.
  Platine hat einen EE-Kerntrafo → isoliert; Listing nennt es „Abwärtsmodul",
  deshalb **Isolation prüfen**: AC zwischen Ausgangs-GND und N messen
  (isoliert ≈ 0 V).
- **Last (vorgesehener Betrieb)**: EIN = K1 + genau ein Kettenrelais. Je Spule
  (5 V − 0,9 V) / 147 Ω ≈ 28 mA, also 56 mA; ESP32 ~100 mA Mittel, ~240 mA
  Spitze (WLAN); LEDs/AHT20 ~5 mA → ≈ 160 mA Mittel, ≈ 300 mA Spitze. Die
  700 mA des Netzteils reichen damit deutlich. (Alle 5 Spulen gleichzeitig ist
  kein Betriebszustand; selbst dann nur ≈ 400 mA Spitze.)

## Lochrasterplatine (Bestückung & Lötplan)

![Lötplan der Lochrasterplatine](stripboard-plan.png)

Von der Unterseite (`media/rasterplatine-unterseite.jpg`) abgelesen: 19
Spalten (0–18) × 18 Reihen (0–17), 2,54 mm Raster. Kupferseite: senkrechte
**3-Loch-Gruppen** (Reihen 1–3, 4–6, 7–9, 10–12, 13–15) in jeder Spalte;
durchgehende Schienen in Reihe 0 (GND), Reihe 16 (+5 V) und Reihe 17 (frei);
die Ecken sind Montagelöcher.

- **IC ULN2803A quer, Kerbe links**: Pin 1…9 (IN1…IN8, GND) in **Reihe 5**,
  Spalten 6…14; Pin 18…10 (OUT1…OUT8, COM) in **Reihe 2**, Spalten 6…14.
  Kontrolle: Kerbe links heißt **Pin 1 unten links** (6,5) und Pin 9 unten
  rechts (14,5); Pin 10 (COM) oben rechts (14,2), Pin 18 (OUT1) oben links
  (6,2). Steckt der IC um 180° verdreht, liegt COM an der GND-Schiene und GND
  an +5 V → Kurzschluss.
  **Keine Leiterbahnschnitte nötig**: die Pins liegen waagerecht in getrennten
  3-Loch-Streifen (je Pin ein Streifen, freie Löcher für Drähte).
- **LEDs D1…D5** in den Spalten 1…5: Kathode (Balken) Loch Reihe 6,
  Anode Loch Reihe 7. **R1…R5 (1 kΩ)** in den Spalten 1…5: Beine Reihe 9 und
  Reihe 13.
- **Frei**: IN6…IN8, OUT6…OUT8 (Pins 6–8 und 13–11), Spalten 15…18, Reihe 17.
- **C1 100 nF** (Abblockung ULN/+5 V): Beine (17, 4) und (17, 3); die
  Gruppen dieser Spalte hängen über (17,6)–(17,16) an +5 V und
  (17,1)–(17,0) an GND. Spalte 14 scheidet aus — dort liegen die Löcher
  Reihe 3/4 unter dem IC-Körper.
- **C2 10 µF Keramik** (X7R/X5R, ≥ 10 V; optional 100 nF parallel) direkt am
  Modul zwischen VIN und GND — AHT20-Datenblatt fordert 10 µF an VDD–GND;
  **47 µF geht auch** (Keramik ≥ 6,3 V, besser 10 V, oder Elko 47 µF/10 V mit
  + an VIN) — mehr Kapazität schadet an dieser Stelle nicht
  (wegen der ca. 15 cm Zuleitung); sonst nichts an Kondensatoren nötig.

| Nr. | Lötstelle (Spalte, Reihe) | Anschluss |
| :--- | :--- | :--- |
| 1 | (6, 6) | GPIO25 → IN1 (Pin 1) |
| 2 | (7, 6) | GPIO26 → IN2 (Pin 2) |
| 3 | (8, 6) | GPIO27 → IN3 (Pin 3) |
| 4 | (9, 6) | GPIO32 → IN4 (Pin 4) |
| 5 | (10, 6) | GPIO33 → IN5 (Pin 5) |
| 6 | (1, 4) | Spule K1 − (OUT1, Pin 18) |
| 7 | (2, 4) | Spule K2 − (OUT2, Pin 17) |
| 8 | (3, 4) | Spule K3 − (OUT3, Pin 16) |
| 9 | (4, 4) | Spule K4 − (OUT4, Pin 15) |
| 10 | (5, 4) | Spule K5 − (OUT5, Pin 14) |
| 11 | (7, 16) | +5 V vom Netzteil → Schiene Reihe 16 |
| 12 | (8, 0) | GND (ESP / Netzteil) → Schiene Reihe 0 |
| 13 | (12, 16) | +5 V für die Spulen K1…K5 (+) |

**Drähte auf der Platine** (Bestückungsseite):
- GND (Pin 9, Gruppe Reihe 4–6): `(14,6)–(15,6)`, dann Brücken in Spalte 15
  `(15,4)–(15,3)` und `(15,1)–(15,0)` → GND-Schiene (Reihe 0)
- COM (Pin 10, Gruppe Reihe 1–3): `(14,1)–(16,1)` (Bogen unter der Lochreihe 1),
  dann Brücken in Spalte 16 alle 3 Reihen: `(16,3)–(16,4)`, `(16,6)–(16,7)`,
  `(16,9)–(16,10)`, `(16,12)–(16,13)`, `(16,15)–(16,16)` → +5-V-Schiene (Reihe 16)
- `(c,1)–(d,5)` OUT1…OUT5 → LED-Kathode für c = 6…10, d = 1…5
- `(15,d)–(16,d)` R1…R5 → +5 V für d = 1…5

Rückseite: von unten gesehen, Spalten gegengleich (Spalte c vorne = Spalte
18−c hinten); die Nummern sind auf beiden Ansichten dieselben. Kreuzungen in
der Zeichnung sind keine Verbindungen (isolierte Drähte auf der Bestückungs-
seite).

## Lichtkontakt (230-V-Optokoppler-Modul)

6-polige Platine (2 Klemmen L/N auf der HIGH-VOLTAGE-Seite, 3 Pin VCC/OUT/GND
auf der Logikseite): Brückengleichrichter, Vorwiderstand, 5,1-V-Zener,
100 µF, LED und Optokoppler 817. Der Ausgang OUT hat einen 47-kΩ-Pull-up auf
VCC und wird bei 230 V an L/N nach GND gezogen (aktiv low).

| Modul | Anschluss |
| :--- | :--- |
| L | Lampenphase (L der Leuchte, geschaltet mit dem Licht) |
| N | N |
| VCC | ESP32 `3V3` (Modul mit 3,3 V versorgen, nicht 5 V) |
| GND | ESP32 `GND` |
| OUT | GPIO14 (`TMS`), ESPHome `INPUT_PULLUP`, `inverted: true` |

- Die L/N-Seite führt Netzpotential — Abstand, Gehäuse, Berührschutz wie bei
  den Relais. Die Logikseite ist über den Optokoppler getrennt.
- Nur bei Lampenphase an L: Bei Dauerspannung auf L (falsche Phase) meldet der
  Eingang dauerhaft „Licht an".
- Modul-Ausgang und ESP teilen sich GND; die 3,3-V-Versorgung kommt vom
  ESP32-Bord (`3V3`), nicht vom 5-V-Netzteil.

## Sicherheit

- Feinsicherung F1 aus dem SCNR5-Spender (Glas-Sicherung + Halter im Deckel):
  **F400mA L250V** (flink, 400 mA, 250 V). Der Lüfter zieht 0,23 A (Anlauf
  0,37 A), dazu das 5-V-Netzteil (ca. 0,02 A) — die Sicherung liegt bei gut
  60 % Last. Der Wert passt zum SCNR5-Spender (Gerät für 100 W / 0,45 A), die
  Sicherung sitzt vor K1 und schützt damit Trafo, Lüfter und Netzteil.
- Der Spartrafo trennt nicht — die Anzapfungen führen Netzpotenzial. Nur der
  5-V-Teil (Netzteil) ist isoliert.
- Schutzleiter des Lüfters direkt auf PE, nie über eine Relaisplatine.
- Gehäuse, Berührschutz, RCD 30 mA.
