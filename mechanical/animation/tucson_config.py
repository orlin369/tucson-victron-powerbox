"""Animation configuration for the TUCSON power box (../Tucson.FCStd).

Everything project-specific lives here; fcanim/ is generic. Values come from the model
(see the notes); the assumptions are marked ASSUMPTION and listed in README.md.

Coordinates (model): X along the box (left -> right, 0..429.8), Y depth (front 0 ->
rear 220), Z up (base underside 0). The box front faces the tailgate in the boot model.
"""
from pathlib import Path

HERE = Path(__file__).resolve().parent
DOCUMENT = HERE.parent / "Tucson.FCStd"
OUTPUT_DIR = HERE.parent / "images" / "animations"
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

# Wooden box (all 20 mm MDF): P1 base, P2 rear panel (BatteryBack), 2x P3 divider (Divider1Cut,
# Divider2Cut, same part), B1 batten (MtBatteryCleat). MtBoxScrews = 14 Confirmat 7x50 as 28
# solids (head + shank each), from the model:
#   0-7   base -> P2, from below (x 46.15 / 140 / 289.8 / 383.65, y 210)
#   8-11  base -> P3 left (x 102.3, y 65 / 155)     18-21  base -> P3 right (x 327.5)
#   12-17 P2 -> P3 left, from behind (z 85 / 210 / 335)   22-27  P2 -> P3 right
# MtCleatScrews: 2 countersunk 4x35 (2 solids each), from above through B1 into the base.
# Build order = mechanical/cnc/README.md: glue + clamp square, Confirmat step drill, screw.
EXPLODE = {"rear_z": 230.0, "d1_y": -270.0, "d2_y": -270.0, "b1_z": 170.0}
SCREW_OUT = 70.0                     # screws start this far out along their axis

# Equipment on the finished box. Each device moves in along the normal of the face it is
# screwed to, carrying its own screws: the model has no mounting holes (the devices are
# solid blocks the screws sit in), so a screw driven on its own would cut through the
# device. The screw tips enter the wood as the device arrives; the check counts that only
# if it exceeds the as-modelled overlap. Order: nothing passes through a fitted part.
EQUIP_OUT = {"bus_z": 120.0, "bms_y": -230.0, "plates_x": 110.0, "mppt_x": 150.0, "orion_x": 150.0,
             "inv_x": -130.0, "rail_y": -230.0, "s1_y": -260.0, "gear_y": -260.0, "w1_z": 90.0,
             "fittings": 0.0}

MCBS = ["F1", "F2", "F3", "F4", "F5"]

# ------------------------------------------------------------------ wiring (cables are not in the model)
# Wire numbers, sections and colours: schematic folio 2 (DC power & control) and folio 3
# (wire schedule). The cables are built as tubes in memory (fcanim/cable.py), never saved.
# The devices are plain blocks, so every terminal point is an ASSUMPTION on the face named:
#   battery G1: M8 +/- and the two BMS cords on the lid at the front edge (README: terminal
#   edge to the front), right of the strap
#   S1: two studs on the bottom face; F1-F5: bottom terminal (top is the comb busbar W1)
#   K1 socket: 11 21 14 24 in a row at the front of the bottom face, A2 at the back
#   inverter A2: DC+, DC-, PE lug, Rem H on the top face (DC end up, as modelled)
#   Orion A3, MPPT A4: on the bottom face (terminals down); smallBMS A1: bottom face, cords on top
#   W2 / W3 tunnels: cable end at the clamp screw (lugs, ferrules and bend radii not modelled)
# Routes: the rear channel above the battery and under the DIN gear (y 172-194, z 259-293),
# the 25 x 36 slots in both dividers, the gap behind the inverter, and the free column behind
# the MPPT and Orion (x 344-380, y 151-200) down to the busbars.
W2_X, W3_X, BAR_TOP = 419.3, 400.3, 53.0
TUNNEL = [131.3, 141.98, 152.66, 163.34, 174.02, 184.7]     # clamp screw y, W2 and W3
MCB_X = {"F5": 129.0, "F4": 147.0, "F2": 165.0, "F3": 183.0, "F1": 201.0}
MCB_BOT, K1_BOT, S1_BOT, BAT_TOP, INV_TOP, ORION_BOT, MPPT_BOT, BMS_BOT, BMS_TOP = \
    296.9, 304.4, 317.4, 254.7, 337.4, 229.6, 90.0, 181.6, 288.6
