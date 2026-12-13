#!/usr/bin/env python3
"""Build the TUCSON aux power box schematic (QElectroTech) from scratch.

Run: python3 build.py   (env for qet_mcp is set inside)
"""
import json, os, shutil, subprocess, sys
from pathlib import Path

HOME = Path.home()
W = HOME / "snap/qelectrotech/common/tucson"
EL = W / "elements"                     # common collection for this project
SH = Path("/snap/qelectrotech/current/usr/share/qelectrotech")
MCP = SH / "mcp/qet_mcp.py"
LIB = SH / "elements/10_electric"
ENV = dict(os.environ,
           TMPDIR=str(HOME / "snap/qelectrotech/common/tmp"),
           QET_BINARY=str(HOME / "snap/qelectrotech/common/qet-run.sh"),
           QET_MCP_WORKSPACE=":".join([str(HOME / "Documents/Projects/TUCSON"), str(W), str(SH)]),
           QET_ENABLE_SCRIPTING="1", QT_QPA_PLATFORM="offscreen")


def call(tool, args):
    r = subprocess.run(["python3", str(MCP), "--call", tool, json.dumps(args)],
                       env=ENV, capture_output=True, text=True)
    try:
        d = json.loads(r.stdout)
    except Exception:
        sys.exit(f"{tool} failed:\n{r.stdout[-3000:]}\n{r.stderr[-3000:]}")
    return d


# ---------------------------------------------------------------- elements
THIN = "line-style:normal;line-weight:normal;filling:none;color:black"
BOLD = "line-style:normal;line-weight:hight;filling:none;color:black"
FILL = "line-style:normal;line-weight:normal;filling:black;color:black"
DASH = "line-style:dashed;line-weight:normal;filling:none;color:black"


def T(x, y, s, size=7, **kw):
    return dict(type="text", x=x, y=y, text=s, size=size, **kw)


TERMS = {}   # fname -> terminal names in qet_edit index order
ELF = {}     # element id -> fname


def register(fname, tl):
    TERMS[fname] = [t.get("name", "") for t in sorted(tl, key=lambda t: (t["y"], t["x"]))]


def block(fname, names, w, h, lines, terms, extra=(), show_names=True):
    """Device block: rectangle, centred description, named terminals.

    terms: (side, offset, name) -- n/s offsets are x, e/w offsets are y."""
    parts = [dict(type="rect", x=0, y=0, width=w, height=h, style=BOLD)]
    tl = []
    for side, off, nm in terms:
        if side == "n":
            parts.append(dict(type="line", x1=off, y1=0, x2=off, y2=-10, style=THIN))
            tl.append(dict(x=off, y=-10, orientation="n", name=nm))
            show_names and parts.append(T(off - 2.2 * len(nm), 11, nm, 6))
        elif side == "s":
            parts.append(dict(type="line", x1=off, y1=h, x2=off, y2=h + 10, style=THIN))
            tl.append(dict(x=off, y=h + 10, orientation="s", name=nm))
            parts.append(T(off - 2.2 * len(nm), h - 4, nm, 6))
        elif side == "e":
            parts.append(dict(type="line", x1=w, y1=off, x2=w + 10, y2=off, style=THIN))
            tl.append(dict(x=w + 10, y=off, orientation="e", name=nm))
            parts.append(T(w - 4 - 4.4 * len(nm), off + 3, nm, 6))
        elif side == "w":
            parts.append(dict(type="line", x1=0, y1=off, x2=-10, y2=off, style=THIN))
            tl.append(dict(x=-10, y=off, orientation="w", name=nm))
            show_names and parts.append(T(4, off + 3, nm, 6))
    y = h / 2 - 8 * (len(lines) - 1) / 2 + 4
    for i, (s, size) in enumerate(lines):
        parts.append(T(w / 2 - 2.6 * size / 7 * len(s), y + 13 * i, s, size))
    parts.extend(extra)
    register(fname, tl)
    r = call("qet_element_build", dict(output=str(EL / "tucson" / fname), overwrite=True,
                                       names=names, parts=parts, terminals=tl))
    if "error" in r:
        sys.exit(f"{fname}: {r}")
    return r


