"""Interactive playback inside the FreeCAD GUI with a Qt timer.

    player = Player(rig, timeline, fps=12, on_finish=cleanup)
    player.start()      # returns at once; the timer drives the frames
    player.stop()       # stops and calls on_finish

The 3D view stays interactive while it plays (you can rotate and zoom).
"""
import logging
import traceback

try:
    from PySide import QtCore
except ImportError:  # FreeCAD builds without the PySide shim
    from PySide6 import QtCore



log = logging.getLogger("fcanim.playback")


class Player:
    def __init__(self, rig, timeline, fps=12, loops=1, on_frame=None, on_finish=None):
        self.rig, self.timeline, self.fps, self.loops = rig, timeline, fps, loops
        self.on_frame, self.on_finish = on_frame, on_finish
        self.frames = list(timeline.frames())
        self.i, self.loop, self.wait = 0, 0, 0
        self.timer = QtCore.QTimer()
        self.timer.timeout.connect(self._tick)

    def start(self):
        self.rig.set(self.timeline.initial)
        self.timer.start(int(1000 / self.fps))
        return self

    def _tick(self):
        try:
            self._step()
        except Exception:   # an exception in a Qt slot would only reach the report view
            log.error("playback stopped:\n%s", traceback.format_exc())
            try:
                import FreeCAD
                FreeCAD.Console.PrintError("fcanim playback stopped:\n" + traceback.format_exc())
            except Exception:
                pass
            self.stop()

    def _step(self):
        if self.i == 0 and self.loop == 0 and self.wait == 0:
            log.info("first tick")
        if self.wait > 0:
            self.wait -= 1
            return
        if self.i >= len(self.frames):
            self.loop += 1
            if self.loops and self.loop >= self.loops:
                self.stop()
                return
            self.i = 0
        f = self.frames[self.i]
        self.rig.set(f.values)   # the event loop repaints between ticks
        if self.on_frame:
            self.on_frame(f)
        self.wait = f.hold
        self.i += 1

    def stop(self):
        self.timer.stop()
        if self.on_finish:
            cb, self.on_finish = self.on_finish, None
            cb()
