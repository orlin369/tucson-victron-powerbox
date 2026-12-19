#!/usr/bin/env python3
"""Build the TUCSON schematic and export it into schematic/ (run from the repository root).

  python3 .agents/skills/build-schematic/scripts/build_schematic.py               # build + export + copy
  python3 .agents/skills/build-schematic/scripts/build_schematic.py --export-only # export the repo's tucson.qet
  ... --out DIR      write the results to DIR instead of schematic/ (for a test run)

Steps:
 1. python3 schematic/build.py: writes tucson.qet into the QElectroTech snap workspace
    (~/snap/qelectrotech/common/tucson). Skipped with --export-only, which copies
    schematic/tucson.qet into a scratch folder instead.
 2. qet_mcp qet_export: tucson.pdf (all folios, with SOURCE_DATE_EPOCH so a repeat build
    gives the same bytes if this QElectroTech supports it) and one PNG per folio
    (01_Cover.png, "02_DC power _ control.png", "03_Wire schedule _ settings.png").
 3. Copies tucson.qet, tucson.pdf and the folio PNGs into schematic/ (or --out).
Leaves the battery-expansion files and anything else in schematic/png alone.
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
SCHEM = ROOT / "schematic"
HOME = Path.home()
SNAP = HOME / "snap" / "qelectrotech" / "common"
WORKSPACE = SNAP / "tucson"
SHARE = Path("/snap/qelectrotech/current/usr/share/qelectrotech")
MCP = SHARE / "mcp" / "qet_mcp.py"


def env(extra_ws):
    return dict(os.environ, TMPDIR=str(SNAP / "tmp"), QET_BINARY=str(SNAP / "qet-run.sh"),
                QET_MCP_WORKSPACE=":".join([str(WORKSPACE), str(extra_ws), str(SHARE)]),
                QET_ENABLE_SCRIPTING="1", QT_QPA_PLATFORM="offscreen")


def qet_export(project, fmt, output, e):
    args = {"project": str(project), "format": fmt, "output": str(output)}
    if fmt == "pdf":
        args["reproducible"] = True
    r = subprocess.run([sys.executable, str(MCP), "--call", "qet_export", json.dumps(args)],
                       env=e, capture_output=True, text=True, timeout=600)
    try:
        d = json.loads(r.stdout)
    except json.JSONDecodeError:
        sys.exit(f"qet_export {fmt} failed:\n{r.stdout[-2000:]}\n{r.stderr[-2000:]}")
    if not d.get("ok"):
        sys.exit(f"qet_export {fmt} failed: {json.dumps(d)[:2000]}")
    return d


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--export-only", action="store_true", help="skip build.py; export schematic/tucson.qet")
    ap.add_argument("--out", help="destination instead of schematic/")
    a = ap.parse_args()
    if not MCP.exists():
        sys.exit(f"QElectroTech MCP not found at {MCP} (snap qelectrotech needed)")
    (SNAP / "tmp").mkdir(parents=True, exist_ok=True)
    scratch = Path(tempfile.mkdtemp(prefix="schematic_", dir=SNAP / "tmp"))  # snap-visible
    try:
        e = env(scratch)
        if a.export_only:
            qet = scratch / "tucson.qet"
            shutil.copy(SCHEM / "tucson.qet", qet)
        else:
            r = subprocess.run([sys.executable, str(SCHEM / "build.py")], cwd=SCHEM)
            if r.returncode:
                sys.exit(f"schematic/build.py failed (exit {r.returncode})")
            qet = WORKSPACE / "tucson.qet"
        pdf = qet_export(qet, "pdf", scratch / "tucson.pdf", e)
        png = qet_export(qet, "png", scratch / "png", e)
        print(pdf.get("stdout", "").strip())
        print(png.get("stdout", "").strip().splitlines()[-1])
        if pdf.get("reproducible") is False:
            print("note: this QElectroTech ignores SOURCE_DATE_EPOCH; the PDF carries the export time")
        dest = Path(a.out) if a.out else SCHEM
        (dest / "png").mkdir(parents=True, exist_ok=True)
        if qet != dest / "tucson.qet":
            shutil.copy(qet, dest / "tucson.qet")
        shutil.copy(scratch / "tucson.pdf", dest / "tucson.pdf")
        for f in sorted((scratch / "png").glob("*.png")):
            shutil.copy(f, dest / "png" / f.name)
            print(f"  {dest / 'png' / f.name}")
        print(f"written to {dest}")
    finally:
        shutil.rmtree(scratch, ignore_errors=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
