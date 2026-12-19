"""Moving parts driven by a spreadsheet and FreeCAD Expressions.

The real objects of the model are never moved: their placements are often bound to the
parametric layout (moving them would move other parts too). For each moving group the rig
makes in-memory proxies (Part::Feature, the same shape and colours), hides the originals
and binds each proxy's Placement to an expression over cells of a spreadsheet
"AnimParams". Animating = writing those cells and recomputing. restore() deletes the
proxies and the sheet and shows the originals again; the document is never saved.

Group kinds (project configuration, dict per group):
  move    {"objects": [...], "move": {"x": "p_x", "y": "p_y", "z": "p_z"}}   translation (mm)
  rotate  {"objects": [...], "rotate": {"axis": (ux, uy, uz), "pivot": (x, y, z),
                                        "angle": "p_a"}}                     rotation (deg)
  fade    {"objects": [...], "fade": "p_opacity"}       opacity 0..1 (appear / disappear)
  parent  optional "parent": "<move group>": the group also follows that translation
  check   optional, for a fade group: collision-test it where it is (cables). It has no
          as-modelled baseline, and two check groups are not tested against each other
Objects are names, or "Name[0-7,12]" for some of its solids (e.g. a compound of screws);
solids of a split object that no group names stay in place (static proxy "Anim_<name>_rest").
Parameters are absolute: 0 = as modelled.
"""
import FreeCAD as App
import Part

SHEET = "AnimParams"


def parse_spec(spec):
    """'Name' -> (Name, None); 'Name[0-7,12]' -> (Name, [0..7, 12]): a subset of the solids."""
    if "[" not in spec:
        return spec, None
    name, rng = spec[:-1].split("[", 1)
    idx = []
    for part in rng.split(","):
        a, _, b = part.strip().partition("-")
        idx += list(range(int(a), int(b) + 1)) if b else [int(a)]
    return name, idx
UNITS = {"mm": "mm", "deg": "deg", "": ""}


def _v(x, y, z, unit="mm"):
    return f"vector({x} {unit}; {y} {unit}; {z} {unit})" if unit else f"vector({x}; {y}; {z})"


