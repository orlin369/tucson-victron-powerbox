"""View styling and fixed, envelope-based camera framing (FreeCAD GUI).

Styling rules come from the project configuration: an ordered list of
    {"match": [patterns], "color": "#rrggbb" | None, "transparency": 0..100,
     "line": "#rrggbb", "hide": bool}
The first rule whose pattern matches an object's name or label wins; color None keeps the
model's own colours (lettering, prints). Styles apply to originals and to rig proxies (a
proxy is matched by the name of its original). Every change is recorded and undone by
Styler.restore().

Framing: the camera looks along -direction, with `up` as the screen's up direction. The
points of all objects in the frame set are collected at every key position of the
timeline (the movement envelope), projected onto the screen plane, and the orthographic
camera is centred on them with a margin. The camera is set once per animation and never
touched again, so there is no zoom change or jitter between frames.
"""
import fnmatch
import math

import FreeCAD as App
import FreeCADGui as Gui
from pivy import coin  # noqa: F401  (getCameraNode() needs the SWIG wrapper loaded)

VIEW_PROPS = ("Visibility", "ShapeAppearance", "Transparency", "LineColor", "LineWidth", "DisplayMode")


def hex_rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4))


def _match(o, pats):
    return any(fnmatch.fnmatchcase(o.Name, p) or fnmatch.fnmatchcase(o.Label, p) for p in pats)


class Styler:
    def __init__(self, doc):
        self.doc = doc
        self.saved = {}

    def _save(self, o):
        if o.Name not in self.saved:
            vo = o.ViewObject
            self.saved[o.Name] = {p: getattr(vo, p) for p in VIEW_PROPS if hasattr(vo, p)}

    def apply(self, rules, rig=None, overrides=()):
        """rules: palette; overrides: extra rules evaluated first (per animation)."""
        for o in self.doc.Objects:
            vo = getattr(o, "ViewObject", None)
            if vo is None or not hasattr(o, "Shape") or "ShapeAppearance" not in vo.PropertiesList:
                continue  # groups, sheets, other non-part views
            model = rig.orig[o.Name] if rig and o.Name in rig.orig else o
            if rig and model is o and o in rig.hidden:
                continue  # original replaced by a proxy
            # palette rule sets the look; an override adds only what it names (hide,
            # transparency, an explicit colour), so colours stay the same in every animation
            base = next((r for r in rules if _match(model, r["match"])), None)
            over = next((r for r in overrides if _match(model, r["match"])), None)
            if base is None and over is None:
                continue
            r = dict(base or {})
            r.update({k: v for k, v in (over or {}).items() if v is not None})
            self._save(o)
            if r.get("hide"):
                vo.Visibility = False
                continue
            if r.get("color"):
                vo.ShapeColor = hex_rgb(r["color"])
            if "transparency" in r:
                vo.Transparency = int(r["transparency"])
            if hasattr(vo, "LineColor"):
                vo.LineColor = hex_rgb(r.get("line", "#2b2b2b"))
                vo.LineWidth = float(r.get("line_width", 1.0))
            if "DisplayMode" in vo.PropertiesList and "Flat Lines" in vo.getEnumerationsOfProperty("DisplayMode"):
                vo.DisplayMode = r.get("display", "Flat Lines")

    def hide(self, patterns):
        for o in self.doc.Objects:
            vo = getattr(o, "ViewObject", None)
            if vo is None or "ShapeAppearance" not in vo.PropertiesList:
                continue  # never toggle a group: that would also show/hide its children
            if _match(o, patterns) and vo.Visibility:
                self._save(o)
                vo.Visibility = False

    def show_only(self, patterns, rig=None):
        """Hide every part view whose model object (a proxy's original) matches no pattern."""
        for o in self.doc.Objects:
            vo = getattr(o, "ViewObject", None)
            if vo is None or "ShapeAppearance" not in vo.PropertiesList or not vo.Visibility:
                continue
            model = rig.orig[o.Name] if rig and o.Name in rig.orig else o
            if not _match(model, patterns):
                self._save(o)
                vo.Visibility = False

    def restore(self):
        for name, props in self.saved.items():
            o = self.doc.getObject(name)
            if o is None:
                continue
            for p, v in props.items():
                try:
                    setattr(o.ViewObject, p, v)
                except Exception:
                    pass
        self.saved = {}


# -------------------------------------------------------------------- camera
def basis(direction, up=(0, 0, 1)):
    """Screen basis: x right, y up, z toward the viewer (camera looks along -z)."""
    z = App.Vector(*direction); z.normalize()
    u = App.Vector(*up)
    x = u.cross(z)
    if x.Length < 1e-9:
        x = App.Vector(1, 0, 0)
    x.normalize()
    y = z.cross(x); y.normalize()
    return x, y, z


def shape_points(shape):
    """Corner points of the bounding box of every solid (tight, cheap envelope)."""
    pts = []
    solids = shape.Solids or [shape]
    for s in solids:
        b = s.BoundBox
        for X in (b.XMin, b.XMax):
            for Y in (b.YMin, b.YMax):
                for Z in (b.ZMin, b.ZMax):
                    pts.append(App.Vector(X, Y, Z))
    return pts


