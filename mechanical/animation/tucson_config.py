"""Animation configuration for the TUCSON power box (../Tucson.FCStd).

Everything project-specific lives here; fcanim/ is generic. Values come from the model
(see the notes); the assumptions are marked ASSUMPTION and listed in README.md.

Coordinates (model): X along the box (left -> right, 0..429.8), Y depth (front 0 ->
rear 220), Z up (base underside 0). The box front faces the tailgate in the boot model.
"""
from pathlib import Path

HERE = Path(__file__).resolve().parent
DOCUMENT = HERE.parent / "Tucson.FCStd"
OUTPUT_DIR = HERE.parent / "renders" / "animations"
REPORT = HERE / "collision_report.md"
FPS = 12                      # GIF playback: 12 frames/s = 83 ms per frame
GIF_WIDTH = 800

# ------------------------------------------------------------------ geometry from the model
# MCB toggles F1..F5 (DinF<n>Handle): a 12 x 20 x 1.5 mm plate on the front face (y = 129.5)
# with a 10 x 9 mm lever, centred at z = 352.4. The model shows them straight out (neutral).
HANDLE_PIVOT = (0.0, 135.5, 352.4)   # ASSUMPTION: axis 6 mm behind the front face, along X
HANDLE_ON, HANDLE_OFF = 25.0, -25.0  # ASSUMPTION: +-25 deg swing; ON = lever up (Acti9)
HANDLE_AXIS = (-1, 0, 0)             # + angle lifts the lever tip (checked by the rig self-test)

# Battery (Battery, 197.2 x 160.3 x 234.7, at x 116.3, y 34, z 20) sits between the dividers
# (4 mm each side) behind the 20 x 20 batten B1 (MtBatteryCleat, y 14..34, z 20..40).
# Only path in: held 2 mm above the batten top (dz = +22), slid back, lowered 22 mm.
# The DIN gear above (MCB bodies from z 296.9) leaves ~20 mm over the battery on the way.
BATTERY_LIFT = 22.0                  # 40 (batten top) + 2 mm - 20 (base top)
BATTERY_OUT = -230.0                 # battery back face (y 194.3) clear of the base front (y 0)

# Boot (TucsonBoot group, BootParams sheet): the box is in its as-modelled place at x = 0
# (against the left wheel arch) and y = 0 (rear panel top edge on the raked backrest).
# The tailgate opening starts at x = 7.5, so the box goes in 20 mm to the right, lifted
# 30 mm over the sill, then is set down, pushed left and slid back.
BOOT_START = {"box_x": 20.0, "box_y": -850.0, "box_z": 30.0}   # outside: front of the frame plate y -566

MCBS = ["F1", "F2", "F3", "F4", "F5"]
LETTERING = ["*Name", "*Print"]


def _members(group):
    """Objects in a group and its sub-groups (membership, not dependencies: BootParams
    references Battery.TotalHeight, so OutListRecursive would pull the battery in)."""
    out = []
    for o in group.Group:
        out.append(o)
        if hasattr(o, "Group"):
            out += _members(o)
    return out


def box_objects(doc):
    """Every visible solid of the box (not the boot, not helper objects)."""
    boot = {o.Name for o in _members(doc.getObject("TucsonBoot"))} | {"TucsonBoot"}
    out = []
    for o in doc.Objects:
        if o.Name in boot or not hasattr(o, "Shape") or o.Shape.isNull() or o.Shape.Volume <= 0:
            continue
        if o.TypeId.startswith("App::") or o.TypeId.startswith("Spreadsheet"):
            continue
        if getattr(o, "Visibility", False):
            out.append(o.Name)
    return out


def boot_objects(doc):
    return [o.Name for o in _members(doc.getObject("TucsonBoot"))
            if hasattr(o, "Shape") and o.Visibility and not o.Shape.isNull()]


