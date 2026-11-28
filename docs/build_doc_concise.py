"""Builds a concise design description scoped to ADCS-PWR-01..04, ADCS-SEN-01..04, and ADCS-COM-01."""

import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from docgen_lib import (Doc, doc_control, rev_history, req_table, acronyms)

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                   "ADCS_Sensing_and_Power_Design_Description_Concise.docx")

d = Doc(
    title="Power, Sensing & CAN Bus",
    subtitle="Concise design description - ADCS-PWR-01..04, ADCS-SEN-01..04 & ADCS-COM-01",
    doc_id="ADCS-HW-DD-002-C",
    revision="Rev A (concise)",
    date="28 November 2026",
    author="ADCS Hardware Team",
    reviewer="ADCS Subsystem Lead",
)

# ---------------------------------------------------------------- front matter
d.h1_plain("Document control")

doc_control(d, [
    ("Project", "CubeSat ADCS - 3-axis magnetorquer board"),
    ("Document ID", "ADCS-HW-DD-002-C (concise copy of ADCS-HW-DD-002)"),
    ("Revision", "Rev A (concise draft for design review)"),
    ("Date", "28 November 2026"),
    ("Source design", "ADCS_Magnetorquer_Board.kicad_sch, KiCad 10.0.3 (6 sheets)"),
    ("In-scope reqs", "ADCS-PWR-01..04, ADCS-SEN-01..04, ADCS-COM-01"),
    ("Related docs", "ADCS-HW-DD-002 (full power/actuator doc), ADCS-HW-DD-003 (IMU & Mag)"),
])

rev_history(d, [
    ("A", "2026-11-28", "ADCS HW", "Concise edition scoped to Power Distribution (PWR-01..04), "
                                    "Sensing & Telemetry (SEN-01..04), and Dual CAN (COM-01), "
                                    "reconciled against kicad-cli netlist export."),
])

d.note("**Status note.** Sections 2-4 describe the *intended* architecture. Section 5 documents "
       "compliance and open defects verified directly against the KiCad netlist (`kicad-cli sch export "
       "netlist`). The board is not yet ready for layout or fabrication.", "warn")

d.h1_plain("Contents", in_toc=False)
d.toc()
d.page_break()

# ---------------------------------------------------------------- 1
d.h1("Scope, architecture and power tree")

d.h2("Scope and reference baseline")
d.p("This concise document covers the ADCS magnetorquer board subsystems required for power entry and "
    "distribution (`ADCS-PWR-01` to `-04`), housekeeping telemetry and sensor placement (`ADCS-SEN-01` "
    "to `-04`), and redundant CAN bus interfacing (`ADCS-COM-01`). H-bridge switching theory, PWM "
    "ripple analysis, and mechanical layout rules remain in `ADCS-HW-DD-002` and `ADCS-HW-DD-003`.")

d.table(
    ["Ref", "Component / Document", "Role in this scope"],
    [
        ("[R1]", "ADCS Board Requirements", "ADCS-PWR-01..04, ADCS-SEN-01..04, ADCS-COM-01"),
        ("[R3]", "TI INA226 (SBOS547C)", "3x bidirectional I2C current & 5 V bus-voltage monitors"),
        ("[R4]", "TI DRV8837 (SLVSBA4F)", "3x H-bridge loads fed from protected 5 V via INA226 shunts"),
        ("[R5]", "TI TPS25940L-Q1 (SLVSDJ0E)", "Per-rail eFuse (U2 on 3.3 V, U4 on 5 V)"),
        ("[R6]", "ST LIS3MDL (DS9463 Rev 7)", "3-axis magnetometer (U20, placement & I2C bus)"),
        ("[R7]", "ST STM32L496RGTx (DS11585)", "MCU (U5): I2C, ADC, CAN1/CAN2, eFuse & alert GPIOs"),
        ("[R8]", "Microchip MCP9808 (DS20005095)", "Digital thermal sensor (U3) adjacent to H-bridges"),
        ("[R9]", "TI TCAN337 (SLLSEQ7)", "Dual 3.3 V CAN transceivers (U15 primary, U16 redundant)"),
    ],
    widths=[1.4, 5.4, 9.8],
    caption="Key components and reference baseline",
    font=8.4,
)

