"""Batch rendering of numbered PNG frames with per-frame metadata (FreeCAD GUI).

render() steps a timeline through the rig, saves frame_00000.png ... with
ActiveView.saveImage() and writes meta.json next to the frames:
  {"animation": ..., "width": .., "height": .., "frames": [
     {"index", "file", "step", "description", "values", "hold", "key",
      "displacement": {group: [dx, dy, dz]}, "rotation": {group: deg},
      "measures": [{"label", "value", "unit", "text"}]}, ...]}
"""
import json
import logging
from pathlib import Path

import FreeCAD as App

from . import camera as cam

log = logging.getLogger("fcanim.render")


def group_motion(rig):
    """Displacement of each moving group (mm) and rotation (deg) at the current state."""
    disp, rot = {}, {}
    for g, conf in rig.groups.items():
        lst = rig.proxies.get(g)
        if not lst:
            continue
        pl = lst[0].Placement
        if "rotate" in conf:
            rot[g] = round(rig.values[conf["rotate"]["angle"]], 3)
        if "move" in conf or conf.get("parent"):
            b = pl.Base if "rotate" not in conf else App.Vector(*[rig._parent_offset(conf, i) for i in range(3)])
            disp[g] = [round(b.x, 3), round(b.y, 3), round(b.z, 3)]
    return disp, rot


def render(rig, timeline, view, out_dir, cam_spec, measure=None, name="animation", extra=None,
           background="White", check=None, before=None):
    """measure(rig) -> list of measure dicts; before(frame) -> called before each image is saved
    (e.g. a Highlighter); check(frame) -> called after it."""
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    w, h = cam_spec["width_px"], cam_spec["height_px"]
    frames = []
    cam.apply_camera(view, cam_spec)
    ref = cam.camera_state(view)
    for f in timeline.frames():
        rig.set(f.values)   # view providers update their Coin nodes synchronously; no event loop pass
        if cam.camera_state(view) != ref:   # nothing may move the camera; re-apply if it did
            log.warning("camera changed at frame %d; re-applied", f.index)
            cam.apply_camera(view, cam_spec)
        if before:
            before(f)
        fn = f"frame_{f.index:05d}.png"
        view.saveImage(str(out / fn), w, h, background)
        if check:
            check(f)
        disp, rot = group_motion(rig)
        frames.append({"index": f.index, "file": fn, "step": f.step, "description": f.description,
                       "values": {k: round(v, 4) for k, v in f.values.items()}, "hold": f.hold, "key": f.key,
                       "displacement": disp, "rotation": rot,
                       "measures": measure(rig) if measure else []})
        if f.index % 25 == 0:
            log.info("%s: frame %d", name, f.index)
    meta = {"animation": name, "width": w, "height": h, "frames": frames, **(extra or {})}
    (out / "meta.json").write_text(json.dumps(meta, indent=1, ensure_ascii=False))
    return meta
