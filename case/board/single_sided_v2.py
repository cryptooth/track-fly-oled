#!/usr/bin/env python3
"""Track Fly OLED carrier, single-sided v02 (home etching, toner transfer).

What changed from v01: the 2x8 header and the ESP32-C3 SuperMini are now BOTH on the
component side, the side that faces the OLED. The header is soldered the usual way:
plastic on the component side, short pins soldered on the copper side, long pins
pointing at the OLED. The copper side faces away from the display (outwards).

Coordinates: mm, seen from the COPPER side (from behind the display, looking at the
display's back), origin top-left, y down. The header is at the top (the OLED's edge).
In this view the header looks exactly like the OLED's own header seen from behind:
pin 1 bottom-left, pin 2 above it, pin 16 top-right.

The SuperMini lies on its side, USB-C pointing LEFT, chip side towards the OLED. Seen
from the copper side we look at its back, so its pin rows are mirrored and rotated:
top row (left to right) GPIO5 6 7 8 9 10 20 21, bottom row 5V GND 3V3 4 3 2 1 0.

Firmware pin map unchanged (board mode 1, "Single-sided board"): OLED CLK GPIO5,
DIN GPIO6, DC GPIO7, CS GPIO20, RES GPIO21, VDD 3V3; keys K1-K4 GPIO1-4 to GND;
battery 100k/100k divider to GPIO0.

    python3 single_sided_v2.py   -> v02_copper.svg      copper as seen on the board (copper side)
                                    v02_copper_print.svg A4 page, MIRRORED for toner transfer
                                    v02_parts.svg        component side, parts + copper seen through
                                    v02_copper_side.svg  copper side with labels (for checking)
"""
import math

P = 2.54
TRACE, NECK, CLEAR, PAD_D = 0.8, 0.6, 0.5, 1.9
X_L, X_R = 4.45, 30.48                       # board outline (left / right edge)
TOP = 3.0
def gx(c): return 1.27 + c * P
def gy(r): return TOP + 1.7 + r * P          # r=0: outer header row (pins 2..16), r=1: inner (1..15)

# ---------------------------------------------------------------- the SuperMini
# Chip-side view, USB-C down: left row 5V GND 3V3 4 3 2 1 0, right row 5 6 7 8 9 10 20 21,
# both counted from the USB end; first pin 2.37 mm from the USB end, rows 15.24 apart.
SM_L = ["5V", "GND", "3V3", "IO4", "IO3", "IO2", "IO1", "IO0"]
SM_R = ["IO5", "IO6", "IO7", "IO8", "IO9", "IO10", "IO20", "IO21"]
SM_LEN, SM_WID, SM_X0, SM_ROW = 22.52, 18.0, 2.37, 7.62
USB_X, SM_YC = 6.52, 19.5                    # USB end (copper view, at the left) and centre line
def sm_chip(n):
    """(u, v) in the chip-side view: u to the right, v = distance from the USB end."""
    if n in SM_L: return -SM_ROW, SM_X0 + SM_L.index(n) * P
    return SM_ROW, SM_X0 + SM_R.index(n) * P
def sm(n):
    u, v = sm_chip(n)
    # chip-side view (u, -v) -> seen from the back: mirror x -> (-u, -v)
    # -> turn 90 deg clockwise on screen (USB from down to left): (x, y) -> (-y, x) = (v, -u)
    return round(USB_X + v, 3), round(SM_YC - u, 3)
SM_BOX = (USB_X, SM_YC - SM_WID / 2, USB_X + SM_LEN, SM_YC + SM_WID / 2)
Y_T, Y_B = sm("IO5")[1], sm("5V")[1]          # top and bottom pin rows

pads = []     # (x, y, net, ref, label, shape, d)
def pad(x, y, net, ref, label="", shape="c", d=PAD_D): pads.append((round(x, 3), round(y, 3), net, ref, label, shape, d))