RED, BLACK, PE_GY, BLUE, BROWN = "#c62828", "#1e1e1e", "#b5c42a", "#1e63c8", "#7b4a26"
D10, D6, D4, D075, DCORD = 7.5, 6.0, 5.0, 2.6, 4.5           # outer diameters, mm


def _w(id_, label, d, colour, pts):
    return {"id": id_, "label": label, "d": d, "colour": colour, "points": pts}


# Slot = stadium, 22 mm wide (y 171.5-193.5), round ends r 11 at z 270.5 and 281.5 (inside the
# rubber trim). Each cable's (y, z) through the slots is packed inside it with 0.3 mm to spare.
CABLES = {   # wiring step -> cables
    "c_pe": [
        _w("PE2", "PE2  W3 PE bar -> W2 (6 mm2 g/y, single bonding point)", D6 - 1.0, PE_GY,
           [(W3_X, TUNNEL[5], BAR_TOP), (W3_X, TUNNEL[5], 60), (W2_X, TUNNEL[5], 60), (W2_X, TUNNEL[5], BAR_TOP)]),
        _w("PE1", "PE1  inverter PE lug -> W3 (4 mm2 g/y)", D4, PE_GY,
           [(20, 150, INV_TOP), (20, 150, 370), (20, 190, 370), (20, 190, 273), (358, 190, 273),
            (358, 190, 70), (W3_X, 190, 70), (W3_X, TUNNEL[4], 70), (W3_X, TUNNEL[4], BAR_TOP)]),
    ],
    "c_bneg": [
        _w("22", "22  G1 - -> W2 (10 mm2 black, M8 lug)", D10, BLACK,
           [(255, 55, BAT_TOP), (255, 55, 266), (255, 179, 266), (350, 179, 266), (350, 179, 84),
            (350, TUNNEL[2], 84), (W2_X, TUNNEL[2], 84), (W2_X, TUNNEL[2], BAR_TOP)]),
    ],
    "c_bpos": [
        _w("1", "1  G1 + -> S1 (10 mm2 red, keep < 0.3 m)", D10, RED,
           [(290, 55, BAT_TOP), (290, 55, 264), (290, 160, 264), (290, 160, 300), (300, 160, 300), (300, 160, S1_BOT)]),
    ],
    "c_s1f1": [
        _w("2", "2  S1 -> F1 bottom (10 mm2 red)", D10, RED,
           [(265, 160, S1_BOT), (265, 160, 286), (MCB_X["F1"], 160, 286), (MCB_X["F1"], 160, MCB_BOT)]),
    ],
    "c_inv": [
        _w("6_7", "6/7  F3 -> A2 DC+ (6 mm2 red)", D6, RED,
           [(MCB_X["F3"], 160, MCB_BOT), (MCB_X["F3"], 160, 268), (MCB_X["F3"], 178, 268), (80, 178, 268),
            (80, 178, 350), (80, 130, 350), (60, 130, 350), (60, 130, INV_TOP)]),
        _w("21", "21  A2 DC- -> W2 (6 mm2 black)", D6, BLACK,
           [(40, 130, INV_TOP), (40, 130, 362), (40, 187.5, 362), (40, 187.5, 266.5), (350, 187.5, 266.5),
            (350, 187.5, 75), (350, TUNNEL[0], 75), (W2_X, TUNNEL[0], 75), (W2_X, TUNNEL[0], BAR_TOP)]),
    ],
    "c_orion": [
        _w("4_5", "4/5  F4 -> A3 OUT+ (6 mm2 red)", D6, RED,
           [(MCB_X["F4"], 160, MCB_BOT), (MCB_X["F4"], 160, 273), (MCB_X["F4"], 176, 273),
            (362, 176, 273), (362, 176, 215), (362, 110, 215), (362, 110, ORION_BOT)]),
        _w("20", "20  A3 OUT- -> W2 (6 mm2 black)", D6, BLACK,
           [(370, 125, ORION_BOT), (370, 125, 205), (370, 165, 205), (370, 165, 66), (370, TUNNEL[3], 66),
            (W2_X, TUNNEL[3], 66), (W2_X, TUNNEL[3], BAR_TOP)]),
    ],
    "c_mppt": [
        _w("10_11", "10/11  F5 -> A4 BAT+ (6 mm2 red)", D6, RED,
           [(MCB_X["F5"], 160, MCB_BOT), (MCB_X["F5"], 160, 280), (MCB_X["F5"], 176, 280), (374, 176, 280),
            (374, 176, 80), (374, 130, 80), (385, 130, 80), (385, 130, MPPT_BOT)]),
        _w("24", "24  A4 BAT- -> W2 (6 mm2 black)", D6, BLACK,
           [(385, 115, MPPT_BOT), (385, 115, 72), (385, TUNNEL[1], 72), (W2_X, TUNNEL[1], 72),
            (W2_X, TUNNEL[1], BAR_TOP)]),
    ],
    "c_bms": [
        _w("8_9", "8/9  F2 (AUX) -> A1 Bat+ (0.75 mm2 red)", D075, RED,
           [(MCB_X["F2"], 160, MCB_BOT), (MCB_X["F2"], 160, 286.5), (MCB_X["F2"], 180, 286.5),
            (376, 180, 286.5), (376, 180, 175), (388, 180, 175), (388, 188, 175), (388, 188, BMS_BOT)]),
        _w("23", "23  A1 GND -> W2 (0.75 mm2 black)", D075, BLACK,
           [(396, 188, BMS_BOT), (396, 188, 62), (418, 188, 62), (418, TUNNEL[4], 62), (418, TUNNEL[4], BAR_TOP)]),
    ],
    "c_cords": [
        _w("BMS1", "BMS1  G1 BMS cord -> A1 BMS 1 (M8 cord)", DCORD, BROWN,
           [(240, 60, BAT_TOP), (240, 60, 275.5), (240, 183, 275.5), (372, 183, 275.5), (372, 183, 298),
            (392, 183, 298), (392, 183, BMS_TOP)]),
        _w("BMS2", "BMS2  G1 BMS cord -> A1 BMS 2 (M8 cord)", DCORD, BROWN,
           [(246, 60, BAT_TOP), (246, 60, 280), (246, 188.5, 280), (376, 188.5, 280), (376, 188.5, 298),
            (402, 188.5, 298), (402, 188.5, BMS_TOP)]),
    ],
    "c_ctrl": [
        _w("50", "50  A1 Load -> K1 11 (0.75 mm2 blue)", D075, BLUE,
           [(404, 184.5, BMS_BOT), (404, 184.5, 168), (366, 184.5, 168), (366, 184.5, 288), (214, 184.5, 288),
            (214, 184.5, 299), (214, 122, 299), (214, 122, K1_BOT)]),
        _w("51", "51  A1 Charge -> K1 21 (0.75 mm2 blue)", D075, BLUE,
           [(412, 189, BMS_BOT), (412, 189, 164), (370, 189, 164), (370, 189, 286.5), (220, 189, 286.5),
            (220, 189, 299), (220, 122, 299), (220, 122, K1_BOT)]),
        _w("53", "53  K1 14 -> A2 Rem H (0.75 mm2 blue)", D075, BLUE,
           [(226, 122, K1_BOT), (226, 122, 299), (226, 178, 299), (226, 178, 284), (85, 178, 284), (85, 178, 355),
            (85, 100, 355), (75, 100, 355), (75, 100, INV_TOP)]),
        _w("54", "54  K1 24 -> A3 Rem H (0.75 mm2 blue)", D075, BLUE,
           [(232, 122, K1_BOT), (232, 122, 299), (232, 191.5, 299), (232, 191.5, 278), (346, 191.5, 278),
            (346, 191.5, 222), (346, 135, 222), (350, 135, 222), (350, 135, ORION_BOT)]),
        _w("25", "25  K1 A2 -> W2 (0.75 mm2 black)", D075, BLACK,
           [(236, 188, K1_BOT), (236, 188, 287), (236, 175, 287), (346, 175, 287), (346, 175, 62),
            (420.6, 175, 62), (420.6, TUNNEL[4], 62), (420.6, TUNNEL[4], BAR_TOP)]),
    ],
}
ALL_CABLES = [c for lst in CABLES.values() for c in lst]


