#!/usr/bin/env python3
"""Generate docs/schematic.svg — complete schematic for bathvent-max.
Photos for components are embedded (cropped) as data URIs; symbols drawn in SVG.
Run: env -i /usr/bin/python3 gen_schematic.py   (PIL needed for photo crops)
"""
import base64
import io
import os
from PIL import Image

MEDIA = '/home/ubuntu/work/bathvent-max-esphome/media'
OUT = '/home/ubuntu/work/bathvent-max-esphome/docs/schematic.svg'
W, H = 2040, 1620

C_PWR = '#1e5aa8'      # 230 V wiring
C_COIL = '#e06c00'     # coil / logic control
C_PLUS = '#c62828'     # +5 V
C_TAG_P = '#1e5aa8'
C_TAG_L = '#e06c00'
C_TAG_G = '#2e7d32'
C_TXT = '#111111'


def photo(path, w, h, quality=82):
    """Crop photo to w:h aspect (cover), resize, return data URI."""
    im = Image.open(os.path.join(MEDIA, path)).convert('RGB')
    sw, sh = im.size
    target = w / h
    if sw / sh > target:
        nw = int(sh * target)
        im = im.crop(((sw - nw) // 2, 0, (sw - nw) // 2 + nw, sh))
    else:
        nh = int(sw / target)
        im = im.crop((0, (sh - nh) // 2, sw, (sh - nh) // 2 + nh))
    im = im.resize((int(w * 1.6), int(h * 1.6)), Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, 'JPEG', quality=quality)
    return 'data:image/jpeg;base64,' + base64.b64encode(buf.getvalue()).decode()


o = []


def add(s):
    o.append(s)


def text(x, y, s, size=11, fill=C_TXT, weight='normal', anchor='start', halo=None):
    esc = s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
    h = (f' stroke="{halo}" stroke-width="4" paint-order="stroke"' if halo else '')
    add(f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" font-weight="{weight}" '
        f'text-anchor="{anchor}"{h}>{esc}</text>')


def wire(pts, color=C_PWR, w=3.0, dash=None):
    d = 'M ' + ' L '.join(f'{x} {y}' for x, y in pts)
    da = f' stroke-dasharray="{dash}"' if dash else ''
    add(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" '
        f'stroke-linejoin="round"{da}/>')


def curve(p0, c1, c2, p3, color=C_PWR, w=3.0):
    add(f'<path d="M {p0[0]} {p0[1]} C {c1[0]} {c1[1]} {c2[0]} {c2[1]} {p3[0]} {p3[1]}" fill="none" '
        f'stroke="{color}" stroke-width="{w}" stroke-linecap="round"/>')


def dot(x, y, r=5, color=C_PWR):
    add(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{color}"/>')


def pin(x, y, color='#607d8b', r=5.5):
    add(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#ffd54f" stroke="#6d4c41" stroke-width="1.4"/>')


def tag(x, y, text_, color, w=None, font=11):
    """Tag box with text; x,y = left, top. Returns (x,y,w,h)."""
    if w is None:
        w = int(len(text_) * font * 0.62) + 16
    h = font + 12
    add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="5" fill="#ffffff" stroke="{color}" '
        f'stroke-width="1.8"/>')
    add(f'<text x="{x + 8}" y="{y + h / 2 + font * 0.36}" font-size="{font}" fill="{C_TXT}">'
        f'{text_.replace("&", "&amp;").replace("<", "&lt;")}</text>')
    return x, y, w, h


def panel(x, y, w, h, title, img=None, img_rect=None, fill='#ffffff'):
    add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="{fill}" stroke="#90a4ae" '
        f'stroke-width="1.8"/>')
    text(x + 10, y + 20, title, 12.5, '#0d47a1', 'bold')
    if img:
        ix, iy, iw, ih = img_rect
        add(f'<image x="{ix}" y="{iy}" width="{iw}" height="{ih}" href="{photo(img, iw, ih)}"/>')
        add(f'<rect x="{ix}" y="{iy}" width="{iw}" height="{ih}" fill="none" stroke="#cfd8dc" '
            f'stroke-width="1"/>')


def build():
    # --- header
    add(f'<rect width="100%" height="100%" fill="#fafaf7"/>')
    text(W / 2, 40, 'bathvent-max — kompletter Schaltplan', 23, C_TXT, 'bold', 'middle')
    text(W / 2, 64, 'ESP32 D1 Mini · 5 × HF41F (HF41F-1C) · ULN2803A · Spartrafo SCNR5 · '
                    'Lüfter ebm-papst R2E190-RA26-05 · Netzteil 5 V · AHT20 · 230-V-Optokoppler',
         12.5, '#444', anchor='middle')

    # ---------------- mains
    text(28, 96, 'Netz 230 V~', 13, '#0d47a1', 'bold')
    for y, lbl in ((110, 'L'), (160, 'N'), (215, 'PE')):
        add(f'<circle cx="60" cy="{y}" r="9" fill="#eceff1" stroke="#37474f" stroke-width="1.8"/>')
        text(34, y + 4, lbl, 12.5, C_TXT, 'bold')
    # L -> F1 -> node
    wire([(69, 110), (100, 110)])
    add('<rect x="100" y="96" width="62" height="26" rx="3" fill="#ffffff" stroke="#37474f" stroke-width="2"/>')
    wire([(100, 109), (162, 111)], '#37474f', 1.6)
    text(100, 88, 'F1  400 mAL 250 V', 10.5)
    wire([(162, 110), (1052, 110)])
    dot(330, 110)
    wire([(330, 110), (330, 160), (390, 160)])
    wire([(1052, 110), (1052, 277.5)])
    # N / PE tags
    wire([(69, 160), (110, 160)])
    tag(112, 148, 'N', C_TAG_P, 52)
    wire([(69, 215), (110, 215)])
    tag(112, 203, 'PE', C_TAG_P, 52)

    # ---------------- PSU
    panel(390, 120, 330, 200, 'Netzteil 5 V (Shai3c 011012)', 'netzteil-011012-unterseite.jpg',
          (410, 152, 150, 150))
    text(580, 226, 'AC 50–277 V', 9.5, '#555')
    text(580, 242, '5 V · 700 mA', 9.5, '#555')
    text(580, 258, '3,5 W (4 W max)', 9.5, '#555')
    text(580, 274, 'EE-Trafo', 9.5, '#555')
    pin(390, 160); pin(390, 220); pin(720, 170); pin(720, 220)
    text(400, 148, 'L', 10.5)
    text(400, 240, 'N', 10.5)
    text(712, 158, 'VCC', 10.5, anchor='end')
    text(712, 240, 'GND', 10.5, anchor='end')
    wire([(390, 220), (380, 220)], C_COIL, 2.2)
    tag(300, 208, 'N', C_TAG_P, 72)
    wire([(720, 170), (732, 170)], C_PLUS, 2.2)
    tag(732, 158, '+5 V', C_TAG_P, 78)
    wire([(720, 220), (732, 220)], C_COIL, 2.2)
    tag(732, 208, 'GND', C_TAG_G, 78)

    # ---------------- relay block
    X_L, BAR_W, BAR_H, PITCH, TOP0 = 820, 308, 55, 90, 250
    rows = ['K1', 'K5', 'K4', 'K3', 'K2']
    labels = ['K1 — Master (Ein/Aus)', 'K5 — 230 V', 'K4 — 198 V', 'K3 — 163 V', 'K2 — 66 V / 105 V']
    out_tags = ['OUT1 (6)', 'OUT5 (10)', 'OUT4 (9)', 'OUT3 (8)', 'OUT2 (7)']
    P = [830, 872, 996, 1052, 1107]

    def ry(i):
        return TOP0 + i * PITCH + BAR_H / 2

    y = [ry(i) for i in range(5)]
    labels_svg = []
    for i in range(5):
        t = TOP0 + i * PITCH
        cy = y[i]
        add(f'<rect x="{X_L}" y="{t}" width="{BAR_W}" height="{BAR_H}" rx="4" fill="#e8ecef" '
            f'stroke="#37474f" stroke-width="1.6"/>')
        labels_svg.append(f'<text x="{X_L}" y="{t - 8}" font-size="12.5" font-weight="bold" fill="#111" '
                          f'stroke="#fafaf7" stroke-width="5" paint-order="stroke">{labels[i]}</text>')
        for j, px in enumerate(P):
            pin(px, cy, r=7.5)
            labels_svg.append(f'<text x="{px}" y="{cy - 12}" text-anchor="middle" font-size="10" fill="#555" '
                              f'stroke="#e8ecef" stroke-width="4" paint-order="stroke">{j + 1}</text>')
            if j >= 2:
                nm = ['NC', 'COM', 'NO'][j - 2]
                labels_svg.append(f'<text x="{px}" y="{cy + 24}" text-anchor="middle" font-size="10" fill="#222" '
                                  f'stroke="#e8ecef" stroke-width="4" paint-order="stroke">{nm}</text>')
        # coil tag left of pin 1
        wire([(P[0], cy), (786, cy)], C_COIL, 2.2)
        tag(700, cy - 11, out_tags[i], C_TAG_L, 80, 10)

    # +5V bus on pin 2
    wire([(P[1], y[0]), (P[1], y[4])], C_PLUS, 3.2)
    for i in range(5):
        dot(P[1], y[i], 4.2, C_PLUS)
    wire([(P[1], y[4]), (P[1], 700), (653, 700)], C_PLUS, 2.6)
    tag(575, 689, '+5 V', C_TAG_P, 78)

    # chain links
    for i in (1, 2, 3):
        curve((P[2], y[i]), (P[2] + 30, y[i] + 16), (P[3], y[i + 1] - 56), (P[3], y[i + 1]))

    # K5 COM -> U1 tag (gap between K1 and K5)
    wire([(P[3], y[1]), (P[3], 330)], C_COIL, 2.4)
    tag(1010, 308, 'U1', C_TAG_P, 82)

    # K1 NO - K5 NO bridge, L_sw to trafo L
    wire([(P[4], y[0]), (P[4], y[1])], C_PWR, 3.6)
    for yy in (y[0], y[1]):
        dot(P[4], yy, 4.2)
    wire([(P[4], y[0]), (1200, y[0])])
    text(1134, 272, 'L_sw', 11, C_PWR)

    # ---------------- trafo
    add('<rect x="1240" y="240" width="50" height="480" rx="10" fill="#fff8e1" stroke="#6d4c41" stroke-width="2"/>')
    for k in range(6):
        yy = 280 + k * 70
        add(f'<path d="M 1248 {yy} Q 1265 {yy + 14} 1282 {yy}" fill="none" stroke="#6d4c41" stroke-width="1.6"/>')
    tap_ys = [277.5, 410, 480, 550, 620, 700]
    tap_lbl = ['L (230 V · Wickelkopf)', 'Anzapfung 1 · 198 V', 'Anzapfung 2 · 163 V',
               'Anzapfung 3 · 105 V', 'Anzapfung 4 · 66 V', 'N']
    for ty, tl in zip(tap_ys, tap_lbl):
        pin(1240, ty, r=6)
        wire([(1234, ty), (1200, ty)], C_PWR, 2.4)
        text(1310, ty + 4, tl, 11.5)
    # tap wires
    wire([(P[4], y[2]), (1146, y[2]), (1146, 410), (1200, 410)])
    wire([(P[4], y[3]), (1160, y[3]), (1160, 480), (1200, 480)])
    wire([(P[4], y[4]), (1174, y[4]), (1174, 550), (1200, 550)])
    wire([(P[2], y[4]), (P[2], 730), (1188, 730), (1188, 620), (1200, 620)])
    # trafo N tag
    wire([(1234, 700), (1150, 700)], C_PWR, 2.4)
    tag(1060, 688, 'N', C_TAG_P, 84)

    # ---------------- ESP32
    panel(90, 380, 280, 280, 'ESP32 D1 Mini (ESP32-WROOM-32)', 'esp32-front.jpg', (110, 405, 150, 150))
    # left edge power pins
    for yy, nm in ((410, '5V'), (450, '3V3'), (490, 'GND')):
        pin(90, yy); wire([(84, yy), (72, yy)], C_COIL, 2.2)
        text(98, yy + 4, nm, 10.5)
    tag(6, 398, '+5 V', C_TAG_P, 64, 10)
    tag(6, 438, '3V3', C_TAG_L, 64, 10)
    tag(6, 478, 'GND', C_TAG_G, 64, 10)
    # right edge GPIO -> ULN IN
    for yy, nm in ((420, 'GPIO25'), (450, 'GPIO26'), (480, 'GPIO27'), (510, 'GPIO32'), (540, 'GPIO33')):
        pin(370, yy); text(362, yy + 4, nm, 10, anchor='end')
    # bottom edge GPIO21/22/14
    for xx in (250, 290, 340):
        pin(xx, 660)
    add('<text x="244" y="735" font-size="9.5" fill="#222" transform="rotate(-90 244 735)">GPIO21 (SDA)</text>')
    add('<text x="284" y="735" font-size="9.5" fill="#222" transform="rotate(-90 284 735)">GPIO22 (SCL)</text>')

    # ---------------- ULN
    panel(400, 390, 260, 270, 'ULN2803A (DIP18)', 'uln2803a.jpg', (440, 412, 112, 78))
    uln_y = [420, 450, 480, 510, 540]
    for k, yy in enumerate(uln_y):
        pin(400, yy); pin(660, yy)
        text(408, yy + 4, f'IN{k + 1} ({k + 1})', 9.5)
        text(652, yy + 4, f'OUT{k + 1}', 9.5, anchor='end')
        wire([(370, yy), (400, yy)], C_COIL, 2.4)
    text(408, 560, '9 = GND · 10 = COM', 9.5, '#555')
    text(408, 574, '11…18 = OUT8…OUT1', 9.5, '#555')
    text(408, 588, 'C1 100 nF: COM (10) – GND (9)', 9.5, '#555')
    text(408, 606, 'OUT1…OUT5 → Spulen (Relaisblock)', 9.5, '#555')
    text(408, 620, 'DEBUG: 5× LED + 1 kΩ', 9.5, '#555')
    text(408, 634, '+5 V → R → LED → OUT1…OUT5', 9.5, '#555')
    pin(530, 390); wire([(530, 390), (530, 368)], C_PLUS, 2.2)
    tag(485, 344, '+5 V', C_TAG_P, 78)
    pin(530, 660); wire([(530, 660), (530, 682)], C_COIL, 2.2)
    tag(485, 682, 'GND', C_TAG_G, 78)

    # ---------------- AHT20
    panel(70, 740, 280, 220, 'AHT20 (0x38) · I²C', 'aht20.jpg', (90, 765, 90, 120))
    pin(70, 810); pin(70, 870)
    text(78, 814, 'VIN', 9.5); text(78, 874, 'GND', 9.5)
    wire([(64, 810), (60, 810)], C_COIL, 2.2)
    tag(2, 798, '3V3', C_TAG_L, 56, 10)
    wire([(64, 870), (60, 870)], C_COIL, 2.2)
    tag(2, 858, 'GND', C_TAG_G, 56, 10)
    # C2 10 uF across VIN-GND at the breakout
    add(f'<line x1="220" y1="800" x2="220" y2="824" stroke="#666" stroke-width="2.4"/>')
    add(f'<line x1="204" y1="824" x2="236" y2="824" stroke="#222" stroke-width="3"/>')
    add(f'<line x1="204" y1="832" x2="236" y2="832" stroke="#222" stroke-width="3"/>')
    add(f'<line x1="220" y1="832" x2="220" y2="856" stroke="#666" stroke-width="2.4"/>')
    text(244, 824, 'C2 10 µF', 10, '#111', 'bold')
    text(244, 840, 'VIN–GND', 9.5, '#333')
    text(244, 856, '(Keramik)', 9, '#555')
    pin(250, 740); pin(290, 740)
    text(250, 762, 'SDA', 9.5, anchor='middle'); text(290, 762, 'SCL', 9.5, anchor='middle')
    wire([(250, 660), (250, 740)], C_COIL, 2.4)
    wire([(290, 660), (290, 740)], C_COIL, 2.4)
    # GPIO14 tag
    wire([(340, 660), (340, 690)], C_COIL, 2.2)
    tag(300, 690, 'GPIO14 (TMS)', C_TAG_L, 112, 10.5)

    # ---------------- rasterplatine panel
    panel(60, 1010, 220, 190, 'Rasterplatine', 'rasterplatine.jpg', (75, 1040, 95, 125))
    text(180, 1060, 'ULN2803A + C1', 10, '#333')
    text(180, 1076, '5× LED + 1 kΩ', 10, '#333')
    text(180, 1096, 'Lötplan:', 10, '#333')
    text(180, 1112, 'docs/', 10, '#333')
    text(180, 1126, 'stripboard-plan.png', 9.5, '#333')

    # ---------------- fan
    panel(800, 790, 360, 310, 'Lüfter ebm-papst R2E190-RA26-05 (230 V~)', 'luefter-vorne.jpg',
          (820, 830, 320, 230))
    for yy, nm in ((850, 'U1'), (920, 'U2'), (1000, 'Z'), (1060, 'PE')):
        pin(800, yy)
        text(810, yy - 8, nm, 10, '#222')
    wire([(794, 850), (780, 850)], C_PWR, 2.4); tag(690, 838, 'U1', C_TAG_P, 88)
    wire([(794, 920), (780, 920)], C_PWR, 2.4); tag(700, 908, 'N', C_TAG_P, 78)
    wire([(794, 1000), (780, 1000)], C_PWR, 2.4); tag(690, 988, 'Z', C_TAG_P, 88)
    wire([(794, 1060), (780, 1060)], C_PWR, 2.4); tag(690, 1048, 'PE', C_TAG_P, 88)

    # ---------------- capacitor panel
    panel(380, 1010, 290, 190, 'C 1,5 µF / 400 V AC (MKSP-8)', 'kondensator-miflex-mksp8.jpg',
          (392, 1042, 78, 86))
    text(482, 1060, 'parallel zum Motor:', 9.5, '#333')
    text(482, 1076, 'an U1 (blau) – Z (braun)', 9.5, '#333')
    pin(380, 1090); pin(380, 1150)
    text(388, 1094, 'U1', 9.5); text(388, 1154, 'Z', 9.5)
    wire([(374, 1090), (366, 1090)], C_PWR, 2.2); tag(296, 1078, 'U1', C_TAG_P, 68)
    wire([(374, 1150), (366, 1150)], C_PWR, 2.2); tag(306, 1138, 'Z', C_TAG_P, 58)

    # ---------------- right panels: photo + snubber + opto
    panel(1560, 180, 340, 270, 'Spartrafo (Spender SCNR5)', 'scnr5-trafo.jpg', (1590, 210, 200, 215))
    text(1800, 330, 'Typ 16 VA', 9.5, '#555')
    text(1800, 346, 'Spartrafo:', 9.5, '#555')
    text(1800, 362, 'keine Trennung', 9.5, '#555')

    panel(1560, 480, 340, 250, '5 × HF41F im Block (Kontaktseite)', 'hf41f-5zs.jpg',
          (1580, 508, 230, 190))
    text(1820, 540, 'Pins 1/2 Spule', 9.5, '#555')
    text(1820, 556, '3 NC · 4 COM', 9.5, '#555')
    text(1820, 572, '5 NO', 9.5, '#555')

    panel(1560, 760, 340, 200, 'Snubber 0,1 µF + 100 Ω / 600 V AC', 'snubber.jpg',
          (1580, 790, 150, 110))
    text(1742, 830, 'parallel zum', 9.5, '#555')
    text(1742, 846, 'Motor U1–U2', 9.5, '#555')
    pin(1560, 830); pin(1560, 900)
    text(1568, 834, 'U1', 9.5); text(1568, 904, 'N', 9.5)
    wire([(1554, 830), (1546, 830)], C_PWR, 2.2); tag(1470, 818, 'U1', C_TAG_P, 72)
    wire([(1554, 900), (1546, 900)], C_PWR, 2.2); tag(1480, 888, 'N', C_TAG_P, 62)

    panel(1560, 990, 400, 330, 'Lichtkontakt · 230-V-Optokoppler (817)', 'optokoppler-230v.jpg',
          (1590, 1020, 340, 78))
    text(1580, 1266, 'L/N = Lampenphase · N  ·  OUT aktiv low (47 kΩ Pull-up)', 9.5, '#555')
    text(1580, 1282, 'VCC an 3V3 (nicht 5 V!)', 9.5, '#555')
    opto_pins = [(1050, 'L', 'Lampenphase (L der Leuchte)'), (1095, 'N', 'N'),
                 (1140, 'VCC', '3V3'), (1185, 'GND', 'GND'), (1230, 'OUT', 'GPIO14')]
    for yy, nm, tg in opto_pins:
        pin(1560, yy)
        text(1568, yy - 8, nm, 9.5, '#222')
        wire([(1554, yy), (1546, yy)], C_PWR if nm in ('L', 'N') else C_COIL, 2.2)
        tag(1300, yy - 11, tg, C_TAG_P if nm in ('L', 'N') else C_TAG_L, 240, 10.5)

    # ---------------- labels on relay block (drawn last: on top of wires)
    for s in labels_svg:
        add(s)

    # ---------------- notes
    ny = 1330
    text(700, ny - 70, 'Hinweise', 15, '#0d47a1', 'bold')
    notes = [
        'Gleiche Namen = verbunden: N · PE · U1 (blau) · Z (braun) · U1/Z am Kondensator · '
        '+5 V · GND · 3V3 · GPIO14 · OUT1…OUT5.',
        'Kette (Windungskurzschluss durch Verdrahtung ausgeschlossen): U1 → K5 COM; '
        'K5 NC → K4 COM → K4 NC → K3 COM → K3 NC → K2 COM; K2 NC = 66 V.',
        'Erstes angezogenes Kettenrelais K5 → K4 → K3 → K2 gewinnt (K5 = 230 V via L_sw, '
        'K4 = 198 V, K3 = 163 V, K2 = 105 V); alle aus = 66 V.',
        'Spulen: Pin 2 = +5 V (senkrecht, Lötst. 13) · Pin 1 = OUT1…OUT5 (Lötst. 6…10) '
        '= GPIO25 / 26 / 27 / 32 / 33 · K6 (GPIO13) + IN6/OUT6 frei.',
        'K1 Master: L → F1 → K1 COM, K1 NO = L_sw → Trafo-L und K5 NO (Brücke K1 NO–K5 NO); '
        'K1 NC frei.',
        'HF41F-1C: 1/2 Spule (3,78 mm) · 3 NC · 4 COM · 5 NO (5,04 mm) · 6 A 250 V AC. '
        'Stromlos prüfen: Durchgang 3–4, kein Durchgang 4–5.',
        'Spartrafo trennt nicht: alle Anzapfungen führen Netzpotential. PE direkt zum Lüfter, '
        'nie über die Platine. Arbeiten an 230 V nur spannungsfrei.',
        'C1 100 nF an ULN COM–GND (Rasterplatine Spalte 17) · C2 10 µF Keramik an AHT20 VIN–GND '
        '(direkt am Breakout, wegen ~15 cm Leitung).',
    ]
    for i, n in enumerate(notes):
        text(700, ny - 44 + i * 24, '• ' + n, 11)

    # legend of colours
    lx, ly = 700, 1540
    add(f'<line x1="{lx}" y1="{ly}" x2="{lx + 40}" y2="{ly}" stroke="{C_PWR}" stroke-width="3.5"/>')
    text(lx + 48, ly + 4, '230 V / Kontakt', 10.5)
    add(f'<line x1="{lx + 190}" y1="{ly}" x2="{lx + 230}" y2="{ly}" stroke="{C_COIL}" stroke-width="3.5"/>')
    text(lx + 238, ly + 4, 'Spule / Logik', 10.5)
    add(f'<line x1="{lx + 340}" y1="{ly}" x2="{lx + 380}" y2="{ly}" stroke="{C_PLUS}" stroke-width="3.5"/>')
    text(lx + 388, ly + 4, '+5 V', 10.5)

    add('</svg>')
    return '\n'.join(o)


if __name__ == '__main__':
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
           f'width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
           f'font-family="DejaVu Sans, Arial, sans-serif">\n' + build())
    with open(OUT, 'w') as f:
        f.write(svg)
    print('written', len(svg))
