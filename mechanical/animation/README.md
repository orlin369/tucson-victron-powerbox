# Mechanical animations

Animated GIFs of the power box, rendered from the real geometry in [../Tucson.FCStd](../Tucson.FCStd) with FreeCAD's own 3D view. One command checks every motion for collisions, renders the frames and encodes the GIFs. The output goes to [../images/animations/](../images/animations/), and the check results to [collision_report.md](collision_report.md).

| GIF | Shows |
|---|---|
| [build_all.gif](../images/animations/build_all.gif) | The whole build in one GIF (56 s): the box assembly, the equipment fitting and the wiring as three chapters, each without its way back to the start, cross-fading into the next. Built from the frames of those three animations, so it is made whenever all three are rendered in one run. |
| [box_assembly.gif](../images/animations/box_assembly.gif) | How to build the wooden box, in build order. It starts with the exploded view: base P1, rear panel P2, two dividers P3 and the battery stop B1, with 14 Confirmat 7x50 and 2 screws 4x35. Then each part and each screw group moves into place. The MDF is see-through so the screws stay visible, and the part being fitted is shown in orange. Ten numbered steps, then back to the exploded view. |
| [equipment_install.gif](../images/animations/equipment_install.gif) | Fitting the equipment into the finished box, in fitting order: fittings, busbars W2/W3, smallBMS NG, aluminium plates, MPPT, Orion XS, inverter, DIN rail, S1, F1–F5 and K1, comb busbar W1, then the battery and strap. The part being fitted is shown in orange; each caption names the screws. Then everything comes out again, in two waves. |
| [wiring.gif](../images/animations/wiring.gif) | Wiring the equipped box, seen from behind with the rear panel as a wireframe. The 20 cables inside the box from schematic folio 2 and the folio 3 wire schedule appear in ten steps: PE, battery minus, battery plus, S1 to F1, then the inverter, Orion XS, MPPT and smallBMS branches, the BMS cords and the control wires through K1. Cable colours and diameters follow the wire schedule; the cables being added are shown in cyan. The external cables (X1 car plug, G2 PV module, SW1) are not shown. |
| [powerbox_cycle.gif](../images/animations/powerbox_cycle.gif) | The complete cycle. The battery slides in over batten B1 and drops 22 mm, and the strap is fitted. F1–F5 switch on in commissioning order, then shut down in reverse. The strap comes off and the battery comes out. |
| [battery_install.gif](../images/animations/battery_install.gif) | Battery installation close up. The inverter side is see-through. The caption shows the live clearance over B1 and under the MCBs/K1/S1. |
| [mcb_switching.gif](../images/animations/mcb_switching.gif) | The DIN rail: F1–F5 toggles on their pivot axis, switch-on order and shutdown, angles in the caption. |
| [boot_loading.gif](../images/animations/boot_loading.gif) | The box going into the Tucson NX4 boot: through the tailgate, set down, pushed against the left wheel arch, slid back to the backrest, then unloaded. |

## What moves, and why these motions

The box is a fixed enclosure: no hinges, slides or springs. The only moving parts in the model are the five MCB toggle handles. The other motions are operations: putting the battery in and taking it out, and loading the box into the car. Each is the only path the geometry allows.

