#!/usr/bin/env python3
"""Generate docs/stripboard-plan.svg — stripboard layout, front and back view."""

S = 46          # cell size in px
COLS, ROWS = 19, 18
BOARD_W, BOARD_H = (COLS - 1) * S, (ROWS - 1) * S

C_GPIO = '#1565c0'
C_COIL = '#e06c00'
C_PWR = '#c62828'
C_GND = '#333333'

# IC columns 6..14 (pin1..9 / pin18..10), channel LED columns 1..5
IC_COL0 = 6
LED_COLS = [1, 2, 3, 4, 5]
PIN_COLS = [6, 7, 8, 9, 10]


def esc(t):
    return t.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


class Panel:
    def __init__(self, ox, oy, mirror, copper, title):
        self.ox, self.oy = ox, oy
        self.mirror = mirror
        self.copper = copper
        self.title = title
        self.parts = []

    def X(self, c):
        c = (COLS - 1 - c) if self.mirror else c
        return self.ox + c * S

    def Y(self, r):
        return self.oy + r * S

    def add(self, s):
        self.parts.append(s)

    def render(self):
        out = [f'<g><text x="{self.ox + BOARD_W/2}" y="{self.oy - 58}" text-anchor="middle" '
               f'font-size="27" font-weight="bold" fill="#111">{esc(self.title)}</text>']
        for c in range(COLS):
            out.append(f'<text x="{self.X(c)}" y="{self.oy - 16}" text-anchor="middle" '
                       f'font-size="13" fill="#666">{c}</text>')
        for r in range(ROWS):
            out.append(f'<text x="{self.ox - 22}" y="{self.Y(r) + 4.5}" text-anchor="end" '
                       f'font-size="13" fill="#666">{r}</text>')
        bx, by = self.ox - 0.75 * S, self.oy - 0.75 * S
        bw, bh = BOARD_W + 1.5 * S, BOARD_H + 1.5 * S
        out.append(f'<rect x="{bx}" y="{by}" width="{bw}" height="{bh}" rx="14" '
                   f'fill="#1d55a4" stroke="#0c3468" stroke-width="2"/>')
        sc = '#d9a441' if self.copper else '#ffffff'
        op = '1' if self.copper else '0.09'
        sw = 0.74 * S
        for r in (0, 16, 17):
            x1 = min(self.X(1), self.X(17))
            x2 = max(self.X(1), self.X(17))
            out.append(f'<rect x="{x1 - sw/2}" y="{self.Y(r) - sw/2}" width="{x2 - x1 + sw}" '
                       f'height="{sw}" rx="{sw/2}" fill="{sc}" fill-opacity="{op}"/>')
        for c in range(COLS):
            for g in (1, 4, 7, 10, 13):
                out.append(f'<rect x="{self.X(c) - sw/2}" y="{self.Y(g) - sw/2}" width="{sw}" '
                           f'height="{2 * S + sw}" rx="{sw/2}" fill="{sc}" fill-opacity="{op}"/>')
        for r in range(ROWS):
            for c in range(COLS):
                if (c, r) in ((0, 0), (18, 0), (0, 17), (18, 17)):
                    out.append(self._mount(c, r))
                else:
                    out.append(self._hole(self.X(c), self.Y(r)))
        out.extend(self.parts)
        out.append('</g>')
        return '\n'.join(out)

    def _hole(self, x, y):
        return (f'<circle cx="{x}" cy="{y}" r="13.5" fill="#c9a84c" stroke="#7c6320" stroke-width="1.2"/>'
                f'<circle cx="{x}" cy="{y}" r="6" fill="#2a2a2a"/>')

    def _mount(self, c, r):
        x, y = self.X(c), self.Y(r)
        return (f'<circle cx="{x}" cy="{y}" r="17" fill="#b98b48" stroke="#6d4f1e" stroke-width="1.5"/>'
                f'<circle cx="{x}" cy="{y}" r="9" fill="#e8e2d2"/>')


def badge(x, y, n, color):
    return (f'<circle cx="{x}" cy="{y}" r="13.5" fill="{color}" stroke="#ffffff" stroke-width="1.8"/>'
            f'<text x="{x}" y="{y + 5}" text-anchor="middle" font-size="14.5" font-weight="bold" '
            f'fill="#fff">{n}</text>')


