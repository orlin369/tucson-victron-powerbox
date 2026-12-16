#!/usr/bin/env python3
"""Generate the CNC files for the TUCSON power box enclosure.

Output (next to this script):
  dxf/*.dxf   one DXF per part + one nested MDF sheet; DXF AutoCAD 2007 (AC1021), units mm,
              origin = lower-left corner of the part, layers named by operation
  svg/*.svg   previews of the same geometry (open in any browser)
  parts.csv   part list for the shop

All dimensions come from ../Tucson.FCStd (38.0 L box, all wood 20 mm MDF).
Model -> part coordinates are noted at each part. Re-run after a model change:
    python3 mechanical/cnc/make_cnc.py
Needs ezdxf (pip install ezdxf); everything else is the standard library.
"""
import csv
from xml.sax.saxutils import escape
import math
from pathlib import Path

import ezdxf
from ezdxf import bbox, units

HERE = Path(__file__).resolve().parent
DXF_DIR = HERE / "dxf"
SVG_DIR = HERE / "svg"

# ---------------------------------------------------------------- layers (DXF colour index)
L_OUT = "01_OUTLINE_CUT_THRU"      # outside profile, full depth, tool outside the line
L_IN = "02_INNER_CUT_THRU"         # inside profile (pocket through), tool inside the line
L_D5 = "03_DRILL_D5_THRU"          # Confirmat pilot, through
L_D45 = "04_DRILL_D4.5_THRU"       # through hole for wood screw
L_CSK = "05_DRILL_D3.8_THRU_CSK7.5"  # through + 90 deg countersink to D7.5 on the marked face
L_INFO = "09_INFO_NOT_CUT"         # text, edge-bore markers, sheet frame: do NOT machine
LAYERS = {L_OUT: 7, L_IN: 1, L_D5: 5, L_D45: 4, L_CSK: 6, L_INFO: 8}
SVG_COL = {L_OUT: "#111", L_IN: "#c62828", L_D5: "#1565c0", L_D45: "#00838f",
           L_CSK: "#8e24aa", L_INFO: "#888"}

T_MDF = 20.0
T_ALU = 3.0
CF_EDGE_DEPTH = 32.0  # Confirmat 7x50 through 20 mm face part -> ~30 mm into the edge, bore 32


class Part:
    def __init__(self, pid, name, w, h, qty, material, thk):
        self.pid, self.name, self.w, self.h = pid, name, w, h
        self.qty, self.material, self.thk = qty, material, thk
        self.polys = []    # (layer, [(x, y, bulge)...]) closed
        self.circles = []  # (layer, x, y, d)
        self.lines = []    # (layer, x0, y0, x1, y1, dashed)
        self.texts = []    # (x, y, height, text)
        self.polys.append((L_OUT, [(0, 0, 0), (w, 0, 0), (w, h, 0), (0, h, 0)]))

    def hole(self, layer, x, y, d):
        self.circles.append((layer, x, y, d))

    def stadium_v(self, layer, x0, x1, y0, y1):
        """upright slot: width x0..x1, total height y0..y1, round ends"""
        r = (x1 - x0) / 2
        self.polys.append((layer, [(x1, y0 + r, 0), (x1, y1 - r, 1.0),
                                   (x0, y1 - r, 0), (x0, y0 + r, 1.0)]))

    def edge_bore(self, edge, pos, depth=CF_EDGE_DEPTH, d=5.0):
        """information only: a horizontal bore into an edge (drawn dashed inside the part)"""
        x, y, dx, dy = {"bottom": (pos, 0, 0, 1), "top": (pos, self.h, 0, -1),
                        "left": (0, pos, 1, 0), "right": (self.w, pos, -1, 0)}[edge]
        r = d / 2
        ex, ey = x + dx * depth, y + dy * depth
        px, py = -dy * r, dx * r
        self.lines.append((L_INFO, x + px, y + py, ex + px, ey + py, True))
        self.lines.append((L_INFO, x - px, y - py, ex - px, ey - py, True))
        self.lines.append((L_INFO, ex + px, ey + py, ex - px, ey - py, True))

    def text(self, x, y, s, h=5.0):
        self.texts.append((x, y, h, s))


