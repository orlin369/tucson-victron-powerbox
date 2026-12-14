#!/usr/bin/env python3
"""Generate mechanical/tucson_cut_list.pdf (A4 landscape, 3 pages) for the TUCSON power box enclosure.

All dimensions come from mechanical/Tucson.FCStd (38.0 L). Edit the constants below after a model
change and re-run:  python3 mechanical/tucson_cut_list.py
Needs pycairo; the 3D reference picture is mechanical/renders/views/iso-front-left.png.
"""
import math
from pathlib import Path

import cairo

HERE = Path(__file__).resolve().parent
OUT = HERE / "tucson_cut_list.pdf"
REF_IMG = HERE / "renders" / "views" / "iso-front-left.png"

# ------------------------------------------------------------------ model data (mm)
BOX = (429.8, 220.0, 401.9)
T = 20.0                       # board thickness
BASE = (429.8, 220.0)          # P1  x * y
REAR = (429.8, 381.9)          # P2  x * height
DIV = (200.0, 381.9)           # P3  y (depth) * height, qty 2
BAY_L, BAY_C, BAY_R = 92.3, 205.2, 92.3
BATTEN = (205.2, 20.0)         # B1 battery front stop, cut from the same 20 mm MDF
MAT = "20.0 mm MDF (\u041c\u0414\u0424)"
DIV_X = (102.3, 327.5)         # divider centre lines on the base
# identical upright slot in both dividers (stadium, R12.5, 2x O25 c-c 11)
SLOT_Y = (170.0, 195.0)        # from the front edge
SLOT_H = (238.0, 274.0)        # from the bottom edge of the divider
# Confirmat 7x50
CF_BASE_REAR_X = (46.15, 140.0, 289.8, 383.65)   # base -> P2, at y = 210
CF_BASE_DIV_Y = (65.0, 155.0)                     # base -> P3 / P4, at x = 102.3 / 327.5
CF_REAR_DIV_H = (65.0, 190.0, 315.0)              # P2 -> P3 / P4, height from P2 bottom edge
DIN_REF = (114.3, 246.0, 306.9, 341.9)            # TS35 rail on P2 inner face: x0 x1 h0 h1
# references on the divider faces (y from front, height from divider bottom)
M2_REF = (19.4, 150.5, 199.6, 356.9)   # Orion plate on P3 (right position) outer face
M1_REF = (15.5, 154.5, 60.0, 178.6)    # MPPT plate on P3 (right position) outer face
INV_REF = (4.0, 165.3, 60.0, 317.4)    # inverter on P3 (left position) outer face
M1 = (139.0, 118.6)
M2 = (131.1, 157.3)
REV = "38L (identical dividers + mounting)"

# ------------------------------------------------------------------ style
W, H = 841.89, 595.28
BLUE = (0.0, 0.33, 0.65)
GREEN = (0.10, 0.55, 0.25)
RED = (0.80, 0.13, 0.13)
GREY = (0.42, 0.42, 0.42)
DARK = (0.12, 0.12, 0.12)
WOOD = (0.87, 0.78, 0.63)
WOOD_D = (0.79, 0.69, 0.53)
WOOD_E = (0.45, 0.33, 0.20)
ALU = (0.85, 0.88, 0.91)
ALU_E = (0.33, 0.40, 0.47)
PANEL_BG = (0.955, 0.955, 0.96)
FONT = "DejaVu Sans"