def build_cables(doc):
    from fcanim import cable
    return cable.build(doc, ALL_CABLES)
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
    "rear_z": {"unit": "mm", "initial": 0.0, "limits": (0.0, 300.0)},
    "d1_y": {"unit": "mm", "initial": 0.0, "limits": (-300.0, 0.0)},
    "d2_y": {"unit": "mm", "initial": 0.0, "limits": (-300.0, 0.0)},
    "b1_z": {"unit": "mm", "initial": 0.0, "limits": (0.0, 200.0)},
    **{k: {"unit": "mm", "initial": 0.0, "limits": (-SCREW_OUT, SCREW_OUT)}
       for k in ("s_rear", "s_d1_base", "s_d2_base", "s_d1_rear", "s_d2_rear", "s_b1")},
    **{k: {"unit": "mm", "initial": 0.0, "limits": (min(v, 0.0), max(v, 0.0))}
       for k, v in EQUIP_OUT.items() if k != "fittings"},
    "fittings": {"unit": "", "initial": 1.0, "limits": (0.0, 1.0)},
    **{k: {"unit": "", "initial": 1.0, "limits": (0.0, 1.0)} for k in CABLES},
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


def groups_wood(doc=None):
    return {
        "rear": {"objects": ["BatteryBack"], "move": {"z": "rear_z"}},
        "d1": {"objects": ["Divider1Cut"], "move": {"y": "d1_y"}},
        "d2": {"objects": ["Divider2Cut"], "move": {"y": "d2_y"}},
        "b1": {"objects": ["MtBatteryCleat"], "move": {"z": "b1_z"}},
        "s_rear": {"objects": ["MtBoxScrews[0-7]"], "move": {"z": "s_rear"}},
        "s_d1_base": {"objects": ["MtBoxScrews[8-11]"], "move": {"z": "s_d1_base"}},
        "s_d2_base": {"objects": ["MtBoxScrews[18-21]"], "move": {"z": "s_d2_base"}},
        "s_d1_rear": {"objects": ["MtBoxScrews[12-17]"], "move": {"y": "s_d1_rear"}},
        "s_d2_rear": {"objects": ["MtBoxScrews[22-27]"], "move": {"y": "s_d2_rear"}},
        "s_b1": {"objects": ["MtCleatScrews"], "move": {"z": "s_b1"}},
    }