| Motion | Parameter(s) | Range | Taken from the model |
|---|---|---|---|
| Battery in/out | `battery_dy` (depth), `battery_dz` (lift) | −230…0 mm, 0…22 mm | The battery sits behind the 20 mm batten B1 (top z = 40), 4 mm from each divider. So the only way in is 2 mm above B1, back to y = 34, then down 22 mm. On the way, the MCBs (from z = 296.9) leave about 20 mm above the lid. |
| Hold-down strap | `strap` (opacity) | 0…1 | The strap wraps the battery, so it can't be on while the battery moves. It is faded in and out, not moved. |
| MCB toggles F1–F5 | `f1_angle` … `f5_angle` | −25° (OFF) … +25° (ON) | Each handle rotates about an axis along X through z = 352.4, the handle centre on the 129.5 mm front face. |
| Box assembly (wood) | `rear_z`, `d1_y`, `d2_y`, `b1_z`; screw groups `s_rear`, `s_d1_base`, `s_d2_base`, `s_d1_rear`, `s_d2_rear`, `s_b1` | 0…230 mm (P2 up), −270…0 mm (dividers in from the front), 0…170 mm (B1 up), screws 0…1 × 70 mm out along their own axis | The base stays put. Every part moves along the only direction it can be fitted from: P2 down onto the back edge, the dividers in from the front against P2, B1 down between the dividers. Each screw group is a subset of one screw object (`MtBoxScrews[0-7]` and so on), driven out 70 mm along its axis. |
| Equipment onto the box | `bus_z`, `bms_y`, `plates_x`, `mppt_x`, `orion_x`, `inv_x`, `rail_y`, `s1_y`, `gear_y`, `w1_z`; `fittings` (opacity); battery and strap as above | 90…260 mm out along the normal of the mounting face | Each device moves along the normal of the face it is screwed to, with its screws. The model has no mounting holes: the devices are solid and the screws sit in them, so a screw driven on its own would cut through its device. The screw tips enter the wood as the device arrives, and stay within the as-modelled overlap. The order keeps every path clear: the smallBMS goes in before the MPPT and Orion, the busbars before both. On the way out, the side devices leave before the smallBMS and the busbars. |
| Wiring | `c_pe`, `c_bneg`, `c_bpos`, `c_s1f1`, `c_inv`, `c_orion`, `c_mppt`, `c_bms`, `c_cords`, `c_ctrl` (opacity) | 0…1 | The cables are not in the model. `CABLES` in the config lists each one as a polyline with its outer diameter and colour (10 mm² 7.5 mm, 6 mm² 6 mm, 4 mm² 5 mm, 0.75 mm² 2.6 mm, BMS cord 4.5 mm). `fcanim/cable.py` builds them as tubes in memory before the run and removes them afterwards. The routes use the rear channel above the battery and under the DIN gear, the slots in both dividers, the gap behind the inverter, and the free column behind the MPPT and Orion down to W2/W3. In the slots, every cable lies inside the stadium-shaped opening (22 mm wide, round ends r 11) of the rubber trim, with at least 0.4 mm to spare. Every cable is collision-checked against the box and all devices; cables are not checked against each other, because they bundle and cross. |
| Box into the boot | `box_x`, `box_y`, `box_z` | 0…20, −850…0, 0…30 mm | The tailgate opening starts at x = 7.5 mm but the box sits at x = 0 against the arch. So it goes in 20 mm to the right, 30 mm above the sill, then is set down, pushed left and slid back. |

All parameters are absolute; 0 means as modelled. The box assembly starts and ends exploded; the equipment animation starts and ends with the empty box. The cycle and the battery animation start with the battery out and the MCBs OFF. The MCB animation starts with the battery in and the MCBs OFF. The boot animation starts with the box behind the car. Every animation ends where it started, so the GIFs loop seamlessly; the run checks this.

**Assumptions** (not in the model, so marked `ASSUMPTION` in [tucson_config.py](tucson_config.py)):
- The toggle pivot is 6 mm behind the MCB front face (y = 135.5). The swing is ±25°, with ON = lever up (as on the Acti9).
- The model has no recess for the toggle, so the lever base overlaps the MCB body when tilted. This overlap is allowed by name in the configuration and listed in the report.
- S1's knob is not modelled, so S1 is mentioned in the captions but doesn't move.
- The boot is the approximate model from the `BootParams` sheet, not a scan of the car.
- **Wiring:** the devices are plain blocks, so every terminal point is assumed: battery M8 terminals and BMS cords on the lid at the front edge (the main README puts the terminal edge to the front), S1 studs and the F1–F5 feeds on their bottom faces, the K1 socket terminals on its bottom face, inverter terminals on top (DC end up), Orion, MPPT and smallBMS terminals on their bottom faces (the smallBMS cords on top), and the W2/W3 cable ends at the clamp screws. Lugs, ferrules and bend radii are not modelled. Wire 3 (F1 to W1) is the comb busbar itself.
- The MCB switch-on order is F1 (feeds the comb busbar), F2 AUX, F3 inverter, F5 MPPT, F4 Orion. This follows schematic folio 2 and the commissioning stages in the main README.

## Requirements

- **FreeCAD 1.1+, GUI build.** The frames come from its 3D view (`ActiveView.saveImage()`). The snap, AppImage and distribution packages all work. Tested with the snap, FreeCAD 1.1.4.
- **Python 3 with Pillow**, for the GIFs. It runs in the system Python, outside FreeCAD.
- No display is needed: FreeCAD runs with `QT_QPA_PLATFORM=offscreen`. If offscreen OpenGL doesn't work on a machine, use `--display xvfb`, which needs `xvfb-run`.

## Commands

Run these from the repository root:

