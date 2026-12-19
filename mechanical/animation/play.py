"""Interactive playback inside a running FreeCAD (1.1+). In FreeCAD's Python console:

    import sys; sys.path.insert(0, "<repo>/mechanical/animation")
    import play; p = play.play("battery_install")      # or powerbox_cycle, mcb_switching, boot_loading
    p.stop()                                            # stop early (the model is restored)

Uses Tucson.FCStd if it is already open, otherwise opens it. The model is restored when
the animation ends: proxies and the AnimParams sheet are removed, colours and visibility
come back. Nothing is saved; FreeCAD may still mark the document as modified, so close it
without saving (or just keep working; the geometry is as before).
"""
import importlib.util
import os
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import FreeCAD as App  # noqa: E402
import FreeCADGui as Gui  # noqa: E402

from fcanim import camera  # noqa: E402
from fcanim.playback import Player  # noqa: E402
from fcanim.rig import Rig  # noqa: E402
from fcanim.timeline import Timeline  # noqa: E402


def load_config(path=os.path.join(HERE, "tucson_config.py")):
    spec = importlib.util.spec_from_file_location("project_config", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def play(name, speed=1.0, loops=1, fps=None, config=None):
    cfg = config or load_config()
    conf = cfg.ANIMATIONS[name]
    target = os.path.realpath(str(cfg.DOCUMENT))
    doc = next((d for d in App.listDocuments().values() if d.FileName and os.path.realpath(d.FileName) == target), None)
    doc = doc or App.openDocument(str(cfg.DOCUMENT))
    App.setActiveDocument(doc.Name)
    Gui.ActiveDocument = Gui.getDocument(doc.Name)
    initial = conf["initial"]
    built = conf["build"](doc) if conf.get("build") else []   # temporary objects (cables)
    groups = conf["groups"](doc) if callable(conf["groups"]) else conf["groups"]
    rig = Rig(doc, groups, {p: {**cfg.PARAMS[p], "initial": initial[p]} for p in initial}).build()
    styler = camera.Styler(doc)
    styler.apply(cfg.PALETTE, rig, conf.get("style", []))
    styler.hide(conf.get("hide", []))
    if conf.get("show_only"):
        styler.show_only(conf["show_only"], rig)
    rig.freeze_transparency()
    tl = Timeline(initial, conf["steps"], speed=speed,
                  initial_description=conf.get("initial_description", "Initial position"))
    highlight = camera.Highlighter(rig, tl.steps, conf["highlight"]) if conf.get("highlight") else None
    view = Gui.ActiveDocument.ActiveView
    view.setCameraType("Orthographic")
    view.viewIsometric()
    view.fitAll()

    def status(f):
        if highlight:
            highlight(f)
        mw = Gui.getMainWindow()
        mw.statusBar().showMessage(f"{name}  frame {f.index}: {f.description}")

    def done():
        rig.restore()
        styler.restore()
        for n in built:
            if doc.getObject(n):
                doc.removeObject(n)
        doc.recompute()
        App.Console.PrintMessage(f"fcanim: {name} finished; model restored (nothing saved)\n")

    App.Console.PrintMessage(f"fcanim: playing {name}, {tl.count()} frames at {fps or cfg.FPS} fps\n")
    player = Player(rig, tl, fps=fps or cfg.FPS, loops=loops, on_frame=status, on_finish=done)
    Gui._fcanim_player = player   # keep a reference so the timer is not garbage-collected
    return player.start()
