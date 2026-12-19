# Hyundai Tucson + Victron Power System

[Tucson.FCStd](mechanical/Tucson.FCStd) is the current design: three compartments on a 20 mm MDF base (all wooden parts are 20 mm MDF) — inverter (left), battery (middle), MPPT and Orion XS (right) — closed at the back by a full-height rear panel along the whole base. The left and right compartments are equal, 92.3 mm each (base edge to divider face; the base length keeps them linked). Outer envelope is 429.8 × 220.0 × 401.9 mm (38.0 L); nothing is mounted outside the base footprint.

![Current layout](mechanical/renders/current.png)

## System Specifications

| Parameter | Value | Notes |
|---|---|---|
| **Outer dimensions (`W × D × H`)** | **429.8 × 220.0 × 401.9 mm** | 20 mm MDF enclosure ([Tucson.FCStd](mechanical/Tucson.FCStd)) |
| **Volume** | **38.0 L** | `0.4298 × 0.2200 × 0.4019 m³` |
| **Estimated total mass** | **~20.9 kg** | Battery 9.0 kg, Inverter 2.7 kg, MPPT 0.65 kg, Orion XS 0.33 kg, BMS 0.10 kg, Switch 0.20 kg, 20 mm MDF (~6.1 kg at ~740 kg/m³), 3 mm Al plates (0.30 kg), DIN/cables/hardware (~1.5 kg) |
| **Battery capacity** | **1280 Wh** (`12.8 V / 100 Ah`) | Usable at 80% DoD (20% → 100%): ~1024 Wh |
| **Discharge time at full power** | **~5.3 h** (100% → 0%) / **~4.3 h** (100% → 20%) | Inverter `12/250` continuous full load **200 W AC** (250 VA), ~84% efficiency + ~2 W BMS/relay ≈ **240 W DC** (~18.6 A) |
| **Charge time — Driving (Orion XS)** | **~7.5–8.5 h** (0% → 100%) / **~6.0–6.8 h** (20% → 100%) | Tucson 12 V socket limited to ≤ 13 A (~150–170 W net into battery) |
| **Charge time — Solar (MPPT 100/20)** | **~7.5–8.5 sun h** (200 W panel, ~150–170 W real) / **~4.7 h** at MPPT max (20 A / ~275 W) | 20% → 100%: **~6.0–6.8 sun h** (200 W panel) or **~3.7 h** (at 20 A max) |

Preview renders of the current and earlier layouts are in [mechanical/renders/](mechanical/renders/); earlier FreeCAD versions live in the git history. [mechanical/renders/views/](mechanical/renders/views/) holds the current layout from all sides (four isometric corners, front, back, left, right, top) and two views with the cooling clearances drawn as translucent boxes; [overview.png](mechanical/renders/views/overview.png) shows them all on one sheet. Workshop cutting & CNC drawings for the wood panels and aluminium plates are in [mechanical/tucson_cut_list.pdf](mechanical/tucson_cut_list.pdf); ready-to-cut DXF files (per part + nested MDF sheet) are in [mechanical/cnc/](mechanical/cnc/).

1. **Inverter compartment** — inverter in vertical wall mounting (manual option 3, fan end down) on the outer face of Divider 1, directly beside the battery, its top 64.5 mm below the divider edge and its bottom 60 mm above the base. Vented ends point up and down; the closed long side faces the battery. Check on the unit which end carries the fan: that end goes down. The model shows the DC end up.
2. **Battery compartment** — battery held between Divider 1, Divider 2 and the rear panel; terminal edge to the front. The ON/OFF switch sits on the inner face of the rear panel over the rear half of the battery lid, its underside 62.7 mm above the lid, knob to the front; it needs a terminal cover in front of the knob.
3. **Right compartment** — MPPT and Orion XS stacked on the outer face of Divider 2 (aluminium plates), both terminals down: MPPT at the bottom, Battery → Layout → Mppt Cable Gap above the base; Orion XS on top, its top 35 mm below the divider edge (its plate 25 mm). The MPPT and Orion XS never run at the same time, so the space between them is shared. The smallBMS NG stands upright on the inner face of the rear panel at the back of the compartment, beside the Orion XS, above the W2/W3 busbars on the base.