def groups_equipment(doc=None):
    gear = ([f"Din{f}" for f in MCBS] + [f"Din{f}Handle" for f in MCBS] + [f"Din{f}Screws" for f in MCBS]
            + [f"Din{f}Print" for f in MCBS] + ["DinK1", "DinK1Name", "MtDinEndStops"])
    g = groups_box_internal(doc)
    g = {"battery": g["battery"], "strap": g["strap"]}
    g.update({
        "fittings": {"objects": ["MtTieDownRings", "MtStrapAnchors", "MtSlotTrim", "MtTieSaddles"],
                     "fade": "fittings"},
        "bus": {"objects": ["W2Base", "W2Bar", "W2Screws", "PEBase", "PEBar", "PEScrews", "MtBusbarScrews"],
                "move": {"z": "bus_z"}},
        "bms": {"objects": ["SmallBMS", "SmallBMSName", "MtBmsScrews"], "move": {"y": "bms_y"}},
        "plates": {"objects": ["Backplate", "OrionPlate", "MtPlateScrews"], "move": {"x": "plates_x"}},
        "mppt": {"objects": ["Solar", "SolarName", "MtMpptScrews"], "move": {"x": "mppt_x"}},
        "orion": {"objects": ["Orion", "OrionName", "MtOrionScrews"], "move": {"x": "orion_x"}},
        "inverter": {"objects": ["Inverter", "InverterName", "MtInverterScrews"], "move": {"x": "inv_x"}},
        "rail": {"objects": ["DinRail2", "MtDinRailScrews"], "move": {"y": "rail_y"}},
        "s1": {"objects": ["SwitchS", "SwitchSName", "MtSwitchScrews"], "move": {"y": "s1_y"}},
        "gear": {"objects": gear, "move": {"y": "gear_y"}},
        "w1": {"objects": ["CombBusbar"], "move": {"z": "w1_z"}},
    })
    return g