# ------------------------------------------------------------------ parameters
PARAMS = {
    "battery_dy": {"unit": "mm", "initial": 0.0, "limits": (BATTERY_OUT, 0.0)},
    "battery_dz": {"unit": "mm", "initial": 0.0, "limits": (0.0, BATTERY_LIFT)},
    "strap": {"unit": "", "initial": 1.0, "limits": (0.0, 1.0)},
    **{f"{f.lower()}_angle": {"unit": "deg", "initial": 0.0, "limits": (HANDLE_OFF, HANDLE_ON)} for f in MCBS},
    "box_x": {"unit": "mm", "initial": 0.0, "limits": (0.0, 40.0)},
    "box_y": {"unit": "mm", "initial": 0.0, "limits": (-900.0, 0.0)},
    "box_z": {"unit": "mm", "initial": 0.0, "limits": (0.0, 40.0)},
}


def groups_box_internal(doc=None):
    g = {
        "battery": {"objects": ["Battery", "BatteryName"], "move": {"y": "battery_dy", "z": "battery_dz"}},
        "strap": {"objects": ["MtBatteryStrap", "MtStrapBuckle"], "fade": "strap"},
    }
    for f in MCBS:
        g[f.lower()] = {"objects": [f"Din{f}Handle"],
                        "rotate": {"axis": HANDLE_AXIS, "pivot": HANDLE_PIVOT, "angle": f"{f.lower()}_angle"}}
    return g


def groups_boot(doc):
    return {"box": {"objects": box_objects(doc), "move": {"x": "box_x", "y": "box_y", "z": "box_z"}}}


# ------------------------------------------------------------------ palette (engineering)
PALETTE = [
    {"match": LETTERING, "color": None},                                     # keep model colours
    {"match": ["TucsonBoot", "Boot*"], "color": "#c9ced6", "transparency": 72, "line": "#7d8590"},
    {"match": ["BootFloor"], "color": "#b7bcc4", "transparency": 45, "line": "#7d8590"},
    {"match": ["BaseBoard", "BatteryBack", "Divider*", "MtBatteryCleat"], "color": "#dcc9a3"},   # MDF
    {"match": ["Backplate", "OrionPlate", "DinRail2"], "color": "#b9c2cb"},  # aluminium / steel
    {"match": ["Battery"], "color": "#1f4e79"},                              # energy storage
    {"match": ["Inverter", "Solar", "Orion", "SmallBMS"], "color": "#2f7fc1"},   # Victron devices
    {"match": ["DinF?Handle"], "color": "#f28c28"},                          # moving: MCB toggles
    {"match": ["DinF?", "DinF?Screws", "DinK1"], "color": "#eeeeee"},        # switchgear
    {"match": ["SwitchS"], "color": "#c0392b"},                              # main switch S1
    {"match": ["CombBusbar", "W2Bar", "PEBar"], "color": "#c58a3a"},         # copper / brass
    {"match": ["W2Base"], "color": "#3d3d3d"},
    {"match": ["PEBase"], "color": "#7cb342"},                               # PE green
    {"match": ["MtBatteryStrap", "MtStrapBuckle"], "color": "#303030"},      # webbing
    {"match": ["Mt*", "*Screws"], "color": "#7a7a7a"},                       # fasteners, mounting
]

# ------------------------------------------------------------------ sequences
ON, OFF = HANDLE_ON, HANDLE_OFF
# (parameter, switch-on caption, shutdown caption); order = schematic folio 2: F1 feeds W1
SWITCH_ON = [
    ("f1_angle", "S1 ON, then F1 main breaker ON: battery + to the comb busbar W1", "F1 main breaker OFF"),
    ("f2_angle", "F2 AUX ON: smallBMS NG + SW1/K1 control supply", "F2 AUX OFF"),
    ("f3_angle", "F3 inverter feed ON", "F3 inverter OFF"),
    ("f5_angle", "F5 MPPT battery side ON", "F5 MPPT OFF"),
    ("f4_angle", "F4 Orion XS output ON  -  system ON", "Shutdown: F4 Orion XS OFF"),
]
ALL_OFF = {f"{f.lower()}_angle": OFF for f in MCBS}


