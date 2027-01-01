#!/usr/bin/env python3
"""Generate docs/relay-block-plan.svg — HF41F relay block, contact side view.
Order top->bottom: K3, K4, K1, K5, K2 — zero crossings, all wires short.
K1 NO and K5 NO (both L_sw) are adjacent and bridged directly on the module."""

SC = 18.0        # px per mm
X_L = 240.0      # left edge of the relay bars
BAR_W = 28 * SC
BAR_H = 5 * SC
ROW_PITCH = 112.0
TOP0 = 170.0

P_MM = [0.9, 4.68, 16.02, 21.06, 26.10]       # pin offsets from left edge
P = [X_L + m * SC for m in P_MM]

C_CONTACT = '#1e5aa8'
C_PLUS = '#c62828'
C_COILM = '#e06c00'

ROWS = [
    ('K3', 'K3 — Beipass / 163 V'),
    ('K4', 'K4 — Beipass / 198 V'),
    ('K1', 'K1 — Master (Ein/Aus)'),
    ('K5', 'K5 — Beipass / 230 V'),
    ('K2', 'K2 — 66 V / 105 V'),
]
PIN_NAMES = ['', '', 'NC', 'COM', 'NO']

OUT_TAGS = ['K3 · OUT3 (Lötst. 8)', 'K4 · OUT4 (Lötst. 9)', 'K1 · OUT1 (Lötst. 6)',
            'K5 · OUT5 (Lötst. 10)', 'K2 · OUT2 (Lötst. 7)']


def row_top(i):
    return TOP0 + i * ROW_PITCH


def row_y(i):
    return row_top(i) + BAR_H / 2


def box(x, y, w, h, text, color, font=12.5):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="5" fill="#ffffff" '
            f'stroke="{color}" stroke-width="1.8"/>'
            f'<text x="{x + 10}" y="{y + h/2 + 4.5}" font-size="{font}" fill="#111">{text}</text>')


def wire(d, color, w=3.5):
    return (f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{w}" '
            f'stroke-linecap="round" stroke-linejoin="round"/>')


