"""Interference checks along an animation with OpenCASCADE booleans.

For every checked frame, each moving proxy is tested against every other relevant object
(fixed objects and proxies of other groups):
  1. bounding boxes, enlarged by the clearance tolerance  -> cheap filter
  2. Shape.common()  -> intersection volume
  3. volume <= volume_tol: contact (touching faces / numerical noise) -> distToShape() tells
     "contact" from "clear".

Pairs that already overlap in the as-modelled state (frame where all parameters are at
their modelled values, if the timeline reaches it) are baseline overlaps: these are part
of the CAD model (screws in wood, a lever drawn into its body ...). They only count as a
collision when the volume grows by more than volume_tol. Pairs can also be allowed
explicitly with a reason (configuration: "allow").

Limits of a discrete check: only the checked frames are tested. A thin part can pass
through another between two frames. Use a frame step small enough for the speed of the
motion (every key position is always checked).
"""
import fnmatch
import time

import FreeCAD as App


def _match(name, label, patterns):
    return any(fnmatch.fnmatchcase(name, p) or fnmatch.fnmatchcase(label, p) for p in patterns)


def cell(text):
    """Text for a Markdown table cell (model labels use '|' as a separator)."""
    return " ".join(str(text).replace("|", "/").split())


class Hit:
    def __init__(self, frame, desc, values, a, b, volume, kind, note=""):
        self.frame, self.desc, self.values = frame, desc, values
        self.a, self.b, self.volume, self.kind, self.note = a, b, volume, kind, note