def switching(frames=8, pause=3, last_pause=14, off_frames=6):
    on = [dict(description=d, targets={p: ON}, frames=frames, pause=pause, key=True) for p, d, _ in SWITCH_ON]
    on[-1]["pause"] = last_pause
    off = [dict(description=d, targets={p: OFF}, frames=off_frames, pause=1, key=True)
           for p, _, d in reversed(SWITCH_ON)]
    off[-1]["pause"] = 8
    return on + off


INSTALL = [
    dict(description="Slide the battery in, 2 mm above the front batten B1", targets={"battery_dy": 0.0},
         frames=30, pause=2, key=True),
    dict(description="Lower the battery 22 mm onto the base, behind B1", targets={"battery_dz": 0.0},
         frames=14, pause=3, key=True),
    dict(description="Fit the hold-down strap over the lid", targets={"strap": 1.0}, frames=8, pause=6, key=True),
]
REMOVE = [
    dict(description="Service: release the strap", targets={"strap": 0.0}, frames=6, key=True),
    dict(description="Lift the battery over the batten", targets={"battery_dz": BATTERY_LIFT}, frames=12, key=True),
    dict(description="Slide the battery out to the front", targets={"battery_dy": BATTERY_OUT}, frames=24,
         pause=6, key=True),
]
BATTERY_OUT_STATE = {"battery_dy": BATTERY_OUT, "battery_dz": BATTERY_LIFT, "strap": 0.0}

BOOT_IN = [
    dict(description="Carry the box in through the tailgate, 30 mm over the sill", targets={"box_y": -60.0},
         frames=40, pause=2, key=True),
    dict(description="Set the box down on the boot floor", targets={"box_z": 0.0}, frames=12, key=True),
    dict(description="Push it left against the wheel arch", targets={"box_x": 0.0}, frames=10, key=True),
    dict(description="Slide it back until the rear panel meets the backrest", targets={"box_y": 0.0},
         frames=14, pause=14, key=True),
]
BOOT_OUT = [
    dict(description="Unload: pull the box forward", targets={"box_y": -60.0, "box_x": 20.0}, frames=14, key=True),
    dict(description="Lift and carry it out", targets={"box_z": 30.0}, frames=8, key=True),
    dict(description="Out through the tailgate", targets=dict(box_y=BOOT_START["box_y"]), frames=32, pause=8, key=True),
]

# ------------------------------------------------------------------ measurements (per frame)
DIN_GEAR = [f"Din{f}" for f in MCBS] + [f"Din{f}Handle" for f in MCBS] + ["DinK1", "SwitchS", "DinRail2", "CombBusbar"]
M_BATTERY = [
    {"kind": "params", "label": "Battery", "params": [("battery_dy", "y {:+.1f} mm"), ("battery_dz", "z {:+.1f} mm")]},
    {"kind": "distance", "label": "gap to B1", "a": ["Battery"], "b": ["MtBatteryCleat"], "unit": "mm"},
    {"kind": "distance", "label": "under MCBs/K1/S1", "a": ["Battery"], "b": DIN_GEAR, "unit": "mm"},
]
M_MCB = [{"kind": "params", "label": "", "params": [(f"{f.lower()}_angle", f + " {:+.0f}°") for f in MCBS]}]
M_BOOT = [
    {"kind": "params", "label": "Box", "params": [("box_x", "x {:+.0f}"), ("box_y", "y {:+.0f}"), ("box_z", "z {:+.0f} mm")]},
    {"kind": "distance", "label": "to backrest", "a": ["BatteryBack"], "b": ["BootBackrest"], "unit": "mm"},
    {"kind": "distance", "label": "to arch", "a": ["BaseBoard", "BatteryBack"], "b": ["BootArchL"], "unit": "mm"},
    {"kind": "distance", "label": "to shelf", "a": ["BatteryBack", "Divider1Cut", "Divider2Cut"], "b": ["BootShelf"], "unit": "mm"},
]