```bash
python3 mechanical/animation/make_animations.py                      # check + render + GIFs, all seven
python3 mechanical/animation/make_animations.py --only mcb_switching # just one
python3 mechanical/animation/make_animations.py check                # collision/limit checks only, no images
python3 mechanical/animation/make_animations.py render --work-dir /some/dir   # frames + meta.json, kept
python3 mechanical/animation/make_animations.py gif --frames-dir /some/dir    # GIFs from kept frames
python3 mechanical/animation/make_animations.py play battery_install # opens FreeCAD and plays it
python3 mechanical/animation/make_animations.py list
```

Options:

| Option | Default | Effect |
|---|---|---|
| `--only NAME …` | all | Animations to process. |
| `--speed F` | 1.0 | Frame counts are divided by F: 2 = half the frames, twice as fast. |
| `--fps N` | 12 | GIF playback rate (83 ms per frame); pauses are multiples of it. |
| `--width PX` | 800 | GIF width; height follows the content. |
| `--crossfade N` | 0 | N blended frames from the last image back to the first. Not needed here, because every animation already ends where it starts. |
| `--display` | offscreen | `offscreen`, `xvfb` or `native` (needs a desktop session). |
| `--freecad PATH` | auto | The FreeCAD GUI executable. Without it, the runner tries `$FREECAD`, then `freecad` and `FreeCAD` on the `PATH`. |
| `--work-dir DIR` / `--keep-frames` | temp dir, deleted | Where the PNG frames go, and whether to keep them. With the snap, the default temp dir is under `~/snap/freecad/common/tmp`, because the snap has a private `/tmp`. |

The exit code is 0 only when every check passes and the model file is unchanged.

**Playback in an open FreeCAD.** In the Python console:

```python
import sys; sys.path.insert(0, "/path/to/tucson-victron-powerbox/mechanical/animation")
import play; p = play.play("powerbox_cycle")      # p.stop() ends it early
```

The view stays interactive while it plays. When the animation ends, the model is restored. Nothing is saved, but FreeCAD may still mark the document as modified.

## How it works

```
make_animations.py   runner (system Python): finds FreeCAD, runs the job, writes the report, makes GIFs
fc_job.py            job inside FreeCAD: per animation open -> rig -> style -> checks -> frames -> restore
play.py              interactive playback in a running FreeCAD
tucson_config.py     everything project-specific: parameters, moving groups, palette, sequences,
                     views, measurements, allowed overlaps
fcanim/              generic, reusable in other FreeCAD projects:
  timeline.py          steps -> frames, cosine easing        (pure Python)
  rig.py               moving parts via spreadsheet + Expressions
  collision.py         bounding boxes -> Shape.common() volumes -> distToShape() contacts
  camera.py            palette, transparency, hiding; fixed orthographic camera from the motion envelope
  render.py            numbered PNG frames + meta.json per frame
  playback.py          Qt-timer player
  gif.py               Pillow encoder (also usable alone: python3 -m fcanim.gif FRAMES OUT.gif)
```

- **The model is never moved.** The battery's placement drives the dividers through expressions, so moving the real battery would rebuild the box around it. For each moving part the rig adds an in-memory copy (`Anim_<name>`) and hides the original. A spreadsheet `AnimParams` holds one alias per parameter, and the copy's `Placement` is a FreeCAD expression over those aliases. For a toggle, the expression is `placement(T) * placement(pivot; rotation(axis; AnimParams.f1_angle)) * placement(-pivot)`. Animating means writing the cells and recomputing. Afterwards the copies, the sheet and every colour change are removed. The run compares the objects, placements, visibility and volumes before and after, and the SHA-256 of `Tucson.FCStd`.
- **Timeline.** Each step names absolute targets, a frame count and an optional pause. Parameters a step doesn't name keep their value, so moves can run at the same time or one after another. Easing is `0.5 − 0.5·cos(πt)`, so every move starts and stops smoothly. A pause becomes a longer GIF frame, not repeated frames.
- **Camera.** The view is orthographic, along a fixed direction per animation. The run collects the bounding-box corners of every solid at every key position (the full movement envelope), projects them onto the screen plane and sets the camera once. The near and far planes are set explicitly, so nothing is clipped. If anything moves the camera, the next frame re-applies it and logs a warning. The image size follows the envelope's aspect ratio, with the short side at least 960 px.
- **Collisions.** Every checked frame tests each moving solid against all fixed solids and against the solids of other moving groups:
  1. Bounding boxes filter the pairs.
  2. `Shape.common()` gives the overlap volume. More than 1 mm³ counts as an overlap.
  3. For smaller overlaps, `distToShape()` tells a contact (faces touching) from a clearance.

  Overlaps that already exist in the as-modelled state (screws in wood and the like) are the baseline, and count only if they grow. Pairs in `ALLOW` are listed with their reason. Lettering is excluded.