class CollisionChecker:
    def __init__(self, doc, rig, obstacles, exclude=(), allow=(), volume_tol=1.0, clearance=0.0):
        """obstacles: names of fixed objects to test against (originals);
        exclude: name/label patterns never tested (lettering, prints ...);
        allow: [(pattern_a, pattern_b, reason)] pairs that may overlap."""
        self.doc, self.rig = doc, rig
        self.exclude, self.allow = list(exclude), list(allow)
        self.volume_tol, self.clearance = volume_tol, clearance
        self.moving = {}   # proxy name -> (group, original)
        for g, lst in rig.moving().items():
            for px in lst:
                o = rig.orig[px.Name]
                if not _match(o.Name, o.Label, self.exclude):
                    self.moving[px.Name] = (g, o)
        mov_orig = {o.Name for _, o in self.moving.values()} | {o.Name for o in rig.orig.values()}
        self.fixed = []
        for n in obstacles:
            o = doc.getObject(n)
            if o is None or n in mov_orig or _match(o.Name, o.Label, self.exclude):
                continue
            if hasattr(o, "Shape") and not o.Shape.isNull() and o.Shape.Volume > 0:
                self.fixed.append(o)
        # solids of split objects that stay in place are obstacles too
        self.fixed += [px for px in rig.proxies.get("_static", [])
                       if not _match(rig.orig[px.Name].Name, rig.orig[px.Name].Label, self.exclude)]
        self.baseline = {}
        self.hits, self.contacts, self.checked = [], {}, []
        self.pair_tests = 0
        self.label = {}   # live object name -> label of the model object
        self.seconds = 0.0

    # ---------------------------------------------------------------- pairs
    def _pairs(self, baseline=False):
        """Pairs to test. Check groups (static cables) have no baseline and are not tested
        against each other: cables bundle and cross, they are flexible."""
        chk = {g for g, d in self.rig.groups.items() if d.get("check")}
        mv = [(self.doc.getObject(p), g, o) for p, (g, o) in self.moving.items()]
        for i, (pa, ga, oa) in enumerate(mv):
            if baseline and ga in chk:
                continue
            for fo in self.fixed:
                yield pa, oa, fo, fo
            for pb, gb, ob in mv[i + 1:]:
                if gb != ga and not (ga in chk and gb in chk) and not (baseline and gb in chk):
                    yield pa, oa, pb, ob

    def _lab(self, live, model):
        """Model label; a proxy of some solids of an object also names its group."""
        if live.Name.startswith("Anim_") and live.Name != f"Anim_{model.Name}":
            return f"{model.Label} [{live.Name[len('Anim_') + len(model.Name) + 1:]}]"
        return model.Label

    def _allowed(self, oa, ob):
        for pa, pb, why in self.allow:
            if (_match(oa.Name, oa.Label, [pa]) and _match(ob.Name, ob.Label, [pb])) or \
               (_match(ob.Name, ob.Label, [pa]) and _match(oa.Name, oa.Label, [pb])):
                return why
        return None

    def _overlap(self, sa, sb):
        ba, bb = sa.BoundBox, sb.BoundBox
        if self.clearance:
            ba = App.BoundBox(ba)
            ba.enlarge(self.clearance)
        if not ba.intersect(bb):
            return None
        self.pair_tests += 1
        try:
            return sa.common(sb).Volume
        except Exception:
            return None

    def capture_baseline(self):
        """Call with the rig at the as-modelled state (all parameters 0)."""
        for pa, oa, pb, ob in self._pairs(baseline=True):
            v = self._overlap(pa.Shape, pb.Shape)
            if v is not None and v > self.volume_tol:
                self.baseline[(pa.Name, pb.Name)] = v
                self.label[pa.Name], self.label[pb.Name] = self._lab(pa, oa), self._lab(pb, ob)

    # ---------------------------------------------------------------- frames
    def check(self, frame):
        """Test the current state (rig already set to the frame's values)."""
        t0 = time.time()
        self.checked.append(frame.index)
        for pa, oa, pb, ob in self._pairs():
            v = self._overlap(pa.Shape, pb.Shape)
            if v is None:
                continue
            key = (pa.Name, pb.Name)   # live objects: a split original has several proxies
            self.label[pa.Name], self.label[pb.Name] = self._lab(pa, oa), self._lab(pb, ob)
            if v <= self.volume_tol:
                try:
                    dist = pa.Shape.distToShape(pb.Shape)[0]
                except Exception:
                    dist = None
                if dist is not None and dist <= 1e-6:
                    c = self.contacts.setdefault(key, [frame.index, frame.index, 0])
                    c[1] = frame.index
                    c[2] += 1
                continue
            base = self.baseline.get(key, 0.0)
            if v <= base + self.volume_tol:
                continue
            why = self._allowed(oa, ob)
            kind = "allowed" if why else ("grows" if base else "COLLISION")
            hit = Hit(frame.index, frame.description, dict(frame.values), oa, ob, v, kind,
                      why or (f"as-modelled overlap {base:.1f} mm3" if base else ""))
            hit.la, hit.lb = self.label[pa.Name], self.label[pb.Name]
            self.hits.append(hit)
        self.seconds += time.time() - t0

    def collisions(self):
        return [h for h in self.hits if h.kind != "allowed"]

    # ---------------------------------------------------------------- report
    def report(self, title, fmt_values):
        """Markdown section for this animation."""
        L = [f"### {title}", ""]
        L.append(f"- Frames checked: {len(self.checked)} (every key position included); "
                 f"moving solids: {len(self.moving)}; obstacles: {len(self.fixed)}; "
                 f"exact boolean tests: {self.pair_tests}; {self.seconds:.1f} s")
        L.append(f"- Tolerance: intersection volume > {self.volume_tol:g} mm³ counts; "
                 f"less is contact or numerical noise")
        bad = self.collisions()
        L.append(f"- **Result: {'no collisions' if not bad else f'{len(bad)} colliding frame/pair results'}**")
        L.append("")
        if bad:
            L += ["| Frame | Operation | Parameters | Part A | Part B | Volume mm³ | Kind |",
                  "|---:|---|---|---|---|---:|---|"]
            for h in bad[:60]:
                L.append(f"| {h.frame} | {cell(h.desc)} | {fmt_values(h.values)} | {cell(h.la)} | {cell(h.lb)} | "
                         f"{h.volume:.1f} | {h.kind} {h.note} |")
            if len(bad) > 60:
                L.append(f"| … | {len(bad) - 60} more | | | | | |")
            L.append("")
        allowed = {}
        for h in self.hits:
            if h.kind == "allowed":
                k = (h.la, h.lb, h.note)
                a = allowed.setdefault(k, [h.frame, h.frame, 0.0])
                a[1], a[2] = h.frame, max(a[2], h.volume)
        if allowed:
            L += ["Allowed overlaps (intentional, see configuration):", "",
                  "| Part A | Part B | Frames | Max volume mm³ | Reason |", "|---|---|---|---:|---|"]
            for (a, b, why), (f0, f1, v) in allowed.items():
                L.append(f"| {cell(a)} | {cell(b)} | {f0}–{f1} | {v:.1f} | {cell(why)} |")
            L.append("")
        if self.contacts:
            L += ["Contacts (faces touch, zero volume):", "", "| Part A | Part B | Frames |", "|---|---|---|"]
            for (a, b), (f0, f1, n) in sorted(self.contacts.items(), key=lambda kv: kv[1][0]):
                L.append(f"| {cell(self.label.get(a, a))} | {cell(self.label.get(b, b))} | {f0}–{f1} ({n} checked) |")
            L.append("")
        if self.baseline:
            lab = dict(self.label)
            for o in self.doc.Objects:
                lab.setdefault(o.Name, o.Label)
            L += ["As-modelled overlaps of moving parts (part of the CAD model, not counted unless they grow):", "",
                  "| Part A | Part B | Volume mm³ |", "|---|---|---:|"]
            for (a, b), v in sorted(self.baseline.items()):
                L.append(f"| {cell(lab.get(a, a))} | {cell(lab.get(b, b))} | {v:.1f} |")
            L.append("")
        return "\n".join(L)