def build_elements():
    if EL.exists():
        shutil.rmtree(EL)
    (EL / "tucson").mkdir(parents=True)
    (EL / "qet_directory").write_text(
        '<qet-directory>\n    <names>\n        <name lang="en">Collection</name>\n'
        '    </names>\n</qet-directory>\n')
    (EL / "tucson/qet_directory").write_text(
        '<qet-directory>\n    <names>\n        <name lang="en">TUCSON Victron</name>\n'
        '    </names>\n</qet-directory>\n')
    # library symbols copied in, so the project's collection is self-contained
    (EL / "iec").mkdir()
    (EL / "iec/qet_directory").write_text(
        '<qet-directory>\n    <names>\n        <name lang="en">IEC</name>\n'
        '    </names>\n</qet-directory>\n')
    for src, dst in [("11_singlepole/200_fuses_protective_gears/10_fuses/fusible.elmt", "fuse.elmt"),
                     ("91_en_60617/en_60617_07/en_60617_07_13/en_60617_07_13_08.elmt", "switch_disconnector.elmt"),
                     ("91_en_60617/en_60617_07/en_60617_07_13/en_60617_07_13_05.elmt", "breaker.elmt"),
                     ("91_en_60617/en_60617_02/en_60617_02_15/en_60617_02_15_01.elmt", "earth.elmt")]:
        shutil.copy(LIB / src, EL / "iec" / dst)

    (EL / "relay").mkdir()
    (EL / "relay/qet_directory").write_text(
        '<qet-directory>\n    <names>\n        <name lang="en">Relay</name>\n'
        '    </names>\n</qet-directory>\n')
    R = LIB / "10_allpole/310_relays_contactors_contacts"
    for src, dst in [(R / "01_coils/bobine3.elmt", "coil.elmt"),
                     (R / "02_contacts_cross_referencing/01_auxiliary_contacts/con_simple.elmt", "contact_no.elmt"),
                     (LIB / "10_allpole/380_signaling_operating/21_selector_switches/010_switch_1pos.elmt", "switch.elmt")]:
        shutil.copy(src, EL / "relay" / dst)

    block("orion_xs.elmt", {"en": "Orion XS 12/12-50A DC-DC charger", "fr": "Orion XS 12/12-50A"},
          180, 120,
          [("Orion XS 12/12-50A", 8), ("ORI121217040", 6), ("DC-DC charger, non-isolated", 6),
           ("Iin limit 13 A / Iout 15 A", 6)],
          [("n", 20, "IN+"), ("n", 60, "IN-"), ("n", 120, "OUT+"),
           ("s", 40, "OUT-"), ("s", 110, "Rem L"), ("s", 150, "Rem H")])
    block("inverter_12_250.elmt", {"en": "Inverter 12/250 VE.Direct 230V", "fr": "Onduleur 12/250"},
          200, 120,
          [("Inverter 12/250 230V", 8), ("PIN121251210 (HW15)", 6), ("int. DC fuse 2x30 A", 6),
           ("VE.Direct / Bluetooth", 6)],
          [("n", 40, "DC+"),
           ("s", 40, "DC-"), ("s", 80, "PE lug"), ("s", 130, "Rem H"), ("s", 170, "Rem L"),
           ("e", 30, "L"), ("e", 50, "N"), ("e", 70, "PE")])
    block("schuko.elmt", {"en": "Schuko outlet 230V (integrated)", "fr": "Prise Schuko"},
          80, 80,
          [("Schuko", 8), ("230 V~ 50 Hz", 6), ("in inverter", 6)],
          [("w", 30, "L"), ("w", 50, "N"), ("w", 70, "PE")])
    block("lifepo4_ng.elmt", {"en": "LiFePO4 battery 12,8V/100Ah NG", "fr": "Batterie LiFePO4 12,8V/100Ah NG"},
          160, 120,
          [("LiFePO4 12,8V/100Ah NG", 7), ("BAT512110620", 6), ("1280 Wh, M8 terminals", 6)],
          [("n", 40, "+"), ("s", 40, "-"), ("e", 40, "BMS 1"), ("e", 70, "BMS 2")],
          extra=[dict(type="line", x1=20, y1=20, x2=60, y2=20, style=BOLD),
                 dict(type="line", x1=28, y1=28, x2=52, y2=28, style=BOLD)])
    block("smallbms_ng.elmt", {"en": "smallBMS NG", "fr": "smallBMS NG"},
          260, 120,
          [("smallBMS NG", 8), ("BMS400100300", 6), ("Vbat 8-70 V", 6)],
          [("n", 40, "Bat+"),
           ("s", 40, "GND"), ("s", 85, "Load"), ("s", 130, "Charge"), ("s", 175, "Alarm"),
           ("s", 210, "RL"), ("s", 240, "RH"),
           ("w", 40, "BMS 1"), ("w", 70, "BMS 2")])
    block("mppt_100_20.elmt", {"en": "SmartSolar MPPT 100/20", "fr": "SmartSolar MPPT 100/20"},
          200, 120,
          [("SmartSolar MPPT 100/20", 8), ("SCC110020160R", 6), ("Voc max 100 V, Isc max 20 A", 6),
           ("Ibat max 20 A", 6)],
          [("n", 40, "BAT+"), ("n", 130, "PV+"), ("n", 170, "PV-"),
           ("s", 40, "BAT-"), ("s", 100, "VE.Dir"), ("s", 140, "LOAD+"), ("s", 175, "LOAD-")])
    block("car_plug.elmt", {"en": "Vehicle 12V socket plug", "fr": "Fiche allume-cigare 12V"},
          80, 50,
          [("12 V plug", 7), ("car socket", 6)],
          [("s", 20, "+"), ("s", 60, "-")])
    block("pv_module.elmt", {"en": "PV module", "fr": "Module photovoltaique"},
          100, 50,
          [("PV module", 7), ("Voc < 100 V", 6)],
          [("s", 20, "+"), ("s", 60, "-")],
          extra=[dict(type="line", x1=0, y1=0, x2=14, y2=14, style=THIN)])

    def bus(fname, names, length, terms, side, text):
        sgn = 1 if side == "s" else -1
        parts = [dict(type="rect", x=0, y=-3, width=length, height=6, style=FILL),
                 T(4, -8 if side == "s" else 16, text, 7)]
        tl = []
        for off, s in terms:
            sd = s or side
            sg = 1 if sd == "s" else -1
            parts.append(dict(type="line", x1=off, y1=3 * sg, x2=off, y2=10 * sg, style=THIN))
            tl.append(dict(x=off, y=10 * sg, orientation=sd))
        r = call("qet_element_build", dict(output=str(EL / "tucson" / fname), overwrite=True,
                                           names=names, parts=parts, terminals=tl))
        if "error" in r:
            sys.exit(f"{fname}: {r}")
    # positive busbar from x=140 (origin), terminals at absolute x below
    bus("busbar_pos.elmt", {"en": "Positive busbar", "fr": "Barre +"}, 1220,
        [(x - 140, "") for x in PBUS], "s",
        "W1  + comb busbar (copper, 1P, 18 mm pitch) on top terminals of F1 F3 F2 F4 F5 - fed by F1")
    bus("busbar_neg.elmt", {"en": "Negative busbar", "fr": "Barre -"}, 1340,
        [(x - 60, "") for x in NBUS], "n",
        "W2  - bar  (system negative)  VEMARK ZZ-250V63, 6-pole tunnel bar, 63 A")
    bus("busbar_pe.elmt", {"en": "PE bar", "fr": "Barre PE"}, 80,
        [(15, "n"), (55, "")], "s", "")


