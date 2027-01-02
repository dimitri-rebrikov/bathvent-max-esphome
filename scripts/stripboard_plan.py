#!/usr/bin/env python3
"""Generate docs/stripboard-plan.svg — stripboard layout in the builder's orientation.

Platine wie auf dem Foto um 90° gedreht (Streifen laufen waagerecht):
  cols 0..17 (links -> rechts), rows 0..18 (oben -> unten)
  Spalte 0 = +5 V-Schiene, Spalte 16 = GND-Schiene, Spalte 17 frei
  Sockel senkrecht: Spalten 10 (linke Pin-Reihe) und 13 (rechte Pin-Reihe), Reihen 5..13,
  Kerbe unten -> rechte Spalte von unten nach oben Pin 1..9 (IN1..IN8, GND),
  linke Spalte von oben nach unten Pin 10..18 (COM, OUT8..OUT1).
  LEDs D1..D5 + R1..R5 links in den Reihen 8, 10, 12, 14, 16 (R: Spalte 0 -> 2,
  LED: Anode Spalte 3, Kathode Spalte 4); IN-Kabel rechts an Spalte 14 (vorhanden);
  OUT-Drähte (gestrichelt, noch zu legen) von Spalte 10 auf die Kathoden-Reihen.
"""

S = 50
COLS, ROWS = 18, 19
BOARD_W, BOARD_H = (COLS - 1) * S, (ROWS - 1) * S

C_GPIO = '#1565c0'
C_COIL = '#e06c00'
C_PWR = '#c62828'
C_GND = '#333333'
C_ADD = '#c62828'

