# bathvent-max-esphome

Badlüftung mit ESP32, zweite Implementierung von
[bathvent-esphome](https://github.com/dimitri-rebrikov/bathvent-esphome).
Statt Kondensatorbank (bathvent) oder Triac (Versuch verworfen) regelt diese
Version die Drehzahl über einen **Stufentrafo** (Spartrafo aus einem
SCNR5-Spender) mit sechs Relais.

## Hardware

| Teil | Typ | Foto |
| :--- | :--- | :--- |
| Board | AZ-Delivery ESP32 D1 Mini (ESP32-WROOM-32, 4 MB) | `media/esp32-front.jpg`, `media/esp32-back.jpg` |
| Sensor | AHT20-Breakout (I2C 0x38) | `media/aht20.jpg` |
| Relais | 6× Hongfa HF41F/5-ZS (5 V Spule, 1C, 6 A 250 V AC) | `media/hf41f-5zs.jpg` |
| Treiber | ULN2803A (ST, DIP18) | `media/uln2803a.jpg` |
| Trafo + Sicherung | SCNR5-Spender: Spartrafo 4 Anzapfungen + 230 V direkt, Glas-Sicherung F400mA L250V im Deckel | `media/scnr5-trafo.jpg`, `media/scnr5-gehaeuse.jpg` |
| Lüfter | ebm-papst R2E190-RA26-05 (230 V, 52 W, 0,23 A, 1,5 µF) | `media/luefter-vorne.jpg`, `media/luefter-anschluss.jpg`, `media/luefter-typschild-*.jpg` |
| Betriebskondensator | MIFLEX MKSP-8, 1,5 µF ±10 %, 400 V AC (EN 60252-1) | `media/kondensator-miflex-mksp8.jpg` |
| Snubber | MCR-P 0,1 µF + 100 Ω / 600 V AC, parallel zum Motor | `media/snubber.jpg` |
| Netzteil | Shai3c SKU 011012 (5 V, 700 mA, 3,5 W isoliert — messen) | `media/netzteil-011012-*.jpg` |
| Kleinkram | Rasterplatine, Lüsterklemmen | `media/rasterplatine.jpg`, `media/luesterklemme.jpg` |

## Aufbau

- **Leistung**: L → Feinsicherung → K1 (Master) → `L_sw`. `L_sw` speist den
  Wickelkopf des Trafos (230 V) und den Kettenanfang (K6 NC). N direkt an
  Lüfter U2 (schwarz), PE direkt.
- **Wechsler-Kette** (`power_stage.h`, `docs/wiring.md`): Lüfter U1 hängt am
  COM von K2; K2…K6 sind Umschalter, die nacheinander den nächsten Abgriff
  durchschalten (K2 NC = 66 V, K3 NC = 105 V, K4 NC = 163 V, K5 NC = 198 V,
  K6 NC = 230 V, K6 NO = frei). Der Lüfter folgt immer genau einem Weg —
  **Windungskurzschluss ist durch die Verdrahtung ausgeschlossen**, auch bei
  klebendem Relais oder Softwarefehler. Der Umschalter trennt von selbst
  (break-before-make), also keine Schaltpausen in der Software.
- **Stufen** (unär, n = angezogene Kettenrelais): **vorläufiges Test-Mapping**
  LOW = 0 → 66 V (K1), MID = 1 → 105 V (K2), FULL = 2 → 163 V (K3). Die
  endgültige Zuordnung auf K1…K5 (0…4 = 66/105/163/198/230 V) folgt nach den
  Tests; umgestellt wird über `low_steps`/`mid_steps`/`full_steps` in
  `packages/bathvent_logic.yaml` (und die Defaults in `power_stage.h`).
  Aus = K1 offen.
- **Sensorik**: AHT20 für Feuchte/Temperatur; Licht-Optokoppler und SGP40
  (VOC) sind optional (SGP40 in der YAML auskommentiert).
- **Regelung**: unverändert aus bathvent-esphome übernommen
  (`bathvent.h/.cpp`, `docs/state-machine.md`): Zustände off/flush/sniff/run,
  Stufen LOW/MID/FULL, keine Baseline/EMA, Prüfintervall statt Hysterese.

Vollständige Verdrahtung: `docs/wiring.md`. Messwerte, Datenblätter und
Quellen: `docs/research.md`.

## Pinbelegung (ESP32 D1 Mini)

| Funktion | GPIO | Aufdruck Rückseite | Pfad |
| :--- | :--- | :--- | :--- |
| K1 Master | GPIO25 | IO25 | ULN IN1 → OUT1 |
| K2 Schritt 1 | GPIO26 | IO26 | ULN IN2 → OUT2 |
| K3 Schritt 2 | GPIO27 | IO27 | ULN IN3 → OUT3 |
| K4 Schritt 3 | GPIO32 | IO32 | ULN IN4 → OUT4 |
| K5 Schritt 4 | GPIO33 | IO33 | ULN IN5 → OUT5 |
| K6 Schritt 5 | GPIO13 | **TCK** | ULN IN6 → OUT6 |
| Licht-Optokoppler (optional) | GPIO14 | **TMS** | INPUT_PULLUP, invertiert |
| I2C SDA / SCL | GPIO21 / GPIO22 | IO21 / IO22 | AHT20 (0x38) |

GPIO13/14 sind auf diesem Board nicht als „IO13/IO14" gedruckt, sondern mit
ihrer JTAG-Funktion **TCK** bzw. **TMS** (GPIO12 = TDI, GPIO15 = TDO, nicht
verwenden: GPIO12 ist ein Strapping-Pin).

ULN2803A: COM an +5 V, GND an GND, 10 kΩ Pull-down je Eingang.

Auf dem AZ-Delivery-Board steht die Beschriftung auf der **Rückseite** (die
Bestückungsseite ist blank). Achtung: von hinten betrachtet ist links und
rechts vertauscht. Die Pins heißen dort `IO25`, `IO26`, `IO27`, `3.3V`, `GND`
(Detailfotos: `media/sp32-back-pins-left.jpg`, `media/sp32-back-pins-right.jpg`).
GPIO-Nummern sind boardunabhängig, Positionen nicht.

## Bauen und Flashen

ESPHome-Version steht im uv-Projekt (`pyproject.toml`, `uv.lock`):
ESPHome 2026.10.2, Board `esp32dev`, Framework ESP-IDF.

```powershell
uv sync                                  # einmalig, legt .venv/ an
cp secrets.yaml.example secrets.yaml     # und ausfüllen
.\build.ps1 config bathvent-max.yaml
.\build.ps1 run bathvent-max.yaml        # erster Flash über USB
.\build.ps1 logs bathvent-max.yaml       # Log über WLAN
```

`build.ps1` gilt für Windows (PowerShell/cmd, nicht Git Bash): setzt den
IDF-Prefix ins Projekt (`.esphome\idf`, gitignored) und beschränkt die
Toolchain auf `esp32`.

MQTT-Topic-Präfix: `bathvent-max` (bewusst anders als `bathvent` des alten
Geräts, damit beide parallel laufen können).

## Tests

Die Regelung ist hardwareunabhängig und läuft auf dem PC gegen synthetische
Messwerte und eine synthetische Uhr; die Relaiszuordnung wird geprüft
(Master aus bei OFF, Kettenpräfix ohne Lücke, nie mehr als 4 Schritte):

```
g++ -std=c++17 -Wall -Wextra -DBATHVENT_HOST_TEST -I. -o tests/bathvent_test tests/bathvent_test.cpp bathvent.cpp
./tests/bathvent_test

g++ -std=c++17 -Wall -Wextra -DBATHVENT_HOST_TEST -I. -o tests/power_stage_test tests/power_stage_test.cpp power_stage.cpp
./tests/power_stage_test
```

## Offene Punkte

- Anzapfspannungen sind gemessen (Leerlauf: 1 = 198 V, 2 = 163 V, 3 = 105 V,
  4 = 66 V); der Lüfter läuft auf 66 V (LOW) an und läuft durch — bestätigt.
- Ausgangsspannung des Shai3c-Moduls messen (5 V erwartet).
- An jeder genutzten Stufe: Strom, Trafo- und Motortemperatur prüfen
  (ebm-papst verlangt die Prüfung der Motorerwärmung bei Spannungssteuerung).

## Lizenz

MIT, siehe `LICENSE`.