**Height.** Battery → Layout → Total Height (401.9 mm, 13.5 % less than the earlier 464.9 mm) sets the top of both dividers and the rear panel; the inverter and Orion XS hang from that edge. Battery → Layout also holds Gap (102 mm, still used to keep the Orion XS clear of Divider 1 in plan views) and Board Thickness; the battery position carries the inverter height (84.3 mm) and the 8 mm base overhang as constants. The base runs on to make the right compartment as wide as the left, and the rear panel follows the base.

**Accepted deviations from the Victron 10 cm clearances** (chosen for a lower box):

| Unit | Where | Free space | Reasoning |
|---|---|---|---|
| Inverter | fan end down to the base | 60 mm | 250 VA unit; check the fan end on the unit and watch for thermal shutdown under load |
| MPPT | terminals down to the base | 70 mm | enough for cable bends; MPPT runs alone |
| MPPT ↔ Orion XS | between them | 41 mm | the two never run at the same time |
| Orion XS | to the rear panel | 53.5 mm | runs at about 13 A of 50 A (180 W socket limit); limited cooling only makes it derate sooner |

Measure inverter and Orion XS temperatures under real load during commissioning.

Earlier versions of the model are in the git history (`git log -- mechanical/Tucson.FCStd`).

Layout rules (Victron manuals): inverter, Orion XS and MPPT never directly above the battery; inverter 10 cm free at its vented ends and cover face (long sides closed); Orion XS vertical, terminals down, 10 cm free around; MPPT vertical, terminals down, 10 cm free above and below.

This fit study excludes external airflow space, cable bends and pass-throughs, fuse holders, busbars, terminal protection, panel joints and vehicle restraints.

---

## Luggage Compartment Fit (Hyundai Tucson NX4)

Isometric views of the 38 L box (`429.8 × 220.0 × 401.9 mm`) placed in the Hyundai Tucson NX4 luggage compartment (against the rear seat backrest, clearing the left wheel arch and parcel shelf):

![Tucson luggage compartment fit — tailgate right isometric](mechanical/renders/views/boot-fit-iso-tailgate-right.png)

![Tucson luggage compartment fit — tailgate left isometric](mechanical/renders/views/boot-fit-iso-tailgate-left.png)

Additional boot-fit views: [from tailgate](mechanical/renders/views/boot-fit-from-tailgate.png), [side profile](mechanical/renders/views/boot-fit-side.png), [top plan](mechanical/renders/views/boot-fit-top.png), [overview render](mechanical/renders/views/boot-fit-iso-tailgate-left.png).

Loading the box through the tailgate (collision-checked against the approximate boot model):

![Loading the box into the Tucson boot](mechanical/images/animations/boot_loading.gif)

---

## Mechanical Animations

The whole build in one GIF, about a minute: [build_all.gif](mechanical/images/animations/build_all.gif). The three parts, one by one:

How to build the wooden box: 20 mm MDF, glue and Confirmat 7x50 screws, in build order. The part being fitted is shown in orange.

![Building the wooden box](mechanical/images/animations/box_assembly.gif)

Then the equipment goes onto the finished box: busbars, smallBMS NG, MPPT, Orion XS, inverter, DIN rail with S1, F1–F5 and K1, and finally the battery.

![Fitting the equipment](mechanical/images/animations/equipment_install.gif)

Wiring, from schematic folio 2 and the folio 3 wire schedule, seen from behind (terminal points assumed; external cables not shown):

![Wiring the box](mechanical/images/animations/wiring.gif)

These GIFs are rendered from [Tucson.FCStd](mechanical/Tucson.FCStd) by [mechanical/animation/](mechanical/animation/). Every frame is collision-checked; the results are in [collision_report.md](mechanical/animation/collision_report.md). The full cycle: battery in over the front batten B1, strap fitted, F1–F5 switched on in commissioning order, shutdown, battery out.

![Power box cycle](mechanical/images/animations/powerbox_cycle.gif)

Close-ups: [battery installation](mechanical/images/animations/battery_install.gif) (with live clearances), [DIN rail switching](mechanical/images/animations/mcb_switching.gif). To regenerate them (all seven), run `python3 mechanical/animation/make_animations.py`. It needs FreeCAD 1.1+ and Pillow; see [mechanical/animation/README.md](mechanical/animation/README.md).

