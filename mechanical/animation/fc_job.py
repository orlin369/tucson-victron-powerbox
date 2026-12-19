"""Runs INSIDE the FreeCAD GUI. Started by make_animations.py; do not run directly.

Reads the job file named by the environment variable FCANIM_JOB:
  {"home": <dir of this file>, "config": <config module path>, "mode": "render"|"collisions"|"play",
   "animations": [...], "work": <frames dir>, "speed": 1.0}
For each animation: open the model, build the rig, style the view, check travel limits,
loop and rig geometry, check collisions, frame the camera, render PNG frames + meta.json,
then restore and close the document WITHOUT saving. Writes <work>/result.json and leaves
FreeCAD with exit code 0 (all good) or 1.
"""
import hashlib
import importlib.util
import json
import logging
import os
import sys
import time
import traceback

sys.dont_write_bytecode = True
JOB = json.loads(open(os.environ["FCANIM_JOB"]).read())
sys.path.insert(0, JOB["home"])
WORK = JOB["work"]
os.makedirs(WORK, exist_ok=True)
logging.basicConfig(filename=os.path.join(WORK, "fc_job.log"), level=logging.INFO,
                    format="%(asctime)s %(levelname)s %(name)s: %(message)s")
log = logging.getLogger("fc_job")
import faulthandler  # noqa: E402
_trace = open(os.path.join(WORK, "stack_dump.txt"), "w")
faulthandler.dump_traceback_later(JOB.get("watchdog", 300), repeat=True, file=_trace)  # stuck? see stack

import FreeCAD as App  # noqa: E402
import FreeCADGui as Gui  # noqa: E402

from fcanim.timeline import Timeline  # noqa: E402
from fcanim.rig import Rig  # noqa: E402
from fcanim.collision import CollisionChecker  # noqa: E402
from fcanim import camera  # noqa: E402
from fcanim.render import render  # noqa: E402