PBUS = (160, 400, 780, 1020, 1340)               # F4 F3 F1 F2 F5
NBUS = (80, 400, 480, 780, 1020, 1270, 1340)     # A3 A2 W3(PE2) G1 A1 K1 A4
YPE = 730                                         # W3 PE bar (above W2, next to A2 PE lug)
YN = 820                                          # negative busbar


# ---------------------------------------------------------------- project
RED, BLK, BLU, BRN, GRN = "#cc0000", "#000000", "#0050c8", "#8b4513", "#00a000"

ops = []


def op(**kw):
    ops.append(kw)


def el(id_, path, x, y, folio="$fo2"):
    ELF[id_] = path.split("/")[-1]
    op(op="add_element", id=id_, folio=folio, path=path, x=x, y=y)


def label(id_, lab, lx, ly, info=None, folio="$fo2", extra=None, show=True):
    op(op="set_label", folio=folio, element="$" + id_, label=lab)
    show and op(op="add_element_text", folio=folio, element="$" + id_, source="info", value="label", x=lx, y=ly)
    for k, v in (info or {}).items():
        op(op="set_info", folio=folio, element="$" + id_, key=k, value=v)
    for i, s in enumerate(extra or []):
        op(op="add_element_text", folio=folio, element="$" + id_, source="text", value=s,
           x=lx, y=ly + 12 * (i + 1))


def tidx(id_, t):
    if isinstance(t, int):
        return t
    names = TERMS[ELF[id_]]
    if names.count(t) != 1:
        sys.exit(f"terminal {t!r} of {id_}: {names}")
    return names.index(t)


def wire(a, at, b, bt, num, sec, color, function="", corners=None, folio="$fo2"):
    at, bt = tidx(a, at.lstrip("$").split("_", 1)[1] if isinstance(at, str) else at), \
             tidx(b, bt.lstrip("$").split("_", 1)[1] if isinstance(bt, str) else bt)
    op(op="add_conductor", folio=folio, **{"from": "$" + a, "from_terminal": at,
                                            "to": "$" + b, "to_terminal": bt})
    thick = "2" if sec in ("10 mm²", "6 mm²") else ""
    for prop, val in (("num", num), ("conductor_section", sec), ("color", color),
                      ("function", function), ("condsize", thick)):
        if val:
            op(op="set_conductor", folio=folio, element="$" + a, terminal=at,
               property=prop, value=val)
    if corners:
        op(op="set_conductor_path", folio=folio, **{"from": "$" + a, "from_terminal": at,
                                                     "to": "$" + b, "to_terminal": bt},
           corners=corners)