def envelope(rig, timeline, objects):
    """Points of `objects` (live objects: proxies or fixed) over all key positions."""
    pts = []
    for _, vals in timeline.keyframes():
        rig.set(vals)
        for o in objects:
            if not o.Shape.isNull():
                pts += shape_points(o.Shape)
    rig.set(timeline.initial)
    return pts


def fit(points, direction, up=(0, 0, 1), margin=0.06, min_size=(1440, 960), max_long=2160):
    """Camera and image size for a fixed orthographic view of `points`.

    Returns dict(orientation quaternion, position, height, width_px, height_px)."""
    x, y, z = basis(direction, up)
    us = [p.dot(x) for p in points]
    vs = [p.dot(y) for p in points]
    ws = [p.dot(z) for p in points]
    u0, u1, v0, v1 = min(us), max(us), min(vs), max(vs)
    W = (u1 - u0) * (1 + 2 * margin)
    H = (v1 - v0) * (1 + 2 * margin)
    aspect = W / H if H > 0 else 1.5
    mw, mh = min_size
    if aspect >= mw / mh:
        wpx = max(mw, min(max_long, round(mh * aspect)))
        hpx = round(wpx / aspect)
    else:
        hpx = max(mh, min(max_long, round(mw / aspect)))
        wpx = round(hpx * aspect)
    wpx, hpx = wpx + wpx % 2, hpx + hpx % 2
    img_aspect = wpx / hpx
    # Coin ADJUST_CAMERA: for aspect >= 1 `height` is the visible height; for < 1 it is the width
    height = max(H, W / img_aspect) if img_aspect >= 1 else max(W, H * img_aspect)
    cu, cv = (u0 + u1) / 2, (v0 + v1) / 2
    depth = max(ws) - min(ws)
    centre = x * cu + y * cv + z * ((max(ws) + min(ws)) / 2)
    dist = depth + 2000.0
    pos = centre + z * dist
    m = App.Matrix(x.x, y.x, z.x, 0, x.y, y.y, z.y, 0, x.z, y.z, z.z, 0, 0, 0, 0, 1)
    rot = App.Rotation(m)
    # explicit clipping planes around the envelope (offscreen saveImage keeps the stored ones)
    return {"orientation": tuple(rot.Q), "position": (pos.x, pos.y, pos.z), "height": height,
            "focal": dist, "near": max(1.0, dist - depth / 2 - 500.0), "far": dist + depth / 2 + 500.0,
            "width_px": wpx, "height_px": hpx}


def apply_camera(view, cam_spec):
    view.setCameraType("Orthographic")
    try:
        view.setAnimationEnabled(False)
    except Exception:
        pass
    view.setCameraOrientation(cam_spec["orientation"])
    cam = view.getCameraNode()
    cam.position.setValue(*cam_spec["position"])
    cam.height.setValue(cam_spec["height"])
    cam.focalDistance.setValue(cam_spec["focal"])
    cam.nearDistance.setValue(cam_spec["near"])
    cam.farDistance.setValue(cam_spec["far"])
    Gui.Selection.clearSelection()


def camera_state(view):
    cam = view.getCameraNode()
    return (tuple(cam.position.getValue().getValue()), tuple(cam.orientation.getValue().getValue()),
            float(cam.height.getValue()) if hasattr(cam, "height") else None)


def prepare_view(view, background="White"):
    """Hide view decorations that would end up in the frames."""
    for setter, val in (("setAxisCross", False),):
        try:
            getattr(view, setter)(val)
        except Exception:
            pass
    p = App.ParamGet("User parameter:BaseApp/Preferences/View")
    for k in ("ShowNaviCube", "ShowFPS", "CornerCoordSystem"):
        p.SetBool(k, False)
    Gui.Selection.clearSelection()


class Highlighter:
    """Colour the groups that move in the current step (e.g. the part being fitted).

    The styled look of every proxy is saved once; each frame, proxies of active groups get
    `color`, the others get their styled look back. Frame 0 (step -1) highlights nothing."""

    def __init__(self, rig, steps, color="#e07b39", skip=()):
        self.rig, self.color, self.skip = rig, hex_rgb(color), set(skip)
        self.by_param = {}
        for g, conf in rig.groups.items():
            ps = list(conf.get("move", {}).values()) + [conf.get("rotate", {}).get("angle"), conf.get("fade")]
            for p in filter(None, ps):
                self.by_param.setdefault(p, set()).add(g)
        self.steps = steps
        self.look = {px.Name: (px.ViewObject.ShapeAppearance, px.ViewObject.Transparency)
                     for lst in rig.proxies.values() for px in lst}
        self.current = None

    def __call__(self, frame):
        active = set()
        if frame.step >= 0 and getattr(self.steps[frame.step], "highlight", True):
            for p in self.steps[frame.step].targets:
                active |= self.by_param.get(p, set())
        active -= self.skip
        if active == self.current:
            return
        self.current = active
        for g, lst in self.rig.proxies.items():
            for px in lst:
                app, tr = self.look[px.Name]
                if g in active:
                    px.ViewObject.ShapeColor = self.color
                else:
                    px.ViewObject.ShapeAppearance = app
                if "fade" not in self.rig.groups[g]:   # a fading group's transparency is the rig's
                    px.ViewObject.Transparency = tr
