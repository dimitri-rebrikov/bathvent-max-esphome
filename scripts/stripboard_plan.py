#!/usr/bin/env python3
"""Generate docs/stripboard-plan.svg — stripboard layout, front and back view.

Layout (reworked from scratch):
  IC ULN2803A horizontal, notch on the RIGHT: top row = pin 9 (GND, col 4) ... pin 1 (IN1, col 12);
  bottom row = pin 10 (COM, col 4) ... pin 18 (OUT1, col 12).
  IN badges on top (cols 8..12), LED/resistor columns 13..17 (right of the IC),
  +5V = row 16 (bottom rail), GND = row 0 (top rail), C1 in column 2.
"""

S = 46          # cell size in px
COLS, ROWS = 19, 18
BOARD_W, BOARD_H = (COLS - 1) * S, (ROWS - 1) * S

C_GPIO = '#1565c0'
C_COIL = '#e06c00'
C_PWR = '#c62828'
C_GND = '#333333'

IC_COL0 = 4                 # IC columns 4..12
LED_COLS = [13, 14, 15, 16, 17]
PAIRS = [(12, 13), (11, 14), (10, 15), (9, 16), (8, 17)]   # (OUT col, LED col)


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
    W, H = 2240, 1560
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
    # notch on the RIGHT edge (pin 1 top-right)
    p.add(f'<path d="M {bx2} {ny - 16} A 16 16 0 0 0 {bx2} {ny + 16}" fill="#1d55a4" stroke="#000" stroke-width="1.5"/>')
    top = [('GND', 9), ('IN8', 8), ('IN7', 7), ('IN6', 6), ('IN5', 5),
           ('IN4', 4), ('IN3', 3), ('IN2', 2), ('IN1', 1)]
    bot = [('COM', 10), ('OUT8', 11), ('OUT7', 12), ('OUT6', 13), ('OUT5', 14),
           ('OUT4', 15), ('OUT3', 16), ('OUT2', 17), ('OUT1', 18)]
    for i in range(9):
        c = IC_COL0 + i
        p.add(f'<line x1="{p.X(c)}" y1="{p.Y(2)}" x2="{p.X(c)}" y2="{by1}" stroke="#ccc" stroke-width="5"/>')
        p.add(f'<line x1="{p.X(c)}" y1="{p.Y(5)}" x2="{p.X(c)}" y2="{by2}" stroke="#ccc" stroke-width="5"/>')
        p.add(f'<text x="{p.X(c)}" y="{by1 + 12}" text-anchor="middle" font-size="10" fill="#bbb">{top[i][1]}</text>')
        p.add(f'<text x="{p.X(c)}" y="{by1 + 25}" text-anchor="middle" font-size="10.5" font-weight="bold" fill="#fff">{top[i][0]}</text>')
        p.add(f'<text x="{p.X(c)}" y="{by2 - 14}" text-anchor="middle" font-size="10.5" font-weight="bold" fill="#fff">{bot[i][0]}</text>')
        p.add(f'<text x="{p.X(c)}" y="{by2 - 4}" text-anchor="middle" font-size="10" fill="#bbb">{bot[i][1]}</text>')
    # LEDs D1..D5 in LED_COLS, legs rows 6 (cathode) & 7 (anode)
    for i, d in enumerate(LED_COLS):
        x = p.X(d)
        ytop, ybot = p.Y(6), p.Y(7)
        p.add(f'<line x1="{x}" y1="{ytop}" x2="{x}" y2="{ybot}" stroke="#777" stroke-width="3"/>')
        ay, byy, hw = ytop + 11, ybot - 12, 12
        p.add(f'<polygon points="{x},{ay} {x - hw},{byy} {x + hw},{byy}" fill="#ffd54f" stroke="#8a6d00" stroke-width="1.3"/>')
        p.add(f'<line x1="{x - hw}" y1="{ay}" x2="{x + hw}" y2="{ay}" stroke="#8a6d00" stroke-width="2.5"/>')
        p.add(f'<path d="M {x + 14} {ay + 6} l 10 -8 m -9 15 l 10 -8" stroke="#8a6d00" stroke-width="1.3" fill="none"/>')
        p.add(f'<text x="{x + 15}" y="{(ytop + ybot) / 2 + 5}" text-anchor="start" font-size="13" font-weight="bold" fill="#111">D{i + 1}</text>')
    # resistors R1..R5 rows 9..13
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
    # OUT wires (c,6) -> (d,5)
    for c, d in PAIRS:
        x0, y0 = p.X(c), p.Y(6)
        x1, y1 = p.X(d), p.Y(5)
        p.add(f'<path d="M {x0} {y0} C {x0 + 0.35 * S} {y0 - 0.6 * S} {x1 - 0.5 * S} {y1 + 0.55 * S} {x1} {y1}" '
              f'fill="none" stroke="#222" stroke-width="2.6"/>')
    # R -> +5 V rail
    for d in LED_COLS:
        p.add(f'<line x1="{p.X(d)}" y1="{p.Y(15)}" x2="{p.X(d)}" y2="{p.Y(16)}" stroke="{C_PWR}" stroke-width="4" stroke-linecap="round"/>')
    # GND pin 9 (4,1) -> (4,0)
    p.add(f'<line x1="{p.X(4)}" y1="{p.Y(1)}" x2="{p.X(4)}" y2="{p.Y(0)}" stroke="{C_GND}" stroke-width="4" stroke-linecap="round"/>')
    # COM pin 10 (4,6) -> (4,16) along the right side of column 4
    xc4 = p.X(4) + 23
    p.add(f'<path d="M {p.X(4)} {p.Y(6)} Q {xc4} {p.Y(6) + 8} {xc4} {p.Y(6) + 22} '
          f'L {xc4} {p.Y(16) - 22} Q {xc4} {p.Y(16) - 6} {p.X(4)} {p.Y(16)}" '
          f'fill="none" stroke="{C_PWR}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>')
    p.add(f'<text x="{xc4 + 10}" y="{p.Y(11)}" font-size="11.5" fill="#b71c1c" '
          f'transform="rotate(90 {xc4 + 10} {p.Y(11)})">COM (Pin 10) → +5 V</text>')
    # C1 in column 2: legs (2,4) and (2,3); G1 -> GND rail, G2 -> +5 V rail
    x2 = p.X(2)
    cyc = (p.Y(3) + p.Y(4)) / 2
    p.add(f'<line x1="{x2}" y1="{p.Y(4)}" x2="{x2}" y2="{cyc - 4}" stroke="#666" stroke-width="3"/>')
    p.add(f'<line x1="{x2}" y1="{p.Y(3)}" x2="{x2}" y2="{cyc + 4}" stroke="#666" stroke-width="3"/>')
    p.add(f'<line x1="{x2 - 12}" y1="{cyc - 4}" x2="{x2 + 12}" y2="{cyc - 4}" stroke="#222" stroke-width="3.4"/>')
    p.add(f'<line x1="{x2 - 12}" y1="{cyc + 4}" x2="{x2 + 12}" y2="{cyc + 4}" stroke="#222" stroke-width="3.4"/>')
    p.add(f'<text x="{x2}" y="{p.Y(3) - 26}" text-anchor="middle" font-size="11" font-weight="bold" fill="#111">C1 100 nF</text>')
    p.add(f'<line x1="{x2}" y1="{p.Y(1)}" x2="{x2}" y2="{p.Y(0)}" stroke="{C_GND}" stroke-width="4" stroke-linecap="round"/>')
    xc2 = p.X(2) - 23
    p.add(f'<path d="M {p.X(2)} {p.Y(6)} Q {xc2} {p.Y(6) + 8} {xc2} {p.Y(6) + 22} '
          f'L {xc2} {p.Y(16) - 22} Q {xc2} {p.Y(16) - 6} {p.X(2)} {p.Y(16)}" '
          f'fill="none" stroke="{C_PWR}" stroke-width="3.4" stroke-linecap="round" stroke-linejoin="round"/>')
    # badges
    for k, c in enumerate([12, 11, 10, 9, 8]):
        p.add(badge(p.X(c), p.Y(1), k + 1, C_GPIO))
    for k, d in enumerate(LED_COLS):
        p.add(badge(p.X(d), p.Y(4), k + 6, C_COIL))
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
    for k, c in enumerate([12, 11, 10, 9, 8]):
        q.add(badge(q.X(c), q.Y(1), k + 1, C_GPIO))
    for k, d in enumerate(LED_COLS):
        q.add(badge(q.X(d), q.Y(4), k + 6, C_COIL))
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
    ly = OY + BOARD_H + 110
    svg.append(f'<text x="{OX}" y="{ly}" font-size="22" font-weight="bold" fill="#111">'
               'Anschlüsse — Nummer = Lötstelle, Angabe (Spalte, Reihe) auf der Bestückungsseite</text>')
    lines_l = [
        ('GPIO / Eingänge (blau)', C_GPIO),
        ('1   (12, 1)   GPIO25 → IN1 (Pin 1)', None),
        ('2   (11, 1)   GPIO26 → IN2 (Pin 2)', None),
        ('3   (10, 1)   GPIO27 → IN3 (Pin 3)', None),
        ('4   (9, 1)    GPIO32 → IN4 (Pin 4)', None),
        ('5   (8, 1)    GPIO33 → IN5 (Pin 5)', None),
        ('Spulen (orange)', C_COIL),
        ('6   (13, 4)   Spule K1 − (OUT1, Pin 18)', None),
        ('7   (14, 4)   Spule K2 − (OUT2, Pin 17)', None),
        ('8   (15, 4)   Spule K3 − (OUT3, Pin 16)', None),
        ('9   (16, 4)   Spule K4 − (OUT4, Pin 15)', None),
        ('10  (17, 4)   Spule K5 − (OUT5, Pin 14)', None),
    ]
    lines_r = [
        ('Versorgung (rot / grau)', C_PWR),
        ('11  (7, 16)   +5 V vom Netzteil → Schiene Reihe 16', None),
        ('12  (8, 0)    GND (ESP / Netzteil) → Schiene Reihe 0', None),
        ('13  (12, 16)  +5 V für die Spulen K1…K5 (+)', None),
        ('Drähte auf der Platine', '#111'),
        ('·  (c,6)–(d,5)   OUT → LED-Kathode: (12,13) (11,14) (10,15) (9,16) (8,17)', None),
        ('·  (15,d)–(16,d)   R1…R5 → +5 V (d = 13…17)', None),
        ('·  (4,1)–(4,0)   GND: Pin 9 → GND-Schiene', None),
        ('·  (4,6)–(4,16)  COM: Pin 10 → +5-V-Schiene (Kabel neben Spalte 4)', None),
        ('·  C1: (2,1)–(2,0) GND · (2,6)–(2,16) +5 V (Kabel neben Spalte 2)', None),
        ('Bestückung', '#111'),
        ('·  IC quer, Kerbe RECHTS: oben Pin 9 GND (4,2) … Pin 1 IN1 (12,2)', None),
        ('·  unten Pin 10 COM (4,5) … Pin 18 OUT1 (12,5); IN6–IN8, OUT6–OUT8 frei', None),
        ('·  D1…D5: Kathode (Balken) Reihe 6, Anode Reihe 7 · R1…R5 1 kΩ: Reihe 9 und 13', None),
        ('·  C1 100 nF: Beine (2,4) und (2,3) · alle Löcher außerhalb des IC-Körpers', None),
    ]
    for i, (txt, col) in enumerate(lines_l):
        yy = ly + 34 + i * 25
        weight = 'font-weight="bold"' if col else ''
        svg.append(f'<text x="{OX}" y="{yy}" font-size="{16 if col else 15}" {weight} '
                   f'fill="{col or "#222"}">{esc(txt)}</text>')
    lx2 = OX + 900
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