SCOL_L, SCOL_R = 10, 13
SROW_TOP, SROW_BOT = 5, 13
LED_ROWS = [8, 10, 12, 14, 16]           # K1..K5 (top -> bottom)
IN_ROWS = [13, 12, 11, 10, 9]            # IN1..IN5 (rows of pins 1..5)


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
        for c in (0, 16, 17):
            y1 = min(self.Y(1), self.Y(17))
            y2 = max(self.Y(1), self.Y(17))
            out.append(f'<rect x="{self.X(c) - sw/2}" y="{y1 - sw/2}" width="{sw}" '
                       f'height="{y2 - y1 + sw}" rx="{sw/2}" fill="{sc}" fill-opacity="{op}"/>')
        for r in range(ROWS):
            for g in (1, 4, 7, 10, 13):
                out.append(f'<rect x="{self.X(g) - sw/2}" y="{self.Y(r) - sw/2}" width="{2 * S + sw}" '
                           f'height="{sw}" rx="{sw/2}" fill="{sc}" fill-opacity="{op}"/>')
        for r in range(ROWS):
            for c in range(COLS):
                if (c, r) in ((0, 0), (COLS - 1, 0), (0, ROWS - 1), (COLS - 1, ROWS - 1)):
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
    W, H = 2360, 1760
    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" '
           f'viewBox="0 0 {W} {H}" font-family="DejaVu Sans, Arial, sans-serif">',
           '<rect width="100%" height="100%" fill="#fafaf7"/>']
    svg.append('<text x="1120" y="42" text-anchor="middle" font-size="28" font-weight="bold" fill="#111">'
               'bathvent-max — Lochrasterplatine in DEINER Bauweise (LEDs links, Sockel senkrecht rechts)</text>')
    svg.append('<text x="1120" y="70" text-anchor="middle" font-size="16" fill="#444">'
               '18 Spalten (0–17) × 19 Reihen (0–18), Streifen waagerecht (3-Loch-Gruppen 1–3 · 4–6 · 7–9 · 10–12 · 13–15) · '
               'Spalte 0 = +5 V · Spalte 16 = GND · Spalte 17 frei · durchgezogen = ist auf deinem Foto schon dran, gestrichelt = noch legen</text>')

    OX, OY = 100, 220
    OX2 = OX + BOARD_W + 250

    # ---------------- FRONT ----------------
    p = Panel(OX, OY, mirror=False, copper=False, title='Vorderseite (Bestückung)')

    bx1, bx2 = p.X(SCOL_L - 0.5), p.X(SCOL_R + 0.5)
    by1, by2 = p.Y(SROW_TOP - 0.5), p.Y(SROW_BOT + 0.5)
    p.add(f'<rect x="{bx1}" y="{by1}" width="{bx2 - bx1}" height="{by2 - by1}" rx="8" fill="#222" '
          f'stroke="#000" stroke-width="1.5" fill-opacity="0.6"/>')
    nxc, nyb = (bx1 + bx2) / 2, by2
    p.add(f'<path d="M {nxc - 16} {nyb} A 16 16 0 0 1 {nxc + 16} {nyb}" fill="#1d55a4" stroke="#000" stroke-width="1.5"/>')

    right = ['IN1', 'IN2', 'IN3', 'IN4', 'IN5', 'IN6', 'IN7', 'IN8', 'GND']       # rows 13..5
    left = ['COM', 'OUT8', 'OUT7', 'OUT6', 'OUT5', 'OUT4', 'OUT3', 'OUT2', 'OUT1']  # rows 5..13
    for k in range(9):
        r = SROW_BOT - k
        p.add(f'<text x="{p.X(SCOL_R) + 18}" y="{p.Y(r) - 12}" font-size="10.5" font-weight="bold" fill="#ffffff" '
              f'stroke="#1d55a4" stroke-width="3" paint-order="stroke">{k + 1}</text>')
        p.add(f'<text x="{p.X(SCOL_R) - 20}" y="{p.Y(r) + 4}" text-anchor="end" font-size="11" font-weight="bold" fill="#fff">{right[k]}</text>')
        r2 = SROW_TOP + k
        p.add(f'<text x="{p.X(SCOL_L) - 18}" y="{p.Y(r2) - 12}" text-anchor="end" font-size="10.5" font-weight="bold" fill="#ffffff" '
              f'stroke="#1d55a4" stroke-width="3" paint-order="stroke">{10 + k}</text>')
        p.add(f'<text x="{p.X(SCOL_L) + 20}" y="{p.Y(r2) + 4}" font-size="11" font-weight="bold" fill="#fff">{left[k]}</text>')

    # LEDs + resistors
    for i, r in enumerate(LED_ROWS):
        y = p.Y(r)
        x0, x2 = p.X(0), p.X(2)
        p.add(f'<line x1="{x0}" y1="{y}" x2="{x0 + 18}" y2="{y}" stroke="#777" stroke-width="3"/>')
        p.add(f'<line x1="{x2 - 18}" y1="{y}" x2="{x2}" y2="{y}" stroke="#777" stroke-width="3"/>')
        p.add(f'<rect x="{x0 + 18}" y="{y - 10}" width="{x2 - x0 - 36}" height="20" rx="4" fill="#d7c39a" stroke="#7a6a3f" stroke-width="1.3"/>')
        p.add(f'<text x="{(x0 + x2) / 2}" y="{y - 16}" text-anchor="middle" font-size="10" font-weight="bold" fill="#222">R{i + 1}</text>')
        xa, xk = p.X(3), p.X(4)
        p.add(f'<line x1="{xa}" y1="{y}" x2="{xa + 10}" y2="{y}" stroke="#777" stroke-width="3"/>')
        p.add(f'<line x1="{xk - 8}" y1="{y}" x2="{xk}" y2="{y}" stroke="#777" stroke-width="3"/>')
        p.add(f'<polygon points="{xa + 12},{y} {xa + 30},{y - 13} {xa + 30},{y + 13}" fill="#ffd54f" stroke="#8a6d00" stroke-width="1.3"/>')
        p.add(f'<line x1="{xa + 30}" y1="{y - 13}" x2="{xa + 30}" y2="{y + 13}" stroke="#8a6d00" stroke-width="2.5"/>')
        p.add(f'<text x="{(xa + xk) / 2 + 8}" y="{y + 30}" text-anchor="middle" font-size="11" font-weight="bold" fill="#111">D{i + 1}</text>')

    # existing IN wires
    for k, r in enumerate(IN_ROWS):
        p.add(f'<line x1="{p.X(SCOL_R)}" y1="{p.Y(r)}" x2="{p.X(14)}" y2="{p.Y(r)}" stroke="{C_GPIO}" stroke-width="3"/>')
        p.add(badge(p.X(14), p.Y(r), k + 1, C_GPIO))

    # OUT wires to add (dashed) + coil badges
    out_rows = [9, 10, 11, 12, 13]   # K5..K1 -> rows 8,10,12,14,16
    for i, r_led in enumerate(LED_ROWS):
        r_out = out_rows[i]
        x0, y0 = p.X(SCOL_L), p.Y(r_out)
        x1, y1 = p.X(5), p.Y(r_led)
        p.add(f'<path d="M {x0} {y0} C {x0 - 40} {y0} {x1 + 40} {y1} {x1} {y1}" fill="none" '
              f'stroke="{C_ADD}" stroke-width="2.6" stroke-dasharray="8 6"/>')
        p.add(badge(p.X(6), p.Y(r_led), 10 - i, C_COIL))

    # COM -> +5V rail (dashed)
    p.add(f'<path d="M {p.X(SCOL_L)} {p.Y(SROW_TOP)} C {p.X(9)} {p.Y(SROW_TOP) - 34} {p.X(1)} {p.Y(SROW_TOP) - 34} '
          f'{p.X(0)} {p.Y(SROW_TOP)}" fill="none" stroke="{C_ADD}" stroke-width="2.8" stroke-dasharray="8 6"/>')
    # GND pin 9 -> GND rail (dashed)
    p.add(f'<path d="M {p.X(SCOL_R)} {p.Y(SROW_TOP)} C {p.X(14)} {p.Y(SROW_TOP) - 34} {p.X(15)} {p.Y(SROW_TOP) - 34} '
          f'{p.X(16)} {p.Y(SROW_TOP)}" fill="none" stroke="{C_ADD}" stroke-width="2.8" stroke-dasharray="8 6"/>')

    p.add(badge(p.X(0), p.Y(17), 11, C_PWR))
    p.add(badge(p.X(16), p.Y(17), 12, C_GND))
    p.add(f'<text x="{p.X(0) + 10}" y="{p.Y(18) + 34}" font-size="11" fill="#333">11 = +5 V (Spalte 0)</text>')
    p.add(f'<text x="{p.X(16) - 60}" y="{p.Y(18) + 34}" font-size="11" fill="#333">12 = GND (Spalte 16)</text>')
    p.add(f'<text x="{p.X(0)}" y="{p.Y(0) - 34}" text-anchor="middle" font-size="12" fill="#333">+5 V</text>')
    p.add(f'<text x="{p.X(16)}" y="{p.Y(0) - 34}" text-anchor="middle" font-size="12" fill="#333">GND</text>')
    svg.append(p.render())

    # ---------------- BACK ----------------
    q = Panel(OX2, OY, mirror=True, copper=True, title='Rückseite (Kupferseite, von unten)')
    for k, r in enumerate(IN_ROWS):
        q.add(badge(q.X(14), q.Y(r), k + 1, C_GPIO))
    for i, r in enumerate(LED_ROWS):
        q.add(badge(q.X(6), q.Y(r), 10 - i, C_COIL))
    q.add(badge(q.X(0), q.Y(17), 11, C_PWR))
    q.add(badge(q.X(16), q.Y(17), 12, C_GND))
    svg.append(q.render())
    svg.append(f'<text x="{OX2 + BOARD_W/2}" y="{OY + BOARD_H + 52}" text-anchor="middle" font-size="13" fill="#666">'
               'Spalten gegengleich (Spalte c vorne = Spalte 17−c hinten) · keine Schnitte in den Kupferbahnen nötig</text>')

    # ---------------- LEGEND ----------------
    ly = OY + BOARD_H + 120
    svg.append(f'<text x="{OX}" y="{ly}" font-size="22" font-weight="bold" fill="#111">'
               'Anschlüsse — (Spalte, Reihe), Zählung wie auf deinem Foto</text>')
    lines_l = [
        ('GPIO / IN — auf dem Foto schon verdrahtet (blau, durchgezogen)', C_GPIO),
        ('1   (14, 13)  GPIO25 → IN1 (Pin 1, rechte Sockelspalte unten)', None),
        ('2   (14, 12)  GPIO26 → IN2 (Pin 2)', None),
        ('3   (14, 11)  GPIO27 → IN3 (Pin 3)', None),
        ('4   (14, 10)  GPIO32 → IN4 (Pin 4)', None),
        ('5   (14, 9)   GPIO33 → IN5 (Pin 5)', None),
        ('Spulen (orange) — auf den LED-Kathoden-Streifen', C_COIL),
        ('6   (6, 16)   Spule K1 − (OUT1)', None),
        ('7   (6, 14)   Spule K2 − (OUT2)', None),
        ('8   (6, 12)   Spule K3 − (OUT3)', None),
        ('9   (6, 10)   Spule K4 − (OUT4)', None),
        ('10  (6, 8)    Spule K5 − (OUT5)', None),
    ]
    lines_r = [
        ('STROM / Leitungen — gestrichelt = noch legen', C_ADD),
        ('·  OUT1 (10,13) → (5,16)  ·  OUT2 (10,12) → (5,14)  ·  OUT3 (10,11) → (5,12)', None),
        ('·  OUT4 (10,10) → (5,10)  ·  OUT5 (10,9) → (5,8)   (Kathoden-Streifen Spalte 4–6)', None),
        ('·  COM Pin 10 (10,5) → Spalte 0 (+5 V): Bogen über Reihe 4', None),
        ('·  GND Pin 9 (13,5) → Spalte 16 (GND): Bogen über Reihe 4', None),
        ('·  11 = +5 V an Spalte 0 , 12 = GND an Spalte 16 (vom Netzteil)', None),
        ('Bestückung', '#111'),
        ('·  Sockel senkrecht, Spalten 10/13, Reihen 5–13, KERBE UNTEN', None),
        ('·  rechte Spalte unten→oben: Pin 1 IN1 … Pin 8 IN8, Pin 9 GND', None),
        ('·  linke Spalte oben→unten: Pin 10 COM, Pin 11 OUT8 … Pin 18 OUT1', None),
        ('·  R1…R5 (1 kΩ): Beine (0, r) [=+5 V] und (2, r) · D1…D5: Anode (3, r), Kathode (4, r)', None),
        ('·  LED-Reihen 16, 14, 12, 10, 8 = K1…K5 (K5 oben) · freie Pins: IN6–IN8 (Reihen 7–5), OUT6–OUT8 (Reihen 6–8 links)', None),
        ('·  C1 (100 nF) ist hier nicht eingeplant — optional separat zwischen +5 V und GND', None),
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