def groups_wiring(doc=None):
    g = {f.lower(): grp for f, grp in ((f, groups_box_internal(doc)[f.lower()]) for f in MCBS)}  # MCBs OFF
    for step, cables in CABLES.items():
        g[step] = {"objects": [f"Cable_{c['id']}" for c in cables], "fade": step, "check": True}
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
WOOD_START = {**EXPLODE, "s_rear": -SCREW_OUT, "s_d1_base": -SCREW_OUT, "s_d2_base": -SCREW_OUT,
              "s_d1_rear": SCREW_OUT, "s_d2_rear": SCREW_OUT, "s_b1": SCREW_OUT}
SCREWS_OUT = {k: v for k, v in WOOD_START.items() if k.startswith("s_")}
PANELS_OUT = {k: v for k, v in WOOD_START.items() if not k.startswith("s_")}
WOOD_STEPS = [
    dict(description="Exploded view: 5 MDF parts (20 mm), 14 Confirmat 7x50, 2 screws 4x35",
         targets={}, frames=0, pause=14, key=True),
    dict(description="1  Rear panel P2 onto the back edge of the base P1: glue, clamp square",
         targets={"rear_z": 0.0}, frames=18, pause=3, key=True),
    dict(description="2  4 Confirmats from below through the base into P2 (step-drill each pilot first)",
         targets={"s_rear": 0.0}, frames=14, pause=4, key=True),
    dict(description="3  Left divider P3 in from the front, against P2: glue, clamp square",
         targets={"d1_y": 0.0}, frames=18, pause=3, key=True),
    dict(description="4  2 Confirmats from below into the left divider",
         targets={"s_d1_base": 0.0}, frames=12, pause=3, key=True),
    dict(description="5  3 Confirmats from behind through P2 into the left divider",
         targets={"s_d1_rear": 0.0}, frames=12, pause=4, key=True),
    dict(description="6  Right divider P3 (the same part, turned) in from the front, against P2",
         targets={"d2_y": 0.0}, frames=18, pause=3, key=True),
    dict(description="7  2 Confirmats from below into the right divider",
         targets={"s_d2_base": 0.0}, frames=12, pause=3, key=True),
    dict(description="8  3 Confirmats from behind through P2 into the right divider",
         targets={"s_d2_rear": 0.0}, frames=12, pause=4, key=True),
    dict(description="9  Battery stop B1 between the dividers, on the base, glued",
         targets={"b1_z": 0.0}, frames=14, pause=3, key=True),
    dict(description="10  2 countersunk screws 4x35 through B1 into the base",
         targets={"s_b1": 0.0}, frames=10, pause=20, key=True),
    dict(description="Back to the exploded view: screws out", targets=SCREWS_OUT, frames=10, key=True, highlight=False),
    dict(description="Back to the exploded view: parts out", targets=PANELS_OUT, frames=16, pause=4, key=True, highlight=False),
]

