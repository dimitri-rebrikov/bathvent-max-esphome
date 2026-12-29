# Verdrahtung — bathvent-max (Stufentrafo)

Alle 230-V-Verbindungen: 0,75 mm², Aderendhülsen, Lüsterklemmen. Arbeiten an
230 V nur durch Fachpersonal; vor dem Umbau allpolig abschalten.

## Übersicht

```
L ──[F1]──┬── K1 COM
          │   K1 NO ── L_sw ──┬── Trafo L (Wickelkopf, 230 V)
          │                   ├── K6 COM
          │                   └── (K6 NO → Lüfter U1 = 230 V direkt)
          └── Netzteil 5 V L

N ──┬── Trafo N
    ├── Lüfter U2 (schwarz)
    └── Netzteil 5 V N

PE ─── Lüfter PE (grün/gelb); Netzteil-Ausgang GND bleibt getrennt von PE.
```

## Relais (6× HF41F/5-ZS, Kontakt NO)

| Relais | GPIO (über ULN INx) | COM | NO | Funktion |
| :--- | :--- | :--- | :--- | :--- |
| K1 Master | GPIO25 / IN1 | nach F1 (L) | `L_sw` | Trafo + Direktzweig unter Spannung |
| K2 Stufe 1 (LOW) | GPIO26 / IN2 | Trafo-Anzapfung 1 | Lüfter U1 | Trafo-Stufe 1 |
| K3 Stufe 2 (MID) | GPIO27 / IN3 | Trafo-Anzapfung 2 | Lüfter U1 | Trafo-Stufe 2 |
| K4 Stufe 3 (Reserve) | GPIO32 / IN4 | Trafo-Anzapfung 3 | Lüfter U1 | frei |
| K5 Stufe 4 (Reserve) | GPIO33 / IN5 | Trafo-Anzapfung 4 | Lüfter U1 | frei |
| K6 Voll | GPIO13 / IN6 | `L_sw` | Lüfter U1 | 230 V direkt am Trafo vorbei |

- NC-Kontakte bleiben unbeschaltet (NO hält 3×10⁴ Schaltungen, NC nur 1×10⁴).
- **Welche Anzapfung welche Spannung hat, steht nicht auf dem Trafo** (nur
  Klemmen 1–4). Einmal messen (Multimeter gegen N) und im Kopf der Tabelle
  notieren; die Logik nutzt LOW = Anzapfung 1, MID = Anzapfung 2
  (`pcfg.low_tap`/`pcfg.mid_tap` in `packages/bathvent_logic.yaml`).
- Die Stufe „230 V" des SCNR5 ist die direkte Netzphase (K6), keine Anzapfung.

## Trafo (Spender SCNR5)

| Klemme | Anschluss |
| :--- | :--- |
| L | `L_sw` (nach K1) |
| N | N |
| 1 … 4 | K2 … K5 COM (Anzapfungen) |

Spartrafo (keine Trennung). Typenschild des Spenders: Sacchetti Mario &
C. SNC, Cod. 5248000114, 16 VA 50 Hz. Daten und Belastungsgrenzen:
`docs/research.md`.

## Lüfter ebm-papst R2E190-RA26-05

| Ader | Farbe | Anschluss |
| :--- | :--- | :--- |
| U1 | blau | Stufenrelais K2…K6 (NO), Snubber |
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
- Licht-Optokoppler (optional): Ausgang → GPIO14, `INPUT_PULLUP`, invertiert.

## Reihenfolge (in `power_stage.cpp`)

1. Einschalten: K1 zu, nach `settle_ms` Stufenrelais zu.
2. Umschalten: altes Stufenrelais auf, nach `break_ms` neues zu — **nie zwei
   Anzapfungen gleichzeitig** (Windungskurzschluss).
3. Ausschalten: Stufenrelais auf, nach `break_ms` K1 auf.

Der Tick läuft 1×/s; mit `break_ms = 500` und `settle_ms = 200` ist die Pause
also ein Tick (1 s).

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
