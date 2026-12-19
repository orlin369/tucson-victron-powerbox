---
name: cut-list-pdf
description: Regenerate the workshop cutting and drilling drawings of the TUCSON box (mechanical/tucson_cut_list.pdf, A4 landscape, 3 pages) with mechanical/tucson_cut_list.py. Use whenever the user asks for the cut list, shop drawings or cutting plan, or after a change to panel sizes, the divider slot, Confirmat positions, plate positions or the DIN rail.
---

# Cut list PDF (workshop drawings)

```
python3 mechanical/tucson_cut_list.py        # writes mechanical/tucson_cut_list.pdf
```

The script needs `pycairo` (system Python has it) and uses the reference picture
`mechanical/renders/views/iso-front-left.png`.

## Facts

- **Sizes are constants** at the top of the script (BOX, BASE, REAR, DIV, the slot, the
  Confirmat positions, the plate references, DIN_REF). They are copied from
  `mechanical/Tucson.FCStd`, and the script doesn't read the model.
- **Keep three sources in step.** After a model change, update the constants here and in
  `mechanical/cnc/make_cnc.py` (`export-cnc-dxf` skill). The PDF, the DXF files and the
  model must give the same numbers. The CNC README's tables (part sizes, Confirmat pilot
  positions) must also match.
- **Material:** all wooden parts are 20 mm MDF. The box depth and the Confirmat
  positions depend on 20 mm, so never substitute 18 or 19 mm.
- **If the layout changed visibly,** re-render `iso-front-left.png` first (FreeCAD view
  export), otherwise the PDF shows the old box.

## Verify before handing over

- `pdfinfo mechanical/tucson_cut_list.pdf`: 3 pages, A4 landscape.
- Render the pages to PNG (`pdftoppm -r 60 -png`) and look at them. Check that the
  dimensions you changed show up and that no text overlaps.
- Cross-check the part sizes against `mechanical/cnc/parts.csv`.

Commit on `main` only when asked: the PDF and the script together.