# ------------------------------------------------------------------ collisions
ALLOW = [(f"Din{f}Handle", f"Din{f}", "toggle swings into its recess; the model has no recess")
         for f in MCBS]
EXCLUDE = LETTERING + ["BootParams"]

# ------------------------------------------------------------------ animations
# view.direction: from the target toward the camera (model axes); frame: objects whose
# movement envelope sets the camera framing (default: everything visible).
ANIMATIONS = {
    "powerbox_cycle": {
        "title": "TUCSON power box: battery in, power up, shut down, battery out",
        "groups": groups_box_internal,
        "initial": {**BATTERY_OUT_STATE, **ALL_OFF},
        "steps": INSTALL + switching() + REMOVE,
        "hide": ["TucsonBoot", "Boot*"],
        "view": {"direction": (0.62, -1.0, 0.72)},
        "measures": M_BATTERY[:1] + M_MCB,
        "obstacles": box_objects,
        "every": 1,
    },
    "battery_install": {
        "title": "Battery installation: over the batten, back, down (inverter side see-through)",
        "groups": groups_box_internal,
        "initial": {**BATTERY_OUT_STATE, **ALL_OFF},
        "steps": INSTALL + [dict(description="Battery fixed", targets={}, frames=0, pause=10)] + REMOVE,
        "hide": ["TucsonBoot", "Boot*"],
        "style": [{"match": ["Divider1Cut", "Inverter", "MtInverterScrews", "MtTieSaddles", "MtSlotTrim"],
                   "color": None, "transparency": 78},
                  {"match": ["InverterName"], "hide": True}],
        "view": {"direction": (-0.95, -1.0, 0.55)},
        "measures": M_BATTERY,
        "obstacles": box_objects,
        "every": 1,
    },
    "mcb_switching": {
        "title": "DIN rail: F1-F5 switch-on in commissioning order, then shutdown",
        "groups": groups_box_internal,
        "initial": {"battery_dy": 0.0, "battery_dz": 0.0, "strap": 1.0, **ALL_OFF},
        "steps": switching(frames=8, pause=4, last_pause=16, off_frames=7),
        "hide": ["TucsonBoot", "Boot*"],
        # oblique, so the toggle tilt reads; Divider 2 and the Orion side see-through (they hide S1)
        "view": {"direction": (0.45, -1.0, 0.40)},
        "style": [{"match": ["Divider2Cut", "Orion", "OrionPlate", "MtOrionScrews", "MtPlateScrews",
                             "MtSlotTrim", "MtTieSaddles"], "color": None, "transparency": 80},
                  {"match": ["OrionName"], "hide": True}],
        "frame": ["DinRail2", "DinK1", "SwitchS", "CombBusbar"] + [f"Din{f}" for f in MCBS] + [f"Din{f}Handle" for f in MCBS],
        "margin": 0.10,
        "measures": M_MCB,
        "obstacles": box_objects,
        "every": 1,
    },
    "boot_loading": {
        "title": "Loading the box into the Tucson NX4 boot (boot model approximate)",
        "groups": groups_boot,
        "initial": dict(BOOT_START),
        "steps": BOOT_IN + BOOT_OUT,
        "hide": ["BootShelf", "BootWallR", "BootArchR"],
        "style": [{"match": ["BootTailgateFrame"], "color": "#c9ced6", "transparency": 80, "line": "#7d8590"}],
        "view": {"direction": (1.05, -1.25, 0.95)},
        "frame_extra": ["BootArchL", "BootTailgateFrame"],
        "frame_clip": {"y": (-900.0, 400.0), "x": (-140.0, 760.0)},
        "measures": M_BOOT,
        "obstacles": lambda doc: boot_objects(doc) + ["BootShelf", "BootWallR", "BootArchR"],
        "every": 2,
    },
}
