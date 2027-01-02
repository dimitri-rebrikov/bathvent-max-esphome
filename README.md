# bathvent-max-esphome

Badlüftung mit ESP32, zweite Implementierung von
[bathvent-esphome](https://github.com/dimitri-rebrikov/bathvent-esphome).
Statt Kondensatorbank (bathvent) oder Triac (Versuch verworfen) regelt diese
Version die Drehzahl über einen **Stufentrafo** (Spartrafo aus einem
SCNR5-Spender) mit fünf Relais.

**Stand**: erst nur fernsteuerbare Aktuatoren (5 Relais) und fernlesbare
Sensoren (AHT20, Lichtkontakt) — keine Regelung, kein Zustandsautomat, kein
SGP40/VOC.

## Hardware

| Teil | Typ | Foto |
| :--- | :--- | :--- |
| Board | AZ-Delivery ESP32 D1 Mini (ESP32-WROOM-32, 4 MB) | `media/esp32-front.jpg`, `media/esp32-back.jpg` |
| Sensor | AHT20-Breakout (I2C 0x38) | `media/aht20.jpg` |
| Licht-Erkennung | 230-V-Optokoppler-Modul (817, L/N-Eingang, 47 kΩ Pull-up, LED, OUT/VCC/GND) | `media/optokoppler-230v.jpg`, `media/optokoppler-230v-rueckseite.jpg` |
| Relais | 5× Hongfa HF41F/5-ZS (5 V Spule, 1C, 6 A 250 V AC), 1 Reserve (K6); die 5 Stück mit Klebeband (Scotch) zu einem Block verbunden | `media/hf41f-5zs.jpg`, `media/hf41f-5x-block.jpg`, `media/hf41f-5x-seite.jpg` |
| Treiber | ULN2803A (ST, DIP18) | `media/uln2803a.jpg` |
| Trafo + Sicherung | SCNR5-Spender: Spartrafo 4 Anzapfungen + 230 V direkt, Glas-Sicherung F400mA L250V im Deckel | `media/scnr5-trafo.jpg`, `media/scnr5-gehaeuse.jpg` |
| Lüfter | ebm-papst R2E190-RA26-05 (230 V, 52 W, 0,23 A, 1,5 µF) | `media/luefter-vorne.jpg`, `media/luefter-anschluss.jpg`, `media/luefter-typschild-*.jpg` |
| Betriebskondensator | MIFLEX MKSP-8, 1,5 µF ±10 %, 400 V AC (EN 60252-1) | `media/kondensator-miflex-mksp8.jpg` |
| Snubber | MCR-P 0,1 µF + 100 Ω / 600 V AC, parallel zum Motor | `media/snubber.jpg` |
| Netzteil | Shai3c SKU 011012 — AC 50–277 V → 5 V, 700 mA, 3,5 W (4 W max), EE-Trafo (Isolation prüfen) | `media/netzteil-011012-*.jpg` |
| Kleinkram | Rasterplatine (3-Loch-Gruppen, 19×18: ULN2803A + 5 LEDs + 5× 1 kΩ + **C1 100 nF** in Spalte 17; Lötplan: `docs/stripboard-plan.png`; Unterseite: `media/rasterplatine-unterseite.jpg`), **C2 10 µF Keramik** am AHT20-Breakout (VIN–GND), Lüsterklemmen | `media/rasterplatine.jpg`, `media/luesterklemme.jpg` |

## Aufbau

- **Leistung**: L → Feinsicherung → K1 (Master) → `L_sw`. `L_sw` speist den
  Wickelkopf des Trafos (230 V) und K5 NO (230 V direkt). N direkt an
  Lüfter U2 (schwarz), PE direkt.
- **Prioritätskette mit 5 Relais** (`docs/wiring.md`): K1 Master (aus/an),
  K5–K3 sind Beipass/Schaltstufe (K5 = 230 V direkt, K4 = 198 V, K3 = 163 V),
  K2 wählt 66/105 V. Lüfter U1 hängt am COM von K5, die Kette läuft durch die
  Blockreihen nach unten: K5 NC → K4 COM, K4 NC → K3 COM, K3 NC → K2 COM,
  K2 NC = 66 V. Jedes Kettenrelais unterbricht die Kette (NC) oder legt seine
  Spannung auf den Lüfter (NO). Das erste angezogene Relais in
  Kettenreihenfolge K5 → K4 → K3 → K2 gewinnt — der Lüfter folgt immer genau
  einem Weg, **Windungskurzschluss ist durch die Verdrahtung ausgeschlossen**,
  auch bei klebendem Relais oder Softwarefehler. Der Umschalter trennt von
  selbst (break-before-make), also keine Schaltpausen in der Software. K6 und
  GPIO13 bleiben frei (Reserve).
- **Software aktuell**: nur Ein-/Ausgänge — jedes Relais ist ein eigener
  MQTT-Schalter (K1…K5, Boot-Zustand aus), AHT20 liefert Temperatur und
  Feuchte, das Licht-Optokoppler-Modul den Lichtkontakt (L/N an der
  Lampenphase, OUT an GPIO14). Keine Logik,
  keine Stufen-Zuordnung.

Vollständige Verdrahtung: `docs/wiring.md`. Messwerte, Datenblätter und
Quellen: `docs/research.md`.

**Lochrasterplatine** (nur ULN2803A + 5 LEDs + 5× 1 kΩ): Bestückung, Lötstellen
und beide Ansichten in `docs/stripboard-plan.png` / `docs/stripboard-plan.svg`.

![Lötplan der Lochrasterplatine](docs/stripboard-plan.png)

**Relaisblock** (5× HF41F mit Isolierband, Kontaktseite): Verbindungsplan in
`docs/relay-block-plan.png` / `docs/relay-block-plan.svg`.

![Relaisblock, Kontaktseite](docs/relay-block-plan.png)

**Kompletter Schaltplan** (Netz, F1, K1, Trafo, Kette, Lüfter, Kondensator,
Snubber, Netzteil, ESP32, ULN, AHT20, Optokoppler): `docs/schematic.png` /
`docs/schematic.svg`.

![Kompletter Schaltplan](docs/schematic.png)

## Pinbelegung (ESP32 D1 Mini)

| Funktion | GPIO | Aufdruck Rückseite | Pfad |
| :--- | :--- | :--- | :--- |
| K1 Master | GPIO25 | IO25 | ULN IN1 → OUT1 |
| K2 (66/105 V) | GPIO26 | IO26 | ULN IN2 → OUT2 |
| K3 (163 V) | GPIO27 | IO27 | ULN IN3 → OUT3 |
| K4 (198 V) | GPIO32 | IO32 | ULN IN4 → OUT4 |
| K5 (230 V) | GPIO33 | IO33 | ULN IN5 → OUT5 |
| K6 (Reserve) | GPIO13 | **TCK** | frei |
| Lichtkontakt (Optokoppler 817) | GPIO14 | **TMS** | INPUT_PULLUP, invertiert |
| I2C SDA / SCL | GPIO21 / GPIO22 | IO21 / IO22 | AHT20 (0x38) |

GPIO13/14 sind auf diesem Board nicht als „IO13/IO14" gedruckt, sondern mit
ihrer JTAG-Funktion **TCK** bzw. **TMS** (GPIO12 = TDI, GPIO15 = TDO, nicht
verwenden: GPIO12 ist ein Strapping-Pin).

ULN2803A: COM an +5 V, GND an GND. Kein externer Pull-down nötig — der IC
bringt 2,7 kΩ in Reihe und 7,2 kΩ + 3 kΩ nach GND mit (offener Eingang ≈ 10 kΩ
nach GND, ST-Datenblatt DocID1536 Rev 4, Bild 1), die Relais bleiben beim Boot
also von selbst aus.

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

## Offene Punkte

- Netzteil: Ausgangsspannung (4,85–5,15 V) und Isolation prüfen (AC zwischen Ausgangs-GND und N ≈ 0 V).
- An jeder genutzten Stufe: Strom, Trafo- und Motortemperatur prüfen
  (ebm-papst verlangt die Prüfung der Motorerwärmung bei Spannungssteuerung).
- Später: Regelung (Zustandsautomat aus bathvent-esphome) aufsetzen.

## Lizenz

MIT, siehe `LICENSE`.