acronyms(d, [
    ("ADCS", "Attitude Determination and Control Subsystem"),
    ("EPS", "Electrical Power Subsystem"),
    ("MTQ", "Magnetorquer (torque rod)"),
    ("eFuse", "Electronic fuse (protected high-side switch)"),
    ("OCP / OVP / UVLO", "Over-current / over-voltage / under-voltage lockout"),
    ("TVS", "Transient voltage suppressor"),
    ("ESR", "Equivalent series resistance"),
    ("CMRR / LSB", "Common-mode rejection ratio / least significant bit"),
])

d.h2("Dual-rail power tree and star-point grounding")
d.p("The board takes two independent regulated feeds from the EPS (`VBUS_3V3` and `VBUS_5V`). They are "
    "never derived from or tied to one another:")
d.bullets([
    "**Fault containment & noise isolation:** An actuator fault or 20 kHz PWM transient on the 5 V rail "
    "cannot brown out the 3.3 V MCU, CAN transceivers, or attitude sensors.",
    "**Power flow:** `VBUS_3V3 -> U2 (TPS25940L) -> +3V3` (~46 mA / ~150 mW housekeeping); "
    "`VBUS_5V -> U4 (TPS25940L) -> +5V -> 3 x (50 mOhm shunt / INA226 -> VM_X/Y/Z -> DRV8837 -> MTQ)`. "
    "Standby draw is ~40 uA (~0.13 mW).",
    "**Return-current star point:** Use a continuous ground plane on the 90 x 96 mm PC/104 board with a "
    "star point physically under `U2`/`U4`. Route high-current H-bridge returns (`U27`-`U29`) via "
    "dedicated vias straight to the star point so PWM return currents never cross under `U17` (IMU), "
    "`U20` (magnetometer), or the I2C traces.",
])
d.figure(
    "Board power tree block diagram: VBUS_3V3 -> U2 -> +3V3, VBUS_5V -> U4 -> +5V, three INA226 + "
    "DRV8837 chains, and return-current star point.",
    "Insert: Power tree block diagram (rendered from the Mermaid diagram or CAD export).",
    height_cm=6.5,
)

d.h2("Schematic hierarchy (verified against KiCad netlist)")
d.table(
    ["KiCad Sheet", "File", "Relevant Contents"],
    [
        ("/ (root)", "ADCS_Magnetorquer_Board.kicad_sch", "Sheet instances, input bulk caps (C3-C6) & TVS (D4, D5)"),
        ("/Sensing/", "Sensing.kicad_sch", "eFuses (U2, U4) and 3 x INA226 current monitors (U21, U23, U26)"),
        ("/Processing/", "Processing.kicad_sch", "STM32L496RGTx MCU (U5), status LEDs"),
        ("/Actuator/", "Actuator.kicad_sch", "3 x DRV8837 H-bridge drivers (U27-U29)"),
        ("/Communications/", "Debug.kicad_sch", "P1 2x7 header, 2 x TCAN337 (U15, U16), split termination"),
        ("/Telemetry/", "Telemetry.kicad_sch", "ICM-42688-P (U17), LIS3MDL (U20), MCP9808 (U3), R30/R31 pull-ups"),
    ],
    widths=[3.2, 5.8, 7.6],
    caption="Actual KiCad schematic hierarchy (note: MCP9808 U3 is in Telemetry.kicad_sch, not Sensing)",
    font=8.4,
)

d.page_break()

# ---------------------------------------------------------------- 2
d.h1("Power distribution (ADCS-PWR-01 to -04)")

d.h2("Rail inputs and eFuse selection (ADCS-PWR-01, -02, -04)")
d.p("Both `VBUS_3V3` (`U2`) and `VBUS_5V` (`U4`) use the TI `TPS25940L-Q1` latch-off eFuse (42 mOhm "
    "typical pass FET, 2.7-18 V range, integrated `IMON`/`PGOOD`/`FLT`, 1 us reverse-current blocking). "
    "It was chosen over the `LTC4368` (requires external FETs and shunt) and `STEF05S` (5 V only, no "
    "current telemetry).")
d.p("Inserting `U2` on the 3.3 V path is a minor, justified deviation from the literal *direct* feed "
    "wording of `ADCS-PWR-01` (~13 mV drop at 0.3 A in exchange for latch-up OCP and reverse blocking). "
    "On the 5 V path (`ADCS-PWR-04`), `U4` latches off rather than auto-retrying every 128 ms so a "
    "shorted bridge or stuck coil becomes a single logged FDIR event (`FLT`) rather than a repeating bus "
    "transient. Even if ADCS is currently the sole 5 V user, `U4` remains essential to protect the EPS "
    "5 V regulator.")

