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

## Prioritätskette (K2…K6) — Windungskurzschluss ausgeschlossen

Jedes Relais ist ein Umschalter (1C, Z-Typ) und **unterbricht die Kette, um
seine eigene Spannung zu liefern**: NC öffnet den Weg zum nächsten Relais, NO
legt die eigene Anzapfung auf den Lüfter. Der Lüfter hängt am COM von K2 und
folgt immer **genau einem** Weg — das erste angezogene Relais in Kettenreihenfolge
gewinnt, auch wenn mehrere Spulen angezogen sind. Zwei Anzapfungen können sich
nie gleichzeitig verbinden; das macht die Verdrahtung, nicht die Software.

```
Lüfter U1 ── K2 COM
   K2 NO ── Anzapfung 3 (105 V)     K2 NC ── K3 COM
   K3 NO ── Anzapfung 2 (163 V)     K3 NC ── K4 COM
   K4 NO ── Anzapfung 1 (198 V)     K4 NC ── K5 COM
   K5 NO ── L_sw (230 V direkt)     K5 NC ── K6 COM
   K6 NO ── frei (nicht beschaltet) K6 NC ── Anzapfung 4 (66 V)
```

| Relais | GPIO (ULN INx) | COM | NC | NO | Rolle |
| :--- | :--- | :--- | :--- | :--- | :--- |
| K1 Master | GPIO25 / IN1 | nach F1 (L) | frei | `L_sw` | Ein/Aus (Primärseite) |
| K2 | GPIO26 / IN2 | Lüfter U1 | K3 COM | Anzapfung 3 (105 V) | 105 V |
| K3 | GPIO27 / IN3 | K2 NC | K4 COM | Anzapfung 2 (163 V) | 163 V |
| K4 | GPIO32 / IN4 | K3 NC | K5 COM | Anzapfung 1 (198 V) | 198 V |
| K5 | GPIO33 / IN5 | K4 NC | K6 COM | `L_sw` (230 V) | 230 V direkt |
| K6 | GPIO13 / IN6 | K5 NC | Anzapfung 4 (66 V) | frei | Kettenende (66 V) |

**Ein Relais pro Spannung** (kein Präfix nötig):

| Lüfter bekommt | angezogenes Kettenrelais |
| :--- | :--- |
| 66 V (Anzapfung 4) | keins — Kette läuft bis K6 NC durch |
| 105 V (Anzapfung 3) | K2 |
| 163 V (Anzapfung 2) | K3 |
| 198 V (Anzapfung 1) | K4 |
| 230 V direkt (`L_sw`) | K5 |
| offen | K6 (nicht verwendet) |

Der Umschalter unterbricht beim Schalten von selbst (break-before-make) — der
Lüfter wird für wenige Millisekunden stromlos und läuft auf der neuen Stufe
wieder an. Keine Schaltpausen in der Software nötig.

- **Stufen der Regelung** (`PowerConfig` in `packages/bathvent_logic.yaml`):
  vorläufiges Test-Mapping LOW → 0 = nur Master (66 V), MID → 1 = K2 (105 V),
  FULL → 2 = K3 (163 V); endgültige Zuordnung auf K1…K5 nach den Tests.
  Frei wählbar 0…4: 0 = 66 V (kein Kettenrelais), 1 = K2 (105 V),
  2 = K3 (163 V), 3 = K4 (198 V), 4 = K5 (230 V). Zuordnung ist eine reine
  Funktion in `power_stage.cpp`. LOW = 66 V ist geprüft: der Lüfter läuft an
  und läuft durch.
- Aus = K1 offen (Spulen alle aus). Bei Spulenausfall fällt die Kette auf
  K6 NC = 66 V (niedrigste Stufe) — nie auf 230 V.
- 230 V ist die direkte Netzphase (`L_sw`), keine Anzapfung.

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
| 4 | K6 NC (66 V) |

Spartrafo (keine Trennung). Typenschild des Spenders: Sacchetti Mario &
C. SNC, Cod. 5248000114, 16 VA 50 Hz. Daten und Belastungsgrenzen:
`docs/research.md`.

## Lüfter ebm-papst R2E190-RA26-05

| Ader | Farbe | Anschluss |
| :--- | :--- | :--- |
| U1 | blau | K2 COM (Ketteneingang), Snubber |
| U2 | schwarz | N, Snubber |
| Z | braun | Betriebskondensator **1,5 µF / 400 V AC** (MIFLEX MKSP-8) an U1 (blau) |
| PE | grün/gelb | PE |

Betriebskondensator zwischen U1 (blau) und Z (braun) — wie im Anschlussbild der
ebm-papst-Betriebsanleitung. Snubber MCR-P (0,1 µF + 100 Ω, 600 V AC) parallel
zum Motor U1–U2.

## Netzteil 5 V und Logik

| Verbindung | Von | Nach |
| :--- | :--- | :--- |
| 230 V Eingang | L (nach F1, Dauerphase) | Netzteil L |
| | N | Netzteil N |
| 5-V-Schiene | Netzteil VCC | ESP32 `5V`, ULN2803 COM, alle Spulen „+" |
| Masse | Netzteil GND | ESP32 `GND`, ULN2803 GND, ULN2803 INx-Pulldowns |
| 3,3 V | ESP32 `3V3` | AHT20 VIN |

- **ULN2803A**: IN1…IN6 ← GPIO25/26/27/32/33/13; OUT1…OUT6 → Spule „−" des
  jeweiligen Relais; COM → +5 V (Freilaufdioden intern); GND → GND.
  Eingänge sind 3,3-V-tauglich. Boardaufdruck: IO25, IO26, IO27, IO32, IO33,
  **TCK** (= GPIO13).
- **10 kΩ** von jedem ULN-Eingang (IN1…IN6) nach GND: hält die Relais beim Boot
  aus, solange die GPIOs noch hochohmig sind.
- I2C: SDA GPIO21, SCL GPIO22 (AHT20, 0x38).
- Licht-Optokoppler (optional): Ausgang → GPIO14 (`TMS`), `INPUT_PULLUP`,
  invertiert.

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