# J1: 2x8 header. Pin n sits in column (n-1)//2; even pins on the outer row.
def hdr(pin): return gx(2 + (pin - 1) // 2), gy(0 if pin % 2 == 0 else 1)
OLED = {1: "GND", 2: "3V3", 3: "CLK", 4: "CLK", 5: "DIN", 14: "DC", 15: "RES", 16: "CS"}   # 3 is NC on the OLED
HDR_OMIT = {11, 12, 13}                       # no hole: cut these three pins off the header
for pin in range(1, 17):
    if pin in HDR_OMIT: continue
    pad(*hdr(pin), OLED.get(pin, ""), "J1", str(pin), "s" if pin == 1 else "c")

SM_NET = {"5V": "5V", "GND": "GND", "3V3": "3V3", "IO0": "ADC", "IO1": "K1", "IO2": "K2", "IO3": "K3", "IO4": "K4",
          "IO5": "CLK", "IO6": "DIN", "IO7": "DC", "IO20": "CS", "IO21": "RES"}
for n in SM_L + SM_R: pad(*sm(n), SM_NET.get(n, ""), "U1", n.replace("IO", "GPIO"), "s" if n == "5V" else "c")

# J2: 7-pin JST-XH laid flat on the copper side at the bottom edge, 2.50 mm edge pads.
# Seen from the copper side, left to right: GND 5V K4 K3 K2 K1 BAT+ (same as v01).
EDGE_PAD_W, EDGE_PAD_L = 1.5, 3.0
J2 = ["GND", "5V", "K4", "K3", "K2", "K1", "VBAT"]
J2_X0 = 9.71
EDGE_PADS = [(round(J2_X0 + i * 2.5, 3), n) for i, n in enumerate(J2)]
H = 45.0
def ep(n): return next(x for x, m in EDGE_PADS if m == n), H - EDGE_PAD_L

# R1 BAT+ -> ADC, standing; R2 ADC -> GND, lying 7.62 mm, its body over the four key tracks.
Y_R = 34.6
R2_G, R2_A = (14.64, Y_R), (22.26, Y_R)
R1_A, R1_B = (sm("IO0")[0], Y_R), (sm("IO0")[0], Y_R + P)
RES2 = {"R1": (R1_B, "VBAT", R1_A, "ADC"), "R2": (R2_G, "GND", R2_A, "ADC")}
for ref, (a, na, b, nb) in RES2.items(): pad(*a, na, ref); pad(*b, nb, ref)

# ---------------------------------------------------------------- tracks
X_VDD = 29.0                 # VDD down the right edge
Y_TOPRUN = 2.0               # VDD across the top, above the header
Y_MID = SM_YC                # power into the SuperMini's middle, between its pin rows
Y_DC = 9.6
X_DC, X_CS = 20.45, 21.86
Y_CS = 8.4
BUS = {"K4": 16.51, "K3": 17.81, "K2": 19.11, "K1": 20.41}   # key tracks squeezed under R2
Y_JOG = Y_B + 1.9
Y_FAN = Y_R + 2.4
tracks = [   # (net, width, points)
    # OLED power: VDD over the top and down the right edge into the SuperMini's middle to 3V3;
    # GND straight down the left edge, into the middle to GND, on to the edge connector.
    ("3V3", TRACE, [hdr(2), (hdr(2)[0], Y_TOPRUN), (X_VDD, Y_TOPRUN), (X_VDD, Y_MID), (sm("3V3")[0], Y_MID), sm("3V3")]),
    ("GND", TRACE, [hdr(1), (hdr(1)[0], H - 6.0), (ep("GND")[0], H - 6.0 + (ep("GND")[0] - hdr(1)[0])), ep("GND")]),
    ("GND", TRACE, [(hdr(1)[0], Y_MID), (sm("GND")[0], Y_MID), sm("GND")]),
    # OLED signals straight down / across to the top row
    ("CLK", TRACE, [hdr(4), hdr(3), sm("IO5")]),
    ("DIN", TRACE, [hdr(5), sm("IO6")]),
    ("DC", TRACE, [hdr(14), (X_DC, hdr(14)[1] + (hdr(14)[0] - X_DC)), (X_DC, Y_DC - 0.7), (X_DC - 0.7, Y_DC), (sm("IO7")[0] + 0.7, Y_DC), (sm("IO7")[0], Y_DC + 0.7), sm("IO7")]),
    ("CS", NECK, [hdr(16), (hdr(16)[0] - 1.27, hdr(16)[1] + 1.27), (X_CS, hdr(16)[1] + 1.27 + (hdr(16)[0] - 1.27 - X_CS))]),
    ("CS", TRACE, [(X_CS, hdr(16)[1] + 1.27 + (hdr(16)[0] - 1.27 - X_CS)), (X_CS, Y_CS), (sm("IO20")[0], Y_CS + (sm("IO20")[0] - X_CS)), sm("IO20")]),
    ("RES", TRACE, [hdr(15), (sm("IO21")[0], hdr(15)[1] + (sm("IO21")[0] - hdr(15)[0])), sm("IO21")]),
    # bottom row: 5V and the keys to the edge connector, the divider
    ("5V", TRACE, [sm("5V"), (sm("5V")[0], Y_FAN), (ep("5V")[0], Y_FAN + (ep("5V")[0] - sm("5V")[0])), ep("5V")]),
    ("GND", TRACE, [sm("GND"), (sm("GND")[0], Y_JOG), (sm("GND")[0] + 1.0, Y_JOG + 1.0), (R2_G[0], Y_JOG + 1.0), R2_G]),
    ("ADC", TRACE, [sm("IO0"), R1_A, R2_A]),
    ("VBAT", TRACE, [R1_B, (R1_B[0], H - 5.0), (ep("VBAT")[0], H - 5.0 + 0.0), ep("VBAT")]),
]
for k, io, dy in (("K4", "IO4", 0), ("K3", "IO3", 1.3), ("K2", "IO2", 1.3), ("K1", "IO1", 0)):
    x0, y0 = sm(io); xb = BUS[k]; xe = ep(k)[0]
    pts = [(x0, y0), (x0, Y_JOG), (xb, Y_JOG + (x0 - xb)), (xb, Y_FAN + dy), (xe, Y_FAN + dy + abs(xb - xe)), (xe, H - EDGE_PAD_L)]
    tracks.append((k, TRACE, pts))

# Signature in copper (reads right on the copper side), inside the SuperMini's outline
FONT = {
    "A": [[(0,6),(0,2),(2,0),(4,2),(4,6)],[(0,3.5),(4,3.5)]], "C": [[(4,1),(3,0),(1,0),(0,1),(0,5),(1,6),(3,6),(4,5)]],
    "D": [[(0,0),(0,6),(2.5,6),(4,4.5),(4,1.5),(2.5,0),(0,0)]], "E": [[(4,0),(0,0),(0,6),(4,6)],[(0,3),(3,3)]],
    "F": [[(4,0),(0,0),(0,6)],[(0,3),(3,3)]], "K": [[(0,0),(0,6)],[(4,0),(0,3.5)],[(1.3,2.7),(4,6)]], "L": [[(0,0),(0,6),(4,6)]],
    "O": [[(1,0),(3,0),(4,1),(4,5),(3,6),(1,6),(0,5),(0,1),(1,0)]], "R": [[(0,6),(0,0),(3,0),(4,1),(4,2),(3,3),(0,3)],[(2,3),(4,6)]],
    "T": [[(0,0),(4,0)],[(2,0),(2,6)]], "V": [[(0,0),(2,6),(4,0)]], "Y": [[(0,0),(2,3),(4,0)],[(2,3),(2,6)]],
    "0": [[(1,0),(3,0),(4,1),(4,5),(3,6),(1,6),(0,5),(0,1),(1,0)],[(4,1),(0,5)]], "2": [[(0,1),(1,0),(3,0),(4,1),(4,2),(0,6),(4,6)]], " ": [],
}
def text(s, x, y, h):
    k = h / 6.0; out = []; cx = 0.0
    for ch in s:
        for pl in FONT[ch]: out.append([(x + cx + gx_ * k, y + gy_ * k) for gx_, gy_ in pl])
        cx += 6 * k
    return out
for li, line in enumerate(["TRACK FLY", "OLED V02"]):
    for pl in text(line, 15.4, 13.7 + li * 2.0, 1.2): tracks.append(("LOGO", 0.3, pl))

# ---------------------------------------------------------------- checks
def dseg(px, py, x1, y1, x2, y2):
    dx, dy = x2 - x1, y2 - y1; L = dx * dx + dy * dy
    t = 0 if L == 0 else max(0, min(1, ((px - x1) * dx + (py - y1) * dy) / L))
    return math.hypot(px - x1 - t * dx, py - y1 - t * dy)
def cross(a, b, c, d):
    def o(p, q, r): return (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
    return o(c, d, a) * o(c, d, b) < 0 and o(a, b, c) * o(a, b, d) < 0
def segdist(a, b, c, d):
    if cross(a, b, c, d): return 0.0
    return min(dseg(*c, *a, *b), dseg(*d, *a, *b), dseg(*a, *c, *d), dseg(*b, *c, *d))
segs = [(n, w, a, b) for n, w, pts in tracks for a, b in zip(pts, pts[1:])]
edge_segs = [(n, EDGE_PAD_W, (x, H - EDGE_PAD_L + EDGE_PAD_W / 2), (x, H - EDGE_PAD_W / 2)) for x, n in EDGE_PADS]
allsegs = segs + edge_segs
def prad(p): return p[6] / 2 * (1.12 if p[5] == "s" else 1.0)
issues = []
for i, (n, w, a, b) in enumerate(allsegs):
    for p in pads:
        if p[2] == n: continue
        g = dseg(p[0], p[1], *a, *b) - w / 2 - prad(p)
        if g < CLEAR - 0.01: issues.append(("pad", round(g, 2), n, p[3], p[4]))
    for m, w2, c, d in allsegs[i + 1:]:
        if m == n: continue
        g = segdist(a, b, c, d) - w / 2 - w2 / 2
        if g < CLEAR - 0.01: issues.append(("track", round(g, 2), n, m, a, c))
    for p in (a, b):
        if (n, w) != (n, EDGE_PAD_W) and min(p[0] - X_L, p[1], X_R - p[0], H - p[1]) < 0.9: issues.append(("EDGE", n, p))
for i, p in enumerate(pads):
    for q in pads[i + 1:]:
        if p[2] and p[2] == q[2]: continue
        g = math.hypot(p[0] - q[0], p[1] - q[1]) - prad(p) - prad(q)
        if g < CLEAR - 0.01: issues.append(("pads", round(g, 2), p[3], p[4], q[3], q[4]))

# Connectivity from the geometry alone: anything whose copper overlaps is joined.
items = [("pad", p) for p in pads] + [("seg", s) for s in allsegs]
parent = list(range(len(items)))
def find(i):
    while parent[i] != i: parent[i] = parent[parent[i]]; i = parent[i]
    return i
def geo(it):
    if it[0] == "pad": p = it[1]; return (p[0], p[1]), (p[0], p[1]), prad(p)
    n, w, a, b = it[1]; return a, b, w / 2
for i in range(len(items)):
    a1, b1, r1 = geo(items[i])
    for j in range(i + 1, len(items)):
        a2, b2, r2 = geo(items[j])
        if segdist(a1, b1, a2, b2) < r1 + r2 - 1e-6: parent[find(i)] = find(j)
groups = {}
for i, it in enumerate(items):
    if it[0] == "pad": groups.setdefault(find(i), []).append(f"{it[1][3]}.{it[1][4]}")
    elif it[1][0] == "LOGO": groups.setdefault(find(i), [])
    else: groups.setdefault(find(i), [])
edge_ids = {}
for i, it in enumerate(items):
    if it[0] == "seg" and it[1] in edge_segs: groups[find(i)].append("J2." + {"VBAT": "BAT+"}.get(it[1][0], it[1][0]))
netlist = sorted(sorted(set(g)) for g in groups.values() if len(set(g)) > 1)

EXPECT = {   # what must be joined, nothing more
    "GND": {"J1.1", "U1.GND", "J2.GND", "R2"},
    "3V3": {"J1.2", "U1.3V3"},
    "CLK": {"J1.3", "J1.4", "U1.GPIO5"},
    "DIN": {"J1.5", "U1.GPIO6"},
    "DC": {"J1.14", "U1.GPIO7"},
    "RES": {"J1.15", "U1.GPIO21"},
    "CS": {"J1.16", "U1.GPIO20"},
    "5V": {"U1.5V", "J2.5V"},
    "K1": {"U1.GPIO1", "J2.K1"}, "K2": {"U1.GPIO2", "J2.K2"}, "K3": {"U1.GPIO3", "J2.K3"}, "K4": {"U1.GPIO4", "J2.K4"},
    "ADC": {"U1.GPIO0", "R1", "R2"},
    "VBAT": {"R1", "J2.BAT+"},
}
def norm(g): return {("R1" if s.startswith("R1.") else "R2" if s.startswith("R2.") else s) for s in g}
got = [norm(g) for g in netlist]
for net, want in EXPECT.items():
    if want not in got: issues.append(("NETLIST", net, "expected", sorted(want)))
if len(got) != len(EXPECT): issues.append(("NETLIST", "count", len(got), len(EXPECT)))

W = X_R - X_L
if __name__ == "__main__":
    print(f"board {W:.2f} x {H} mm (x {X_L}..{X_R}), {len(pads)} holes")
    for g in netlist: print("  net:", " - ".join(g))
    print("issues:", issues if issues else "none")

# ---------------------------------------------------------------- drawings
def mx(x): return X_L + X_R - x            # mirror: copper-side view <-> component-side view
def pts_attr(pts, mirror=False): return " ".join(f"{(mx(x) if mirror else x):.3f},{y:.3f}" for x, y in pts)

def copper_group(mirror, colour="#000", hole="#fff"):
    o = []
    for n, w, pts in tracks:
        o.append(f'<polyline points="{pts_attr(pts, mirror)}" fill="none" stroke="{colour}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>')
    for x, n in EDGE_PADS:
        X = mx(x) if mirror else x
        o.append(f'<rect x="{X - EDGE_PAD_W/2:.3f}" y="{H - EDGE_PAD_L:.3f}" width="{EDGE_PAD_W}" height="{EDGE_PAD_L}" fill="{colour}"/>')
    for (x, y, n, ref, lab, sh, d) in pads:
        X = mx(x) if mirror else x
        if sh == "s": o.append(f'<rect x="{X - d/2:.3f}" y="{y - d/2:.3f}" width="{d}" height="{d}" fill="{colour}"/>')
        else: o.append(f'<circle cx="{X:.3f}" cy="{y:.3f}" r="{d/2}" fill="{colour}"/>')
        o.append(f'<circle cx="{X:.3f}" cy="{y:.3f}" r="0.35" fill="{hole}"/>')
    return o

def corner_marks(ox=0.0, oy=0.0):
    o = []
    for (x, y, dx, dy) in ((X_L, 0, 1, 1), (X_R, 0, -1, 1), (X_L, H, 1, -1), (X_R, H, -1, -1)):
        x += ox; y += oy
        o.append(f'<path d="M{x - dx * 3:.3f},{y:.3f} H{x - dx * 0.6:.3f} M{x:.3f},{y - dy * 3:.3f} V{y - dy * 0.6:.3f}" stroke="#000" stroke-width="0.15" fill="none"/>')
    return o

def print_page():
    """A4 page at true size: two mirrored copies of the copper for toner transfer + a 50 mm bar."""
    o = ['<svg xmlns="http://www.w3.org/2000/svg" width="210mm" height="297mm" viewBox="0 0 210 297">',
         '<rect width="210" height="297" fill="#fff"/>',
         '<style>text{font-family:Helvetica,Arial,sans-serif;fill:#000}</style>',
         '<text x="15" y="20" font-size="4.2" font-weight="700">Track Fly OLED v02 · bakır (tek yüz) · toner transfer</text>',
         '<text x="15" y="27" font-size="3.2">%100 ölçekle bas ("sayfaya sığdır" kapalı). Aşağıdaki çubuk tam 50 mm olmalı.</text>',
         '<text x="15" y="32" font-size="3.2">Çizim AYNALI: kağıtta "TRACK FLY" ters okunur, bakırda düz çıkar. Baskılı yüz bakıra gelecek şekilde koy.</text>',
         f'<text x="15" y="37" font-size="3.2">Kart {W:.1f} × {H:.1f} mm. Delikler 0,8–1 mm.</text>',
         '<path d="M15,44 V47 H65 V44" stroke="#000" stroke-width="0.3" fill="none"/>',
         '<path d="M40,45.5 V47" stroke="#000" stroke-width="0.2"/>',
         '<text x="40" y="51.5" font-size="3" text-anchor="middle">50 mm</text>']
    for i, ox in enumerate((20 - X_L, 70 - X_L, 120 - X_L)):
        oy = 62
        o.append(f'<g transform="translate({ox:.3f},{oy})">')
        o += copper_group(True)
        o += corner_marks()
        o.append('</g>')
    o.append(f'<text x="15" y="{62 + H + 10}" font-size="3">Üç kopya: ilk transfer tutmazsa yedek.</text>')
    o.append('</svg>'); return "".join(o)

def parts_view():
    """Component side (towards the OLED), parts drawn, copper seen through the board."""
    S = 20
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{(W + 40) * S:.0f}" height="{(H + 26) * S:.0f}" viewBox="{X_L - 20} -14 {W + 40} {H + 26}">',
         '<style>.p{font:1.0px -apple-system,Helvetica,sans-serif;fill:#222}.t{font:600 1.35px -apple-system,Helvetica,sans-serif;fill:#222}.w{font:700 0.8px Menlo,monospace;fill:#fff}.r{font:600 1.0px -apple-system,Helvetica,sans-serif;fill:#c62828}</style>',
         f'<rect x="{X_L - 20}" y="-14" width="{W + 40}" height="{H + 26}" fill="#f6f4ef"/>',
         f'<rect x="{X_L}" y="0" width="{W}" height="{H}" rx="0.4" fill="#e6d8b8" stroke="#a88442" stroke-width="0.15"/>',
         f'<text x="{(X_L + X_R)/2}" y="-10.5" text-anchor="middle" class="t">PARÇA YÜZÜ (ekrana bakan yüz) · bakır arkadan görünüyor</text>',
         f'<text x="{(X_L + X_R)/2}" y="-8.6" text-anchor="middle" class="p">Header ve ESP bu yüzde. Header normal takılır: plastik bu yüzde, kısa uçlar bakırda lehimli,</text>',
         f'<text x="{(X_L + X_R)/2}" y="-7.2" text-anchor="middle" class="p">uzun uçlar ekranın soketine girer. ESP çip yüzü yukarıda (ekrana doğru), USB-C sağda.</text>',
         f'<text x="{(X_L + X_R)/2}" y="-3.6" text-anchor="middle" class="p">↑ OLED kenarı</text>']
    for n, w, pts in tracks:
        o.append(f'<polyline points="{pts_attr(pts, True)}" fill="none" stroke="#c58f4f" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round" opacity="0.55"/>')
    for x, n in EDGE_PADS:
        o.append(f'<rect x="{mx(x) - EDGE_PAD_W/2}" y="{H - EDGE_PAD_L}" width="{EDGE_PAD_W}" height="{EDGE_PAD_L}" fill="#c9a04f" opacity="0.45"/>')
        o.append(f'<text x="{mx(x)}" y="{H + 1.5}" text-anchor="middle" class="p" style="font-size:0.85px">{ {"VBAT": "BAT+"}.get(n, n) }</text>')
    o.append(f'<text x="{(X_L + X_R)/2}" y="{H + 3.3}" text-anchor="middle" class="p">J2: 7 pin JST-XH, arka (bakır) yüzde yatık, kenar pedlerine lehimli (v01 ile aynı)</text>')
    # SuperMini outline (mirrored: USB at the right)
    x0, y0, x1, y1 = SM_BOX
    X0, X1 = mx(x1), mx(x0)
    o.append(f'<rect x="{X0}" y="{y0}" width="{X1 - X0}" height="{y1 - y0}" rx="0.5" fill="#1b1b1d" fill-opacity="0.10" stroke="#1b1b1d" stroke-width="0.15"/>')
    o.append(f'<rect x="{X1 - 1.0}" y="{SM_YC - 4.5}" width="2.4" height="9" rx="0.6" fill="#999" stroke="#333" stroke-width="0.1"/>')
    o.append(f'<text x="{X1 + 2.0}" y="{SM_YC + 0.35}" class="p">USB-C</text>')
    o.append(f'<text x="{(X0 + X1)/2}" y="{SM_YC - 1.2}" text-anchor="middle" class="t">ESP32-C3 SuperMini</text>')
    o.append(f'<text x="{(X0 + X1)/2}" y="{SM_YC + 0.6}" text-anchor="middle" class="p">çip yüzü yukarıda (ekrana doğru)</text>')
    o.append(f'<text x="{(X0 + X1)/2}" y="{SM_YC + 2.0}" text-anchor="middle" class="p">pin şeritleri üzerinde</text>')
    # header outline
    hx0, hx1 = mx(hdr(16)[0]) - 1.3, mx(hdr(2)[0]) + 1.3
    o.append(f'<rect x="{hx0}" y="{gy(0) - 1.3}" width="{hx1 - hx0}" height="{P + 2.6}" rx="0.3" fill="#222" fill-opacity="0.08" stroke="#333" stroke-width="0.12"/>')
    o.append(f'<text x="{(hx0 + hx1)/2}" y="-0.8" text-anchor="middle" class="p">J1: 2×8 erkek header (11, 12, 13 numaralı pinleri kes)</text>')
    for pin in sorted(HDR_OMIT):
        x, y = hdr(pin)
        o.append(f'<circle cx="{mx(x)}" cy="{y}" r="0.55" fill="none" stroke="#c62828" stroke-width="0.12" stroke-dasharray="0.25 0.2"/>')
        o.append(f'<text x="{mx(x)}" y="{y + 0.3}" text-anchor="middle" class="r" style="font-size:0.75px">{pin}</text>')
    # resistors
    (a, _, b, _) = RES2["R1"]
    o.append(f'<circle cx="{mx(b[0])}" cy="{b[1]}" r="1.25" fill="#2a6fdb" fill-opacity="0.25" stroke="#2a6fdb" stroke-width="0.12"/>')
    o.append(f'<line x1="{mx(a[0])}" y1="{a[1]}" x2="{mx(b[0])}" y2="{b[1]}" stroke="#2a6fdb" stroke-width="0.25"/>')
    o.append(f'<text x="{mx(a[0]) - 1.8}" y="{(a[1] + b[1])/2 + 0.35}" text-anchor="end" class="p">R1 100k (dik)</text>')
    (a, _, b, _) = RES2["R2"]
    o.append(f'<rect x="{min(mx(a[0]), mx(b[0])) + 0.8}" y="{a[1] - 1.1}" width="{abs(a[0] - b[0]) - 1.6}" height="2.2" rx="0.9" fill="#2a6fdb" fill-opacity="0.25" stroke="#2a6fdb" stroke-width="0.12"/>')
    o.append(f'<text x="{(mx(a[0]) + mx(b[0]))/2}" y="{a[1] - 1.6}" text-anchor="middle" class="p">R2 100k (yatık)</text>')
    for (x, y, n, ref, lab, sh, d) in pads:
        X = mx(x)
        if sh == "s": o.append(f'<rect x="{X - d/2}" y="{y - d/2}" width="{d}" height="{d}" fill="#c9a04f"/>')
        else: o.append(f'<circle cx="{X}" cy="{y}" r="{d/2}" fill="#c9a04f"/>')
        o.append(f'<circle cx="{X}" cy="{y}" r="0.4" fill="#3a2a10"/>')
    for (x, y, n, ref, lab, sh, d) in pads:
        X = mx(x)
        if ref == "J1": o.append(f'<text x="{X}" y="{y + 0.28}" text-anchor="middle" class="w">{lab}</text>')
        elif ref == "U1":
            top = y < SM_YC
            o.append(f'<text x="{X}" y="{y + (-1.25 if not top else 1.85)}" text-anchor="middle" class="p" style="font-size:0.8px">{lab.replace("GPIO", "")}</text>')
    o.append("</svg>"); return "".join(o)

NET_COL = {"GND": "#555", "3V3": "#d32f2f", "5V": "#e65100", "CLK": "#1565c0", "DIN": "#2e7d32", "DC": "#6a1b9a",
           "CS": "#00838f", "RES": "#ad1457", "ADC": "#795548", "VBAT": "#f9a825", "K1": "#3949ab", "K2": "#3949ab",
           "K3": "#3949ab", "K4": "#3949ab", "LOGO": "#b08a4a"}
def copper_side_view():
    """Copper side (outwards, what you see from behind the display), nets coloured and named."""
    S = 20
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{(W + 40) * S:.0f}" height="{(H + 26) * S:.0f}" viewBox="{X_L - 20} -14 {W + 40} {H + 26}">',
         '<style>.p{font:1.0px -apple-system,Helvetica,sans-serif;fill:#222}.t{font:600 1.35px -apple-system,Helvetica,sans-serif;fill:#222}.w{font:700 0.8px Menlo,monospace;fill:#fff}.n{font:600 0.9px -apple-system,Helvetica,sans-serif}</style>',
         f'<rect x="{X_L - 20}" y="-14" width="{W + 40}" height="{H + 26}" fill="#f6f4ef"/>',
         f'<rect x="{X_L}" y="0" width="{W}" height="{H}" rx="0.4" fill="#d9c79c" stroke="#a88442" stroke-width="0.15"/>',
         f'<text x="{(X_L + X_R)/2}" y="-10.5" text-anchor="middle" class="t">BAKIR YÜZÜ (dışa bakan yüz, ekranın arkasından bakış)</text>',
         f'<text x="{(X_L + X_R)/2}" y="-8.6" text-anchor="middle" class="p">Header pinleri ekranın kendi header’ı gibi: 1 sol altta (kare), 2 üstünde, 16 sağ üstte.</text>',
         f'<text x="{(X_L + X_R)/2}" y="-7.2" text-anchor="middle" class="p">ESP’nin arkası görünüyor: USB-C solda.</text>',
         f'<text x="{(X_L + X_R)/2}" y="-3.6" text-anchor="middle" class="p">↑ OLED kenarı</text>']
    x0, y0, x1, y1 = SM_BOX
    o.append(f'<rect x="{x0}" y="{y0}" width="{x1 - x0}" height="{y1 - y0}" rx="0.5" fill="none" stroke="#1b1b1d" stroke-width="0.12" stroke-dasharray="0.6 0.4"/>')
    o.append(f'<text x="{x0 - 0.6}" y="{SM_YC + 0.35}" text-anchor="end" class="p">USB-C</text>')
    for n, w, pts in tracks:
        o.append(f'<polyline points="{pts_attr(pts)}" fill="none" stroke="{NET_COL.get(n, "#888")}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>')
    for x, n in EDGE_PADS:
        o.append(f'<rect x="{x - EDGE_PAD_W/2}" y="{H - EDGE_PAD_L}" width="{EDGE_PAD_W}" height="{EDGE_PAD_L}" fill="{NET_COL[n]}"/>')
        o.append(f'<text x="{x}" y="{H + 1.5}" text-anchor="middle" class="p" style="font-size:0.85px">{ {"VBAT": "BAT+"}.get(n, n) }</text>')
    for (x, y, n, ref, lab, sh, d) in pads:
        c = NET_COL.get(n, "#b9a57a")
        if sh == "s": o.append(f'<rect x="{x - d/2}" y="{y - d/2}" width="{d}" height="{d}" fill="{c}"/>')
        else: o.append(f'<circle cx="{x}" cy="{y}" r="{d/2}" fill="{c}"/>')
        o.append(f'<circle cx="{x}" cy="{y}" r="0.35" fill="#fff"/>')
    for (x, y, n, ref, lab, sh, d) in pads:
        if ref == "J1": o.append(f'<text x="{x}" y="{y + 0.28}" text-anchor="middle" class="w">{lab}</text>')
        elif ref == "U1":
            top = y < SM_YC
            t = lab.replace("GPIO", "")
            o.append(f'<text x="{x}" y="{y + (1.85 if top else -1.25)}" text-anchor="middle" class="p" style="font-size:0.8px">{t}</text>')
    # net names on the left / right margins
    legend = [("1 GND", "GND"), ("2 VDD → 3V3", "3V3"), ("4 CLK → GPIO5", "CLK"), ("5 DIN → GPIO6", "DIN"),
              ("14 DC → GPIO7", "DC"), ("15 RES → GPIO21", "RES"), ("16 CS → GPIO20", "CS")]
    for i, (t, n) in enumerate(legend):
        o.append(f'<rect x="{X_R + 1.5}" y="{2 + i * 1.7 - 0.8}" width="1.0" height="1.0" fill="{NET_COL[n]}"/>')
        o.append(f'<text x="{X_R + 3.0}" y="{2 + i * 1.7}" class="n" fill="#222">{t}</text>')
    o.append("</svg>"); return "".join(o)

def copper_true():
    m = 5
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W + 2*m}mm" height="{H + 2*m}mm" viewBox="{X_L - m} {-m} {W + 2*m} {H + 2*m}">',
         f'<rect x="{X_L - m}" y="{-m}" width="{W + 2*m}" height="{H + 2*m}" fill="#fff"/>']
    o += copper_group(False) + corner_marks()
    o.append("</svg>"); return "".join(o)

if __name__ == "__main__":
    open("v02_copper.svg", "w").write(copper_true())
    open("v02_copper_print.svg", "w").write(print_page())
    open("v02_parts.svg", "w").write(parts_view())
    open("v02_copper_side.svg", "w").write(copper_side_view())