def text(s, x, y, folio, size=None):
    op(op="add_text", folio=folio, text=s, x=x, y=y)


C = "common://tucson/"
I = "common://iec/"


def schematic():
    f = "$fo2"
    RLY = "common://relay/"
    # devices (origin = top-left of block for custom blocks)
    el("x1", C + "car_plug.elmt", 40, 40)
    el("f6", I + "fuse.elmt", 60, 200)
    el("a3", C + "orion_xs.elmt", 40, 400)
    el("a2", C + "inverter_12_250.elmt", 360, 400)
    el("x2", C + "schuko.elmt", 610, 400)
    el("g1", C + "lifepo4_ng.elmt", 740, 400)
    el("a1", C + "smallbms_ng.elmt", 980, 400)
    el("a4", C + "mppt_100_20.elmt", 1300, 400)
    el("g2", C + "pv_module.elmt", 1410, 40)
    el("w1", C + "busbar_pos.elmt", 140, 200)
    el("w2", C + "busbar_neg.elmt", 60, YN)
    el("w3", C + "busbar_pe.elmt", 425, YPE)
    el("f1", I + "breaker.elmt", 780, 260)
    el("s1", I + "switch_disconnector.elmt", 780, 350)
    el("f4", I + "breaker.elmt", 160, 300)
    el("f3", I + "breaker.elmt", 400, 300)
    el("f2", I + "breaker.elmt", 1020, 300)
    el("f5", I + "breaker.elmt", 1340, 300)
    # soft ON/OFF: F2 (+AUX) -> SW1 -> K1 coil, K1 contacts in the BMS signal lines
    el("sw1", RLY + "switch.elmt", 1270, 560)
    el("k1", RLY + "coil.elmt", 1270, 660)
    el("k11", RLY + "contact_no.elmt", 490, 600)
    el("k12", RLY + "contact_no.elmt", 190, 600)

    VE = {"manufacturer": "Victron Energy"}
    label("a3", "A3", 6, 16, dict(VE, designation="Orion XS 12/12-50A", manufacturer_reference="ORI121217040"))
    label("a2", "A2", 6, 16, dict(VE, designation="Inverter 12/250 VE.Direct 230V", manufacturer_reference="PIN121251210"))
    label("x2", "X2", 0, -16, {"designation": "Schuko outlet, integrated in A2"})
    label("g1", "G1", 120, 16, dict(VE, designation="LiFePO4 12,8V/100Ah NG", manufacturer_reference="BAT512110620"))
    label("a1", "A1", 6, 16, dict(VE, designation="smallBMS NG", manufacturer_reference="BMS400100300"))
    label("a4", "A4", 6, 16, dict(VE, designation="SmartSolar MPPT 100/20", manufacturer_reference="SCC110020160R"))
    label("x1", "X1", 84, 14, {"designation": "12 V accessory socket plug (vehicle)"},
          extra=["vehicle socket: max 180 W (~15 A)", "F6 = 15 A fuse inside the plug"])
    label("g2", "G2", -170, 14, {"designation": "PV module (portable)"},
          extra=["Voc(cold) < 100 V, Isc < 20 A", "MC4, 4 mm2 solar cable"])
    label("w3", "W3", 86, -14, {"designation": "PE bar (protective earth / chassis)", "manufacturer": "VEMARK",
                               "manufacturer_reference": "ZZ-250V63"},
          extra=["PE bar - bonded to W2 once (PE2)"])
    label("w1", "W1", 1150, 4, {"designation": "Comb busbar 1P, 5 pins, 18 mm pitch (+ bus: F1 out -> F3 F2 F4 F5)"}, show=False)
    label("w2", "W2", 1270, 4, {"designation": "Negative bar, 6-pole tunnel clamp", "manufacturer": "VEMARK", "manufacturer_reference": "ZZ-250V63"}, show=False)
    label("s1", "S1", 12, -36, dict(VE, designation="Battery switch on/off 275A", manufacturer_reference="VBS127010010"), show=False,
          extra=["275 A battery switch", "main / service isolator"])
    SE = {"manufacturer": "Schneider Electric"}
    label("k1", "K1", 0, 0, dict(SE, designation="Zelio RXM 12 V DC relay, 4 C/O",
                                manufacturer_reference="RXM4AB1JD",
                                comment="DIN socket RXZE2M114M"), show=False)
    label("sw1", "SW1", 0, 0, {"designation": "System ON/OFF toggle switch (panel), 1 A 12 V DC"},
          show=False, extra=["ON / OFF", "(soft switch)"])
    for cid, term in (("k11", ("11", "14")), ("k12", ("21", "24"))):
        op(op="link_elements", folio=f, element="$" + cid, to_folio=f, to="$k1")
    fuses = [("f1", "F1", "MCB DC C50  1P", "main breaker, battery +"),
             ("f2", "F2", "MCB DC C1  1P", "AUX - auxiliary supply (self-consumption): A1 smallBMS + SW1/K1 control"),
             ("f3", "F3", "MCB DC C40  1P", "inverter feed"),
             ("f4", "F4", "MCB DC C25  1P", "Orion output"),
             ("f5", "F5", "MCB DC C25  1P", "MPPT battery (25-30 A)"),
             ("f6", "F6", "15 A", "")]
    for fid, lab, rating, note in fuses:
        if fid != "f6":
            op(op="set_info", folio="$fo2", element="$" + fid, key="manufacturer", value="Schneider Electric")
            op(op="set_info", folio="$fo2", element="$" + fid, key="manufacturer_reference",
               value="Acti9 C60H-DC 1P " + rating.split()[2])
        label(fid, lab, 24, -12, {"designation": rating, "comment": note or "-"},
              show=False, extra=[x for x in ((rating.split()[2] + " DC") if fid != "f6" else rating,
                                             {"f4": "Orion", "f1": "main", "f3": "inverter",
                                              "f2": "AUX supply", "f5": "MPPT"}.get(fid, "")) if x])

    # ---- main DC path: battery + -> F1 -> S1 -> busbar
    wire("g1", 0, "s1", 1, "1", "10 mm²", RED, "+BAT")
    wire("s1", 0, "f1", 1, "2", "10 mm²", RED, "+BAT")
    wire("f1", 0, "w1", 2, "3", "10 mm²", RED, "+BUS")
    # branches  (busbar terminals: 160 270 400 780 1020 1340)
    wire("w1", 0, "f4", 0, "4", "6 mm²", RED, "+BUS")
    wire("f4", 1, "a3", 2, "5", "6 mm²", RED, "+ORION")
    wire("w1", 1, "f3", 0, "6", "6 mm²", RED, "+BUS")
    wire("f3", 1, "a2", 0, "7", "6 mm²", RED, "+INV")
    wire("w1", 3, "f2", 0, "8", "0,75 mm²", RED, "+BUS")
    wire("f2", 1, "a1", 0, "9", "0,75 mm²", RED, "+AUX")
    wire("w1", 4, "f5", 0, "10", "6 mm²", RED, "+MPPT")
    wire("f5", 1, "a4", 0, "11", "6 mm²", RED, "+MPPT")
    # soft ON/OFF coil circuit
    wire("sw1", 0, "f2", 1, "9", "0,75 mm²", RED, "+AUX", corners="1270,375;1020,375")
    wire("sw1", 1, "k1", 0, "14", "0,75 mm²", RED, "+K1")
    wire("k1", 1, "w2", 5, "25", "0,75 mm²", BLK, "-")
    # negatives to W2 (terminals: 80 400 480 780 1020 1270 1340); 480 = PE2 bond from W3
    wire("a3", "$a3_OUT-", "w2", 0, "20", "6 mm²", BLK, "-")
    wire("a2", "$a2_DC-", "w2", 1, "21", "6 mm²", BLK, "-")
    wire("a2", "$a2_PE lug", "w3", 0, "PE1", "4 mm²", GRN, "PE")
    wire("g1", "$g1_-", "w2", 3, "22", "10 mm²", BLK, "-")
    wire("a1", "$a1_GND", "w2", 4, "23", "0,75 mm²", BLK, "-")
    wire("a4", "$a4_BAT-", "w2", 6, "24", "6 mm²", BLK, "-")
    wire("w3", 1, "w2", 2, "PE2", "6 mm²", GRN, "PE bond")
    # vehicle input
    wire("x1", 0, "f6", 0, "30", "2,5 mm²", RED, "+CAR")
    wire("f6", 1, "a3", 0, "31", "2,5 mm²", RED, "+CAR")
    wire("x1", 1, "a3", 1, "32", "2,5 mm²", BLK, "-CAR")
    # PV
    wire("g2", 0, "a4", 1, "40", "4 mm²", RED, "PV+")
    wire("g2", 1, "a4", 2, "41", "4 mm²", BLK, "PV-")
    # BMS cords (factory M8 cords of the battery)
    wire("g1", "$g1_BMS 1", "a1", "$a1_BMS 1", "BMS1", "", BRN, "BMS cord M8")
    wire("g1", "$g1_BMS 2", "a1", "$a1_BMS 2", "BMS2", "", BRN, "BMS cord M8")
    # AC (integrated socket)
    wire("a2", "$a2_L", "x2", "$x2_L", "L", "", BRN, "230V~ L")
    wire("a2", "$a2_N", "x2", "$x2_N", "N", "", BLU, "230V~ N")
    wire("a2", "$a2_PE", "x2", "$x2_PE", "PE", "", GRN, "PE (floating output)")
    # control signals: BMS outputs -> K1 NO contacts -> device remote inputs
    wire("k11", 0, "a2", "$a2_Rem H", "53", "0,75 mm²", BLU, "ATD via K1")
    wire("a1", "$a1_Load", "k11", 1, "50", "0,75 mm²", BLU, "ATD load disconnect",
         corners="1065,700;490,700")
    wire("k12", 0, "a3", "$a3_Rem H", "54", "0,75 mm²", BLU, "ATC via K1")
    wire("a1", "$a1_Charge", "k12", 1, "51", "0,75 mm²", BLU, "ATC charge disconnect",
         corners="1110,760;190,760")
    wire("a1", "$a1_RL", "a1", "$a1_RH", "52", "0,75 mm²", BLU, "remote on/off bridge",
         corners="1190,550;1220,550")
    # contact terminal numbers
    for cid, (t1, t2), rot in (("k11", ("11", "14"), 0), ("k12", ("21", "24"), 0)):
        op(op="add_element_text", folio=f, element="$" + cid, source="text", value=t1, x=-16, y=-24)
        op(op="add_element_text", folio=f, element="$" + cid, source="text", value=t2, x=-16, y=14)

    text("n.c.", 140, 534, f)            # Orion Rem L
    text("n.c.", 520, 534, f)            # inverter Rem L
    text("n.c.", 1146, 534, f)           # pre-alarm
    text("n.c.", 1390, 534, f)           # MPPT VE.Direct
    text("not used", 1430, 534, f)       # MPPT load output
    text("bridge = BMS on", 1140, 566, f)
    notes = [
        "Notes",
        "1  SW1 ON -> K1 pulls in -> its NO contacts pass the BMS signals: ATD (50) -> A2 Rem H, ATC (51) -> A3 Rem H.",
        "   SW1 OFF -> K1 drops -> inverter and Orion switch off (MPPT keeps solar charging). The BMS keeps priority: ATD/ATC low = off whatever SW1 says.",
        "2  S1 (275 A) stays the main / service isolator. Remove the factory wire bridge L-H on A2 and the wire loop on A3.",
        "3  K1 = Schneider Zelio RXM4AB1JD 12 V DC, 4 C/O (gold RXM4GB2JD optional), DIN socket RXZE2M114M. K1.3 / K1.4 spare. Coil ~0,9 W while ON only.",
        "   A1 RL-RH bridge keeps the BMS on. Pre-alarm output not used.",
        "4  Orion XS is non-isolated: car negative (32) = system negative W2. Orion and MPPT never charge at the same time.",
        "5  Colours: red +12 V, black -, green/yellow PE, blue signal, brown BMS cord / AC L. Thick = 6-10 mm2. Sections: folio 3.",
    ]
    for i, s in enumerate(notes):
        text(s, 40, 845 + 14 * i, f)