# ================================================================ parts
# Box axes in the model: X left->right (0..429.8), Y front->rear (0..220), Z up (0..401.9).
# P1 base     : z 0..20,   part x = model X,  part y = model Y (front edge at y=0)
# P2 rear     : y 200..220, z 20..401.9; part x = model X, part y = model Z - 20
# P3 divider  : x 92.3..112.3 and 317.5..337.5, y 0..200, z 20..401.9;
#               part x = model Y (front edge at x=0, rear edge at x=200), part y = model Z - 20
# B1 batten   : x 112.3..317.5, y 14..34, z 20..40; part x = model X - 112.3, part y = model Y - 14
# M1/M2 plates: on the outer face of divider 2 (x 337.5..340.5); part x = model Y - y0,
#               part y = model Z - z0, seen from OUTSIDE the box (countersinks on this face)
BASE_W, BASE_D = 429.8, 220.0
REAR_H = 381.9
DIV_D = 200.0
DIV_X = (102.3, 327.5)
CF_BASE_REAR_X = (46.15, 140.0, 289.8, 383.65)   # at model y = 210 (centre of P2)
CF_BASE_DIV_Y = (65.0, 155.0)
CF_REAR_DIV_H = (65.0, 190.0, 315.0)              # from P2 bottom edge (model z 85/210/335)
SLOT_X = (170.0, 195.0)                           # divider: from the front edge
SLOT_Y = (238.0, 274.0)                           # divider: from the bottom edge
REV = "rev 38L  |  identical dividers, Confirmat 7x50, all MDF 20 mm"

parts = []

p1 = Part("P1", "Base", BASE_W, BASE_D, 1, "MDF", T_MDF)
for x in CF_BASE_REAR_X:
    p1.hole(L_D5, x, 210.0, 5.0)
for x in DIV_X:
    for y in CF_BASE_DIV_Y:
        p1.hole(L_D5, x, y, 5.0)
p1.text(8, 8, "FRONT EDGE", 6)
p1.text(160, BASE_D - 16, "REAR EDGE (under P2)", 6)
p1.text(150, 105, "P1 BASE  MDF 20  x1", 9)
parts.append(p1)

p2 = Part("P2", "Rear panel", BASE_W, REAR_H, 1, "MDF", T_MDF)
for x in DIV_X:
    for h in CF_REAR_DIV_H:
        p2.hole(L_D5, x, h, 5.0)
for x in CF_BASE_REAR_X:
    p2.edge_bore("bottom", x)
p2.text(8, REAR_H - 16, "TOP EDGE", 6)
p2.text(8, 40, "BOTTOM EDGE (sits on P1) - dashed = D5 x32 edge bores, drill at assembly", 5)
p2.text(140, 190, "P2 REAR PANEL  MDF 20  x1", 9)
parts.append(p2)

p3 = Part("P3", "Divider (identical, both positions)", DIV_D, REAR_H, 2, "MDF", T_MDF)
p3.stadium_v(L_IN, *SLOT_X, *SLOT_Y)
for y in CF_BASE_DIV_Y:
    p3.edge_bore("bottom", y)
for h in CF_REAR_DIV_H:
    p3.edge_bore("right", h)
p3.text(6, REAR_H - 16, "TOP", 6)
p3.text(6, 8, "FRONT EDGE <-", 5)
p3.text(120, 300, "REAR EDGE ->", 5)
p3.text(20, 190, "P3 DIVIDER  MDF 20  x2", 8)
p3.text(20, 176, "slot 25 x 36 R12.5 through", 5)
parts.append(p3)

b1 = Part("B1", "Battery front stop (batten 20x20)", 205.2, 20.0, 1, "MDF", T_MDF)
for x in (140.0 - 112.3, 290.0 - 112.3):
    b1.hole(L_D45, x, 10.0, 4.5)  # 2x countersunk 4x35 into the base; countersink on top at assembly
b1.text(60, 6, "B1  MDF 20x20  x1", 5)
parts.append(b1)

# aluminium plates (3 mm) on divider 2, outer face
m1 = Part("M1", "MPPT plate", 139.0, 118.6, 1, "Aluminium", T_ALU)
y0, z0 = 15.5, 80.0
for yy in (30.0, 140.0):
    for zz in (85.0, 193.6):
        m1.hole(L_CSK, yy - y0, zz - z0, 3.8)
for yy in (25.7, 144.3):
    for zz in (112.3, 166.3):
        m1.hole(L_D45, yy - y0, zz - z0, 4.5)