def build():
    W, H = 2240, 1620
    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" '
           f'viewBox="0 0 {W} {H}" font-family="DejaVu Sans, Arial, sans-serif">',
           '<rect width="100%" height="100%" fill="#fafaf7"/>']
    svg.append('<text x="1120" y="42" text-anchor="middle" font-size="29" font-weight="bold" fill="#111">'
               'bathvent-max — Lochrasterplatine: Bestückung &amp; Lötplan (ULN2803A + 5 LEDs + 5 Widerstände + C1 100 nF)</text>')
    svg.append('<text x="1120" y="72" text-anchor="middle" font-size="16.5" fill="#444">'
               'Platine 19 Spalten (0–18) × 18 Reihen (0–17), 2,54 mm Raster · senkrechte 3-Loch-Gruppen · '
               'Schienen: Reihe 0 = GND, Reihe 16 = +5 V, Reihe 17 frei · keine Leiterbahnschnitte nötig</text>')

    OX, OY = 100, 210
    OX2 = OX + BOARD_W + 250

    # ---------------- FRONT (component side) ----------------
    p = Panel(OX, OY, mirror=False, copper=False, title='Vorderseite (Bestückung)')
    bx1, bx2 = p.X(IC_COL0 - 0.5), p.X(IC_COL0 + 8 + 0.5)
    by1, by2 = p.Y(2.25), p.Y(4.75)
    p.add(f'<rect x="{bx1}" y="{by1}" width="{bx2 - bx1}" height="{by2 - by1}" rx="6" '
          f'fill="#222" stroke="#000" stroke-width="1.5"/>')
    ny = p.Y(3.5)
    p.add(f'<path d="M {bx1} {ny - 16} A 16 16 0 0 1 {bx1} {ny + 16}" fill="#1d55a4" stroke="#000" stroke-width="1.5"/>')
    in_names = ['IN1', 'IN2', 'IN3', 'IN4', 'IN5', 'IN6', 'IN7', 'IN8', 'GND']
    out_names = ['OUT1', 'OUT2', 'OUT3', 'OUT4', 'OUT5', 'OUT6', 'OUT7', 'OUT8', 'COM']
    for i in range(9):
        c = IC_COL0 + i
        p.add(f'<line x1="{p.X(c)}" y1="{p.Y(2)}" x2="{p.X(c)}" y2="{by1}" stroke="#ccc" stroke-width="5"/>')
        p.add(f'<line x1="{p.X(c)}" y1="{p.Y(5)}" x2="{p.X(c)}" y2="{by2}" stroke="#ccc" stroke-width="5"/>')
        p.add(f'<text x="{p.X(c)}" y="{by1 + 12}" text-anchor="middle" font-size="10" fill="#bbb">{18 - i}</text>')
        p.add(f'<text x="{p.X(c)}" y="{by1 + 25}" text-anchor="middle" font-size="11" font-weight="bold" fill="#fff">{out_names[i]}</text>')
        p.add(f'<text x="{p.X(c)}" y="{by2 - 14}" text-anchor="middle" font-size="11" font-weight="bold" fill="#fff">{in_names[i]}</text>')
        p.add(f'<text x="{p.X(c)}" y="{by2 - 4}" text-anchor="middle" font-size="10" fill="#bbb">{i + 1}</text>')
    # LEDs D1..D5 in LED_COLS, legs rows 6 & 7 (cathode row6, anode row7)
    for i, d in enumerate(LED_COLS):
        x = p.X(d)
        ytop, ybot = p.Y(6), p.Y(7)
        p.add(f'<line x1="{x}" y1="{ytop}" x2="{x}" y2="{ybot}" stroke="#777" stroke-width="3"/>')
        ay, byy, hw = ytop + 11, ybot - 12, 12
        p.add(f'<polygon points="{x},{ay} {x - hw},{byy} {x + hw},{byy}" fill="#ffd54f" stroke="#8a6d00" stroke-width="1.3"/>')
        p.add(f'<line x1="{x - hw}" y1="{ay}" x2="{x + hw}" y2="{ay}" stroke="#8a6d00" stroke-width="2.5"/>')
        p.add(f'<path d="M {x + 14} {ay + 6} l 10 -8 m -9 15 l 10 -8" stroke="#8a6d00" stroke-width="1.3" fill="none"/>')
        p.add(f'<text x="{x + 15}" y="{(ytop + ybot) / 2 + 5}" text-anchor="start" font-size="13" font-weight="bold" fill="#111">D{i + 1}</text>')
    # Resistors R1..R5 rows 9..13
    for i, d in enumerate(LED_COLS):
        x = p.X(d)
        y1, y2 = p.Y(9), p.Y(13)
        ty, byy = p.Y(9) + 24, p.Y(13) - 24
        p.add(f'<line x1="{x}" y1="{y1}" x2="{x}" y2="{ty}" stroke="#777" stroke-width="3"/>')
        p.add(f'<line x1="{x}" y1="{y2}" x2="{x}" y2="{byy}" stroke="#777" stroke-width="3"/>')
        p.add(f'<rect x="{x - 10}" y="{ty}" width="20" height="{byy - ty}" rx="4" fill="#d7c39a" stroke="#7a6a3f" stroke-width="1.3"/>')
        m = (ty + byy) / 2
        p.add(f'<text x="{x}" y="{m + 4}" text-anchor="middle" font-size="11.5" font-weight="bold" fill="#222" '
              f'transform="rotate(-90 {x} {m})">R{i + 1}  1 kΩ</text>')
    # C1 100 nF across rows 3 (GND group) and 4 (+5V group) in free column 16
    xc = p.X(17)
    cyc = (p.Y(3) + p.Y(4)) / 2
    p.add(f'<line x1="{xc}" y1="{p.Y(4)}" x2="{xc}" y2="{cyc - 4}" stroke="#666" stroke-width="3"/>')
    p.add(f'<line x1="{xc}" y1="{p.Y(3)}" x2="{xc}" y2="{cyc + 4}" stroke="#666" stroke-width="3"/>')
    p.add(f'<line x1="{xc - 12}" y1="{cyc - 4}" x2="{xc + 12}" y2="{cyc - 4}" stroke="#222" stroke-width="3.4"/>')
    p.add(f'<line x1="{xc - 12}" y1="{cyc + 4}" x2="{xc + 12}" y2="{cyc + 4}" stroke="#222" stroke-width="3.4"/>')
    p.add(f'<text x="{p.ox + BOARD_W + 0.75 * S + 10}" y="{cyc - 2}" font-size="13" font-weight="bold" fill="#111">C1</text>')
    p.add(f'<text x="{p.ox + BOARD_W + 0.75 * S + 10}" y="{cyc + 14}" font-size="11.5" fill="#333">100 nF</text>')
    # jumpers: (16,6)-(16,16) to +5V rail, (16,1)-(16,0) to GND rail
    p.add(f'<line x1="{xc}" y1="{p.Y(6) + 8}" x2="{xc}" y2="{p.Y(16) - 8}" stroke="{C_PWR}" stroke-width="4" stroke-linecap="round"/>')
    p.add(f'<line x1="{xc}" y1="{p.Y(1)}" x2="{xc}" y2="{p.Y(0)}" stroke="{C_GND}" stroke-width="4" stroke-linecap="round"/>')
    # internal wires
    # COM (pin 10, top group (14,1-3)) -> +5V rail row 16: arc to col 16, then 1-row bridges down
    p.add(f'<path d="M {p.X(14)} {p.Y(1)} C {p.X(14) + 18} {p.Y(1) + 24} {p.X(16) - 18} {p.Y(1) + 24} '
          f'{p.X(16)} {p.Y(1)}" fill="none" stroke="{C_PWR}" stroke-width="3.6" stroke-linecap="round"/>')
    for r0 in (3, 6, 9, 12, 15):
        p.add(f'<line x1="{p.X(16)}" y1="{p.Y(r0)}" x2="{p.X(16)}" y2="{p.Y(r0 + 1)}" stroke="{C_PWR}" '
              f'stroke-width="5" stroke-linecap="round"/>')
    p.add(f'<text x="{p.X(16) + 22}" y="{p.Y(11)}" font-size="11" fill="#b71c1c" '
          f'transform="rotate(90 {p.X(16) + 22} {p.Y(11)})">+5 V (COM Pin 10)</text>')
    # GND (pin 9, bottom group (14,4-6)) -> GND rail row 0: to col 15, two 1-row bridges up
    p.add(f'<line x1="{p.X(14)}" y1="{p.Y(6)}" x2="{p.X(15)}" y2="{p.Y(6)}" stroke="{C_GND}" '
          f'stroke-width="4" stroke-linecap="round"/>')
    for r0 in (0, 3):
        p.add(f'<line x1="{p.X(15)}" y1="{p.Y(r0)}" x2="{p.X(15)}" y2="{p.Y(r0 + 1)}" stroke="{C_GND}" '
              f'stroke-width="5" stroke-linecap="round"/>')
    p.add(f'<text x="{p.X(15) - 12}" y="{p.Y(2)}" font-size="10.5" fill="#222" '
          f'transform="rotate(-90 {p.X(15) - 12} {p.Y(2)})">GND (Pin 9)</text>')
    for d in LED_COLS:
        p.add(f'<line x1="{p.X(d)}" y1="{p.Y(15)}" x2="{p.X(d)}" y2="{p.Y(16)}" stroke="{C_PWR}" stroke-width="4" stroke-linecap="round"/>')
    # OUT pin group (6,c) -> LED node (5,d)
    for c, d in zip(PIN_COLS, LED_COLS):
        x0, y0 = p.X(c), p.Y(1)
        x1, y1 = p.X(d), p.Y(5)
        p.add(f'<path d="M {x0} {y0} C {x0 - 0.7 * S} {y0 - 0.55 * S} {x1 + 0.9 * S} {y1 + 0.5 * S} {x1} {y1}" '
              f'fill="none" stroke="#222" stroke-width="2.6"/>')
    # badges
    for n, c in zip(range(1, 6), PIN_COLS):
        p.add(badge(p.X(c), p.Y(6), n, C_GPIO))
    for n, d in zip(range(6, 11), LED_COLS):
        p.add(badge(p.X(d), p.Y(4), n, C_COIL))
    p.add(badge(p.X(7), p.Y(16), 11, C_PWR))
    p.add(badge(p.X(8), p.Y(0), 12, C_GND))
    p.add(badge(p.X(12), p.Y(16), 13, C_PWR))
    rx = p.ox + BOARD_W + 0.75 * S + 10
    p.add(f'<text x="{rx}" y="{p.Y(0) + 5}" font-size="13" fill="#333">GND-Schiene (12)</text>')
    p.add(f'<text x="{rx}" y="{p.Y(16) + 5}" font-size="13" fill="#333">+5-V-Schiene (11, 13)</text>')
    p.add(f'<text x="{rx}" y="{p.Y(17) + 5}" font-size="13" fill="#999">frei</text>')
    svg.append(p.render())

    # ---------------- BACK (copper side, mirrored) ----------------
    q = Panel(OX2, OY, mirror=True, copper=True, title='Rückseite (Kupferseite, von unten)')
    for n, c in zip(range(1, 6), PIN_COLS):
        q.add(badge(q.X(c), q.Y(6), n, C_GPIO))
    for n, d in zip(range(6, 11), LED_COLS):
        q.add(badge(q.X(d), q.Y(4), n, C_COIL))
    q.add(badge(q.X(7), q.Y(16), 11, C_PWR))
    q.add(badge(q.X(8), q.Y(0), 12, C_GND))
    q.add(badge(q.X(12), q.Y(16), 13, C_PWR))
    rx2 = q.ox + BOARD_W + 0.75 * S + 10
    q.add(f'<text x="{rx2}" y="{q.Y(0) + 5}" font-size="13" fill="#333">GND</text>')
    q.add(f'<text x="{rx2}" y="{q.Y(16) + 5}" font-size="13" fill="#333">+5 V</text>')
    q.add(f'<text x="{rx2}" y="{q.Y(17) + 5}" font-size="13" fill="#999">frei</text>')
    svg.append(q.render())
    svg.append(f'<text x="{OX2 + BOARD_W/2}" y="{OY + BOARD_H + 52}" text-anchor="middle" font-size="13" fill="#666">'
               'Spalten gegengleich (Spalte c vorne = Spalte 18−c hinten) · keine Schnitte in den Kupferbahnen</text>')

    # ---------------- LEGEND ----------------
    ly = OY + BOARD_H + 120
    svg.append(f'<text x="{OX}" y="{ly}" font-size="22" font-weight="bold" fill="#111">'
               'Anschlüsse — Nummer = Lötstelle, Angabe (Spalte, Reihe) auf der Bestückungsseite</text>')
    lines_l = [
        ('GPIO / Eingänge (blau)', C_GPIO),
        ('1   (6, 6)    GPIO25 → IN1 (Pin 1)', None),
        ('2   (7, 6)    GPIO26 → IN2 (Pin 2)', None),
        ('3   (8, 6)    GPIO27 → IN3 (Pin 3)', None),
        ('4   (9, 6)    GPIO32 → IN4 (Pin 4)', None),
        ('5   (10, 6)   GPIO33 → IN5 (Pin 5)', None),
        ('Spulen (orange)', C_COIL),
        ('6   (1, 4)    Spule K1 − (OUT1, Pin 18)', None),
        ('7   (2, 4)    Spule K2 − (OUT2, Pin 17)', None),
        ('8   (3, 4)    Spule K3 − (OUT3, Pin 16)', None),
        ('9   (4, 4)    Spule K4 − (OUT4, Pin 15)', None),
        ('10  (5, 4)    Spule K5 − (OUT5, Pin 14)', None),
    ]
    lines_r = [
        ('Versorgung (rot / grau)', C_PWR),
        ('11  (7, 16)   +5 V vom Netzteil → Schiene Reihe 16', None),
        ('12  (8, 0)    GND (ESP / Netzteil) → Schiene Reihe 0', None),
        ('13  (12, 16)  +5 V für die Spulen K1…K5 (+)', None),
        ('Drähte auf der Platine (in der Zeichnung schwarz/rot)', '#111'),
        ('·  GND (Pin 9): (14,6)–(15,6) + Brücken Spalte 15: (15,1)–(15,0), (15,4)–(15,3)', None),
        ('·  COM (Pin 10): (14,1)–(16,1) + Brücken Spalte 16: (16,3)–(16,4) (16,6)–(16,7) (16,9)–(16,10) (16,12)–(16,13) (16,15)–(16,16)', None),
        ('·  (c,1)–(d,5)     OUT1…OUT5 → LED-Kathode (c = 6…10, d = 1…5)', None),
        ('·  (15,d)–(16,d)   R1…R5 → +5 V (d = 1…5)', None),
        ('·  (17,6)–(17,16)  C1-Gruppe → +5-V-Schiene', None),
        ('·  (17,1)–(17,0)   C1-Gruppe → GND-Schiene', None),
        ('Bestückung', '#111'),
        ('·  D1…D5: Kathode (Balken) Reihe 6, Anode Reihe 7', None),
        ('·  R1…R5 1 kΩ: Beine Reihe 9 und Reihe 13', None),
        ('·  C1 100 nF: Beine (17,4) und (17,3), Symbol Spalte 17', None),
        ('·  IC: Kerbe links → Pin 1–9 (IN1…IN8, GND) Reihe 5 · Pin 18–10 (OUT1…OUT8, COM) Reihe 2', None),
        ('·  IC-Kerbe (Pin 1/18) links; freie Pins IN6–IN8, OUT6–OUT8 nicht beschaltet', None),
    ]
    for i, (txt, col) in enumerate(lines_l):
        yy = ly + 34 + i * 25
        weight = 'font-weight="bold"' if col else ''
        svg.append(f'<text x="{OX}" y="{yy}" font-size="{16 if col else 15}" {weight} '
                   f'fill="{col or "#222"}">{esc(txt)}</text>')
    lx2 = OX + 880
    for i, (txt, col) in enumerate(lines_r):
        yy = ly + 34 + i * 25
        weight = 'font-weight="bold"' if col else ''
        svg.append(f'<text x="{lx2}" y="{yy}" font-size="{16 if col else 15}" {weight} '
                   f'fill="{col or "#222"}">{esc(txt)}</text>')

    svg.append('</svg>')
    return '\n'.join(svg)


if __name__ == '__main__':
    out = build()
    with open('/home/ubuntu/work/bathvent-max-esphome/docs/stripboard-plan.svg', 'w') as f:
        f.write(out)
    print('written', len(out))