def cover():
    f = "$f1"
    lines = [
        ("TUCSON - Victron auxiliary power box", 60, 80),
        ("Hyundai Tucson 2023 - portable 12 V / 230 V supply", 60, 110),
        ("Electrical schematic", 60, 140),
        ("Folio 1  Cover, system description", 60, 200),
        ("Folio 2  DC power distribution, charging sources, BMS control, AC output", 60, 220),
        ("Folio 3  Wire & protection schedule, device settings, commissioning order", 60, 240),
        ("Equipment", 60, 300),
        ("G1  Victron LiFePO4 12,8V/100Ah NG  BAT512110620  (1280 Wh)", 80, 320),
        ("A1  Victron smallBMS NG  BMS400100300", 80, 340),
        ("A2  Victron Inverter 12/250 VE.Direct 230V  PIN121251210 (HW15), Schuko outlet X2", 80, 360),
        ("A3  Victron Orion XS 12/12-50A DC-DC  ORI121217040  (fed from car 12 V socket)", 80, 380),
        ("A4  Victron SmartSolar MPPT 100/20  SCC110020160R", 80, 400),
        ("S1  Victron Battery switch on/off 275A  VBS127010010", 80, 420),
        ("W1  + comb busbar linking F1 F3 F2 F4 F5 on the DIN rail,  W2  - bar + W3 PE bar (2x VEMARK ZZ-250V63)", 80, 440),
        ("F1-F5  DC miniature circuit breakers Schneider Acti9 C60H-DC 1P (DIN rail),  F2 = AUX auxiliary supply,  F6 fuse in 12 V plug", 80, 460),
        ("SW1 + K1  soft ON/OFF: toggle switch + Schneider Zelio RXM4AB1JD (12 V DC, 4 C/O) on RXZE2M114M DIN socket", 80, 480),
        ("Operating concept", 60, 510),
        ("- Car running: Orion XS charges G1 from the 12 V socket, input limited to 13 A (socket max 180 W).", 80, 530),
        ("- Parked: SmartSolar charges G1 from a PV module. Orion and MPPT are not used at the same time.", 80, 550),
        ("- smallBMS NG protects G1: ATD switches the inverter off, ATC switches the Orion off.", 80, 570),
        ("- SW1 is the everyday ON/OFF: K1 contacts pass the BMS signals, so OFF = inverter and Orion off; MPPT is not BMS-controlled.", 80, 590),
        ("- S1 (275 A) isolates the whole box for service / storage (BMS included -> zero standby drain).", 80, 610),
        ("Values from Victron manuals: inverter 12/250 (4 mm2 <1,5 m, 6 mm2 1,5-3 m, internal fuse 2x30 A),", 60, 640),
        ("MPPT 100/20 (battery fuse 25-30 A, terminals max 6 mm2), smallBMS NG (Bat+ fuse 0,3-2,5 A),", 60, 655),
        ("Orion XS (full 50 A needs 16 mm2 + 60-70 A fuse; here current-limited, see folio 3).", 60, 670),
    ]
    for s, x, y in lines:
        text(s, x, y, f)