d.table(
    ["Parameter", "3.3 V eFuse (U2)", "5 V eFuse (U4)", "Basis / Note"],
    [
        ("R1 / R10 (IN to EN/UVLO)", "243 kOhm (1%)", "432 kOhm (1%)", "Proposed (currently unvalued)"),
        ("R2 / R11 (EN/UVLO to OVP)", "20.0 kOhm (1%)", "22.1 kOhm (1%)", "Proposed (currently unvalued)"),
        ("R3 / R12 (OVP to GND)", "100 kOhm (1%)", "100 kOhm (1%)", "Proposed (currently unvalued)"),
        ("UV / OV thresholds", "3.00 V / 3.59 V", "4.49 V / 5.49 V", "+/-10% nominal [R5] Fig. 9-1"),
        ("R_{ILIM} (R9 / R14)", "44.2 kOhm (1%)", "29.4 kOhm (1%)", "I_{LIM} = 89 / R_{ILIM} (kOhm)"),
        ("I_{LIM} / I_{FASTRIP}", "2.0 A / 3.4 A", "3.0 A / 4.9 A", "1 us fast-trip backstop"),
        ("C_{dVdT} (C1 / C2) & ramp", "1.5 nF (0.41 ms)", "1.5 nF (0.62 ms)", "As drawn; ~80 mA into 10 uF"),
        ("R_{IMON} (R7 / R16)", "10 kOhm (1.04 V @ 2 A)", "16.9 kOhm (2.66 V @ 3 A)", "52 uA/A; cap < V_{IN} - 2.2 V"),
    ],
    widths=[4.4, 3.8, 3.8, 4.6],
    caption="eFuse configuration summary (proposed resistor values not yet entered in schematic)",
    font=8.3,
    align_center_cols=(1, 2),
)

d.h2("Transient suppression and bulk capacitance (ADCS-PWR-03)")
d.p("The root sheet places `10 uF + 100 nF` decoupling and a bidirectional TVS on each raw bus "
    "(`C3/C4/D4` on `VBUS_3V3`; `C5/C6/D5` on `VBUS_5V`). Two schematic gaps remain:")
d.bullets([
    "**5 V bulk sizing (`C5`):** `10 uF` is only a minimum floor (`dV = I*dt/C` gives 1 V droop for 1 A "
    "over 10 us). Size the bank from measured coil inductance/PWM step; respecting the 0603 ceramic cap "
    "limit (`ADCS-MECH-06`), use a parallel bank (e.g., `4 x 10 uF` 0603 X5R + `47 uF` polymer tantalum) "
    "placed directly at the `U4` IN pins.",
    "**TVS selection (`D4`, `D5`):** Both carry placeholder `'VALUE'`. Specify `D5` as a 5 V "
    "bidirectional TVS (`SMBJ5.0CA` class). `D4` must clamp below the STM32 `4.0 V` abs max (use a "
    "`3.6 V`-standoff TVS/ESD clamp alongside `U2` OVP at `3.59 V`).",
])

d.note("**Critical schematic wiring defects (PWR):** In the current netlist, `P1.3` connects to `+3V3` "
       "(the `U2` *output*) rather than `VBUS_3V3`, leaving `U2` unfed and bypassed. Likewise, `VBUS_5V` "
       "has no connector pin anywhere on the board (`F-02`). eFuse `FLT`, `PGOOD`, `IMON`, and `DEVSLP` "
       "signals terminate locally without reaching `U5` (`F-07`).", "crit")

d.page_break()

# ---------------------------------------------------------------- 3
d.h1("Sensing and telemetry (ADCS-SEN-01 to -04)")

d.h2("Coil current telemetry - INA226 (ADCS-SEN-01)")
d.p("Three `INA226` monitors (`U21` at `0x40` X-axis, `U23` at `0x41` Y-axis, `U26` at `0x42` Z-axis) "
    "provide 16-bit bidirectional shunt sensing (`+/-81.92 mV`, `126 dB` CMRR) with hardware averaging "
    "(1-1024 samples) to reject 20 kHz PWM ripple. A **50 mOhm, 1%, <50 ppm/C Kelvin-connected shunt** "
    "is recommended (`R32`-`R34`): full scale is `1.64 A` (matching the DRV8837 `1.8 A` limit), "
    "resolution is `50 uA/LSB` (`CAL = 2048`), burden at `0.3 A` is `15 mV` (`4.5 mW`), and worst-case "
    "RSS accuracy is `~1.01%` (dominated by the 1% shunt tolerance).")