- **Frame metadata.** `meta.json` lists, for every frame: its number, the operation, all parameter values, each group's displacement and rotation, and the measurements (distances with units). The GIF captions are drawn from it, and the run checks that the metadata matches the timeline.
- **GIF.** The encoder:
  - finds frames by their number and crops all frames to the same union of the content;
  - resizes with Lanczos to 800 px;
  - builds one adaptive palette from a sample of frames, with no dithering, so colours stay stable without shimmer;
  - loops forever, and stores the pauses as frame durations.

## Extending

- **New motion:** add parameters to `PARAMS` with their limits. Then add a group to a groups function: `move` (x/y/z parameters), `rotate` (axis, pivot, angle parameter), `fade` (opacity), optionally with a `parent` move group to follow. Use object names from the model.
- **New animation:** add an entry to `ANIMATIONS` with:
  - `title`, `groups`, `initial`, `steps` and `view.direction` (from the target toward the camera, in model axes);
  - optionally `frame` (the objects that set the framing), `style` (overrides, e.g. transparency), `hide`, `measures`, `obstacles` and `every` (collision-check frame step);
  - optionally `build` (a function that adds temporary objects, e.g. cables, before the run; they are removed afterwards), `show_only` (object name patterns: everything else is hidden), `highlight` (a colour for the groups the current step moves; a step with `highlight=False` is not coloured) and `initial_description` (the caption of frame 0).
- **Static parts that appear:** a `fade` group with `"check": True` is collision-tested where it is, with no as-modelled baseline. Two such groups are not tested against each other. The wiring cables use this.
- **Part of an object:** a group's object can be `Name[0-7,12]`. That moves only those solids of the object (in `Shape.Solids` order); the rest stay in place as an obstacle. This is how single screws of one screw array move.
- **Combined GIF:** add an entry to `SEQUENCES` with `chapters` (animation names), `titles` and `skip` (step descriptions to leave out, by prefix). `fcanim.gif.make_sequence` fits each chapter, with its own crop, onto one canvas and uses one palette for the whole GIF.
- **Another project:** copy `fcanim/` and write a config like `tucson_config.py`. `fc_job.py` and `make_animations.py` only need the config path, the document, `PARAMS`, `PALETTE`, `ANIMATIONS`, `EXCLUDE` and `ALLOW`.

## Known limitations

- **Discrete collision checks.** Only rendered or checked frames are tested. A part moving more than its own thickness between two frames could pass through something unseen. Here the fastest motion is the boot loading, at about 30 mm per frame. That is far thinner than any part it could hit; key positions are always checked, and the boot obstacles are 10–20 mm walls. Use a smaller `every` or more frames for thinner parts.
- **Assembly order is shown, not checked.** The collision check proves that each part can move into place along its path. It doesn't check that a clamp or a drill fits, or that the glue is applied in time. Pilot holes, clamping and glue are in the captions only.
- **Rigid-body motion only.** The strap doesn't wrap and unwrap; it fades. Cables are not modelled.
- **Approximate boot.** The boot model comes from the `BootParams` sheet. Measure the car and correct the sheet before trusting the boot clearances.
- **Lighting.** FreeCAD's headlight brightens the toggle top faces when they tilt up. That is lighting, not a colour change.
- **Offscreen repaint.** On Qt's `offscreen` platform, repainting the interactive 3D view can block (`saveImage()` uses its own offscreen renderer and is not affected). So the batch job never runs the Qt event loop between frames. If FreeCAD's first paint blocks at startup, which happens now and then, the runner stops the run after 240 s without progress and retries once; the stack is in `stack_dump.txt` in the work dir. Interactive playback needs a real desktop session. Its logic (timer, pauses, loops, restore) is tested offscreen with the 3D view closed: 41 of 41 frames played, model restored.
- **Partial runs.** `--only` writes its report into the work dir. `collision_report.md` is written only by a run over all animations.
- **FreeCAD temp files.** The job exits with `os._exit`, so FreeCAD's normal shutdown doesn't run. The job removes its empty document folders itself. Its lock file is removed by the next FreeCAD start, so at most one stale lock is left in FreeCAD's temp dir.