m1.text(30, 55, "M1 MPPT PLATE  ALU 3  x1", 5)
m1.text(30, 47, "<- FRONT EDGE   (seen from outside)", 3.5)
parts.append(m1)

m2 = Part("M2", "Orion plate", 131.1, 157.3, 1, "Aluminium", T_ALU)
y0, z0 = 19.45, 219.6
for yy in (30.0, 140.0):
    for zz in (224.6, 371.9):
        m2.hole(L_CSK, yy - y0, zz - z0, 3.8)
for yy in (30.3, 139.6):
    for zz in (241.75, 354.75):
        m2.hole(L_D45, yy - y0, zz - z0, 4.5)
m2.text(22, 78, "M2 ORION PLATE  ALU 3  x1", 5)
m2.text(22, 70, "<- FRONT EDGE   (seen from outside)", 3.5)
parts.append(m2)


# ================================================================ DXF 2007 writer
DXF_VERSION = "R2007"  # AutoCAD 2007 (AC1021); the CNC software needs this version


def dxf_doc(items):
    """items: list of (part, dx, dy, copy_label) placed parts + extra info lines/texts"""
    doc = ezdxf.new(DXF_VERSION, setup=False, units=units.MM)
    doc.header["$MEASUREMENT"] = 1  # metric
    doc.header["$INSBASE"] = (0, 0, 0)
    doc.linetypes.add("DASHED", pattern=[6.0, 4.0, -2.0], description="__ __ __")
    for name, col in LAYERS.items():
        doc.layers.add(name, color=col, linetype="CONTINUOUS")
    msp = doc.modelspace()

    def line(layer, ax, ay, bx, by, dashed):
        attr = {"layer": layer}
        if dashed:
            attr["linetype"] = "DASHED"
        msp.add_line((ax, ay), (bx, by), dxfattribs=attr)

    for part, dx, dy in items["parts"]:
        for layer, pts in part.polys:
            msp.add_lwpolyline([(x + dx, y + dy, b) for x, y, b in pts], format="xyb",
                               close=True, dxfattribs={"layer": layer})
        for layer, x, y, d in part.circles:
            msp.add_circle((x + dx, y + dy), d / 2, dxfattribs={"layer": layer})
        for layer, x0, y0, x1, y1, dashed in part.lines:
            line(layer, x0 + dx, y0 + dy, x1 + dx, y1 + dy, dashed)
        for x, y, h, s in part.texts:
            msp.add_text(s, height=h, dxfattribs={"layer": L_INFO, "insert": (x + dx, y + dy)})
    for x0, y0, x1, y1 in items.get("frame", []):
        for (ax, ay, bx, by) in ((x0, y0, x1, y0), (x1, y0, x1, y1), (x1, y1, x0, y1), (x0, y1, x0, y0)):
            line(L_INFO, ax, ay, bx, by, True)
    for x, y, h, s in items.get("texts", []):
        msp.add_text(s, height=h, dxfattribs={"layer": L_INFO, "insert": (x, y)})
    ext = bbox.extents(msp, fast=True)  # so CAM software opens zoomed to the part
    msp.dxf.extmin, msp.dxf.extmax = ext.extmin, ext.extmax
    doc.header["$EXTMIN"], doc.header["$EXTMAX"] = ext.extmin, ext.extmax  # ezdxf skips a (0,0,0) msp value
    msp.dxf.limmin, msp.dxf.limmax = ext.extmin.vec2, ext.extmax.vec2
    doc.set_modelspace_vport(height=max(ext.size.y, ext.size.x / 1.6) * 1.1, center=ext.center.vec2)
    return doc


