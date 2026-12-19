---
name: build-schematic
description: Rebuild the 3-folio QElectroTech schematic of the TUCSON power box (schematic/build.py -> tucson.qet) and export schematic/tucson.pdf and the folio PNGs in schematic/png/. Use whenever the user asks to change the schematic (devices, wires, fuses, wire schedule, cover text), to regenerate the schematic PDF/PNGs, or after a wiring change in the README or the order list that the schematic must show.
---

# Schematic: build.py → tucson.qet → PDF + PNG

```
python3 .agents/skills/build-schematic/scripts/build_schematic.py                 # build + export + copy
python3 .agents/skills/build-schematic/scripts/build_schematic.py --export-only   # only re-export schematic/tucson.qet
python3 .agents/skills/build-schematic/scripts/build_schematic.py --out /tmp/x    # test run, repo untouched
```

Output: `schematic/tucson.qet`, `schematic/tucson.pdf` (3 folios: Cover, DC power &
control, Wire schedule & settings) and `schematic/png/01_Cover.png`,
`02_DC power _ control.png`, `03_Wire schedule _ settings.png`. The main README links these
names, so keep them.

## Facts

- **The source is `schematic/build.py`.** Edit it, never the `.qet` by hand. It drives the
  QElectroTech MCP (`/snap/qelectrotech/current/usr/share/qelectrotech/mcp/qet_mcp.py`,
  run as `--call <tool> <json>`):
  - it builds the custom elements in `elements/tucson/`;
  - it creates the project and applies every operation with `qet_edit`;
  - it writes to the snap workspace `~/snap/qelectrotech/common/tucson/`, not to the repo;
    the script copies the result over.
- **Snap confinement:** QElectroTech only sees `~/snap/qelectrotech/common` and the
  workspace dirs. The script exports from a scratch folder there, so the `.qet` export never
  points at a path the snap can't read.
- **Export by CLI flag:** `qet_export` with format `pdf` / `png`. It runs offscreen. A
  wrong flag form starts the GUI, which then hangs on the offscreen platform, so go
  through the MCP tool, not your own CLI call.
- **Reproducible files:** `--export-only` on an unchanged `tucson.qet` reproduces the
  committed PNGs byte for byte. The PDF is reproducible only if this QElectroTech honours
  `SOURCE_DATE_EPOCH`, and the script says when it doesn't. A PDF that differs only by
  its date is not a change worth committing.
- **Battery expansion:** `schematic/battery_expansion.pdf` and its PNGs are a separate
  drawing. Its generator is not in the repo, and the script doesn't touch those files.
  Ask before folding them into `build.py`.

## Verify before handing over

- `build.py` prints `ops: N failed: 0`. Any failed operation is a bug in `build.py`.
- `pdfinfo schematic/tucson.pdf` shows 3 pages. Look at the changed folio PNG(s).
- Wire numbers, sections and fuse ratings must match the README (control logic, safety
  rules) and `tucson_order_list.xlsx`. Point out any mismatch; don't fix the other
  documents without asking.

Commit on `main` only when asked: `build.py`, `tucson.qet`, `tucson.pdf` and the PNGs together.