EQUIP_STEPS = [
    dict(description="The finished box: now the equipment, in fitting order", targets={}, frames=0, pause=12, key=True),
    dict(description="1  Fittings: 4 D-rings, 2 strap anchors, slot trims, 4 cable tie saddles",
         targets={"fittings": 1.0}, frames=8, pause=4, key=True),
    dict(description="2  Busbars W2 (-) and W3 (PE) onto the base: 4x screws 3.5x25",
         targets={"bus_z": 0.0}, frames=12, pause=3, key=True),
    dict(description="3  smallBMS NG onto the rear panel: 4x screws 3.5x16",
         targets={"bms_y": 0.0}, frames=14, pause=3, key=True),
    dict(description="4  Aluminium plates onto Divider 2: 8x countersunk screws 3.5x16",
         targets={"plates_x": 0.0}, frames=12, pause=3, key=True),
    dict(description="5  SmartSolar MPPT 100/20 onto its plate, terminals down: 4x 4x20",
         targets={"mppt_x": 0.0}, frames=12, pause=3, key=True),
    dict(description="6  Orion XS 12/12-50 onto its plate, terminals down: 4x 4x60",
         targets={"orion_x": 0.0}, frames=12, pause=3, key=True),
    dict(description="7  Inverter 12/250 onto the outer face of Divider 1: 4x screws 4.5x20",
         targets={"inv_x": 0.0}, frames=14, pause=3, key=True),
    dict(description="8  DIN rail TS35 onto the rear panel: 2x screws 4x16",
         targets={"rail_y": 0.0}, frames=14, pause=3, key=True),
    dict(description="9  Main switch S1 (275 A) onto the rear panel: 4x screws 4.5x20",
         targets={"s1_y": 0.0}, frames=14, pause=3, key=True),
    dict(description="10  Clip F1-F5 and relay K1 onto the rail, end stops either side",
         targets={"gear_y": 0.0}, frames=14, pause=3, key=True),
    dict(description="11  Comb busbar W1 down into the top terminals of F1-F5",
         targets={"w1_z": 0.0}, frames=10, pause=3, key=True),
    dict(description="12  Battery NG 12.8 V 100 Ah: slide it in, 2 mm above the batten B1",
         targets={"battery_dy": 0.0}, frames=20, pause=2, key=True),
    dict(description="13  Lower the battery 22 mm onto the base, behind B1",
         targets={"battery_dz": 0.0}, frames=10, pause=2, key=True),
    dict(description="14  Hold-down strap over the lid. Ready for wiring (see schematic/)",
         targets={"strap": 1.0}, frames=6, pause=22, key=True),
    dict(description="Back to the empty box", targets={"strap": 0.0, "w1_z": EQUIP_OUT["w1_z"]},
         frames=6, key=True, highlight=False),
    dict(description="Back to the empty box", targets={"battery_dz": BATTERY_LIFT}, frames=6, key=True, highlight=False),
    # the side devices leave first: the smallBMS and the busbars would cross their paths
    dict(description="Back to the empty box",
         targets={**{k: EQUIP_OUT[k] for k in ("plates_x", "mppt_x", "orion_x", "inv_x", "rail_y", "s1_y", "gear_y")},
                  "battery_dy": BATTERY_OUT}, frames=16, key=True, highlight=False),
    dict(description="Back to the empty box",
         targets={k: EQUIP_OUT[k] for k in ("bms_y", "bus_z", "fittings")}, frames=10, pause=4, key=True,
         highlight=False),
]

WIRING_STEPS = [
    dict(description="Equipped box, S1 OFF, F1-F5 OFF. Seen from behind, rear panel as wireframe",
         targets={}, frames=0, pause=14, key=True),
    dict(description="1  PE: W3 bonded to W2 (PE2, 6 mm2), inverter PE lug to W3 (PE1, 4 mm2)",
         targets={"c_pe": 1.0}, frames=8, pause=8, key=True),
    dict(description="2  Battery minus G1- to W2 (wire 22, 10 mm2 black, M8 lug)",
         targets={"c_bneg": 1.0}, frames=8, pause=8, key=True),
    dict(description="3  Battery plus G1+ to S1 (wire 1, 10 mm2 red, keep it under 0.3 m)",
         targets={"c_bpos": 1.0}, frames=8, pause=8, key=True),
    dict(description="4  S1 to the bottom of F1 (wire 2, 10 mm2); F1 feeds the comb busbar W1",
         targets={"c_s1f1": 1.0}, frames=8, pause=8, key=True),
    dict(description="5  Inverter: F3 to DC+ (6/7, 6 mm2 red), DC- to W2 (21, black)",
         targets={"c_inv": 1.0}, frames=8, pause=8, key=True),
    dict(description="6  Orion XS output: F4 to OUT+ (4/5, 6 mm2), OUT- to W2 (20)",
         targets={"c_orion": 1.0}, frames=8, pause=8, key=True),
    dict(description="7  MPPT battery side: F5 to BAT+ (10/11, 6 mm2), BAT- to W2 (24)",
         targets={"c_mppt": 1.0}, frames=8, pause=8, key=True),
    dict(description="8  smallBMS supply: F2 to Bat+ (8/9, 0.75 mm2), GND to W2 (23)",
         targets={"c_bms": 1.0}, frames=8, pause=8, key=True),
    dict(description="9  The two BMS cords from the battery to the smallBMS",
         targets={"c_cords": 1.0}, frames=8, pause=8, key=True),
    dict(description="10  Control: Load/Charge to K1, K1 to Rem H of A2/A3, K1 A2 to W2",
         targets={"c_ctrl": 1.0}, frames=8, pause=10, key=True),
    dict(description="Wired. Outside the box, not shown: X1 car plug, G2 PV module, SW1",
         targets={}, frames=0, pause=22, key=True),
    dict(description="Back to the unwired box", targets={k: 0.0 for k in CABLES}, frames=10, pause=4,
         key=True, highlight=False),
]
WIRE_COLOURS = {}
for _c in ALL_CABLES:
    WIRE_COLOURS.setdefault(_c["colour"], []).append(f"Cable_{_c['id']}")

