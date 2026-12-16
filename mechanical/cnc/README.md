# TUCSON power box: CNC files

These are the CNC files for the enclosure: 4 different MDF parts (5 pieces in all) and 2 aluminium plates. All dimensions are in **mm**. The geometry comes from `../Tucson.FCStd` (box 429.8 × 220 × 401.9 mm). The full drawings are in `../tucson_cut_list.pdf`.

## Files

| File | Part | Qty | Size (mm) | Material |
|---|---|---|---|---|
| `dxf/P1_base.dxf` | P1 Base | 1 | 429.8 × 220 | MDF 20 mm (МДФ) |
| `dxf/P2_rear_panel.dxf` | P2 Rear panel | 1 | 429.8 × 381.9 | MDF 20 mm |
| `dxf/P3_divider_x2.dxf` | P3 Divider (both are the same part) | **2** | 200 × 381.9 | MDF 20 mm |
| `dxf/B1_battery_stop.dxf` | B1 Battery front stop (batten) | 1 | 205.2 × 20 | MDF 20 mm |
| `dxf/TUCSON_MDF20_nest.dxf` | All 5 MDF pieces nested on one blank | – | blank **890 × 647** min. | MDF 20 mm |
| `dxf/M1_mppt_plate_alu3.dxf` | M1 MPPT plate | 1 | 139 × 118.6 | Aluminium 3 mm |
| `dxf/M2_orion_plate_alu3.dxf` | M2 Orion plate | 1 | 131.1 × 157.3 | Aluminium 3 mm |

There are also:
- `svg/`: a preview of every DXF, with hole coordinates. Open it in a browser.
- `parts.csv`: the part list.
- `make_cnc.py`: the script that generates all of the above. Run `python3 make_cnc.py`; it needs the `ezdxf` package (`pip install ezdxf`).

The DXF files are **AutoCAD 2007 (AC1021)**, the version our CNC machine's software needs. Units are mm (`$INSUNITS` = 4). In each file:
- the origin (0,0) is the lower-left corner of the part;
- outlines and the divider slot are closed polylines (LWPOLYLINE, arcs as bulges);
- holes are circles.

## Layers = operations

| Layer | Operation |
|---|---|
| `01_OUTLINE_CUT_THRU` | Outside profile cut, full 20 mm. Tool **outside** the line. Use tabs or an onion skin. |
| `02_INNER_CUT_THRU` | Divider slot 25 × 36, R12.5, through. Tool **inside** the line, Ø ≤ 10 mm. Cut it before the outline. |
| `03_DRILL_D5_THRU` | Ø5 through: pilot holes for the Confirmat screws. |
| `04_DRILL_D4.5_THRU` | Ø4.5 through: clearance holes for wood screws. |
| `05_DRILL_D3.8_THRU_CSK7.5` | Ø3.8 through, plus a 90° countersink to Ø7.5 on the face shown in the drawing (the outside face). |
| `09_INFO_NOT_CUT` | Text, the dashed edge-bore markers, the blank frame. **Do not machine.** |

Notes:
- Sizes are **finished sizes**, with no allowance for edge banding. Plan is to seal or paint the edges. If you apply ABS edge banding (кант), reduce the cut size on each banded edge by the band thickness.
- Use **20 mm** MDF. Do not substitute 18 or 19 mm: the box depth and the Confirmat positions depend on 20.
- The base and the rear panel have mirror-symmetric hole patterns, so either face can be up. The two dividers are identical and can be turned either way.
- MDF has no grain, so you can rotate parts freely when nesting.

## Holes that are NOT CNC (drill at assembly)

The Confirmat 7×50 screws (14 in total) go through the Ø5 pilot hole in the face part and into the edge of the mating part. At assembly:
1. Glue and clamp the parts square.
2. Run a Confirmat step drill through each Ø5 pilot. This opens the face hole to Ø7 plus a countersink, and bores Ø5 about 32 deep into the mating edge.
3. Drive the screw.

The previews show these edge bores as dashed lines.

| Face part → edge part | Pilot positions (from the part origin) |
|---|---|
| P1 Base → P2 bottom edge (4×) | x 46.15, 140, 289.8, 383.65; y 210 |
| P1 Base → P3 bottom edges (2× each) | x 102.3 and 327.5; y 65, 155 |
| P2 Rear → P3 rear edges (3× each) | x 102.3 and 327.5; y 65, 190, 315 |

Holes for the devices, D-rings, strap anchors and DIN rail are also drilled at assembly, using the 3D model's "Mounting" group. This keeps the two dividers identical.

## Aluminium plates

- **Material:** 3 mm aluminium. Deburr all edges and break the corners slightly.
- **Plate fixing:** the countersunk holes (layer 05) take 3.5×16 countersunk wood screws into Divider 2.
- **Device fixing:** the Ø4.5 holes (layer 04) take the MPPT or Orion screws. These go through the plate into the divider.
- **Machining:** if your router cannot mill aluminium, the same DXF works for a laser or waterjet cutter. You can also print the SVG at 1:1 and use it as a drilling template.