def schedule():
    f = "$fo3"
    cols = [40, 125, 300, 500, 610, 700, 880]
    head = ["Wire", "From", "To", "Section", "Colour", "Protection", "Note"]
    rows = [
        ["1", "G1 +", "S1", "10 mm2", "red", "(none)", "M8 lug, keep < 0,3 m"],
        ["2", "S1", "F1", "10 mm2", "red", "(none)", "keep short"],
        ["3", "F1", "W1 comb feed-in", "10 mm2", "red", "F1 50 A", ""],
        ["22", "G1 -", "W2 -bar", "10 mm2", "black", "-", "M8 lug / ferrule"],
        ["4/5", "W1", "F4 -> A3 OUT+", "6 mm2", "red", "F4 25 A", "Orion out <= 15 A"],
        ["6/7", "W1", "F3 -> A2 DC+", "6 mm2", "red", "F3 40 A", "manual: 4 mm2 < 1,5 m"],
        ["8/9", "W1", "F2 (AUX) -> A1 Bat+", "0,75 mm2", "red", "F2 1 A", "manual: 0,3-2,5 A"],
        ["10/11", "W1", "F5 -> A4 BAT+", "6 mm2", "red", "F5 25 A", "manual: 25-30 A"],
        ["20,21,23,24", "A3/A2/A1/A4 -", "W2 -bar", "as + wire", "black", "-", ""],
        ["PE1", "A2 PE lug", "W3 PE bar", "4 mm2", "green/yel", "-", ">= half of DC cable"],
        ["PE2", "W3 PE bar", "W2 -bar", "6 mm2", "green/yel", "-", "single bonding point"],
        ["30/31", "X1 +", "F6 -> A3 IN+", "2,5 mm2", "red", "F6 15 A", "<= 3 m, in-plug fuse"],
        ["32", "X1 -", "A3 IN-", "2,5 mm2", "black", "-", "car chassis negative"],
        ["40/41", "G2 +/-", "A4 PV+/PV-", "4 mm2", "red/black", "-", "solar cable, MC4"],
        ["50", "A1 Load", "K1 11", "0,75 mm2", "blue", "F2", "remove A2 wire bridge"],
        ["51", "A1 Charge", "K1 21", "0,75 mm2", "blue", "F2", "remove A3 wire loop"],
        ["52", "A1 RL", "A1 RH", "0,75 mm2", "blue", "-", "BMS on bridge"],
        ["53/54", "K1 14/24", "A2 RemH / A3 RemH", "0,75 mm2", "blue", "F2", "via K1 NO contacts"],
        ["9/14", "F2 (AUX)", "SW1 -> K1 A1", "0,75 mm2", "red", "F2 1 A", "soft ON/OFF"],
        ["25", "K1 A2", "W2", "0,75 mm2", "black", "-", ""],
        ["BMS1/2", "G1 BMS cords", "A1 BMS 1/2", "M8 cord", "-", "-", "factory cords"],
    ]
    y0, dy = 70, 18
    for x, h in zip(cols, head):
        text(h, x, y0, f)
    for i, r in enumerate(rows):
        for x, c in zip(cols, r):
            if c:
                text(c, x, y0 + dy * (i + 1), f)
    op(op="add_shape", folio=f, shape="line", x1=35, y1=y0 + 20, x2=1060, y2=y0 + 20)
    yb = y0 + dy * (len(rows) + 1) + 30
    sets = [
        "Device settings (VictronConnect)",
        "A3 Orion XS: input current limit 13 A, output current limit 15 A, charge profile LiFePO4 14,2 V / 13,5 V,",
        "      engine-running detection on (or remote via L), BMS control through Rem H (ATC).",
        "A4 MPPT 100/20: battery preset LiFePO4 (14,2 V / 13,5 V); no BMS link - set low-temperature charge cut-off if available.",
        "A2 Inverter: low-voltage cut-off per Lithium setting; remote H from ATD; ECO mode optional.",
        "A1 smallBMS NG: pre-alarm output not used.",
        "",
        "Commissioning order",
        "1. S1 OFF, all breakers OFF.   2. G1 -, W2, then G1 + to S1.   3. Wire branches, F1 ON, F2 (AUX) ON -> A1 + SW1/K1 powered.",
        "4. F3 ON -> A2; check SW1/ATD switch it.   5. F4 ON -> A3; car plug last.   6. F5 ON -> A4 battery, wait 10 s, then PV.",
        "",
        "Assumptions / to verify",
        "- Order battery -> S1 -> F1 -> W1 (user choice): wires 1-2 are not protected by F1 - keep them short, fixed and",
        "  insulated; Victron recommends the main fuse close to the battery (optional Class-T/MEGA at G1 + covers this too).",
        "- F1 50 A chosen for inverter surge (~40 A) + margin; 10 mm2 main cable is short (<0,5 m).",
        "- Breakers MUST be DC-rated and polarity-correct (C60H-DC: + on the marked terminal). AC household MCBs are not allowed.",
        "- Check breaking capacity Icu (DC) of F1 >= prospective LiFePO4 short-circuit current (several kA); if not, add a",
        "  Class-T / MEGA fuse at battery + ahead of F1. Victron's manuals specify fuses; MCBs here are the user's choice.",
        "- Orion branch sized for the 13 A socket limit; if ever hard-wired to the car battery at 50 A,",
        "  upgrade to 16 mm2 and a 60-70 A fuse/breaker (Orion XS manual).",
        "- smallBMS NG GND terminal: check against the device label/datasheet.",
        "- A4 is not stopped by the BMS (no VE.Direct remote cable): BMS over-voltage / low-temp charge stop covers the Orion only.",
        "- W1 comb busbar: rated >= 63 A, must fit C60H-DC terminals; S1 feeds F1 bottom terminal, F1 top terminal drives W1",
        "  (check C60H-DC polarity / supply direction for bottom feed).",
        "- F2 = AUX auxiliary supply (self-consumption): smallBMS + K1 coil (~0,1 A total); F2 OFF = BMS off -> ATD/ATC low -> loads off.",
        "- K1: RXM4AB1JD (order list), socket RXZE2M114M; gold RXM4GB2JD is better for mA signals; optional coil diode RXM040W.",
    ]
    for i, s in enumerate(sets):
        text(s, 40, yb + 16 * i, f)


