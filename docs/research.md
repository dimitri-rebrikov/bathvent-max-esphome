# Recherche — Bauteile und Datenblätter

Stand 29.12.2026. Jede Zahl mit Quelle; Annahmen sind als solche markiert.

## ebm-papst R2E190-RA26-05

Datenblatt (Produktdatenblatt / Betriebsanleitung R2E190RA2605):

- Motor M2E068-BF, 1~, 230 V, 50 Hz
- Drehzahl 2350 min⁻¹ (50 Hz), Leistungsaufnahme 52 W, Strom 0,23 A,
  Anlaufstrom 0,37 A (50 Hz)
- Betriebskondensator 1,5 µF / 400 V (S0 CE)
- Schutzart IP44, Isolationsklasse B, Temperatur -25 … +65 °C, 1,3 kg
- Anschluss: 4 Adern — U1 blau, Z braun, U2 schwarz, PE grün/gelb
- Typenschild des verbauten Lüfters (`media/luefter-typschild-*.jpg`):
  `ebm-papst R2E190-RA26-05`, `230 V~ 50/60 Hz 0,23/0,29 A 52/65 W
  2350/2500 min⁻¹`, `1,5 µF 400 VDB`, `Ins Cl. B`, `TOP` (Thermoschalter),
  CE / EAC
- Anschlussbild: L an U1, N an U2, Kondensator zwischen U1 und Z
- Drehzahlsteuerung per Spannungssteuerung (Stufentrafo) ist zulässig;
  die Betriebsanleitung verlangt: „Die Erwärmung des Motors bei Einsatz einer
  Spannungssteuerung ist vom Kunden in der Einbausituation im Endgerät zu
  prüfen." Außerdem kann der Strom bei Spannungssteuerung über dem Nennstrom
  liegen.

## Betriebskondensator

- MIFLEX Solutions **MKSP-8 1,5 µF ±10 %**, 400 V AC (25/85/21, kI.C),
  450 V AC (25/70/21, kI.D), EN 60252-1 U4 — Motor-Betriebskondensator,
  passt zur Lüfterangabe 1,5 µF / 400 VDB (`media/kondensator-miflex-mksp8.jpg`)

## SCNR5 (Vortice) — Spender

