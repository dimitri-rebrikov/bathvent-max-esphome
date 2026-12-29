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
| Trafo + Sicherung | SCNR5-Spender: Spartrafo 4 Anzapfungen + 230 V direkt, Glas-Sicherung im Deckel | `media/scnr5-trafo.jpg`, `media/scnr5-gehaeuse.jpg` |
| Lüfter | ebm-papst R2E190-RA26-05 (230 V, 52 W, 0,23 A, 1,5 µF) | `media/luefter-vorne.jpg`, `media/luefter-anschluss.jpg`, `media/luefter-typschild-*.jpg` |
| Betriebskondensator | MIFLEX MKSP-8, 1,5 µF ±10 %, 400 V AC (EN 60252-1) | `media/kondensator-miflex-mksp8.jpg` |
| Snubber | MCR-P 0,1 µF + 100 Ω / 600 V AC, parallel zum Motor | `media/snubber.jpg` |
| Netzteil | Shai3c SKU 011012 (5 V, 700 mA, 3,5 W isoliert — messen) | `media/netzteil-011012-*.jpg` |
| Kleinkram | Rasterplatine, Lüsterklemmen | `media/rasterplatine.jpg`, `media/luesterklemme.jpg` |

## Aufbau

- **Leistung**: L → Feinsicherung → K1 (Master) → `L_sw`. `L_sw` speist den
  Wickelkopf des Trafos und K6 (230 V direkt). Die Anzapfungen 1–4 gehen über
  K2–K5 auf den Lüfter U1 (blau). N direkt an Lüfter U2 (schwarz), PE direkt.
- **Stufen**: LOW = Anzapfung 1 (K2), MID = Anzapfung 2 (K3), FULL = 230 V
  direkt (K6). K4/K5 (Anzapfungen 3/4) sind Reserve.
- **Reihenfolge** (`power_stage.cpp`): Master zuerst, Stufe nach `settle_ms`;
  beim Umschalten altes Stufenrelais auf und nach `break_ms` neues zu; beim
  Aus Stufe auf, Master nach. Nie zwei Anzapfungen gleichzeitig
  (Windungskurzschluss).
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
| K2 Stufe 1 (LOW) | GPIO26 | IO26 | ULN IN2 → OUT2 |
| K3 Stufe 2 (MID) | GPIO27 | IO27 | ULN IN3 → OUT3 |
| K4 Stufe 3 (Reserve) | GPIO32 | IO32 | ULN IN4 → OUT4 |
| K5 Stufe 4 (Reserve) | GPIO33 | IO33 | ULN IN5 → OUT5 |
| K6 Voll (230 V) | GPIO13 | **TCK** | ULN IN6 → OUT6 |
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
Messwerte und eine synthetische Uhr; die Relaisfolge wird mit einer
synthetischen `millis()`-Uhr geprüft (nie zwei Stufenrelais, Master vor Stufe):

```
g++ -std=c++17 -Wall -Wextra -DBATHVENT_HOST_TEST -I. -o tests/bathvent_test tests/bathvent_test.cpp bathvent.cpp
./tests/bathvent_test

g++ -std=c++17 -Wall -Wextra -DBATHVENT_HOST_TEST -I. -o tests/power_stage_test tests/power_stage_test.cpp power_stage.cpp
./tests/power_stage_test
```

## Offene Punkte

- Spannungen der Trafo-Anzapfungen 1–4 messen (keine Aufschrift) und die
  niedrigste sicher anlaufende Stufe als LOW eintragen.
- Sicherungswert ablesen und in `docs/wiring.md` eintragen.
- Ausgangsspannung des Shai3c-Moduls messen (5 V erwartet).
- An jeder genutzten Stufe: Anlauf, Strom, Trafo- und Motortemperatur prüfen
  (ebm-papst verlangt die Prüfung der Motorerwärmung bei Spannungssteuerung).

## Lizenz

MIT, siehe `LICENSE`.
