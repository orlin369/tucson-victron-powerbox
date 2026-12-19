"""Cables that the CAD model does not contain: round tubes along polylines (FreeCAD).

A cable is {"id": "22", "points": [(x, y, z), ...], "d": outer diameter mm, "label": "..."}.
Each straight run is a cylinder; a sphere of the same diameter rounds every bend; the
pieces are fused into one solid. The ends are flat, so a cable that ends on a terminal
face only touches it.

build() adds one Part::Feature per cable (name prefix + id) to the document and returns
the names; remove() deletes them again. The objects live in memory only: the document is
never saved, and fc_job.py removes them before it compares the document with its state
before the run.
"""
import FreeCAD as App
import Part


def tube(points, d):
    r = d / 2.0
    pts = [App.Vector(*p) for p in points]
    pieces = []
    for a, b in zip(pts, pts[1:]):
        v = b - a
        if v.Length < 1e-6:
            continue
        pieces.append(Part.makeCylinder(r, v.Length, a, v))
    for p in pts[1:-1]:
        pieces.append(Part.makeSphere(r, p))
    if not pieces:
        raise ValueError("cable needs two distinct points")
    shape = pieces[0].multiFuse(pieces[1:]) if len(pieces) > 1 else pieces[0]
    shape = shape.removeSplitter()
    solids = shape.Solids
    return solids[0] if len(solids) == 1 else Part.makeCompound(solids)


def length(points):
    pts = [App.Vector(*p) for p in points]
    return sum((b - a).Length for a, b in zip(pts, pts[1:]))


def build(doc, cables, prefix="Cable_"):
    names = []
    for c in cables:
        o = doc.addObject("Part::Feature", prefix + c["id"])
        o.Label = c.get("label", o.Name)
        o.Shape = tube(c["points"], c["d"])
        names.append(o.Name)
    doc.recompute()
    return names


def remove(doc, names):
    for n in names:
        if doc.getObject(n):
            doc.removeObject(n)
    doc.recompute()
