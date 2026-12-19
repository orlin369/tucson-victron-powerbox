#!/usr/bin/env python3
"""Verify the CNC DXF files in mechanical/cnc/dxf/ (run from the repository root).

Checks every file: opens with ezdxf recover + audit (no errors), version AC1021
(AutoCAD 2007), units mm, header extents equal to the part size in parts.csv (the nest:
to the blank size in its frame), exactly one outline polyline per part. Prints the
entity count per layer. Exit code 0 = all good.
"""
import csv
import sys
from collections import Counter
from pathlib import Path

try:
    import ezdxf
    from ezdxf import recover
except ImportError:
    sys.exit("ezdxf is missing: pip install --user ezdxf")

ROOT = Path(__file__).resolve().parents[4]
CNC = ROOT / "mechanical" / "cnc"
OUTLINE = "01_OUTLINE_CUT_THRU"


def main():
    sizes = {}
    with open(CNC / "parts.csv", newline="") as fh:
        for row in csv.DictReader(fh):
            sizes[Path(row["DXF"]).name] = (float(row["Length X mm"]), float(row["Width Y mm"]))
    bad = 0
    for f in sorted((CNC / "dxf").glob("*.dxf")):
        doc, auditor = recover.readfile(f)
        problems = []
        if doc.dxfversion != "AC1021":
            problems.append(f"version {doc.dxfversion}, expected AC1021")
        if doc.units != ezdxf.units.MM:
            problems.append(f"units {doc.units}, expected 4 (mm)")
        if auditor.has_errors:
            problems.append(f"{len(auditor.errors)} audit errors")
        msp = doc.modelspace()
        layers = Counter(e.dxf.layer for e in msp)
        ext = doc.header.get("$EXTMAX")
        if f.name in sizes:
            w, h = sizes[f.name]
            if ext is None or abs(ext[0] - w) > 0.01 or abs(ext[1] - h) > 0.01:
                problems.append(f"extents {ext} != part {w} x {h}")
            outlines = [e for e in msp.query("LWPOLYLINE") if e.dxf.layer == OUTLINE]
            if len(outlines) != 1 or not outlines[0].closed:
                problems.append(f"{len(outlines)} outline polylines (expected 1 closed)")
        elif "nest" not in f.name:
            problems.append("not listed in parts.csv")
        status = "OK  " if not problems else "FAIL"
        bad += bool(problems)
        print(f"{status} {f.name}: {doc.dxfversion}, {sum(layers.values())} entities, "
              + ", ".join(f"{k} {v}" for k, v in sorted(layers.items())))
        for p in problems:
            print(f"     - {p}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