d.p("**Required schematic fix:** Currently `U21/U23/U26` `IN+` pins sit on `+5V`, `IN-` pins return to "
    "`+5V` via unvalued `R32`-`R34`, and all three `DRV8837` `VM` pins share one unpowered `/Actuator/VM` "
    "net. Wire each axis as `+5V -> IN+ --[50 mOhm shunt]-- IN- -> VM_X/Y/Z -> U27/U28/U29 VM`, and "
    "separate the driver `IN1/IN2/SLEEP/OUT1/OUT2` nets per axis (`F-01`, `F-03`).")

d.h2("Rail voltage telemetry (ADCS-SEN-02)")
d.bullets([
    "**5.0 V rail (deviation):** `U21/U23/U26` `VBUS` pins monitor `+5V` directly (`0-36 V`, "
    "`1.25 mV/LSB`, 0.1% gain error) over I2C - more accurate than a 12-bit MCU ADC divider. Amend "
    "`ADCS-SEN-02` to permit digital bus-voltage monitoring, or add a `100k / 68k` divider (`2.02 V` tap).",
    "**3.3 V rail (gap):** Currently unmonitored. Add a `100k / 220k` (1%) divider with a `1 nF` tap "
    "capacitor (`2.27 V` tap, `1.2 mV/LSB` at 3.3 V ref) to an MCU ADC pin. Note that `U5` pin 13 (`VDDA`) "
    "is currently unconnected (`F-05`), blocking all MCU ADC measurements until tied to `+3V3` via a "
    "ferrite + `100 nF / 1 uF` decoupling.",
])

d.h2("Actuator thermal monitoring - MCP9808 (ADCS-SEN-03)")
d.p("`U3` (`MCP9808T-E/MS`, `+/-0.5 C` max, `0.0625 C` res, `0.1 uF` decoupling `C28`) is strapped to "
    "I2C address `0x1F` (`A2=A1=A0=+3V3`) on `Telemetry.kicad_sch`. At PCB layout, place `U3` on the same "
    "copper island as `U27`-`U29` exposed thermal pads. In the current schematic, `U3.3` (`ALERT` on "
    "`/Telemetry/TEMP_SENSE`) has no destination (`F-08`); route it to an `U5` GPIO (and optionally gate "
    "driver `nSLEEP` for hardware over-temperature shutdown).")

d.h2("Magnetometer placement & I2C buses (ADCS-SEN-04)")
d.p("Confine the H-bridges (`U27`-`U29`), 5 V traces, and coil connectors to one board edge; place the "
    "`LIS3MDL` magnetometer (`U20`, `0x1C`) at the diagonally opposite corner with no copper pour beneath "
    "it (see `ADCS-HW-DD-003`).")
d.p("All five I2C addresses are unique (`0x1C` `U20`, `0x1F` `U3`, `0x40`-`0x42` `U21/U23/U26`), so "
    "`/Sensing/` (`U21/U23/U26`) and `/Telemetry/` (`U20/U3`) can be merged onto one MCU I2C bus with "
    "`2.2 kOhm` pull-ups (4.7 kOhm on `R30/R31` is marginal at 400 kHz above ~75 pF). Currently neither "
    "I2C bus connects to `U5` (`F-06`), `/Sensing/` has no pull-ups, and `U20` has `C1` (pin 4), `Vdd_IO` "
    "(pin 6), and `~CS` (pin 10) unconnected.")

d.page_break()

# ---------------------------------------------------------------- 4
d.h1("Communications and CAN bus (ADCS-COM-01)")

d.h2("Dual TCAN337 architecture")
d.p("To match the Payload and OBC physical layer, `Debug.kicad_sch` (`/Communications/`) instantiates two "
    "TI `TCAN337` 3.3 V CAN transceivers: `U15` (primary `CAN1`) and `U16` (redundant `CAN2`). Both are "
    "powered from `+3V3` with local `0.1 uF` decoupling (`C18`, `C20`) and use split bus termination:")