class Rig:
    def __init__(self, doc, groups, params, gui=True):
        """groups: {name: group dict}; params: {name: {"unit": "mm"|"deg"|"", "initial": v}}"""
        self.doc, self.groups, self.params, self.gui = doc, groups, params, gui
        self.proxies = {}      # group -> [proxy objects]
        self.orig = {}         # proxy name -> original object
        self.hidden = []       # originals hidden by the rig
        self.sheet = None
        self.values = {}
        self.volume = {}       # proxy name -> volume at build (rigid-body check)

    # ---------------------------------------------------------------- build
    def build(self):
        d = self.doc
        self.sheet = d.addObject("Spreadsheet::Sheet", SHEET)
        for i, (name, p) in enumerate(self.params.items(), start=1):
            self.sheet.set(f"A{i}", f"'{name}")
            self.sheet.set(f"B{i}", self._cell(p.get("initial", 0.0), p.get("unit", "")))
            self.sheet.setAlias(f"B{i}", name)
            self.values[name] = p.get("initial", 0.0)
        used = {}   # original name -> solid indices claimed by groups (subset specs)
        for gname, g in self.groups.items():
            self.proxies[gname] = []
            for spec in g["objects"]:
                name, idx = parse_spec(spec)
                o = d.getObject(name)
                if o is None:
                    raise KeyError(f"group {gname}: object not in the document: {name}")
                if idx is None:
                    shape, pname = o.Shape.copy(), f"Anim_{o.Name}"
                else:
                    solids = o.Shape.Solids
                    bad = [i for i in idx if i >= len(solids)]
                    if bad:
                        raise IndexError(f"group {gname}: {name} has {len(solids)} solids, not {bad}")
                    shape, pname = Part.makeCompound([solids[i].copy() for i in idx]), f"Anim_{o.Name}_{gname}"
                    used.setdefault(o.Name, set()).update(idx)
                self._proxy(o, shape, pname, self._placement_expr(g), gname)
        # solids of a subset-split object that no group claimed stay where they are
        for name, idx in used.items():
            o = d.getObject(name)
            rest = [s.copy() for i, s in enumerate(o.Shape.Solids) if i not in idx]
            if rest:
                self.proxies.setdefault("_static", [])
                self._proxy(o, Part.makeCompound(rest), f"Anim_{name}_rest", None, "_static")
        if "_static" in self.proxies:
            self.groups.setdefault("_static", {"objects": []})
        d.recompute()
        return self

    def _proxy(self, o, shape, pname, expr, gname):
        d = self.doc
        px = d.addObject("Part::Feature", pname)
        px.Label = f"anim: {o.Label}"
        # compound of the world-placed shape: proxy placement identity = as modelled
        px.Shape = Part.makeCompound([shape])   # always wrap: keeps any placement of the source shape
        if expr:
            px.setExpression("Placement", expr)
        self.proxies[gname].append(px)
        self.orig[px.Name] = o
        self.volume[px.Name] = px.Shape.Volume
        if self.gui:
            self._copy_view(o, px)
            if o.ViewObject.Visibility:
                o.ViewObject.Visibility = False
                self.hidden.append(o)
        return px

    def _cell(self, v, unit):
        u = UNITS.get(unit, unit)
        return f"={v:.6f} {u}".rstrip() if u else f"={v:.6f}"

    def _tr(self, g):
        """Translation expression parts (x, y, z) of a group incl. its parent chain."""
        parts = [[], [], []]
        chain = [g]
        while chain[-1].get("parent"):
            chain.append(self.groups[chain[-1]["parent"]])
        for c in chain:
            for i, ax in enumerate("xyz"):
                p = c.get("move", {}).get(ax)
                if p:
                    parts[i].append(f"{SHEET}.{p}")
        return [" + ".join(p) if p else "0 mm" for p in parts]

    def _placement_expr(self, g):
        if "fade" in g and not ("move" in g or "rotate" in g or g.get("parent")):
            return None
        tx, ty, tz = self._tr(g)
        T = f"placement(vector({tx}; {ty}; {tz}); rotation(vector(0; 0; 1); 0 deg))"
        if "rotate" in g:
            r = g["rotate"]
            ux, uy, uz = r["axis"]
            px, py, pz = r["pivot"]
            R = f"placement({_v(px, py, pz)}; rotation({_v(ux, uy, uz, '')}; {SHEET}.{r['angle']}))"
            back = f"placement({_v(-px, -py, -pz)}; rotation(vector(0; 0; 1); 0 deg))"
            return f"{T} * {R} * {back}"
        return T

    def _copy_view(self, o, px):
        ov, pv = o.ViewObject, px.ViewObject
        for prop in ("DisplayMode", "LineColor", "LineWidth", "PointColor", "Transparency", "ShapeAppearance"):
            try:
                setattr(pv, prop, getattr(ov, prop))
            except Exception:
                pass

    # ---------------------------------------------------------------- drive
    def set(self, values, recompute=True):
        """Write absolute parameter values into the sheet, update fades, recompute."""
        for name, v in values.items():
            p = self.params[name]
            if self.values.get(name) != v:
                row = list(self.params).index(name) + 1
                self.sheet.set(f"B{row}", self._cell(v, p.get("unit", "")))
                self.values[name] = v
        if self.gui:
            for gname, g in self.groups.items():
                if "fade" in g:
                    a = min(max(self.values[g["fade"]], 0.0), 1.0)
                    for px in self.proxies[gname]:
                        base = self.base_transparency.get(px.Name, 0) if hasattr(self, "base_transparency") else 0
                        px.ViewObject.Visibility = a > 0.02
                        px.ViewObject.Transparency = int(round(base + (100 - base) * (1 - a)))
        if recompute:
            self.doc.recompute()

    def freeze_transparency(self):
        """Remember the styled transparency of fading proxies (fade goes from that to 100)."""
        self.base_transparency = {px.Name: px.ViewObject.Transparency
                                  for g, lst in self.proxies.items() if "fade" in self.groups[g] for px in lst}

    def moving(self):
        """Proxies that move (not fade-only), group name -> list."""
        return {g: lst for g, lst in self.proxies.items() if "move" in self.groups[g]
                or "rotate" in self.groups[g] or self.groups[g].get("parent") or self.groups[g].get("check")}

    def group_placement(self, gname):
        lst = self.proxies[gname]
        return lst[0].Placement if lst else App.Placement()

    def proxy_for(self, name):
        """The live object for an original name: its proxy if the rig made one."""
        px = self.doc.getObject(f"Anim_{name}")
        return px if px is not None and px.Name in self.orig else self.doc.getObject(name)

    # ---------------------------------------------------------------- checks
    def self_check(self, tol=1e-6):
        """Rig validation: rotation pivots stay put, rigid groups keep their shape.

        Returns a list of (check, ok, detail)."""
        out = []
        for gname, g in self.groups.items():
            lst = self.proxies[gname]
            if not lst:
                continue
            pl = lst[0].Placement
            if "rotate" in g:
                piv = App.Vector(*g["rotate"]["pivot"])
                tx = App.Vector(*[self._parent_offset(g, i) for i in range(3)])
                err = (pl.multVec(piv) - (piv + tx)).Length
                out.append((f"{gname}: pivot fixed", err < 1e-4, f"pivot moves {err:.2e} mm"))
                ax = pl.Rotation.Axis
                u = App.Vector(*g["rotate"]["axis"]); u.normalize()
                ang = pl.Rotation.Angle
                okax = ang < 1e-9 or abs(abs(ax.dot(u)) - 1) < 1e-6
                out.append((f"{gname}: rotation axis", okax, f"axis {tuple(round(c, 4) for c in ax)}"))
            vols = [abs(px.Shape.Volume - self.volume[px.Name]) for px in lst]
            out.append((f"{gname}: rigid (volumes kept)", max(vols) < 1e-3, f"max dV {max(vols):.2e} mm3"))
            if len({px.Placement.toMatrix().A for px in lst}) > 1:
                out.append((f"{gname}: one placement for the group", False, "proxies disagree"))
        return out

    def _parent_offset(self, g, i):
        tot = 0.0
        chain = [g]
        while chain[-1].get("parent"):
            chain.append(self.groups[chain[-1]["parent"]])
        for c in chain:
            p = c.get("move", {}).get("xyz"[i])
            if p:
                tot += self.values[p]
        return tot

    # ---------------------------------------------------------------- restore
    def restore(self):
        d = self.doc
        for lst in self.proxies.values():
            for px in lst:
                if d.getObject(px.Name):
                    d.removeObject(px.Name)
        if self.sheet is not None and d.getObject(self.sheet.Name):
            d.removeObject(self.sheet.Name)
        for o in self.hidden:
            o.ViewObject.Visibility = True
        self.proxies, self.hidden, self.sheet = {}, [], None
        d.recompute()
