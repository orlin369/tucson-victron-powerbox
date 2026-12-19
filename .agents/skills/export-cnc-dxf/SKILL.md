---
name: export-cnc-dxf
description: Regenerate the CNC files of the TUCSON box enclosure (per-part DXF + nested 20 mm MDF sheet, AutoCAD 2007 / AC1021, SVG previews, parts.csv) in mechanical/cnc/ with make_cnc.py, and verify them. Use whenever the user asks for CNC/DXF/cutting files, a different DXF version for a machine, a nesting change, or after a change to panel sizes, holes, the divider slot or the aluminium plates.
---

# CNC files: DXF 2007 + SVG previews + part list

```
python3 mechanical/cnc/make_cnc.py
python3 .agents/skills/export-cnc-dxf/scripts/check_dxf.py      # verify every DXF
```

Output (all in `mechanical/cnc/`):
- `dxf/P1_base.dxf`, `P2_rear_panel.dxf`, `P3_divider_x2.dxf`, `B1_battery_stop.dxf`
- `dxf/M1_mppt_plate_alu3.dxf`, `M2_orion_plate_alu3.dxf`
- `dxf/TUCSON_MDF20_nest.dxf`, with a blank of at least 890 × 647
- `svg/*.svg`
- `parts.csv`

The shop's instructions are in [mechanical/cnc/README.md](../../../mechanical/cnc/README.md):
layers = operations, holes drilled at assembly, Confirmat positions.

## Facts

- **DXF version:** AutoCAD 2007 (AC1021), because the user's CNC machine needs it. The
  version is one setting, `DXF_VERSION = "R2007"` in `make_cnc.py`. Do not go back to R12.
- **Dependency:** `ezdxf`. A hand-written 2007 DXF needs handles, CLASSES and OBJECTS, so
  don't write one by hand. If `ezdxf` is missing, install it in the user's environment
  (`pip install --user ezdxf`, or ask). For a one-off run without installing:
  `pip install --target <scratch>/pylib ezdxf`, then `PYTHONPATH=<scratch>/pylib python3 …`.
- **File content:** units are mm (`$INSUNITS` 4). The origin is the lower-left corner of each
  part. Outlines and the slot are closed LWPOLYLINEs, with arcs as bulges. Holes are CIRCLEs.
  Extents, limits and the opening view are set so CAM software opens zoomed to the part.
- **Source of the sizes:** the dimensions are constants in `make_cnc.py`, copied from
  `mechanical/Tucson.FCStd`, and the script doesn't read the model. After a model change,
  update the constants and keep `mechanical/tucson_cut_list.py` consistent (see the
  `cut-list-pdf` skill).

## Verify before handing over

`check_dxf.py` opens every DXF with ezdxf's recover/audit and checks:
- the version is AC1021, the units are mm and the audit has no errors;
- the extents match the part size in `parts.csv`;
- each part has exactly one outline on `01_OUTLINE_CUT_THRU`.

It prints the number of entities per layer. If the geometry should not have changed
(a format-only change), compare against the previous files: same entities per layer and
the same coordinates.

Commit on `main` only when asked: DXF, SVG, `parts.csv` and the script together.
