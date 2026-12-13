# Hyundai Tucson + Victron Power System

[Tucson.FCStd](3d/Tucson.FCStd) is the current design: three compartments on a 20 mm particleboard base — inverter (left), battery (middle), MPPT and Orion XS (right) — closed at the back by a full-height rear panel along the whole base. The left and right compartments are equal, 92.3 mm each (base edge to divider face; the base length keeps them linked). 429.8 × 190 × 371.9 mm (30.4 L); nothing is mounted outside the base footprint.

![Current layout](3d/renders/current.png)

Preview renders of the current and every archived layout are in [3d/renders/](3d/renders/), named like the archived FreeCAD files. [3d/renders/views/](3d/renders/views/) holds the current layout from all sides (four isometric corners, front, back, left, right, top) and two views with the cooling clearances drawn as translucent boxes; [overview.png](3d/renders/views/overview.png) shows them all on one sheet. Workshop cutting & CNC drawings for the wood panels and aluminium plates are in [3d/tucson_cut_list.pdf](3d/tucson_cut_list.pdf).

1. **Inverter compartment** — inverter in vertical wall mounting (manual option 3, fan end down) on the outer face of Divider 1, directly beside the battery, its top 6 mm below the divider edge. The smallBMS lies flat on the base under it (long side front to back, LEDs up). Vented ends point up and down; the closed long side faces the battery. Check on the unit which end carries the fan: that end goes down. The model shows the DC end up.
2. **Battery compartment** — battery held between Divider 1, Divider 2 and the rear panel; terminal edge to the front. The ON/OFF switch sits on the inner face of the rear panel over the rear half of the battery lid, 10 mm above the terminals, knob to the front; it needs a terminal cover in front of the knob.
3. **Right compartment** — MPPT and Orion XS stacked on the outer face of Divider 2 (aluminium plates), both terminals down: MPPT at the bottom, Battery → Layout → Mppt Cable Gap above the base; Orion XS on top, its top 5 mm below the divider edge (its plate runs flush to the edge). The MPPT and Orion XS never run at the same time, so the space between them is shared.

**Height.** Battery → Layout → Total Height (371.9 mm, 80 % of the previous 464.9 mm) sets the top of both dividers and the rear panel; the inverter and Orion XS hang from that edge. Battery → Layout also holds Gap (102 mm, still used to keep the Orion XS clear of Divider 1 in plan views) and Board Thickness; the battery position carries the inverter height (84.3 mm) and the 8 mm base overhang as constants. The base runs on to make the right compartment as wide as the left, and the rear panel follows the base.

**Accepted deviations from the Victron 10 cm clearances** (chosen for a 20 % lower box):

| Unit | Where | Free space | Reasoning |
|---|---|---|---|
| Inverter | fan end down to the smallBMS | 65.5 mm | 250 VA unit; check the fan end on the unit and watch for thermal shutdown under load |
| MPPT | terminals down to the base | 70 mm | enough for cable bends; MPPT runs alone |
| MPPT ↔ Orion XS | between them | 41 mm | the two never run at the same time |
| Orion XS | to the rear panel | 23.4 mm | runs at about 13 A of 50 A (180 W socket limit); limited cooling only makes it derate sooner |

Measure inverter and Orion XS temperatures under real load during commissioning.

Earlier versions are archived: [MPPT and Orion stacked with full gaps, 38.0 L](archive/Tucson-mppt-orion-right-38L.FCStd), [MPPT on the rear panel, 45.1 L](archive/Tucson-orion-top-aligned-45L.FCStd), [Orion at the cooling Gap height](archive/Tucson-full-rear-panel-45L.FCStd), [rear panel stops at Divider 2](archive/Tucson-three-compartments-equal-sides-45L.FCStd), [two compartments, equal dividers, 40.0 L](archive/Tucson-equal-dividers-40L.FCStd), [Orion right, lower Divider 2](archive/Tucson-orion-right-40L.FCStd), [Orion behind the inverter, 43.5 L](archive/Tucson-orion-behind-inverter-43L.FCStd), [compact, horizontal inverter, 28.7 L](archive/Tucson-compact-28L-horizontal-inverter.FCStd), [Orion behind the battery](archive/Tucson-bms-under-inverter-orion-behind-battery.FCStd), [rear units, smallBMS compartment, 46.3 L](archive/Tucson-rear-units-bms-compartment.FCStd), [vertical inverter, equipment compartment, 47.3 L](archive/Tucson-vertical-inverter-side-equipment.FCStd), [three compartments, flat inverter, 46.4 L](archive/Tucson-three-compartment-flat-inverter.FCStd), [compact single spine, 38.1 L](archive/Tucson-compact-38L.FCStd), [380.2 mm version](archive/Tucson-labelled-six.FCStd), [two-device study](archive/Tucson-labelled-pair.FCStd), [Revision 03 — earlier switch & DC concept](archive/Tucson-before-restart.FCStd).

Layout rules (Victron manuals): inverter, Orion XS and MPPT never directly above the battery; inverter 10 cm free at its vented ends and cover face (long sides closed); Orion XS vertical, terminals down, 10 cm free around; MPPT vertical, terminals down, 10 cm free above and below.

This fit study excludes external airflow space, cable bends and pass-throughs, fuse holders, busbars, terminal protection, panel joints and vehicle restraints.

---

## Luggage Compartment Fit (Hyundai Tucson NX4)

Isometric views of the 38 L box (`429.8 × 220.0 × 401.9 mm`) placed in the Hyundai Tucson NX4 luggage compartment (against the rear seat backrest, clearing the left wheel arch and parcel shelf):

![Tucson luggage compartment fit — tailgate right isometric](3d/renders/views/boot-fit-iso-tailgate-right.png)

![Tucson luggage compartment fit — tailgate left isometric](3d/renders/views/boot-fit-iso-tailgate-left.png)

Additional boot-fit views: [from tailgate](3d/renders/views/boot-fit-from-tailgate.png), [side profile](3d/renders/views/boot-fit-side.png), [top plan](3d/renders/views/boot-fit-top.png), [overview render](3d/renders/Tucson-in-boot-38L.png).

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