d.bullets([
    "**Primary (`U15`):** `CAN1_P`/`CAN1_N` terminated by `R22`/`R23` (`60.4 Ohm` each) with common-mode "
    "midpoint capacitor `C19` (`47 pF`) to `GND`.",
    "**Redundant (`U16`):** `CAN2_P`/`CAN2_N` terminated by `R24`/`R25` (`60.4 Ohm` each) with common-mode "
    "midpoint capacitor `C21` (`47 pF`) to `GND`.",
    "**MCU interface:** `U5` (`STM32L496RGTx`) exposes `CAN1` and `CAN2` alternate-function pins "
    "(e.g., `PA11/PA12` or `PB8/PB9` for `CAN1`, `PB5/PB6` or `PB12/PB13` for `CAN2`).",
])

d.h2("As-drawn CAN schematic defects")
d.p("Netlist inspection of `Debug.kicad_sch` identified four open items that block `ADCS-COM-01` "
    "verification (`F-10`):")
d.bullets([
    "**`FAULT` output shorted to `GND`:** Pin 5 (`FAULT`, an active-low output) on both `U15` and `U16` "
    "is tied directly to `GND`. Pull up to `+3V3` and route to MCU GPIOs (or leave unconnected).",
    "**`TXD`, `RXD`, and `S` unrouted:** `/Communications/CAN1_TX`, `CAN1_RX`, `CAN1_S` and `CAN2_TX`, "
    "`CAN2_RX`, `CAN2_S` do not reach `U5`. Assign MCU CAN pins and pull/drive `S` (pin 8) low for "
    "normal mode (or via GPIO for silent-mode loopback/standby).",
    "**No CAN bus connector:** `CAN1_P/N` and `CAN2_P/N` end at the split termination networks with no "
    "latching stack or bus connector (`P1` carries only `+3V3`, SWD, UART, and `GND`).",
    "**Termination value check:** `60.4 Ohm` split termination belongs only at the physical ends of a "
    "120 Ohm bus; confirm with the spacecraft ICD whether ADCS is a bus end-node or a stub (DNI if stub).",
])

d.page_break()

# ---------------------------------------------------------------- 5
d.h1("Verification, compliance and open findings")

d.h2("Focused verification matrix")
d.table(
    ["ID", "Test / Inspection", "Method & Pass Criterion", "Req."],
    [
        ("T-01", "Ramp & inrush", "Scope 5 V at U4: ramp 0.4-0.7 ms, inrush < 150 mA, no overshoot > 5.5 V", "PWR-03"),
        ("T-02", "UVLO / OVP trip", "Supply sweep: UV 3.00 / 4.49 V (+/-1%), OV 3.59 / 5.49 V (+/-1%)", "PWR-01/02"),
        ("T-03", "5 V OCP & latch", "Load step 0->4 A: limits at 3.0 +/-0.25 A, fast-trip < 5 us, latches off", "PWR-04"),
        ("T-04", "Reverse blocking", "Back-feed OUT > IN + 66 mV: reverse current < 1 mA within 5 us", "PWR-04"),
        ("T-05", "5 V PWM transient", "Scope at 5 V input during 3-axis firing / max step: droop < 5%, settles < 50 us", "PWR-02/03"),
        ("T-06", "Current telemetry", "4-wire DMM vs INA226 (0-1.5 A, +/-): error < 1.5% reading, offset < 1 mA", "SEN-01"),
        ("T-07", "Rail voltage telemetry", "DMM vs INA226 VBUS (5 V) & ADC divider (3.3 V): error < 0.5%", "SEN-02"),
        ("T-08", "Thermal telemetry", "Chamber (-20, +25, +70 C) vs MCP9808: error < 1.0 C; ALERT triggers", "SEN-03"),
        ("T-09", "Mag isolation", "Layout inspection (opposite corner, no pour) + field-offset check vs coil drive", "SEN-04"),
        ("T-10", "Dual CAN & loopback", "Schematic/continuity check + CAN1/CAN2 normal & silent-mode loopback at 1 Mbps", "COM-01"),
    ],
    widths=[1.2, 3.6, 9.6, 2.2],
    caption="Verification matrix scoped to PWR-01..04, SEN-01..04, and COM-01",
    font=8.1,
)