def build():
    W, H = 1180, 1105
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
         f'font-family="DejaVu Sans, Arial, sans-serif">',
         '<rect width="100%" height="100%" fill="#fafaf7"/>',
         '<text x="590" y="40" text-anchor="middle" font-size="23" font-weight="bold" fill="#111">'
         'Relaisblock 5 × HF41F — Kontaktseite von unten gesehen</text>',
         '<text x="590" y="66" text-anchor="middle" font-size="14" fill="#444">'
         'Reihenfolge oben → unten: K3, K4, K1, K5, K2 · Relais 28 × 5 mm · Pins: 1/2 Spule · 3 NC · 4 COM · 5 NO</text>']

    labels = []
    for i, (k, label) in enumerate(ROWS):
        t = row_top(i)
        cy = row_y(i)
        o.append(f'<rect x="{X_L}" y="{t}" width="{BAR_W}" height="{BAR_H}" rx="4" '
                 f'fill="#e8ecef" stroke="#37474f" stroke-width="1.6"/>')
        labels.append(f'<text x="{X_L}" y="{t - 8}" font-size="13.5" font-weight="bold" fill="#111" '
                      f'stroke="#fafaf7" stroke-width="5" paint-order="stroke">{label}</text>')
        for j, px in enumerate(P):
            o.append(f'<circle cx="{px}" cy="{cy}" r="8.5" fill="#ffd54f" stroke="#6d4c41" stroke-width="1.4"/>')
            o.append(f'<text x="{px}" y="{cy - 13}" text-anchor="middle" font-size="10.5" fill="#555">{j + 1}</text>')
            if PIN_NAMES[j]:
                o.append(f'<text x="{px}" y="{cy + 27}" text-anchor="middle" font-size="10.5" fill="#222" '
                         f'stroke="#e8ecef" stroke-width="4" paint-order="stroke">{PIN_NAMES[j]}</text>')

    y = [row_y(i) for i in range(5)]

    # +5 V: vertical bus directly on pin 2 of all five relays
    o.append(wire(f'M {P[1]} {y[0]} L {P[1]} {y[4]}', C_PLUS, 3.5))
    for i in range(5):
        o.append(f'<circle cx="{P[1]}" cy="{y[i]}" r="4.2" fill="{C_PLUS}"/>')
    o.append(wire(f'M {P[1]} {y[4]} L {P[1]} 733 L 300 733', C_PLUS, 3.5))
    o.append(box(110, 720, 190, 26, '+5 V (Lötstelle 13)', C_PLUS, 12))
    o.append(f'<text x="{P[1] + 12}" y="{y[0] - 16}" font-size="11" fill="{C_PLUS}">+5 V senkrecht über Pin 2</text>')

    # coil wires: pin 1 -> ULN output tag (from the left)
    for i in range(5):
        cy = y[i]
        o.append(wire(f'M {P[0]} {cy} L 222 {cy}', C_COILM, 3.2))
        o.append(f'<circle cx="{P[0]}" cy="{cy}" r="4.2" fill="{C_COILM}"/>')
        o.append(box(52, cy - 12, 170, 24, OUT_TAGS[i], C_COILM, 11.5))

    # K3 (row 0): COM <- U1 (above the block) ; NC -> K4 COM ; NO -> Anzapfung 2
    o.append(wire(f'M {P[3] + 8} {y[0] - 4} L {P[3] + 8} {y[0] - 58} L 770 {y[0] - 58}', C_CONTACT))
    o.append(box(770, y[0] - 73, 210, 30, 'Lüfter U1 (blau)', C_CONTACT, 12.5))
    o.append(wire(f'M {P[2]} {y[0]} C {P[2]} {y[0] + 53} {P[3]} {y[1] - 58} {P[3]} {y[1]}', C_CONTACT))
    o.append(wire(f'M {P[4]} {y[0]} L 770 {y[0]}', C_CONTACT))
    o.append(box(770, y[0] - 15, 210, 30, 'Anzapfung 2 · 163 V', C_CONTACT, 12.5))

    # K4 (row 1): NC -> K5 COM (über K1) ; NO -> Anzapfung 1
    o.append(wire(f'M {P[2]} {y[1]} C {P[2]} {y[1] + 56} {P[3]} {y[3] - 56} {P[3]} {y[3]}', C_CONTACT))
    o.append(wire(f'M {P[4]} {y[1]} L 770 {y[1]}', C_CONTACT))
    o.append(box(770, y[1] - 15, 210, 30, 'Anzapfung 1 · 198 V', C_CONTACT, 12.5))

    # K1 (row 2): COM <- L (durch die Lücke über K1, von rechts) ; NO -> Brücke K5 NO ; NC frei
    ygap = (y[1] + y[2]) / 2
    o.append(wire(f'M 770 {ygap} L 660 {ygap} Q 627 {ygap} 627 {ygap + 22} L 627 {y[2] - 8}', C_CONTACT))
    o.append(wire(f'M 627 {y[2] - 8} Q 627 {y[2]} {P[3] + 2} {y[2]}', C_CONTACT))
    o.append(box(770, ygap - 15, 200, 30, 'L (von F1, 230 V)', C_CONTACT, 12.5))
    o.append(f'<text x="{P[2] + 14}" y="{y[2] + 4}" font-size="11" fill="#888">frei</text>')
    o.append(wire(f'M {P[4]} {y[2]} L {P[4]} {y[3]}', C_CONTACT, 4))
    for yy in (y[2], y[3]):
        o.append(f'<circle cx="{P[4]}" cy="{yy}" r="4.2" fill="{C_CONTACT}"/>')
    o.append(f'<text x="{P[4] + 12}" y="{(y[2] + y[3]) / 2 + 4}" font-size="11" fill="{C_CONTACT}">Brücke L_sw</text>')

    # K5 (row 3): NO -> L_sw ; NC -> K2 COM
    o.append(wire(f'M {P[4]} {y[3]} L 770 {y[3]}', C_CONTACT))
    o.append(box(770, y[3] - 15, 170, 30, 'L_sw (230 V)', C_CONTACT, 12.5))
    o.append(wire(f'M {P[2]} {y[3]} C {P[2]} {y[3] + 53} {P[3]} {y[4] - 58} {P[3]} {y[4]}', C_CONTACT))

    # K2 (row 4): NC -> Anzapfung 4 (senkrecht nach unten) ; NO -> Anzapfung 3
    o.append(wire(f'M {P[2]} {y[4]} L {P[2]} 742 L 540 742', C_CONTACT))
    o.append(box(540, 727, 210, 30, 'Anzapfung 4 · 66 V', C_CONTACT, 12.5))
    o.append(wire(f'M {P[4]} {y[4]} L 770 {y[4]}', C_CONTACT))
    o.append(box(770, y[4] - 15, 210, 30, 'Anzapfung 3 · 105 V', C_CONTACT, 12.5))

    o.extend(labels)

    # legend
    ly = 830
    o.append(f'<text x="60" y="{ly}" font-size="19" font-weight="bold" fill="#111">Verbindungen</text>')
    lines = [
        ('K3', 'COM ← Lüfter U1 · NC → K4 COM · NO → Anzapfung 2 (163 V)'),
        ('K4', 'COM ← K3 NC · NC → K5 COM · NO → Anzapfung 1 (198 V)'),
        ('K1', 'COM ← L (von F1) · NO = L_sw (Brücke zu K5 NO) · NC frei'),
        ('K5', 'COM ← K4 NC · NC → K2 COM · NO = L_sw (Brücke zu K1 NO)'),
        ('K2', 'COM ← K5 NC · NC → Anzapfung 4 (66 V) · NO → Anzapfung 3 (105 V)'),
    ]
    for i, (k, txt) in enumerate(lines):
        yy = ly + 30 + i * 26
        o.append(f'<text x="60" y="{yy}" font-size="14" font-weight="bold" fill="{C_CONTACT}">{k}</text>')
        o.append(f'<text x="100" y="{yy}" font-size="14" fill="#222">{txt}</text>')
    yy = ly + 30 + 5 * 26 + 6
    o.append(f'<text x="60" y="{yy}" font-size="14" fill="#222">'
             'Spulen: Pin 2 (Spule 2) alle an +5 V (senkrechte Leitung über die Pins, Lötstelle 13)</text>')
    o.append(f'<text x="60" y="{yy + 22}" font-size="14" fill="#222">'
             'Pin 1 (Spule 1) an ULN: K1=OUT1 (6), K2=OUT2 (7), K3=OUT3 (8), K4=OUT4 (9), K5=OUT5 (10) · Spule ohne Polarität</text>')
    o.append(f'<text x="60" y="{yy + 46}" font-size="13.5" fill="#444">'
             'HF41F-1C, 28 × 5 mm · Pins von links (mm): 0,9 · 4,68 · 16,02 · 21,06 · 26,10 → '
             '1/2 Spule (3,78 mm), 3 NC, 4 COM, 5 NO (5,04 mm)</text>')
    o.append(f'<text x="60" y="{yy + 68}" font-size="13.5" fill="#444">'
             'Kontrolle stromlos: Durchgang 3–4 (NC–COM), kein Durchgang 4–5 (NO) · '
             'keine Kreuzung (nur K4 NC→K5 COM über K1) · Drähte direkt an die Pins</text>')

    o.append('</svg>')
    return '\n'.join(o)


if __name__ == '__main__':
    out = build()
    with open('/home/ubuntu/work/bathvent-max-esphome/docs/relay-block-plan.svg', 'w') as f:
        f.write(out)
    print('written', len(out))