---

## Electrical Schematics

Complete 3-folio QElectroTech schematic:

- Full PDF: [schematic/tucson.pdf](schematic/tucson.pdf)
- Source project & generator: [schematic/tucson.qet](schematic/tucson.qet), [schematic/build.py](schematic/build.py)
- Folios (PNG):
  - Folio 1 — [Cover & system description](schematic/png/01_Cover.png)
  - Folio 2 — [DC power & control](schematic/png/02_DC%20power%20_%20control.png)
  - Folio 3 — [Wire schedule, settings & commissioning](schematic/png/03_Wire%20schedule%20_%20settings.png)

![DC power & control schematic](schematic/png/02_DC%20power%20_%20control.png)

---

## Electrical Materials & Order List

All electrical materials, cables, lugs, and vendor orders are maintained exclusively in [tucson_order_list.xlsx](tucson_order_list.xlsx).

---

## Business Logic & Operating Concept

### Vehicle Constraint

- **Vehicle:** Hyundai Tucson 2023 (1.6 T-GDI 48V Mild Hybrid, 180 hp, 7DCT, AWD)
- **Rear 12 V accessory socket limit:** **12 V, maximum 180 W** (`180 W / 13.8 V ≈ 13 A` theoretical ceiling before losses)

### Energy Flow & Buffering

```text
Tucson 12 V / 180 W ──► Orion XS (current limited) ──┐
                                                     ├──► Auxiliary Battery ──► Inverter ──► 230 V AC load
Portable Solar Panel ─► SmartSolar MPPT ─────────────┘           ▲
                                                            smallBMS NG
```

- **Why the battery is required:** The auxiliary battery decouples 230 V AC load peaks from the 180 W car socket ceiling. Average long-term consumption must still balance vehicle charging, solar charging, and battery capacity.
- **Operating modes:**
  - **Driving:** Orion XS charges the battery from the 12 V socket, current-limited below the 180 W socket rating.
  - **Parked:** SmartSolar MPPT charges the battery from a portable PV module. Orion XS and MPPT never charge at the same time.
- **Control & isolation logic:**
  - **Everyday ON/OFF (`SW1` + `K1`):** `SW1` energizes `K1`, whose NO contacts pass the BMS permission signals (`ATD` → Inverter `Rem H`, `ATC` → Orion `Rem H`). Turning `SW1` OFF shuts down Inverter and Orion while allowing solar charging to continue.
  - **BMS priority:** `smallBMS NG` always overrides `SW1` — if `ATD` or `ATC` drops low, the Inverter or Orion shuts off regardless of `SW1`.
  - **Main / service isolator (`S1`):** Disconnects the entire box (including BMS) for maintenance or storage with zero standby drain.

### Current-Limit Validation

Do **not** run the Orion XS at full capability or assume 13 A without testing. Leave margin for DC-DC conversion losses, wiring/connector heating, voltage variation, and vehicle fuse tolerance. Start conservatively and measure under real load:

- Tucson socket voltage
- Orion input current and actual charging power
- 12 V plug, wiring, inverter, and Orion temperatures

---

## Bench Assembly & Safety Rules

Build and commission in stages — do not connect everything at once:

1. **Stage 1 — Battery + BMS:** Connect `G1` and `A1`, verify BMS communication and status first.
2. **Stage 2 — Inverter:** Add `A2`, verify `SW1` and `ATD` cut-off, test with a small 230 V AC load.
3. **Stage 3 — Solar:** Connect `A4` battery side first (wait 10 s), configure LiFePO4 profile, then connect PV.
4. **Stage 4 — Vehicle charging:** Configure Orion XS input/output current limits in VictronConnect **before** plugging into the Tucson 12 V socket, then validate temperatures and current draw.

### Safety Rules

1. Never operate Orion XS at full output from the Tucson 180 W accessory socket.
2. Never power the inverter directly from the vehicle 12 V socket; always run it from the auxiliary battery.
3. Verify polarity before every first power-up.
4. Keep fusing close to every energy source and verify DC polarity on DC-rated MCBs.
5. Verify terminal assignments and BMS control wiring against physical device labels and current manuals before power-up.
6. Bench-test all stages before installing the box in the vehicle.