d.h2("Requirement compliance summary")
req_table(d, [
    ("ADCS-PWR-01", "Regulated 3V3 direct from EPS (MCU, CAN, IMU/mag)",
     "U2 eFuse (deviation from direct). Currently bypassed: P1.3 wired to +3V3, VBUS_3V3 unfed.", "Not met"),
    ("ADCS-PWR-02", "Regulated 5V direct from EPS for H-bridges",
     "U4 eFuse -> +5V. No 5 V input connector exists yet (F-02).", "Not met"),
    ("ADCS-PWR-03", "Low-ESR bulk cap & bidir TVS at 5 V input",
     "C5 (10 uF floor) + C6 (100 nF) + D5 ('VALUE'). Upgrade C5 bank; assign D4/D5 parts.", "Partial"),
    ("ADCS-PWR-04", "Latching/auto-retry OCP below EPS limit on 5 V",
     "U4 TPS25940L (3.0 A proposed). R10-R12, R14 unvalued; FLT/PGOOD/IMON unrouted.", "Partial"),
    ("ADCS-SEN-01", "Dedicated current-sense amp per coil channel",
     "3 x INA226 placed, but IN- goes to +5V via unvalued R32-R34 and VM is unpowered (F-03).", "Not met"),
    ("ADCS-SEN-02", "3.3 V and 5.0 V rail telemetry via ADC dividers",
     "5 V via INA226 VBUS (deviation). 3.3 V unmonitored; MCU VDDA unconnected (F-05).", "Partial"),
    ("ADCS-SEN-03", "Digital temp sensor adjacent to H-bridges",
     "U3 MCP9808 (0x1F) in Telemetry.kicad_sch. ALERT unrouted (F-08); layout TBD.", "Partial"),
    ("ADCS-SEN-04", "Mag far from H-bridges/high-current traces or boom",
     "Placement rule defined; PCB empty. U20 C1, Vdd_IO, ~CS pins currently unconnected.", "Open"),
    ("ADCS-COM-01", "Dual TI TCAN337 CAN transceivers (prim. & red.)",
     "U15/U16 on +3V3 with split term., but FAULT tied to GND, TX/RX/S unrouted, no CAN conn.", "Not met"),
], caption="Compliance summary for scoped requirements")

d.h2("Open design-review findings (netlist-verified)")
d.table(
    ["ID", "Sev.", "Finding (verified via kicad-cli netlist)", "Required action"],
    [
        ("F-01", "Critical", "U27-U29 share IN1, IN2, SLEEP, OUT1, OUT2, VM.", "Split nets per axis; assign separate MCU PWM pins."),
        ("F-02", "Critical", "P1.3 is wired to +3V3 (bypassing U2); VBUS_3V3 and VBUS_5V have no input connector.", "Feed VBUS_3V3 and VBUS_5V from latching EPS connector(s)."),
        ("F-03", "Critical", "U21/U23/U26 IN- go via unvalued R32-R34 to +5V; /Actuator/VM has no source.", "Insert 50 mOhm shunts IN+ to IN-, wire IN- to VM_X/Y/Z."),
        ("F-04", "Major", "DRV8837 VCC is on net +3.3V (isolated from +3V3).", "Connect DRV8837 VCC to +3V3."),
        ("F-05", "Major", "U5 VDDA (pin 13) and VDDUSB (pin 48) are unconnected.", "Tie VDDA to +3V3 via ferrite + decoupling; add 3V3 divider."),
        ("F-06", "Major", "Neither /Sensing/ nor /Telemetry/ I2C bus reaches U5; /Sensing/ lacks pull-ups.", "Route I2C to U5 with 2.2 kOhm pull-ups; fix U20 C1/Vdd_IO/~CS."),
        ("F-07", "Major", "U2/U4 FLT, PGOOD, IMON, DEVSLP do not connect to U5.", "Route FLT, PGOOD, EN/DEVSLP to GPIOs and IMON to ADC."),
        ("F-08", "Major", "U3 ALERT (/Telemetry/TEMP_SENSE) is unrouted.", "Route to U5 GPIO (and optionally gate driver nSLEEP)."),
        ("F-09", "Major", "P1 is friction-fit (ADCS-MECH-02) and no latching coil/power/CAN connectors exist.", "Add latching power, CAN, and 3-axis coil connectors."),
        ("F-10", "Major", "U15/U16 FAULT (pin 5) shorted to GND; CAN1/2 TX, RX, S unrouted; no CAN bus connector.", "Un-ground FAULT; route TX/RX/S to U5; add CAN bus connector."),
        ("F-11", "Minor", "eFuse resistors R1-R17, R19 unvalued; D4/D5 set to 'VALUE'.", "Enter Table 2-1 values; specify D4 (<4 V clamp) & D5 (SMBJ5.0CA)."),
    ],
    widths=[1.2, 1.6, 7.6, 6.2],
    caption="Open findings affecting PWR-01..04, SEN-01..04, and COM-01",
    font=8.0,
)

path = d.save(OUT)
print("wrote", path)