class Page:
    def __init__(self, ctx):
        self.c = ctx

    # basic drawing helpers --------------------------------------------------------------
    def rect(self, x, y, w, h, fill=None, stroke=None, lw=0.8, dash=None):
        c = self.c
        c.rectangle(x, y, w, h)
        if fill:
            c.set_source_rgb(*fill)
            c.fill_preserve() if stroke else c.fill()
        if stroke:
            c.set_source_rgb(*stroke)
            c.set_line_width(lw)
            c.set_dash(dash or [])
            c.stroke()
            c.set_dash([])

    def line(self, x0, y0, x1, y1, col=DARK, lw=0.6, dash=None):
        c = self.c
        c.set_source_rgb(*col)
        c.set_line_width(lw)
        c.set_dash(dash or [])
        c.move_to(x0, y0)
        c.line_to(x1, y1)
        c.stroke()
        c.set_dash([])

    def text(self, x, y, s, size=7.0, col=DARK, bold=False, align="l", rot=0.0):
        c = self.c
        c.save()
        c.select_font_face(FONT, cairo.FONT_SLANT_NORMAL,
                           cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
        c.set_font_size(size)
        c.set_source_rgb(*col)
        ext = c.text_extents(s)
        c.translate(x, y)
        c.rotate(math.radians(rot))
        dx = {"l": 0, "c": -ext.x_advance / 2, "r": -ext.x_advance}[align]
        c.move_to(dx, 0)
        c.show_text(s)
        c.restore()

    def arrow(self, x, y, ang, col, size=3.2):
        c = self.c
        c.set_source_rgb(*col)
        c.move_to(x, y)
        c.line_to(x - size * math.cos(ang - 0.35), y - size * math.sin(ang - 0.35))
        c.line_to(x - size * math.cos(ang + 0.35), y - size * math.sin(ang + 0.35))
        c.close_path()
        c.fill()

    def hdim(self, x0, x1, y, label, col=DARK, ext_from=None, size=6.5):
        """horizontal dimension line at y; ext_from = y of the feature (extension lines)"""
        if ext_from is not None:
            for x in (x0, x1):
                self.line(x, ext_from, x, y + (3 if y > ext_from else -3), col=GREY, lw=0.3)
        self.line(x0, y, x1, y, col=col, lw=0.5)
        self.arrow(x0, y, math.pi, col)
        self.arrow(x1, y, 0, col)
        self.text((x0 + x1) / 2, y - 3, label, size, col, bold=True, align="c")

    def vdim(self, x, y0, y1, label, col=DARK, ext_from=None, size=6.5):
        if ext_from is not None:
            for y in (y0, y1):
                self.line(ext_from, y, x + (3 if x > ext_from else -3), y, col=GREY, lw=0.3)
        self.line(x, y0, x, y1, col=col, lw=0.5)
        self.arrow(x, y0, -math.pi / 2, col)
        self.arrow(x, y1, math.pi / 2, col)
        self.text(x - 3, (y0 + y1) / 2, label, size, col, bold=True, align="c", rot=-90)

    def cross(self, x, y, col=BLUE, r=3.0):
        c = self.c
        c.set_source_rgb(*col)
        c.set_line_width(0.5)
        c.new_path()
        c.arc(x, y, r * 0.7, 0, 2 * math.pi)
        c.stroke()
        self.line(x - r, y, x + r, y, col=col, lw=0.5)
        self.line(x, y - r, x, y + r, col=col, lw=0.5)

    def stadium(self, cx, cy, w, h, fill=(1, 1, 1), stroke=RED, lw=1.0):
        """upright stadium: w wide, h tall (page units)"""
        c = self.c
        r = w / 2
        a = h / 2 - r
        c.new_path()
        c.arc(cx, cy - a, r, math.pi, 0)
        c.line_to(cx + r, cy + a)
        c.arc(cx, cy + a, r, 0, math.pi)
        c.close_path()
        c.set_source_rgb(*fill)
        c.fill_preserve()
        c.set_source_rgb(*stroke)
        c.set_line_width(lw)
        c.stroke()

    def table(self, x, y, cols, rows, header_col=BLUE, rh=16.0, size=6.6):
        tw = sum(w for _, w in cols)
        self.rect(x, y, tw, rh, fill=(0.91, 0.94, 0.99), stroke=(0.80, 0.84, 0.90), lw=0.5)
        cx = x
        for name, w in cols:
            self.text(cx + 5, y + rh * 0.66, name, size, header_col, bold=True)
            cx += w
        for i, row in enumerate(rows):
            ry = y + rh * (i + 1)
            self.rect(x, ry, tw, rh, fill=(1, 1, 1) if i % 2 == 0 else (0.985, 0.985, 0.985),
                      stroke=(0.86, 0.86, 0.86), lw=0.4)
            cx = x
            for j, ((name, w), cell) in enumerate(zip(cols, row)):
                bold = j == 0 or name.startswith("Cut")
                self.text(cx + 5, ry + rh * 0.66, cell, size, DARK, bold=bold)
                cx += w
        return y + rh * (len(rows) + 1)

    # page frame ---------------------------------------------------------------------------
    def frame(self, n, subtitle):
        self.rect(28, 28, W - 56, H - 56, fill=(1, 1, 1), stroke=(0.80, 0.80, 0.80), lw=0.8)
        self.rect(28, 28, W - 56, 46, fill=PANEL_BG, stroke=(0.80, 0.80, 0.80), lw=0.8)
        self.text(40, 50, "TUCSON — Victron Power Box  |  Enclosure Cut List & CNC Drawings", 11.5, DARK, bold=True)
        self.text(40, 64, subtitle, 7, GREY)
        self.text(W - 40, 50, f"Page {n} / 3", 9.5, BLUE, bold=True, align="r")
        self.text(W - 40, 64, "Units: mm  |  CAD: mechanical/Tucson.FCStd (38.0 L)", 7, GREY, align="r")
        self.line(28, H - 56, W - 28, H - 56, col=(0.80, 0.80, 0.80), lw=0.8)
        self.text(40, H - 40, f"Overall Box: {BOX[0]} × {BOX[1]} × {BOX[2]} mm  |  ALL wooden parts: {MAT}  |  "
                  "Al Plates: 3.0 mm Sheet  |  Tolerance: ±0.5 mm", 6.6, GREY)
        self.text(W - 40, H - 40, f"Rev: {REV}", 6.6, GREY, bold=True, align="r")


# ======================================================================== page 1
def page1(p):
    p.frame(1, "Master Cut List, Material Specification, Edge Banding & Assembly Reference")
    x0 = 40
    p.text(x0, 96, f"1. WOODEN PARTS — ALL {MAT}  [WOOD SHOP / CNC]", 8.5, BLUE, bold=True)
    cols = [("ID", 28), ("Panel Name", 128), ("Qty", 26), ("Cut Size (mm)", 82), ("Thk", 32), ("CNC Machining", 110), ("Edge Band (Кант)", 74)]
    y = p.table(x0, 104, cols, [
        ["P1", "Base (Основа)", "1", f"{BASE[0]} × {BASE[1]}", "20.0", "None (solid)", "Front + L + R"],
        ["P2", "Rear Panel (Заден панел)", "1", f"{REAR[0]} × {REAR[1]}", "20.0", "None (solid)", "Top + L + R"],
        ["P3", "Divider (Преграда) — L & R", "2", f"{DIV[0]} × {DIV[1]}", "20.0", "Slot 25×36 (R12.5), p.3", "Front + Top"],
        ["B1", "Battery stop batten (Летва)", "1", f"{BATTEN[0]} × {BATTEN[1]}", "20.0", "None (strip of the MDF)", "Seal / paint"],
    ])
    area = (BASE[0] * BASE[1] + REAR[0] * REAR[1] + 2 * DIV[0] * DIV[1] + BATTEN[0] * BATTEN[1]) / 1e6
    p.text(x0, y + 12, f"Total net wood area: {area:.3f} m²  (P1, P2, 2× P3, B1 \u2014 all 20 mm MDF)   |   Recommended saw sheet: ~900 × 650 mm (incl. kerf & trim)", 6.6, GREY)
    p.text(x0, y + 34, "2. ALUMINIUM PLATES — 3.0 mm Smooth Aluminium Sheet  [METAL — NOT WOOD]", 8.5, ALU_E, bold=True)
    cols2 = [("ID", 28), ("Plate Name", 128), ("Qty", 26), ("Cut Size (mm)", 82), ("Thk", 32), ("Finish & Mounting", 184)]
    y2 = p.table(x0, y + 42, cols2, [
        ["M1", "MPPT Backplate (A4)", "1", f"{M1[0]} × {M1[1]}", "3.0", "Deburr; right-hand P3, 4× countersunk 3.5×16"],
        ["M2", "Orion XS Backplate (A3)", "1", f"{M2[0]} × {M2[1]}", "3.0", "Deburr; right-hand P3, 4× countersunk 3.5×16"],
    ])
    al = (M1[0] * M1[1] + M2[0] * M2[1]) / 1e6
    p.text(x0, y2 + 12, f"Total net aluminium area: {al:.3f} m²  (fits inside a single 300 × 200 × 3.0 mm blank)", 6.6, GREY)

    # notes box
    ny = y2 + 26
    p.rect(x0, ny, 480, 172, fill=PANEL_BG, stroke=(0.82, 0.82, 0.82), lw=0.6)
    p.text(x0 + 9, ny + 16, "WORKSHOP & CNC MACHINING NOTES (READ BEFORE CUTTING)", 8, DARK, bold=True)
    notes = [
        ("1. MATERIAL: ALL wooden parts are 20.0 mm MDF (МДФ) \u2014 P1, P2, both P3 and the B1 batten. Every dimension",
         "   assumes 20 mm: do NOT substitute 18/19 mm board (bays and heights would change). Moisture-resistant MDF preferred."),
        ("2. EDGES (Кант): sizes are FINISHED sizes (incl. 0.8–1.0 mm ABS banding if applied). Seal/paint all MDF edges.",
         "   Band only the exposed edges listed above; leave butt-joint mating edges unbanded for square assembly."),
        ("3. DIVIDERS ARE ONE PART (qty 2): identical upright slot 25 × 36 mm, 5.0 mm rear web (Page 3).",
         "   Cut both the same; either face can point outwards. Mill with Ø8–10 mm bit; line the slot with rubber edge trim."),
        ("4. ROUNDING: 429.8 → 430.0 mm and 381.9 → 382.0 mm are acceptable (±0.5 mm) if P1 & P2 match identically,",
         "   and P2 and both P3 have the exact same height (381.9 / 382.0 mm)."),
        ("5. ASSEMBLY: butt-joint + wood glue, 14 × Confirmat 7 × 50 mm (24 pcs ordered), pre-drilled with a Confirmat step bit (Page 2).",
         "   Device screws, battery batten/strap and D-rings: drill on assembly (see 3D model, group “Mounting”)."),
    ]
    yy = ny + 32
    for a, b in notes:
        p.text(x0 + 9, yy, a, 6.6, DARK)
        p.text(x0 + 9, yy + 11, b, 6.6, GREY)
        yy += 27

    # 3D reference
    rx, ry, rw, rh = 552, 88, 250, 254
    p.rect(rx, ry, rw, rh, fill=(1, 1, 1), stroke=(0.82, 0.82, 0.82), lw=0.6)
    p.text(rx + 9, ry + 16, "3D ASSEMBLY REFERENCE (38.0 L)", 8, BLUE, bold=True)
    if REF_IMG.exists():
        img = cairo.ImageSurface.create_from_png(str(REF_IMG))
        iw, ih = img.get_width(), img.get_height()
        # crop the white margin of the 1600x1200 render: keep the central 66 % x 84 %
        cw, ch = iw * 0.62, ih * 0.84
        sc = min((rw - 16) / cw, (rh - 44) / ch)
        c = p.c
        c.save()
        c.rectangle(rx + 8, ry + 24, rw - 16, rh - 44)
        c.clip()
        c.translate(rx + rw / 2 - cw * sc / 2, ry + 24 + (rh - 44) / 2 - ch * sc / 2)
        c.scale(sc, sc)
        c.set_source_surface(img, -(iw - cw) / 2, -(ih - ch) / 2)
        c.paint()
        c.restore()
    p.text(rx + rw / 2, ry + rh - 8, "Left: Inverter A2  |  Centre: Battery G1, F1–F5, K1, S1  |  Right: Orion, MPPT, BMS, W2/W3",
           5.0, GREY, align="c")

    # nesting
    nx, ny2, nw, nh = 552, 352, 250, 186
    p.rect(nx, ny2, nw, nh, fill=(1, 1, 1), stroke=(0.82, 0.82, 0.82), lw=0.6)
    p.text(nx + 9, ny2 + 16, "SUGGESTED NESTING (20 mm MDF)", 8, BLUE, bold=True)
    s = 0.245
    ox, oy = nx + 14, ny2 + 26
    sw = (REAR[0] + 2 * DIV[0]) * s + 8
    sh = (REAR[1] + BASE[1]) * s + 6
    p.rect(ox - 2, oy - 2, sw, sh, stroke=GREY, lw=0.5, dash=[3, 2])
    def board(x, y, w, h, name, size):
        p.rect(x, y, w * s, h * s, fill=WOOD, stroke=WOOD_E, lw=0.6)
        p.text(x + w * s / 2, y + h * s / 2 - 2, name, 6.4, DARK, bold=True, align="c")
        p.text(x + w * s / 2, y + h * s / 2 + 8, size, 5.6, GREY, align="c")
    board(ox, oy, REAR[0], REAR[1], "P2 Rear", "429.8×381.9")
    board(ox + REAR[0] * s + 2, oy, DIV[0], DIV[1], "P3", "200×382")
    board(ox + (REAR[0] + DIV[0]) * s + 4, oy, DIV[0], DIV[1], "P3", "200×382")
    board(ox, oy + REAR[1] * s + 2, BASE[0], BASE[1], "P1 Base", "429.8×220.0")
    p.rect(ox + BASE[0] * s + 4, oy + REAR[1] * s + 2, BATTEN[0] * s, BATTEN[1] * s, fill=WOOD, stroke=WOOD_E, lw=0.6)
    p.text(ox + BASE[0] * s + 4 + BATTEN[0] * s / 2, oy + REAR[1] * s + 2 + BATTEN[1] * s + 8, "B1 batten 205.2×20", 5.4, GREY, align="c")
    p.text(ox + (REAR[0] + 2 * DIV[0]) * s / 2 + REAR[0] * s / 2 + 4, oy + REAR[1] * s + 2 + BASE[1] * s / 2 + 2,
           "Offcut", 5.8, GREY, align="c")


# ======================================================================== page 2
def page2(p):
    p.frame(2, "2D Workshop Drawings — P1 Base & P2 Rear Panel (20.0 mm MDF)")
    # ---- P1 base, top view: page x right = model x, page y down = model -y (front at bottom)
    s = 0.80
    bx, by = 76, 200
    p.text(70, 108, "P1 — BASE (Основа)   |   Qty: 1   |   20.0 mm MDF", 9, BLUE, bold=True)
    p.text(70, 120, "Top view (looking down). Dashed zones = mating panels sitting ON TOP of Base.", 6.4, GREY)
    bw, bh = BASE[0] * s, BASE[1] * s
    p.rect(bx, by, bw, bh, fill=WOOD, stroke=WOOD_E, lw=1.0)
    p.rect(bx, by, bw, T * s, fill=WOOD_D, stroke=WOOD_E, lw=0.5, dash=[3, 2])
    p.text(bx + bw / 2, by + T * s / 2 + 2.5, "P2 Rear Panel (20 mm)", 5.8, WOOD_E, bold=True, align="c")
    for xc in DIV_X:
        p.rect(bx + (xc - T / 2) * s, by + T * s, T * s, (BASE[1] - T) * s, fill=WOOD_D, stroke=WOOD_E, lw=0.5, dash=[3, 2])
        p.text(bx + xc * s + 2, by + bh / 2, "P3 (20)", 5.6, WOOD_E, bold=True, align="c", rot=-90)
    p.text(bx + BAY_L / 2 * s, by + bh / 2 + 10, "Left bay", 6.2, DARK, align="c")
    p.text(bx + (DIV_X[0] + T / 2 + BAY_C / 2) * s, by + bh / 2 + 10, f"Battery bay ({BAY_C} mm)", 6.4, DARK, bold=True, align="c")
    p.text(bx + (BASE[0] - BAY_R / 2) * s, by + bh / 2 + 10, "Right bay", 6.2, DARK, align="c")
    for x in CF_BASE_REAR_X:
        p.cross(bx + x * s, by + (BASE[1] - 210) * s)
    for xc in DIV_X:
        for y in CF_BASE_DIV_Y:
            p.cross(bx + xc * s, by + (BASE[1] - y) * s)
    p.text(bx + bw / 2, by - 6, "REAR EDGE (Y = 220)", 6, GREY, bold=True, align="c")
    p.text(bx + bw / 2, by + bh + 10, "FRONT EDGE (Y = 0)  [EDGE BAND / КАНТ]", 6, GREEN, bold=True, align="c")
    p.hdim(bx, bx + bw, by - 22, f"{BASE[0]}", ext_from=by)
    p.vdim(bx - 18, by, by + bh, f"{BASE[1]}", ext_from=bx)
    p.vdim(bx + bw + 18, by + T * s, by + bh, "200.0", ext_from=bx + bw)
    p.vdim(bx + bw + 18, by, by + T * s, "", ext_from=bx + bw)
    p.text(bx + bw + 30, by + T * s / 2 + 2, "20", 6.2, DARK, bold=True)
    yd = by + bh + 26
    p.hdim(bx, bx + BAY_L * s, yd, f"{BAY_L}", ext_from=by + bh)
    p.hdim(bx + (BAY_L + T) * s, bx + (BAY_L + T + BAY_C) * s, yd, f"{BAY_C}", ext_from=by + bh)
    p.hdim(bx + bw - BAY_R * s, bx + bw, yd, f"{BAY_R}", ext_from=by + bh)
    # Confirmat position dims (from the left edge) under the base
    yd2 = yd + 22
    p.text(bx, yd2 + 18, "Confirmat 7×50 from below, centres (from left edge / front edge):", 6.6, DARK, bold=True)
    p.text(bx, yd2 + 30, "into P2 at Y = 210:  X = " + ",  ".join(f"{x:g}" for x in CF_BASE_REAR_X) + "  (4×)", 6.4, DARK)
    p.text(bx, yd2 + 41, f"into P3 (left) X = {DIV_X[0]} and P3 (right) X = {DIV_X[1]}:  Y = "
           + ",  ".join(f"{y:g}" for y in CF_BASE_DIV_Y) + "  (2× each)", 6.4, DARK)
    p.text(bx, yd2 + 55, "Edge banding (Кант): Front (429.8) + Left & Right (220.0).", 6.4, GREEN)

    # ---- P2 rear panel, inner face view
    s2 = 0.74
    rx, ry = 478, 160
    rw, rh = REAR[0] * s2, REAR[1] * s2
    p.text(rx, 108, "P2 — REAR PANEL (Заден панел)   |   Qty: 1   |   20.0 mm MDF", 9, BLUE, bold=True)
    p.text(rx, 120, "Inner face view (sits ON TOP of Base). Dashed = both P3 dividers & DIN rail zone.", 6.4, GREY)
    p.rect(rx, ry, rw, rh, fill=WOOD, stroke=WOOD_E, lw=1.0)
    for xc in DIV_X:
        p.rect(rx + (xc - T / 2) * s2, ry, T * s2, rh, fill=WOOD_D, stroke=WOOD_E, lw=0.5, dash=[3, 2])
        for h in CF_REAR_DIV_H:
            p.cross(rx + xc * s2, ry + rh - h * s2)
    x0, x1, h0, h1 = DIN_REF
    p.rect(rx + x0 * s2, ry + rh - h1 * s2, (x1 - x0) * s2, (h1 - h0) * s2, fill=(0.91, 0.95, 1.0), stroke=BLUE, lw=0.6, dash=[3, 2])
    p.text(rx + (x0 + x1) / 2 * s2, ry + rh - (h0 + h1) / 2 * s2 + 2, "TS35 DIN Rail (ref)", 5.6, BLUE, bold=True, align="c")
    p.text(rx + rw / 2, ry - 6, "TOP EDGE [EDGE BAND / КАНТ]", 6, GREEN, bold=True, align="c")
    p.text(rx + rw / 2, ry + rh + 9, "BOTTOM EDGE (mates flush onto P1 Base)", 5.8, GREY, align="c")
    p.hdim(rx, rx + rw, ry - 18, f"{REAR[0]}", ext_from=ry)
    p.vdim(rx + rw + 16, ry, ry + rh, f"{REAR[1]}", ext_from=rx + rw)
    yd = ry + rh + 22
    p.hdim(rx, rx + BAY_L * s2, yd, f"{BAY_L}", ext_from=ry + rh)
    p.hdim(rx + (BAY_L + T) * s2, rx + (BAY_L + T + BAY_C) * s2, yd, f"{BAY_C}", ext_from=ry + rh)
    p.hdim(rx + rw - BAY_R * s2, rx + rw, yd, f"{BAY_R}", ext_from=ry + rh)
    p.text(rx, yd + 22, "Confirmat 7×50 from the rear face into both P3 edges (X = 102.3 / 327.5):", 6.6, DARK, bold=True)
    p.text(rx, yd + 34, "heights from bottom edge  " + ",  ".join(f"{h:g}" for h in CF_REAR_DIV_H) + "  (3× each, clear of the slot 238–274).", 6.4, DARK)
    p.text(rx, yd + 48, "Edge banding (Кант): Top (429.8) + Left & Right (381.9).", 6.4, GREEN)


# ======================================================================== page 3
def divider(p, ox, oy, s, title, sub, refs=(), slot_dims=True):
    dw, dh = DIV[0] * s, DIV[1] * s
    p.text(ox - 30, oy - 54, title, 9, BLUE, bold=True)
    p.text(ox - 30, oy - 42, sub, 6.4, GREY)
    p.rect(ox, oy, dw, dh, fill=WOOD, stroke=WOOD_E, lw=1.0)
    for (y0, y1, h0, h1), name, col in refs:
        p.rect(ox + y0 * s, oy + dh - h1 * s, (y1 - y0) * s, (h1 - h0) * s, fill=col, stroke=GREY, lw=0.6, dash=[3, 2])
        p.text(ox + (y0 + y1) / 2 * s, oy + dh - (h0 + h1) / 2 * s + 2, name, 5.4, GREY, align="c")
    sy0, sy1 = SLOT_Y
    sh0, sh1 = SLOT_H
    cx = ox + (sy0 + sy1) / 2 * s
    cy = oy + dh - (sh0 + sh1) / 2 * s
    p.stadium(cx, cy, (sy1 - sy0) * s, (sh1 - sh0) * s)
    r = (sy1 - sy0) / 2
    a = (sh1 - sh0) / 2 - r
    for k in (-1, 1):
        p.cross(cx, cy + k * a * s, col=RED, r=2.2)
    p.text(ox + dw / 2, oy + 10, "TOP [Кант]", 5.8, GREEN, bold=True, align="c")
    p.text(ox + 9, oy + dh / 2, "FRONT EDGE (Y = 0)  [Кант]", 5.8, GREEN, bold=True, align="c", rot=-90)
    p.text(ox + dw - 5, oy + dh * 0.72, "REAR EDGE (mates P2)", 5.6, GREY, align="c", rot=-90)
    p.hdim(ox, ox + dw, oy - 14, f"{DIV[0]}", ext_from=oy)
    p.vdim(ox - 16, oy, oy + dh, f"{DIV[1]}", ext_from=ox)
    if slot_dims:
        xr = ox + dw + 14
        p.vdim(xr, oy, oy + dh - sh1 * s, f"{DIV[1] - sh1:.1f}", col=RED, ext_from=cx)
        p.vdim(xr, oy + dh - sh1 * s, oy + dh - sh0 * s, f"{sh1 - sh0:.1f}", col=RED, ext_from=cx)
        p.vdim(xr, oy + dh - sh0 * s, oy + dh, f"{sh0:.1f}", col=RED, ext_from=ox + dw)
        yb = oy + dh + 16
        p.hdim(ox, ox + sy0 * s, yb, f"{sy0:.1f}", col=RED, ext_from=cy)
        p.hdim(ox + sy0 * s, ox + sy1 * s, yb + 16, f"{sy1 - sy0:.1f}", col=RED, ext_from=cy)
        p.hdim(ox + sy1 * s, ox + dw, yb, f"{DIV[0] - sy1:.1f}", col=RED, ext_from=oy + dh)


def page3(p):
    p.frame(3, "CNC Slot Drawing — P3 Divider (qty 2, identical, 20.0 mm MDF) & Aluminium Plates (3.0 mm)")
    s = 0.80
    oy = 162
    divider(p, 92, oy, s, "P3 — DIVIDER (×2, identical part)",
            f"Qty: 2  |  {DIV[0]} × {DIV[1]} × 20.0 mm MDF  |  Slot 25 × 36 mm upright")
    divider(p, 400, oy, s, "AS INSTALLED (reference only)",
            "Outer faces: left P3 carries the inverter, right P3 the M1/M2 plates.",
            refs=[(M2_REF, "M2 Orion plate (right P3)", ALU), (M1_REF, "M1 MPPT plate (right P3)", ALU),
                  (INV_REF, "", None)], slot_dims=False)
    x0, x1, h0, h1 = INV_REF
    p.rect(400 + x0 * s, oy + DIV[1] * s - h1 * s, (x1 - x0) * s, (h1 - h0) * s, stroke=BLUE, lw=0.6, dash=[1.5, 2])
    p.text(400 + 4 + x0 * s, oy + DIV[1] * s - h1 * s + 9, "inverter A2 (left P3)", 5.4, BLUE)
    # slot callout
    by = 506
    p.rect(52, by, 300, 30, fill=(1, 0.96, 0.96), stroke=RED, lw=0.6)
    p.text(60, by + 12, "CNC SLOT (THROUGH), both dividers: 25.0 × 36.0 mm  (2× Ø25, c-c 11, R12.5)", 6.4, RED, bold=True)
    p.text(60, by + 24, f"centre Y = 182.5 from front  |  Z = 249.5 & 260.5 from bottom  |  rear web {DIV[0] - SLOT_Y[1]:.1f} mm", 6.0, DARK)
    p.rect(372, by, 230, 30, fill=PANEL_BG, stroke=(0.8, 0.8, 0.8), lw=0.6)
    p.text(380, by + 12, "Slot is upright so it clears the inverter (Y ≤ 165.3)", 6.0, DARK)
    p.text(380, by + 24, "and sits in the 30 mm rear cable channel.", 6.0, DARK)

    # aluminium column
    ax, ay, aw, ah = 622, 96, 182, 444
    p.rect(ax, ay, aw, ah, fill=(0.97, 0.975, 0.985), stroke=ALU_E, lw=0.8)
    p.rect(ax, ay, aw, 26, fill=ALU_E)
    p.text(ax + aw / 2, ay + 17, "ALUMINIUM 3.0 mm (NOT WOOD)", 7.5, (1, 1, 1), bold=True, align="c")
    s = 0.82
    for (w, h), name, top in ((M2, "M2 — Orion XS", ay + 58), (M1, "M1 — MPPT 100/20", ay + 250)):
        px = ax + aw / 2 - w * s / 2 + 8
        p.rect(px, top, w * s, h * s, fill=ALU, stroke=ALU_E, lw=1.0)
        p.text(px + w * s / 2, top + h * s / 2 - 2, name, 7, DARK, bold=True, align="c")
        p.text(px + w * s / 2, top + h * s / 2 + 9, "Qty: 1  |  3.0 mm Al", 5.8, GREY, align="c")
        p.hdim(px, px + w * s, top - 10, f"{w}", col=ALU_E, ext_from=top)
        p.vdim(px - 12, top, top + h * s, f"{h}", col=ALU_E, ext_from=px)
        for dx in (0.12, 0.88):
            for dy in (0.04, 0.96):
                p.cross(px + w * s * dx, top + h * s * dy, col=ALU_E, r=2)
    ty = ay + 372
    for i, (t, col, b) in enumerate((("Material: 3.0 mm smooth aluminium", DARK, True),
                                     ("Edges: deburr & slightly chamfer", GREY, False),
                                     ("Plate: 4× countersunk 3.5×16 in the", GREY, False),
                                     ("10 mm top/bottom margins (drill on assembly).", GREY, False),
                                     ("Orion: 4× 4×60 through body + plate.", GREY, False),
                                     ("MPPT: 4× 4×20 through ears + plate.", GREY, False))):
        p.text(ax + 10, ty + 11 * i, t, 6.2, col, bold=b)


def main():
    surf = cairo.PDFSurface(str(OUT), W, H)
    ctx = cairo.Context(surf)
    for fn in (page1, page2, page3):
        fn(Page(ctx))
        ctx.show_page()
    surf.finish()
    print(OUT)


if __name__ == "__main__":
    main()
