"""Keyframe timeline with cosine easing. Pure Python: no FreeCAD needed.

A sequence is a list of steps. Each step moves some parameters from their current values
to absolute targets over a number of frames, then optionally holds (pause). Parameters a
step does not name keep their value, so steps can move several parameters at once
(simultaneous) or one after another (sequential).

    ease(t) = 0.5 - 0.5 * cos(pi * t)
    value   = start + (target - start) * ease(t)
"""
from dataclasses import dataclass, field
import math


def ease(t):
    """Cosine ease-in/ease-out on 0..1: zero speed at both ends."""
    t = min(max(t, 0.0), 1.0)
    return 0.5 - 0.5 * math.cos(math.pi * t)


@dataclass
class Step:
    description: str
    targets: dict = field(default_factory=dict)   # parameter -> absolute target value
    frames: int = 12                               # frames for the move (0 = jump)
    pause: int = 0                                 # extra hold, in frames, after the move
    key: bool = False                              # important position: always collision-checked
    highlight: bool = True                         # a Highlighter may colour the parts it moves


@dataclass
class Frame:
    index: int          # 0-based frame number in the whole animation
    step: int           # step index
    description: str
    t: float            # linear progress within the step, 0..1
    eased: float        # ease(t)
    values: dict        # absolute value of every parameter at this frame
    hold: int = 0       # extra frames to hold this image (pause), used by the GIF encoder
    key: bool = False   # last frame of a key step


class Timeline:
    """Expand a step list into frames with absolute parameter values."""

    def __init__(self, initial, steps, speed=1.0, initial_description="Initial position"):
        self.initial = dict(initial)
        self.initial_description = initial_description
        self.steps = [s if isinstance(s, Step) else Step(**s) for s in steps]
        self.speed = speed
        unknown = {k for s in self.steps for k in s.targets} - set(self.initial)
        if unknown:
            raise ValueError(f"steps use parameters without an initial value: {sorted(unknown)}")

    def _n(self, frames):
        return 0 if frames <= 0 else max(1, round(frames / self.speed))

    def frames(self):
        """Yield Frame objects. Frame 0 is the initial state; each step adds its frames.

        Step with frames=n gives n frames at t = 1/n .. 1 (the start was the previous frame)."""
        cur = dict(self.initial)
        idx = 0
        yield Frame(0, -1, self.initial_description, 0.0, 0.0, dict(cur))
        for si, s in enumerate(self.steps):
            start = dict(cur)
            n = self._n(s.frames)
            if n == 0:
                cur.update(s.targets)
            for i in range(1, n + 1):
                t = i / n
                e = ease(t)
                for k, tgt in s.targets.items():
                    cur[k] = start[k] + (tgt - start[k]) * e
                idx += 1
                last = i == n
                yield Frame(idx, si, s.description, t, e, dict(cur),
                            hold=self._n(s.pause) if last else 0, key=last and s.key)
            if n == 0:
                idx += 1
                yield Frame(idx, si, s.description, 1.0, 1.0, dict(cur),
                            hold=self._n(s.pause), key=s.key)

    def keyframes(self):
        """The state after every step: the positions that matter (for checks)."""
        out = [(self.initial_description, dict(self.initial))]
        cur = dict(self.initial)
        for s in self.steps:
            cur.update(s.targets)
            out.append((s.description, dict(cur)))
        return out

    def is_loop(self, tol=1e-9):
        """True when the last state equals the initial state (seamless GIF loop)."""
        end = self.keyframes()[-1][1]
        return all(abs(end[k] - v) <= tol for k, v in self.initial.items())

    def ranges(self):
        """Min/max reached by each parameter (envelope and travel-limit checks)."""
        lo, hi = dict(self.initial), dict(self.initial)
        for _, vals in self.keyframes():   # easing never overshoots: keyframes bound all frames
            for k, v in vals.items():
                lo[k], hi[k] = min(lo[k], v), max(hi[k], v)
        return lo, hi

    def check_limits(self, limits):
        """limits: {param: (min, max)} -> list of violations (text)."""
        lo, hi = self.ranges()
        bad = []
        for k, (mn, mx) in limits.items():
            if k in lo and (lo[k] < mn - 1e-9 or hi[k] > mx + 1e-9):
                bad.append(f"{k}: travel {lo[k]:g}..{hi[k]:g} outside limit {mn:g}..{mx:g}")
        return bad

    def count(self):
        return sum(1 for _ in self.frames())