- 5-Stufen-Drehzahlsteuerung für Deckenventilatoren, 230 V / 50 Hz
- Maximallast 100 W bzw. 0,45 A (Vortice-Datenblatt; ältere Anleitung:
  „Max. anwendbare Last 0,5 A")
- Abgriffstufen je Charge: 70/110/140/170/230 V **oder** 75/110/150/180/230 V;
  SCNR5-CA (Rohr-/Wandlüfter) hat andere Stufen (z. B. 110/125/150/180/230 V)
- Tauchimprägnierter Spartrafo nach VDE 0550, 2-poliger beleuchteter
  Ein-/Aus-Schalter
- Die Stufe „230 V" ist die direkte Netzphase (Wickelkopf), keine Anzapfung

Im Spender verbaut (Fotos `media/scnr5-trafo.jpg`, `media/scnr5-gehaeuse.jpg`):

- Trafo **Sacchetti Mario & C. SNC, Cod. 5248000114, 16 VA 50 Hz, Date 07/26**
- 4 Anzapfungen (Klemmen 1–4, rot) + L / N (schwarz / weiß)
- Gemessen ohne Last (Klemmen gegen N, 29.12.2026): **1 = 198 V, 2 = 163 V,
  3 = 105 V, 4 = 66 V** — Nummerierung von hoch nach niedrig; Leerlauf über
  der Nennstufe (SCNR5: 70/110/140/170/230 V unter Last). Lüfter laufen lassen:
  läuft auf 66 V an und läuft durch (Test)
- Glas-Sicherung mit Halter im Deckel: **F400mA L250V** (flink, 400 mA,
  250 V)
- Keramik-Drehschalter mit 5 Stufen, roter beleuchteter Wippschalter
- Gehäuse-Etikett 0044436375, 782 / C2G

**16 VA vs. 100 W Geräte-Nennlast:** Beim Spartrafo ist die Trafo-Bemessung
die *Bauleistung* P_B = P_Last × (1 − U_Anzapfung / 230 V), nicht die
Lastleistung. Mit 16 VA erlaubt das bei 140 V rund 41 W, bei 170 V rund 61 W
Last. Der Lüfter nimmt bei reduzierter Spannung deutlich weniger als 52 W auf
(Lüfterlast fällt mit der Drehzahl), deshalb passt das zusammen — Grenze bleibt
die Angabe des Geräts (100 W / 0,45 A). Trotzdem gilt: an jeder genutzten Stufe
Strom, Anlauf und Temperatur von Trafo und Motor messen.

## Hongfa HF41F/5-ZS

Datenblatt HF41F (Hongfa):

- Spule 5 V DC, 147 Ω, 34 mA, 170 mW, Anzug ≤ 3,75 V, Abfall ≥ 0,25 V
- Kontakt 1 Umschalter (1C / Z), 6 A 250 V AC / 6 A 30 V DC,
  max. Schaltspannung 400 V AC, max. Schaltleistung 1500 VA
- Spule–Kontakt 4 kV, Surge 6 kV, VDE 0700/0631
- Lebensdauer Z-Typ: 3×10⁴ Schaltungen NO, 1×10⁴ NC (6 A 250 V AC, ohmsch)
- Mindestlast (unvergütet) 5 V DC 100 mA — für 230 V / 0,23 A ohne Belang

## ULN2803A (ST)

- 8 Darlington-Treiber, 50 V, 500 mA je Kanal, Eingangswiderstand 2,7 kΩ,
  Eingangsschwelle typ. 1,3 V (3,3-V-GPIO reicht), V_CE(sat) ca. 0,7–0,9 V
- Freilaufdioden von OUT nach COM (COM an +5 V der Spulenversorgung);
  **C1 = 100 nF Keramik** zwischen +5 V und GND — auf der Rasterplatine
  Spalte 17, Beine Reihe 4/3, Jumper (17,6)–(17,16) an +5 V und
  (17,1)–(17,0) an GND
- 6 von 8 Kanälen belegt; bei 5-V-Spulen bleiben ca. 4,1–4,3 V an der Spule
  (Anzug 3,75 V) — Versorgung muss stabil 5 V liefern

## Netzteil-Modul „Shai3c SKU 011012"

- Rückseite: „晒邦 SKU:011012", `shai3c.com`, Klemmen `L IN N` (Eingang),
  `OUT+ VCC GND` (Ausgang); Aufdruck `DC310V` an den ±-Lötpunkten des
  Primär-Elkos = 310-V-Zwischenkreis
- Bestückung (Fotos): EE-Kerntrafo, HongX-Folienkondensator 400 V,
  Ausgangs-Elko 390 µF / 6,3 V → **Trafotrennung vorhanden**
- Amazon-Beschreibung (Kaufbeleg, Stand 01.01.2027):
  - AC-DC-Abwärtsmodul, Eingang **AC 50–277 V** / DC 70–390 V
  - Ausgang **4,85–5,15 V**, **0–700 mA** (ab 700 mA Konstantstrombetrieb),
    3,5 W bei 80 % Wirkungsgrad, 4 W max
  - Leerlaufleistung 0,05 W, Ausgangsanzeige grün (LED)
  - Schutz: Über­spannung, Überstrom, Übertemperatur, Überleistung, Kurzschluss
  - Betriebstemperatur −25 … 85 °C, 5–95 % r. F.
  - Größe 23,5 × 18 × 15 mm
- Einordnung: Der Listing-Titel „Abwärtsmodul" (Buck) würde ohne Trennung
  bedeuten; die Platine hat aber einen EE-Kerntrafo → isolierter Flyback
  wie die anderen Shai3c-Module dieser Bauform (1688: 220 V → 5 V, 700 mA,
  3,5 W). Trotzdem vor dem Einsatz prüfen:
  **AC zwischen Ausgangs-GND und N messen** (isoliert ≈ 0 V, nicht-isoliert
  wäre Netzpotential) und Ausgangsspannung messen (4,85–5,15 V).
- **Betriebszustand** (so ist die Schaltung gedacht): EIN = K1 Master + **genau
  ein** Kettenrelais. Spulenstrom je Spule (5 V − ULN-Abfall 0,9 V) / 147 Ω ≈
  28 mA → 2 Spulen = 56 mA. Dazu ESP32 D1 Mini (~100 mA Mittel, ~240 mA Spitze
  bei WLAN-Sendung, Datenblatt ESP32-WROOM-32), 2 LEDs (~4 mA) und AHT20
  (~1 mA): ≈ 160 mA Mittel, ≈ 300 mA Spitze → 700 mA reichen locker.
- Kein Betriebszustand: alle 5 Spulen zusammen (5 × 28 = 140 mA, 5 LEDs 10 mA,
  mit ESP32-Spitze ≈ 400 mA) — selbst dann noch unter 700 mA.
- Spulenspannung im Betrieb: 5 V − 0,9 V (ULN) ≈ 4,1 V; HF41F-Anzug max.
  3,75 V → passt. (Bei 4,85 V Netzteilaugang blieben ≈ 4,0 V.)

## AHT20 (Modul)

- Chip AHT20, I²C-Adresse 0x38, Standard-I²C; Ausgang digital, kalibriert
- Daten (Produktbeschreibung): Versorgung **2,0–5,5 V**, Feuchte DC 0–100 % RH,
  ±2 % RH (25 °C), Temperatur −40…+85 °C, ±0,3 °C, Auflösung 0,01 °C /
  0,024 % RH
- Modul-Rückseite (Fotos `media/aht20.jpg` / hier): AHT20-Chip, **SOT-23-LDO**
  (Aufdruck nicht sicher lesbar), **SOT-23-6** (I²C-Pegelwandler, 2 MOSFETs),
  Widerstandsnetzwerk **„472" = 4× 4,7 kΩ** (Pull-ups), 2 Keramik-Kondensatoren;
  Pads **VIN · GND · SCL · SDA**
- Anschluss: VIN an ESP32 `3V3`, GND an GND, SDA an GPIO21, SCL an GPIO22;
  ESPHome `aht10`, `variant: AHT20`, `update_interval: 5s`
- Prüfen: Spannung direkt am AHT20-Chip ≥ 2,2 V (Spec min. 2,0 V). Falls der
  LDO ~1,1 V Dropout hat und am Chip < 2,2 V bleiben: VIN an +5 V — vorher
  aber SDA/SCL im Leerlauf messen (≤ 3,3 V, sonst nicht direkt an ESP32)
- Zuleitung zum Modul ca. **15 cm**: I²C bleibt auf **100 kHz**
  (`common/base_esp32.yaml`). Rechnung: Steilheit mit 4,7 kΩ und ~50 pF
  (15 cm Leitung + Pins) → τ ≈ 0,24 µs, Anstiegszeit ≈ 0,5 µs (bei 100 kHz
  stehen 10 µs zur Verfügung) — passt, Pull-ups nicht ändern.
- Aosong AHT20 Product Manual: IDD Messung 980 µA (typ), Schlaf 250 nA;
  **10 µF Decoupling VDD–GND gefordert**; VDD vor SDA/SCL (oder gleichzeitig)
  hochfahren
- Wegen der 15 cm Leitung: **C2 = 10 µF Keramik (X7R/X5R, ≥ 10 V) direkt am
  Modul zwischen VIN und GND** (dazu optional 100 nF parallel); 47 µF geht
  ebenfalls (Keramik oder Elko, + an VIN) — nur größer, kein Problem. Leitungsführung: SDA/SCL mit **GND** (Signalrückweg)
  zusammen führen, z. B. GND direkt daneben im 3-adrigen Kabel; **nicht mit
  VCC/3V3 verdrillen** (Versorgungsdrähte nicht mit Datenleitungen bündeln).
  Verdrillen ist bei 15 cm optional, kein Muss. Abstand zu 230-V-, Trafo- und
  Spulendrähten halten (≥ 10 mm, nicht parallel bündeln).

## Quellen

- ebm-papst Betriebsanleitung R2E190RA2605 (PDF, Art.-Nr. 10891-5-9970)
- ebm-papst Produktdatenblatt R2E190-RA26-05 (52 W, 0,23 A, 1,5 µF)
- Vortice SCNR5: Produktseite 12955, Betriebsanleitung, Händlerangaben
  (Casafan, Creoven)
- Hongfa HF41F Datenblatt; HF41F/5-ZST (147 Ω, 34 mA, 3,75 V, 1C, 6 A 250 VAC)
- ST ULN2803A Datenblatt
- AHT20-Produktbeschreibung (Modul-Angaben vom Betreiber, 2 Fotos Rückseite)
- Shai3c (晒邦) 1688-Listings 5 V/700 mA/3,5 W isoliert
- Amazon-Produktbeschreibung des gekauften Moduls (Angaben vom Betreiber, 01.01.2027)