# ================================================================ SVG preview
def svg_doc(items, W, H, title, dims=True):
    m = 40.0
    s = []
    s.append(f'<svg xmlns="http://www.w3.org/2000/svg" width="{(W + 2 * m) * 2:.0f}" '
             f'height="{(H + 2 * m + 40) * 2:.0f}" viewBox="{-m} {-m - 20} {W + 2 * m} {H + 2 * m + 40}" '
             f'font-family="DejaVu Sans, Arial, sans-serif">')
    s.append(f'<rect x="{-m}" y="{-m - 20}" width="{W + 2 * m}" height="{H + 2 * m + 40}" fill="#fff"/>')
    t1, _, t2 = title.partition("  |  ")
    fs = min(9.0, (W + 2 * m) / max(len(t1), 1) * 1.6)
    s.append(f'<text x="{-m + 4}" y="{-m - 6}" font-size="{fs:.2f}" font-weight="bold">{escape(t1)}</text>')
    for i, ln in enumerate(t2.split("  |  rev")):
        ln = ln if i == 0 else "rev" + ln
        s.append(f'<text x="{-m + 4}" y="{-m + 4 + i * fs * 0.75:.2f}" font-size="{fs * 0.55:.2f}">{escape(ln)}</text>')

    def Y(y):
        return H - y

    for part, dx, dy in items["parts"]:
        fill = "#e9dcc4" if part.material == "MDF" else "#dfe4ea"
        for i, (layer, pts) in enumerate(part.polys):
            d = ""
            n = len(pts)
            for k in range(n):
                x, y, _ = pts[k]
                if k == 0:
                    d += f"M{x + dx:.3f},{Y(y + dy):.3f} "
                b = pts[k][2]
                nx, ny, _ = pts[(k + 1) % n]
                if b:
                    r = math.hypot(nx - x, ny - y) / 2
                    d += f"A{r:.3f},{r:.3f} 0 0 0 {nx + dx:.3f},{Y(ny + dy):.3f} "
                else:
                    d += f"L{nx + dx:.3f},{Y(ny + dy):.3f} "
            d += "Z"
            f = fill if i == 0 else "#fff"
            s.append(f'<path d="{d}" fill="{f}" stroke="{SVG_COL[layer]}" stroke-width="0.8"/>')
        for layer, x, y, dd in part.circles:
            s.append(f'<circle cx="{x + dx:.3f}" cy="{Y(y + dy):.3f}" r="{dd / 2:.3f}" fill="#fff" '
                     f'stroke="{SVG_COL[layer]}" stroke-width="0.6"/>')
            if layer == L_CSK:
                s.append(f'<circle cx="{x + dx:.3f}" cy="{Y(y + dy):.3f}" r="3.75" fill="none" '
                         f'stroke="{SVG_COL[layer]}" stroke-width="0.3"/>')
        for layer, x0, y0, x1, y1, dashed in part.lines:
            s.append(f'<line x1="{x0 + dx:.3f}" y1="{Y(y0 + dy):.3f}" x2="{x1 + dx:.3f}" y2="{Y(y1 + dy):.3f}" '
                     f'stroke="{SVG_COL[layer]}" stroke-width="0.4"{" stroke-dasharray=\"3 1.5\"" if dashed else ""}/>')
        for x, y, h, t in part.texts:
            s.append(f'<text x="{x + dx:.2f}" y="{Y(y + dy):.2f}" font-size="{h * 1.1:.2f}" fill="#555">{escape(t)}</text>')
        if dims:
            # overall size + hole coordinate callouts
            s.append(f'<text x="{dx + part.w / 2:.1f}" y="{Y(dy) + 14:.1f}" font-size="7" text-anchor="middle" '
                     f'font-weight="bold">{part.w:g}</text>')
            s.append(f'<text x="{dx - 6:.1f}" y="{Y(dy + part.h / 2):.1f}" font-size="7" text-anchor="middle" '
                     f'font-weight="bold" transform="rotate(-90 {dx - 6:.1f} {Y(dy + part.h / 2):.1f})">{part.h:g}</text>')
            for layer, x, y, dd in part.circles:
                s.append(f'<text x="{x + dx + dd / 2 + 1.5:.2f}" y="{Y(y + dy) - 1.5:.2f}" font-size="3.6" '
                         f'fill="{SVG_COL[layer]}">({x:g}, {y:g})</text>')
            for layer, pts in part.polys[1:]:
                xs = [p[0] for p in pts]
                ys = [p[1] for p in pts]
                r = (max(xs) - min(xs)) / 2
                s.append(f'<text x="{dx + max(xs) + 2:.2f}" y="{Y(dy + (min(ys) + max(ys)) / 2):.2f}" font-size="3.6" '
                         f'fill="{SVG_COL[layer]}">x {min(xs):g}-{max(xs):g}, y {min(ys) - r:g}-{max(ys) + r:g}</text>')
    for x, y, h, t in items.get("texts", []):
        s.append(f'<text x="{x:.2f}" y="{Y(y):.2f}" font-size="{h * 1.1:.2f}" fill="#555">{escape(t)}</text>')
    for x0, y0, x1, y1 in items.get("frame", []):
        s.append(f'<rect x="{x0}" y="{Y(y1)}" width="{x1 - x0}" height="{y1 - y0}" fill="none" '
                 f'stroke="#888" stroke-width="0.6" stroke-dasharray="6 3"/>')
    # legend
    fsl = 4.0
    ly = H + 30
    lx = -m + 4
    for layer, col in SVG_COL.items():
        wl = 6 + len(layer) * fsl * 0.6 + 6
        if lx + wl > W + m:
            lx, ly = -m + 4, ly + fsl + 3
        s.append(f'<rect x="{lx:.1f}" y="{ly - fsl:.1f}" width="{fsl}" height="{fsl}" fill="none" stroke="{col}" stroke-width="0.8"/>')
        s.append(f'<text x="{lx + fsl + 2:.1f}" y="{ly:.1f}" font-size="{fsl}" fill="{col}">{layer}</text>')
        lx += wl
    s.append("</svg>")
    return "\n".join(s) + "\n"


