---
name: mechanical-animations
description: Render, check or extend the collision-checked mechanical animation GIFs of the TUCSON power box (wooden box assembly, equipment install, wiring, battery install, F1-F5 MCB switching, full cycle, loading into the Tucson boot) from mechanical/Tucson.FCStd into mechanical/images/animations/, and refresh mechanical/animation/collision_report.md. Use whenever the user asks for an animation, GIF or video of the box, a collision/clearance check of a motion, a new motion or view, or after a model change that moves the battery, the DIN gear or the box outline.
---

# Mechanical animations (FreeCAD → collision check → GIF)

Everything lives in [mechanical/animation/](../../../mechanical/animation/). Its
[README](../../../mechanical/animation/README.md) holds the motions, the assumptions, the
options and the limitations. Run every command from the repository root.

```
python3 mechanical/animation/make_animations.py                 # check + render + GIFs, all seven (~17 min)
python3 mechanical/animation/make_animations.py check           # collisions/limits only (~2.5 min)
python3 mechanical/animation/make_animations.py --only mcb_switching --keep-frames
python3 mechanical/animation/make_animations.py list
```

The exit code is 0 only if every check passed and `Tucson.FCStd` is unchanged (SHA-256).

## Architecture (keep it)

- **The model is never moved or saved.** The `Battery` placement drives the dividers
  through expressions, so moving the real parts breaks the layout. `fcanim/rig.py` makes
  in-memory copies (`Anim_<name>`) with a `Placement` expression over an `AnimParams` sheet,
  hides the originals, and `restore()` removes everything again. Never put `Params`
  into the `.FCStd`: that is the Shelly approach, and it means merging the GUI data back
  after a console save.
- **Project data only in `tucson_config.py`** (PARAMS with limits, groups, PALETTE,
  ANIMATIONS, ALLOW, EXCLUDE). `fcanim/` stays generic.
- **Every animation ends where it started** (seamless loop; checked).

## Environment facts (learned the hard way)

- FreeCAD is the snap (1.1.4). `freecad.cmd FILE.py` does nothing; use the GUI `freecad`
  with `QT_QPA_PLATFORM=offscreen` (the runner does this). The snap has a private `/tmp`,
  so frames go to `~/snap/freecad/common/tmp/` (the runner picks it).
- On the offscreen platform, **repainting the 3D view blocks**: never call
  `Gui.updateGui()` or let the event loop paint between frames. `saveImage()` is fine.
  FreeCAD's first paint sometimes blocks at startup. The runner stops a run with no log
  progress for 240 s and retries once (`stack_dump.txt` in the work dir).
- The job starts from `QTimer.singleShot(0, …)`. Running at import time hangs on `ActiveView`.
- `view.getCameraNode()` needs `from pivy import coin` first. The camera near and far planes
  must be set explicitly, or offscreen frames are blank.
- Find the boot's objects through `Group` membership, not `OutListRecursive`:
  `BootParams` references `Battery.TotalHeight`, which once dropped the battery out of
  the moving box. The collision check caught it (the box passed through the battery).
- Never hide a group (`TucsonBoot`): showing it again also shows the hidden Cut tools.

## After a run

1. Read the runner output: every line `ok`, no `FAIL`.
2. Look at the frames, not only the numbers. Make a contact sheet from the GIF
   (PIL `ImageSequence`, about 6 frames) and check the framing, the colours and the captions.
3. Loop and camera: the first frame equals the last (image area), and in `mcb_switching` only the
   handle area changes (about 4 % of the pixels).
4. Report the hits to the user. A real interference is a finding about the model: do not
   change the model or add to `ALLOW` without asking, and give a reason with every
   `ALLOW` entry.
5. `--only` runs write their report to the work dir. Only an all-animation run updates
   `collision_report.md`, so finish with a full run before committing.
6. Commit on `main` only when asked: GIFs, `collision_report.md` and any code or config
   changes together.

## Extending

- A new motion needs a parameter in `PARAMS` (with limits) and a group: `move`, `rotate`
  (axis, pivot, angle) or `fade`, optionally with a `parent`.
- A new animation needs an entry in `ANIMATIONS`: `steps` of
  `dict(description, targets, frames, pause, key)`, `view.direction`, and optionally
  `frame`, `style`, `hide`, `measures`, `obstacles`, `every`, `show_only`, `highlight`
  and `initial_description`. A step can set `highlight=False`.
- `Name[0-7,12]` in a group moves only those solids of one object (single screws of a
  screw array); the rest become a static obstacle `Anim_<name>_rest`.
- `SEQUENCES` joins animations into one GIF (`build_all` = box, equipment, wiring). It is
  built only when all its chapters are rendered in the same run.
- Cables are not in the model: `CABLES` in the config (polylines from the wire schedule),
  built by `fcanim/cable.py` through the animation's `build` hook. Their groups are
  `fade` + `"check": True`. The divider slots are stadium-shaped (22 mm wide, r 11 ends):
  check that every cable fits inside, and probe new routes against the box before rendering.
- Devices are solid blocks with no mounting holes: move each device with its screws in one
  group; don't drive screws on their own. Moving several parts at once (a reset) can make
  paths cross: the checker finds it; split the move into waves.
- In `box_assembly` and `equipment_install` the captions differ between the first and the last frame, so compare
  the image area above the caption band for the loop check.
- Values not in the model (pivot positions, swing angles) are marked `ASSUMPTION` and
  listed in the animation README.