def load_config(path):
    spec = importlib.util.spec_from_file_location("project_config", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def resolve(conf_val, doc):
    return conf_val(doc) if callable(conf_val) else conf_val


def make_measure(specs):
    def measure(rig):
        out = []
        for m in specs:
            if m["kind"] == "params":
                txt = "  ".join(fmt.format(rig.values[p]) for p, fmt in m["params"])
                out.append({"label": m["label"], "value": [rig.values[p] for p, _ in m["params"]],
                            "unit": "", "text": f"{m['label']} {txt}".strip()})
            elif m["kind"] == "distance":
                best = None
                for a in m["a"]:
                    sa = rig.proxy_for(a).Shape
                    for b in m["b"]:
                        sb = rig.proxy_for(b).Shape
                        d = sa.distToShape(sb)[0]
                        best = d if best is None else min(best, d)
                out.append({"label": m["label"], "value": round(best, 2), "unit": m.get("unit", "mm"),
                            "text": f"{m['label']} {best:.1f} {m.get('unit', 'mm')}"})
        return out
    return measure


def snapshot(doc):
    return {o.Name: (o.Placement.toMatrix().A if hasattr(o, "Placement") else None,
                     getattr(o.ViewObject, "Visibility", None) if getattr(o, "ViewObject", None) else None,
                     round(o.Shape.Volume, 6) if hasattr(o, "Shape") and not o.Shape.isNull() else None)
            for o in doc.Objects}


def fmt_values(vals):
    return ", ".join(f"{k}={v:.1f}" for k, v in vals.items())


def run_animation(cfg, name, mode, speed):
    conf = cfg.ANIMATIONS[name]
    res = {"name": name, "ok": True, "checks": [], "collisions": 0}
    doc = App.openDocument(str(cfg.DOCUMENT))
    Gui.ActiveDocument = Gui.getDocument(doc.Name)
    view = Gui.ActiveDocument.ActiveView
    camera.prepare_view(view)
    before = snapshot(doc)
    log.info('%s: document open', name)
    built = conf["build"](doc) if conf.get("build") else []   # temporary objects (cables)
    if built:
        log.info('%s: built %d temporary objects', name, len(built))
    groups = resolve(conf["groups"], doc)
    obstacles = resolve(conf.get("obstacles", []), doc)
    initial = conf["initial"]
    params = {p: {**cfg.PARAMS[p], "initial": initial[p]} for p in initial}
    rig = Rig(doc, groups, params).build()
    log.info('%s: rig built (%d proxies)', name, len(rig.orig))
    styler = camera.Styler(doc)
    styler.apply(cfg.PALETTE, rig, conf.get("style", []))
    styler.hide(conf.get("hide", []))
    if conf.get("show_only"):
        styler.show_only(conf["show_only"], rig)
    rig.freeze_transparency()
    log.info('%s: styled', name)
    tl = Timeline(initial, conf["steps"], speed=speed,
                  initial_description=conf.get("initial_description", "Initial position"))
    highlight = camera.Highlighter(rig, tl.steps, conf["highlight"]) if conf.get("highlight") else None

    def check(what, ok, detail=""):
        res["checks"].append({"check": what, "ok": bool(ok), "detail": detail})
        if not ok:
            res["ok"] = False
            log.error("%s: %s FAILED %s", name, what, detail)

    # travel limits, loop continuity, rig geometry at every key position
    bad = tl.check_limits({p: cfg.PARAMS[p]["limits"] for p in initial if "limits" in cfg.PARAMS[p]})
    check("travel limits", not bad, "; ".join(bad) or "all parameters inside their limits")
    check("loop: last state = initial state", tl.is_loop())
    rig_fail = []
    for desc, vals in tl.keyframes():
        rig.set(vals)
        rig_fail += [f"{desc}: {c} ({d})" for c, ok, d in rig.self_check() if not ok]
    check("rig: pivots fixed, rotation axes, rigid groups", not rig_fail, "; ".join(rig_fail[:5]) or
          f"{len(tl.keyframes())} key positions")

    checker = CollisionChecker(doc, rig, obstacles, cfg.EXCLUDE, cfg.ALLOW,
                               volume_tol=getattr(cfg, "VOLUME_TOL", 1.0))
    rig.set({p: 0.0 if cfg.PARAMS[p].get("unit") else initial[p] for p in initial})  # as modelled
    checker.capture_baseline()
    log.info('%s: baseline %d overlaps', name, len(checker.baseline))
    rig.set(initial)
    every = conf.get("every", 1)
    nframes = tl.count()

    def collide(f):
        if f.index % every == 0 or f.key or f.index == nframes - 1:
            checker.check(f)

    measure = make_measure(conf.get("measures", []))
    t0 = time.time()
    if mode == "render":
        live = [rig.proxy_for(n) for n in conf["frame"]] if conf.get("frame") else \
            [o for o in doc.Objects if hasattr(o, "Shape") and getattr(o.ViewObject, "Visibility", False)
             and not o.Shape.isNull() and o.Shape.Volume > 0]
        pts = camera.envelope(rig, tl, live)
        clip = conf.get("frame_clip", {})
        for n in conf.get("frame_extra", []):
            for p in camera.shape_points(doc.getObject(n).Shape):
                for ax, (lo, hi) in clip.items():
                    setattr(p, ax, min(max(getattr(p, ax), lo), hi))
                pts.append(p)
        log.info('%s: envelope %d points', name, len(pts))
        spec = camera.fit(pts, conf["view"]["direction"], conf["view"].get("up", (0, 0, 1)),
                          margin=conf.get("margin", 0.05))
        meta = render(rig, tl, view, os.path.join(WORK, name), spec, measure, name,
                      extra={"title": conf["title"], "fps": cfg.FPS}, check=collide,
                      before=highlight)
        res["frames"] = len(meta["frames"])
        res["size"] = [spec["width_px"], spec["height_px"]]
        # caption sync: every frame's metadata matches its timeline frame
        sync = all(m["index"] == f.index and m["description"] == f.description
                   for m, f in zip(meta["frames"], tl.frames()))
        check("frame metadata in sync with the timeline", sync and len(meta["frames"]) == nframes)
    else:
        for f in tl.frames():
            rig.set(f.values)
            collide(f)
        res["frames"] = nframes
    res["seconds"] = round(time.time() - t0, 1)
    res["collisions"] = len(checker.collisions())
    check("no collisions", res["collisions"] == 0, f"{res['collisions']} hits")
    section = checker.report(f"{name}: {conf['title']}", fmt_values)
    lim = "\n".join(f"- {'OK  ' if c['ok'] else 'FAIL'} {c['check']}: {c['detail']}" for c in res["checks"])
    os.makedirs(os.path.join(WORK, name), exist_ok=True)
    with open(os.path.join(WORK, name, "report.md"), "w") as fh:
        fh.write(section + "\nChecks:\n\n" + lim + "\n")

    rig.restore()
    styler.restore()
    for n in built:
        if doc.getObject(n):
            doc.removeObject(n)
    doc.recompute()
    after = snapshot(doc)
    changed = [n for n in set(before) | set(after) if before.get(n) != after.get(n)]
    check("document restored (objects, placements, visibility, volumes)", not changed, ", ".join(changed[:8]))
    App.closeDocument(doc.Name)
    return res


def play(cfg, name, speed):
    if not JOB.get("exit_after_play"):
        faulthandler.cancel_dump_traceback_later()   # interactive: no watchdog
    log.info('play %s', name)
    import play as player_mod
    doc_before = None
    if JOB.get("exit_after_play"):   # test hook: play to the end offscreen, verify, exit
        d0 = App.openDocument(str(cfg.DOCUMENT))
        doc_before = snapshot(d0)
    p = player_mod.play(name, speed=speed, loops=JOB.get("loops", 1), config=cfg)
    if doc_before is not None:
        finish = p.on_finish
        ticks = []
        p.on_frame = (lambda f, inner=p.on_frame: (ticks.append(f.index), inner(f)))

        def done():
            finish()
            d = App.ActiveDocument
            changed = [n for n in set(doc_before) | set(snapshot(d)) if doc_before.get(n) != snapshot(d).get(n)]
            out = {"played_frames": len(ticks), "expected": p.timeline.count(), "restored": not changed,
                   "changed": changed[:8]}
            with open(os.path.join(WORK, "play_result.json"), "w") as fh:
                json.dump(out, fh)
            logging.shutdown()
            cleanup_temp()
            os._exit(0 if out["restored"] and out["played_frames"] == out["expected"] else 1)
        p.on_finish = done
        # offscreen Qt cannot repaint the interactive 3D view (saveImage is fine): close the view
        # window so the test exercises the player logic (timer, holds, loops, restore) only
        try:
            from PySide import QtWidgets
        except ImportError:
            from PySide6 import QtWidgets
        for sub in Gui.getMainWindow().findChildren(QtWidgets.QMdiSubWindow):
            sub.close()
        log.info('player started: %d frames', p.timeline.count())


def main():
    cfg = load_config(JOB["config"])
    mode = JOB["mode"]
    if mode == "play":
        play(cfg, JOB["animations"][0], JOB.get("speed", 1.0))
        return None
    model_before = sha256(cfg.DOCUMENT)
    results = []
    for name in JOB["animations"]:
        log.info("start %s (%s)", name, mode)
        try:
            results.append(run_animation(cfg, name, mode, JOB.get("speed", 1.0)))
        except Exception:
            log.error("%s failed:\n%s", name, traceback.format_exc())
            results.append({"name": name, "ok": False, "error": traceback.format_exc()})
        log.info("done %s", name)
    out = {"freecad": ".".join(App.Version()[:3]), "model_sha256_before": model_before,
           "model_sha256_after": sha256(cfg.DOCUMENT), "results": results}
    out["model_unchanged"] = out["model_sha256_before"] == out["model_sha256_after"]
    with open(os.path.join(WORK, "result.json"), "w") as fh:
        json.dump(out, fh, indent=1)
    return all(r.get("ok") for r in results) and out["model_unchanged"]


_TEMP_AT_START = set(os.listdir(App.getTempPath()))


def cleanup_temp():
    """os._exit skips FreeCAD's own shutdown. Remove what this run added to FreeCAD's temp
    dir: empty transient document folders and this process's lock file. Nothing else."""
    import shutil
    tmp = App.getTempPath()
    lock = f"FreeCAD_{os.getpid()}.lock"   # made at startup, before the snapshot
    for name in (set(os.listdir(tmp)) - _TEMP_AT_START) | {lock}:
        path = os.path.join(tmp, name)
        try:
            if os.path.isdir(path) and name.startswith("FreeCAD_Doc_") and not os.listdir(path):
                shutil.rmtree(path)
            elif name == lock and os.path.exists(path):
                os.remove(path)
        except OSError:
            pass


def _run():
    try:
        ok = main()
    except Exception:
        log.error("job failed:\n%s", traceback.format_exc())
        ok = False
    if JOB["mode"] != "play":
        logging.shutdown()
        cleanup_temp()
        os._exit(0 if ok else 1)


# start once the GUI event loop runs (the main window and its views are fully up)
try:
    from PySide import QtCore
except ImportError:
    from PySide6 import QtCore
QtCore.QTimer.singleShot(0, _run)