# ================================================================ write
def main():
    DXF_DIR.mkdir(exist_ok=True)
    SVG_DIR.mkdir(exist_ok=True)
    files = {"P1": "P1_base", "P2": "P2_rear_panel", "P3": "P3_divider_x2",
             "B1": "B1_battery_stop", "M1": "M1_mppt_plate_alu3", "M2": "M2_orion_plate_alu3"}
    for p in parts:
        stem = files[p.pid]
        items = {"parts": [(p, 0.0, 0.0)]}
        dxf_doc(items).saveas(DXF_DIR / f"{stem}.dxf")
        title = f"{p.pid}  {p.name}  |  {p.w:g} x {p.h:g} x {p.thk:g} mm {p.material}  |  qty {p.qty}  |  {REV}"
        (SVG_DIR / f"{stem}.svg").write_text(svg_doc(items, p.w, p.h, title))

    # nested MDF sheet: P2, P3, P3 on row 1; P1 + B1 on row 2. 15 mm gaps and margins.
    G = 15.0
    P = {p.pid: p for p in parts}
    place = [(P["P2"], G, G), (P["P3"], G + 429.8 + G, G), (P["P3"], G + 429.8 + G + 200 + G, G),
             (P["P1"], G, G + REAR_H + G), (P["B1"], G + 429.8 + G, G + REAR_H + G)]
    sw = G + 429.8 + G + 200 + G + 200 + G
    sh = G + REAR_H + G + BASE_D + G
    sw, sh = math.ceil(sw), math.ceil(sh)
    items = {"parts": place, "frame": [(0, 0, sw, sh)],
             "texts": [(G + 429.8 + G, G + REAR_H + G + 40, 7, f"TUCSON box - all MDF 20 mm parts, min. blank {sw} x {sh} mm"),
                       (G + 429.8 + G, G + REAR_H + G + 30, 5, "15 mm between parts; add tabs/onion skin; dashed frame = blank, not cut")]}
    dxf_doc(items).saveas(DXF_DIR / "TUCSON_MDF20_nest.dxf")
    (SVG_DIR / "TUCSON_MDF20_nest.svg").write_text(
        svg_doc(items, sw, sh, f"Nested MDF 20 mm sheet  |  min. blank {sw} x {sh} mm  |  {REV}", dims=False))

    with open(HERE / "parts.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["ID", "Part", "Qty", "Length X mm", "Width Y mm", "Thickness mm", "Material",
                    "Inner cuts", "Holes", "DXF"])
        for p in parts:
            holes = {}
            for layer, *_ in p.circles:
                holes[layer] = holes.get(layer, 0) + 1
            w.writerow([p.pid, p.name, p.qty, f"{p.w:g}", f"{p.h:g}", f"{p.thk:g}", p.material,
                        len(p.polys) - 1, "; ".join(f"{n}x {k}" for k, n in holes.items()) or "-",
                        f"dxf/{files[p.pid]}.dxf"])
    print(f"written: {len(parts)} parts + nest {sw} x {sh} mm -> {HERE}")


if __name__ == "__main__":
    main()