def main():
    build_elements()
    proj = W / "base.qet"
    r = call("qet_project_new", dict(output=str(proj), title="TUCSON - Victron aux power box",
                                     author="Orlin Dimitrov", overwrite=True, elements_dir=str(EL)))
    if "error" in r:
        sys.exit(r)
    op(op="add_folio", id="fo2")
    op(op="add_folio", id="fo3")
    ops[:0] = []
    op(op="set_folio", folio=0, property="title", value="Cover")
    op(op="set_folio", folio="$fo2", property="title", value="DC power & control")
    op(op="set_folio", folio="$fo3", property="title", value="Wire schedule & settings")
    for fo in (0, "$fo2", "$fo3"):
        op(op="set_folio_border", folio=fo, property="columns", value="26")
        op(op="set_folio_border", folio=fo, property="rows", value="12")
        op(op="set_folio", folio=fo, property="folio", value="%id/%total")
        op(op="set_folio", folio=fo, property="author", value="Orlin Dimitrov")
    # $f1 alias for folio 0
    global_ops = ops[:]
    ops.clear()
    cover()
    schematic()
    schedule()
    allops = global_ops + [dict(o, folio=0) if o.get("folio") == "$f1" else o for o in ops]
    out = W / "tucson.qet"
    r = call("qet_edit", dict(project=str(proj), output=str(out), overwrite=True,
                              elements_dir=str(EL), operations=allops))
    Path(W / "edit_result.json").write_text(json.dumps(r, indent=1, ensure_ascii=False))
    bad = [o for o in r.get("operations", []) if not o.get("succeeded", True)]
    print("error:", r.get("error"))
    print("ops:", len(r.get("operations", [])), "failed:", len(bad))
    for b in bad[:30]:
        print(" ", json.dumps(b, ensure_ascii=False)[:300])


if __name__ == "__main__":
    main()