# One GIF from several animations (built when all its chapters are rendered in a run).
# Each chapter leaves out its own way back to the start; the chapters cross-fade.
SEQUENCES = {
    "build_all": {
        "chapters": ["box_assembly", "equipment_install", "wiring"],
        "titles": ["Wooden box: 20 mm MDF, glue + Confirmat 7x50",
                   "Equipment: Victron devices, DIN gear, battery",
                   "Wiring: folio 2 + wire schedule (terminals assumed)"],
        "skip": ["Back to"],
    },
}

ANIMATIONS = {
    "box_assembly": {
        "title": "Building the wooden box: 20 mm MDF, glue + Confirmat 7x50 (MDF see-through)",
        "groups": groups_wood,
        "initial": dict(WOOD_START),
        "initial_description": WOOD_STEPS[0]["description"],
        "steps": WOOD_STEPS,
        "highlight": "#e07b39",          # the part (or screws) being fitted in the current step
        "show_only": ["BaseBoard", "BatteryBack", "Divider1Cut", "Divider2Cut", "MtBatteryCleat",
                      "MtBoxScrews", "MtCleatScrews"],
        "style": [{"match": ["BaseBoard", "BatteryBack", "Divider*", "MtBatteryCleat"], "transparency": 35},
                  {"match": ["MtBoxScrews", "MtCleatScrews"], "color": "#3b4652"}],
        "view": {"direction": (0.85, -1.15, 0.62)},
        "measures": [{"kind": "params", "label": "Exploded",
                      "params": [("rear_z", "P2 {:+.0f}"), ("d1_y", "P3 L {:+.0f}"),
                                 ("d2_y", "P3 R {:+.0f}"), ("b1_z", "B1 {:+.0f} mm")]}],
        "obstacles": lambda doc: ["BaseBoard"],
        "every": 1,
    },
    "equipment_install": {
        "title": "Fitting the equipment: Victron devices, DIN gear, battery",
        "groups": groups_equipment,
        "initial": {**EQUIP_OUT, **BATTERY_OUT_STATE},
        "initial_description": EQUIP_STEPS[0]["description"],
        "steps": EQUIP_STEPS,
        "highlight": "#e07b39",
        "hide": ["TucsonBoot", "Boot*"],
        "view": {"direction": (0.35, -0.95, 1.05)},   # steep: look over the waiting battery
        "measures": [],
        "obstacles": box_objects,
        "every": 1,
    },
    "wiring": {
        "title": "Wiring the box: folio 2 + wire schedule (terminal points assumed)",
        "build": build_cables,
        "groups": groups_wiring,
        "initial": {**ALL_OFF, **{k: 0.0 for k in CABLES}},
        "initial_description": WIRING_STEPS[0]["description"],
        "steps": WIRING_STEPS,
        "highlight": "#18b8f0",          # cyan: orange would read as a red cable
        "hide": ["TucsonBoot", "Boot*"],
        "style": [{"match": ["BatteryBack"], "display": "Wireframe", "line": "#8a7650", "line_width": 1.5},
                  {"match": ["Divider1Cut", "Divider2Cut"], "transparency": 40},
                  *({"match": names, "color": col} for col, names in WIRE_COLOURS.items())],
        "view": {"direction": (0.42, 1.0, 0.78)},    # from behind, right, above
        "measures": [],
        "obstacles": box_objects,
        "every": 1,
    },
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
