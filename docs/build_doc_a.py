"""Builds: ADCS Sensing & Power System - Design Description (ADCS-HW-DD-002)."""

import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from docgen_lib import (Doc, doc_control, rev_history, req_table, acronyms,
                        NAVY, STEEL, GREY, LIGHT, RED)

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                   "ADCS_Sensing_and_Power_Design_Description.docx")

d = Doc(
    title="Sensing & Power System",
    subtitle="Design description - power entry, actuator drive and housekeeping telemetry",
    doc_id="ADCS-HW-DD-002",
    revision="Rev A (draft)",
    date="28 November 2026",
    author="ADCS Hardware Team",
    reviewer="ADCS Subsystem Lead",
)

# ---------------------------------------------------------------- front matter
d.h1_plain("Document control")

doc_control(d, [
    ("Project", "CubeSat ADCS - 3-axis magnetorquer board"),
    ("Document ID", "ADCS-HW-DD-002"),
    ("Revision", "Rev A (draft for design review)"),
    ("Date", "28 November 2026"),
    ("Source design", "ADCS_Magnetorquer_Board.kicad_sch, KiCad 10.0.3 (6 sheets)"),
    ("Requirements baseline", "ADCS Board Requirements (Sheet1), 28 Nov 2026"),
    ("Related document", "ADCS-HW-DD-003 - Telemetry: IMU & Magnetometer"),
    ("Distribution", "ADCS team, Electrical Lead, Systems"),
])

rev_history(d, [
    ("A", "2026-11-28", "ADCS HW", "Initial issue. Captures the as-drawn power entry, eFuse, "
                                    "H-bridge and telemetry design, component rationale, and the "
                                    "design-review findings in Section 8."),
])

d.p("")
d.h2_plain("How to use this document")
d.p("This document is written to be read alongside the KiCad schematic. Every block discussed in "
    "the text has a dashed **screenshot placeholder** immediately below it. To complete the document, "
    "open the named sheet in KiCad, use *File > Export > Current View as Image* (or a screen capture of "
    "the relevant block), and paste the image into the placeholder. The placeholder text tells you "
    "exactly which sheet, which reference designators and which crop is expected. Delete the placeholder "
    "text once the image is in place; keep the caption.")
d.p("Text set in `monospace` is a KiCad net name or a file name. Values marked *(proposed)* are "
    "engineering recommendations that are not yet entered in the schematic; they appear again in "
    "Appendix B so they can be transferred to the design in one pass.")

d.note("**Reading note on status.** The schematic is at a work-in-progress revision. Sections 3 to 5 "
       "describe the *intended* architecture and justify it against the datasheets; where the drawn "
       "schematic does not yet realise that intent, the text says so explicitly and Section 8 lists "
       "every open item with a severity. Nothing in this document should be read as a claim that the "
       "board is ready for fabrication.", "warn")

d.page_break()

# ---------------------------------------------------------------- TOC
d.h1_plain("Contents", in_toc=False)
d.toc()
d.page_break()

# ---------------------------------------------------------------- 1
d.h1("Purpose, scope and references")

d.h2("Purpose")
d.p("This document describes the sensing and power portion of the ADCS magnetorquer board: how the "
    "board is fed from the Electrical Power Subsystem (EPS), how that power is protected and "
    "distributed, how the three magnetorquer coils are driven, and how the board measures its own "
    "currents, voltages and temperatures. For each block it records the requirement that motivated it, "
    "the component that was selected, and the datasheet evidence behind that selection.")

d.h2("Scope and boundaries")
d.p("In scope:")
d.bullets([
    "Power entry from the EPS 3.3 V and 5 V rails, including protection, current limiting, bulk "
    "capacitance and transient suppression.",
    "The actuator power path: the 5 V rail, the three H-bridge channels and the coil interface.",
    "Housekeeping telemetry: coil current, rail voltage, actuator temperature and eFuse status.",
    "The I2C telemetry bus that carries those measurements to the MCU.",
])
d.p("Out of scope (covered elsewhere):")
d.bullets([
    "The IMU and magnetometer, their selection and placement - see ADCS-HW-DD-003.",
    "MCU firmware, attitude control laws and CAN protocol.",
    "EPS design, battery sizing and the spacecraft-level power budget.",
    "PCB layout, which has not started (the `.kicad_pcb` file is empty at this revision).",
])

d.h2("Reference documents")
d.table(
    ["Ref", "Document", "Version / date", "Used for"],
    [
        ("[R1]", "ADCS Board Requirements (Sheet1)", "28 Nov 2026", "Requirement IDs, verification method"),
        ("[R2]", "QSET SSOT Interface Control Document", "qset-doc/ssot/icd", "Bus and connector definitions"),
        ("[R3]", "TI INA226 - 36 V, 16-bit, ultra-precise I2C current/voltage/power monitor", "SBOS547C, Aug 2026", "Current telemetry"),
        ("[R4]", "TI DRV8837 / DRV8838 - low-voltage H-bridge driver", "SLVSBA4F, Apr 2021", "Actuator drive"),
        ("[R5]", "TI TPS25940xx-Q1 - 2.7 V to 18 V eFuse", "SLVSDJ0E, Jan 2021", "Power entry protection"),
        ("[R6]", "ST LIS3MDL - 3-axis digital magnetometer", "DS9463 Rev 7, Dec 2023", "Magnetometer (Doc 003)"),
        ("[R7]", "ST STM32L496xx - Cortex-M4 MCU", "DS11585 Rev 20, Oct 2025", "MCU, ADC, timers"),
        ("[R8]", "Microchip MCP9808 - +/-0.5 C digital temperature sensor", "DS20005095", "Thermal telemetry"),
        ("[R9]", "TI TCAN337 - 3.3 V CAN transceiver", "SLLSEQ7", "Bus interface"),
        ("[R10]", "ADI LTC4368 - UV/OV and reverse protection controller", "Rev C", "Trade study only"),
        ("[R11]", "ST STEF05S - electronic fuse for 5 V line", "DS13054 Rev 2", "Trade study only"),
    ],
    widths=[1.3, 8.4, 3.2, 3.7],
    caption="Reference documents",
    font=8.4,
)

d.note("**Datasheets still required.** [R8] MCP9808, [R9] TCAN337 and the TDK ICM-42688-P datasheet "
       "(DS-000347, used in ADCS-HW-DD-003) are not in the shared datasheet folder yet. The values "
       "quoted for those three parts in this document are from the manufacturers' published summaries "
       "and must be re-checked against the full datasheets before the design review is closed.", "info")

acronyms(d, [
    ("ADCS", "Attitude Determination and Control Subsystem"),
    ("EPS", "Electrical Power Subsystem"),
    ("MTQ", "Magnetorquer (torque rod)"),
    ("H-bridge", "Four-switch bridge that can reverse current through a load"),
    ("PWM", "Pulse-width modulation"),
    ("OCP / OVP / UVLO", "Over-current / over-voltage / under-voltage lockout protection"),
    ("eFuse", "Electronic fuse: a protected high-side switch with current limit"),
    ("TVS", "Transient voltage suppressor"),
    ("ESR", "Equivalent series resistance"),
    ("LSB", "Least significant bit (one ADC count)"),
    ("CMRR", "Common-mode rejection ratio"),
    ("FDIR", "Fault detection, isolation and recovery"),
    ("SEU", "Single-event upset (radiation-induced bit flip)"),
    ("ICD", "Interface Control Document"),
])

d.page_break()

# ---------------------------------------------------------------- 2
d.h1("System overview")

d.h2("Two independent rails, deliberately")
d.p("The board receives **two separate regulated feeds from the EPS**: a 3.3 V logic rail and a 5 V "
    "actuator rail (ADCS-PWR-01, ADCS-PWR-02). They are not derived from one another on this board, and "
    "they are not tied together anywhere. That decision drives most of the architecture that follows, so "
    "it is worth stating why it is the right one:")
d.bullets([
    "**Fault containment.** The magnetorquer load is the only high-current, highly inductive load on the "
    "spacecraft. If the 5 V rail collapses because of a shorted bridge or a stuck coil, the 3.3 V rail "
    "is unaffected and the MCU stays alive long enough to command the coils off, log the event and "
    "report it over CAN. A single-rail design would lose the controller at the same instant it lost the "
    "actuator.",
    "**Independent current limits.** Each rail gets its own eFuse sized for its own load. The logic rail "
    "needs ~0.3 A of headroom; the actuator rail needs several amps of pulse capability. One shared "
    "limit would either nuisance-trip on coil inrush or fail to protect the logic.",
    "**Noise segregation.** PWM switching and inductive kickback on the 5 V rail would otherwise couple "
    "straight into the MCU, the IMU and the magnetometer through a shared regulator. Separate feeds mean "
    "the only shared impedance is the structure ground.",
    "**EPS simplicity.** The EPS already produces both rails for other subsystems (payload, OBC). Taking "
    "them directly avoids a second conversion stage, its losses and its failure modes, and matches "
    "ADCS-PWR-01/02 which explicitly call for a *direct* feed.",
])

d.h2("Power flow")
d.p("Power enters on the stack connector, passes through a per-rail eFuse, and is distributed to the "
    "loads. The three magnetorquer channels are fed from the protected 5 V rail through individual "
    "current-sense shunts so that each axis can be measured independently.")
d.figure(
    "Power distribution block diagram: EPS 3V3 and 5V inputs, per-rail eFuse, load groups, and the "
    "three coil channels with their inline shunts.",
    "Insert: block diagram of the board power tree (draw from Section 3-5 if no CAD diagram exists). "
    "Show VBUS_3V3 -> U2 -> +3V3 and VBUS_5V -> U4 -> +5V, the three INA226 + DRV8837 chains, and the "
    "return-current star point.",
    height_cm=8.0,
)

d.h2("Load and power budget against ADCS-SYS-01")
d.p("ADCS-SYS-01 limits the board to 5 W active and 1 W standby. The table below is a first-order "
    "budget built from datasheet typical currents. The important result is that **housekeeping is almost "
    "free (~0.15 W) and the entire 5 W budget is effectively an actuator budget**: at 5 V, 4.8 W "
    "corresponds to about 0.96 A of total coil current, or roughly 0.32 A per axis with all three "
    "firing simultaneously.")
d.table(
    ["Load", "Rail", "Typ. current", "Power", "Basis"],
    [
        ("STM32L496 @ 80 MHz (SMPS mode)", "3V3", "3.0 mA", "10 mW", "37 uA/MHz [R7]"),
        ("ICM-42688-P (6-axis, low-noise)", "3V3", "0.88 mA", "2.9 mW", "DS-000347"),
        ("LIS3MDL (ultra-high-res, 20 Hz)", "3V3", "0.27 mA", "0.9 mW", "[R6] Table 4"),
        ("MCP9808", "3V3", "0.20 mA", "0.7 mW", "[R8]"),
        ("3 x INA226", "3V3", "0.99 mA", "3.3 mW", "330 uA each [R3]"),
        ("2 x TCAN337 (normal, dominant)", "3V3", "20 mA", "66 mW", "estimate - verify [R9]"),
        ("3 x DRV8837 quiescent", "3V3 / 5V", "1.0 mA", "3.4 mW", "300 uA VCC + 40 uA VM [R4]"),
        ("3 x status LED", "3V3", "18 mA", "59 mW", "220 ohm, 2.0 V Vf"),
        ("I2C pull-up network", "3V3", "0.7 mA", "2.3 mW", "4.7 k to 3.3 V, both lines low"),
        ("**Housekeeping subtotal**", "", "**~46 mA**", "**~150 mW**", ""),
        ("Coil drive (3 axes, 5 V)", "5V", "0.96 A", "4.80 W", "budget allocation"),
        ("**Total, active**", "", "", "**4.95 W**", "**< 5 W (ADCS-SYS-01)**"),
        ("Standby: MCU Stop 2, sensors PD, drivers in sleep, eFuse quiescent", "both", "~40 uA", "~0.13 mW", "**< 1 W**"),
    ],
    widths=[5.6, 2.0, 2.4, 1.8, 4.8],
    caption="First-order power budget. Housekeeping is negligible; the 5 W limit is an actuator-current limit.",
    font=8.2,
    align_center_cols=(2, 3),
)

d.note("**Requirement clarification needed.** ADCS-SYS-01 does not say whether 5 W is an average or an "
       "instantaneous limit. It matters: three DRV8837 channels at their 1.8 A rating would draw 27 W "
       "from the 5 V rail. This document assumes an *average* limit of 5 W with firmware enforcing a "
       "per-axis current cap, and the eFuse providing the instantaneous backstop. This should be "
       "confirmed with Systems (see Section 8, item F-13).", "warn")

d.h2("Grounding and return currents")
d.p("The coil currents return to the 5 V feed, not through the logic ground plane. On a 90 x 96 mm "
    "PC/104 board the practical implementation is a single continuous ground plane with a defined "
    "*star point* under the eFuses, so that the PWM return current does not flow under the IMU, the "
    "magnetometer or the I2C bus. Two layout rules follow from this and should be treated as hard "
    "constraints when layout starts:")
d.bullets([
    "Coil return current must not cross the region occupied by the IMU and magnetometer, and must not "
    "share vias with logic returns.",
    "The 3V3 and 5V input connectors should be physically adjacent to their eFuses so that the "
    "unprotected segment of each rail is as short as possible.",
])

d.h2("Sheet structure and traceability to the requirement set")
d.p("The requirement spreadsheet proposes a seven-page structure. The schematic currently has six "
    "pages, and the mapping is not one-to-one. The table records the difference so the structure can be "
    "reconciled before release.")
d.table(
    ["Proposed page [R1]", "Current KiCad sheet", "Content", "Comment"],
    [
        ("1. Root", "/ (root)", "Sheet instances, input bulk capacitance and TVS", "Match"),
        ("2. Power Entry & Protection", "/Sensing/ (upper half)", "Both TPS25940 eFuses, IMON, PGOOD, FLT", "Split across two pages"),
        ("3. Microcontroller", "/Processing/", "STM32L496, decoupling, LEDs", "Match"),
        ("4. (unused)", "-", "-", "Numbering gap in [R1]"),
        ("5. Magnetorquer H-Bridge Drivers", "/Actuator/", "3 x DRV8837", "Match"),
        ("6. Attitude Sensors", "/Telemetry/", "ICM-42688-P, LIS3MDL", "See ADCS-HW-DD-003"),
        ("7. Connectors", "/Communications/", "P1 header, 2 x TCAN337, split termination", "No dedicated connector page"),
        ("(not listed)", "/Sensing/ (lower half)", "3 x INA226, MCP9808", "Missing from the proposed structure"),
    ],
    widths=[4.6, 4.2, 5.6, 3.2],
    caption="Requirement sheet structure versus the actual KiCad hierarchy",
    font=8.4,
)
d.figure(
    "Root sheet showing the six sheet instances and the input bulk/TVS network.",
    "Insert: KiCad screenshot of ADCS_Magnetorquer_Board.kicad_sch (page 1 of 6), full page.",
    height_cm=11.0,
)

d.page_break()

# ---------------------------------------------------------------- 3
d.h1("Power entry and protection")

d.h2("Requirements")
d.p("Four requirements govern this block. They are quoted in full in the compliance summary "
    "(Section 7); in short: a dedicated 3.3 V logic feed (PWR-01), a dedicated 5 V actuator feed "
    "(PWR-02), bulk capacitance plus bidirectional TVS at the 5 V input (PWR-03), and over-current "
    "protection on the 5 V magnetorquer path set below the EPS shutdown limit (PWR-04).")

d.h2("Protection device selection")
d.p("Three candidate approaches were carried through the trade study: an integrated eFuse "
    "(TPS25940-Q1), a controller plus external back-to-back MOSFETs (LTC4368), and a 5 V-specific "
    "eFuse (STEF05S). The integrated eFuse won on three counts: it works unchanged on both the 3.3 V "
    "and the 5 V rail (one part number to qualify, one footprint to place twice), it integrates the "
    "current monitor and the power-good comparator that the telemetry section needs anyway, and it "
    "blocks reverse current without an external diode.")
d.table(
    ["Criterion", "TPS25940L-Q1 (selected)", "LTC4368", "STEF05S"],
    [
        ("Input range", "2.7 - 18 V, 20 V abs max", "2.5 - 60 V, 100 V abs max", "5 V optimised, 25 V abs max"),
        ("Pass element", "Integrated, 42 mOhm typ.", "External back-to-back NFETs", "Integrated, 40 mOhm"),
        ("Current limit", "0.6 - 5.3 A, resistor set, +/-8%", "Set by external shunt", "Adjustable"),
        ("Reverse blocking", "Yes, true IN/OUT comparator, 1 us", "Yes, to -40 V", "No dedicated blocking"),
        ("Telemetry", "IMON (52 uA/A), PGOOD, FLT", "FAULT only", "EN/FAULT only"),
        ("Programmable UV/OV", "Yes, +/-2%, one divider", "Yes, +/-1.5%", "UVLO fixed, OVP clamps at 5.7 V"),
        ("Startup slew control", "dVdT capacitor", "Inrush control", "dV/dt pin"),
        ("Board area", "3 x 4 mm WQFN, no FETs", "MSOP + 2 x DFN + shunt", "TSOT23-8"),
        ("Verdict", "**Selected** - smallest, most instrumented, rail-agnostic", "Over-specified for a 5 V bus", "No current telemetry; 5 V only"),
    ],
    widths=[3.4, 5.4, 4.2, 4.0],
    caption="Power-entry protection trade study",
    font=8.2,
)

d.h2("Rail 1 - 3.3 V logic eFuse (U2)")
d.p("The 3.3 V feed passes through a TPS25940L-Q1 before it becomes the board's `+3V3` net. Strictly, "
    "ADCS-PWR-01 asks for a *direct* connection from the EPS, and inserting a series element is a "
    "deviation. It is a justified one: the eFuse contributes 42 mOhm (about 13 mV at 0.3 A), and in "
    "exchange the logic rail gains a hard current limit, reverse-current blocking and a power-good "
    "signal. More importantly, it gives the board a way to survive a latch-up event on any of the six "
    "3.3 V loads without taking the whole spacecraft bus down.")
d.figure(
    "3.3 V eFuse block (U2) with UVLO/OVP divider, ILIM, dVdT, IMON and status outputs.",
    "Insert: KiCad screenshot of Sensing.kicad_sch, upper-left block '3.3V eFuse' (U2 and R1-R9, C1).",
    height_cm=8.5,
)

d.h2("Rail 2 - 5 V actuator eFuse (U4)")
d.p("The 5 V feed is protected by an identical TPS25940L-Q1 (U4). Using the same device on both rails "
    "means one set of calculations, one qualification activity and one spares line. The 5 V eFuse is "
    "the one that actually matters for ADCS-PWR-04: it is the barrier between a failed H-bridge and the "
    "spacecraft's 5 V bus. Its current limit is set at 3 A, roughly three times the steady-state "
    "actuator allocation and well below the fast-trip point of the DRV8837's own protection, so a "
    "shorted bridge trips the eFuse rather than dragging the bus down.")
d.figure(
    "5 V eFuse block (U4) - the ADCS-PWR-04 over-current barrier.",
    "Insert: KiCad screenshot of Sensing.kicad_sch, block '5V eFuse' (U4 and R10-R19, C2).",
    height_cm=8.5,
)

d.h2("Threshold and current-limit design")
d.p("The TPS25940 sets its under-voltage and over-voltage thresholds from a three-resistor divider "
    "chain (R1 from IN to EN/UVLO, R2 from EN/UVLO to OVP, R3 from OVP to ground), with a 0.99 V "
    "reference on both comparators and 0.92 V of hysteresis [R5] Section 9.3.1. The current limit is "
    "set by a single resistor to ground on ILIM, and the startup ramp by a capacitor on dVdT.")
d.eq("I_{LIM} = 89 / R_{ILIM}   (A, kOhm)", "[R5] Eq. 4")
d.eq("t_{dVdT} = 8.3 x 10^{4} x V_{IN} x C_{dVdT}", "[R5] Eq. 2")
d.eq("V_{IN(UV)} = 0.99 x (R1+R2+R3) / (R2+R3),   V_{IN(OV)} = 0.99 x (R1+R2+R3) / R3", "from Fig. 9-1")

d.p("Solving those for the two rails, with UV at -10% and OV at +10% of nominal, gives the values "
    "below. These are *proposed*: in the current schematic R1, R2, R3, R9, R14 and R19 are all "
    "unvalued, so ADCS-PWR-04 cannot yet be verified by inspection.")
d.table(
    ["Parameter", "3.3 V rail (U2)", "5 V rail (U4)", "Note"],
    [
        ("R1 (IN to EN/UVLO)", "243 k", "432 k", "1%"),
        ("R2 (EN/UVLO to OVP)", "20.0 k", "22.1 k", "1%"),
        ("R3 (OVP to GND)", "100 k", "100 k", "1%"),
        ("UV threshold", "3.00 V", "4.49 V", "nominal -10%"),
        ("OV threshold", "3.59 V", "5.49 V", "nominal +10%"),
        ("R_{ILIM}", "44.2 k", "29.4 k", "1%"),
        ("I_{LIM}", "2.0 A", "3.0 A", "Eq. 4"),
        ("I_{FASTRIP} (1.5 I_{LIM} + 0.375)", "3.4 A", "4.9 A", "1 us response"),
        ("C_{dVdT}", "1.5 nF", "1.5 nF", "as drawn"),
        ("t_{dVdT} (0 to V_{IN})", "0.41 ms", "0.62 ms", "Eq. 2"),
        ("Inrush at 10 uF load", "80 mA", "80 mA", "I = C V / t"),
        ("R_{IMON}", "10 k", "16.9 k", "52 uA/A, see below"),
        ("IMON full-scale", "1.04 V at 2.0 A", "2.66 V at 3.0 A", "must stay below V_{IN}-2.2 V"),
    ],
    widths=[5.0, 3.2, 3.2, 5.2],
    caption="Proposed eFuse configuration (values not yet entered in the schematic)",
    font=8.4,
    align_center_cols=(1, 2),
)
d.p("The IMON resistor deserves a note because it is easy to get wrong. The IMON pin sources 52 uA per "
    "amp of load current, but its output is only linear up to min(V_{IN} - 2.2 V, 6 V) [R5] Section 9.3.6. "
    "On a 3.3 V rail that ceiling is only 1.1 V, which caps R_{IMON} at about 10.6 k for a 2 A limit. "
    "With 10 k, 0.3 A of coil current produces 156 mV - about 190 ADC counts on a 12-bit, 3.3 V "
    "converter, which is enough to trend actuator power but not to measure it precisely. That is "
    "acceptable: precise current comes from the INA226, and IMON is a cheap plausibility check.")

d.h2("Startup, inrush and dV/dt")
d.p("The dVdT capacitor sets how fast the output rises, which in turn sets the inrush current into the "
    "board's bulk capacitance. The drawn value of 1.5 nF gives a 0.62 ms ramp on the 5 V rail and an "
    "inrush of about 80 mA into 10 uF - comfortably below the 3 A limit and gentle enough not to disturb "
    "the EPS bus. Leaving dVdT open would give the internal 30 V/ms default, which is an order of "
    "magnitude faster and produces a correspondingly larger current spike. The capacitor is worth "
    "keeping.")

d.h2("Latch-off versus auto-retry")
d.p("The 'L' suffix part latches off after a fault; the plain TPS25940-Q1 and the -1A variant retry "
    "automatically after 128 ms once the die has cooled [R5] Section 9.3.4.1. Latch-off is the right "
    "choice here for a specific reason: the faults this device exists to catch - a shorted H-bridge FET, "
    "a coil that has rubbed through its insulation, a stuck driver input - are *persistent*. An "
    "auto-retry part would re-energise a dead short every 128 ms for the rest of the mission, cycling the "
    "die between ambient and thermal shutdown and injecting a current step into the 5 V bus each time. "
    "Latch-off converts that into a single event, reported once on FLT, that requires an explicit "
    "recovery command (cycle EN/UVLO) after the MCU has diagnosed it. That is the FDIR behaviour we "
    "want, and it satisfies the 'latching or auto-retry' wording of ADCS-PWR-04.")

d.h2("Reverse-current blocking")
d.p("The TPS25940 monitors IN and OUT and blocks current from flowing back to the source when "
    "V_{IN} < V_{OUT} - 66 mV, shutting off within about 1 us. On a CubeSat this matters more than it "
    "first appears: the 5 V bus is shared, and a load-side short-to-battery or a bus transient that "
    "pulls the EPS output below the board's stored bulk-capacitor voltage would otherwise reverse-feed "
    "the bus from this board's capacitance. Reverse blocking keeps the ADCS board from becoming a "
    "fault amplifier on someone else's rail.")

d.h2("Bulk capacitance, TVS and decoupling (ADCS-PWR-03)")
d.p("The requirement is explicit: low-ESR bulk capacitance and bidirectional TVS diodes directly at the "
    "5 V input header, because PWM switching and inductive kickback cause sags and ringing on the EPS "
    "bus. The board implements this with 10 uF plus 100 nF per rail at the input (C3/C4 on 3V3, C5/C6 on "
    "5V) and a bidirectional TVS on each rail (D4, D5).")
d.p("Two observations on the as-drawn values:")
d.bullets([
    "**10 uF is a floor, not a design value.** At 20 kHz PWM with three channels, the 5 V rail sees a "
    "pulsed current of up to 1 A. The droop for a given charge packet is dV = I x dt / C; for 1 A over "
    "10 us with 10 uF that is 1 V - far too much. The bulk bank should be sized from the measured "
    "current step and the tolerable droop, and ADCS-MECH-06 forbids ceramic capacitors larger than "
    "0603, so the practical answer is a parallel bank (for example 4 x 10 uF 0603 X5R plus one 47 uF "
    "polymer tantalum) rather than one large ceramic.",
    "**The 3.3 V TVS cannot protect the MCU with a 5 V-class part.** A TVS that stands off 5 V clamps "
    "around 9 V, but the STM32 absolute maximum on VDD is 4.0 V. For the 3V3 rail the clamp voltage "
    "must be below 4.0 V, which in practice means a 3.6 V-standoff transient suppressor or a dedicated "
    "ESD array, with the eFuse OVP (3.59 V) as the primary clamp. D4 and D5 currently carry a "
    "placeholder value ('VALUE') and must be specified.",
])
d.figure(
    "Input bulk capacitance and bidirectional TVS on both rails (C3-C6, D4, D5).",
    "Insert: KiCad screenshot of the root sheet, top-right corner (VBUS_3V3 / VBUS_5V networks).",
    height_cm=6.0,
)
d.p("Per-device decoupling follows the datasheet recommendations and is discussed with each device: "
    "0.1 uF at every INA226 VS pin (C31, C33, C36), 0.1 uF at the MCP9808 (C28), 100 nF plus 2.2 uF at "
    "the IMU (C20, C29), 100 nF plus the 100 nF C1 charge-pump capacitor at the magnetometer (C30 and "
    "C1 - see ADCS-HW-DD-003), and 0.1 uF at each DRV8837 VCC and VM pin (C37-C42).")

d.h2("Layout, thermal and mechanical notes")
d.bullets([
    "The ILIM node is a bias-current input and is explicitly sensitive: keep R_{ILIM} close to the pin "
    "and its trace away from the switching nodes [R5] Section 9.3.4.",
    "The WQFN exposed pad is the only heat path in vacuum; it needs a via array into the ground plane "
    "(ADCS-MECH-05). At 42 mOhm and 3 A the eFuse dissipates 0.38 W, which is the largest steady "
    "dissipation on the board after the bridges.",
    "The input capacitors must be closer to the eFuse IN pins than to the connector, so that the "
    "current loop between capacitor and switch is small.",
])

d.page_break()

# ---------------------------------------------------------------- 4
d.h1("Actuator power path")

d.h2("Requirements")
d.p("ADCS-ACT-01 to -04 require three independent bidirectional H-bridge channels, flyback protection "
    "for the inductive load, hardware PWM control at a programmable frequency, and hardware-enforced "
    "shoot-through protection. ADCS-MECH-05 adds that high-power parts must be thermally bonded to the "
    "structure.")

d.h2("Driver selection")
d.p("The DRV8837 was selected over a discrete FET bridge, over the dual-channel DRV8833, and over "
    "higher-current industrial drivers. The deciding factor is that ADCS-ACT-04 asks for a guarantee, "
    "not a good-faith effort: *'software bugs or timing glitches must never be capable of turning on "
    "high-side and low-side FETs simultaneously.'* A discrete bridge can only meet that with external "
    "gate-driver dead-time logic that itself becomes a single point of failure. The DRV8837 meets it by "
    "construction - the gate drive, the charge pump and the break-before-make sequencing are inside the "
    "package.")
d.table(
    ["Criterion", "DRV8837 (selected)", "DRV8833 (dual)", "Discrete FET bridge"],
    [
        ("Channels per package", "1", "2", "1"),
        ("VM range", "0 - 11 V", "2.7 - 10.8 V", "designer's choice"),
        ("Continuous / peak current", "1.8 A peak", "1.5 A / 2 A peak", "designer's choice"),
        ("R_{DS(on)} (HS+LS)", "280 mOhm", "360 mOhm", "depends on FETs"),
        ("Shoot-through protection", "Internal, break-before-make", "Internal", "Must be designed and verified"),
        ("Gate drive / charge pump", "Integrated", "Integrated", "External driver + bootstrap"),
        ("Protection", "OCP, UVLO, TSD", "OCP, UVLO, TSD", "Must be designed"),
        ("Package", "WSON-8, 2 x 2 mm", "HTSSOP-16", "Many parts"),
        ("Sleep current", "120 nA max", "~1 uA", "-"),
        ("Verdict", "**Selected** - one channel per axis, smallest, safest", "Two channels would leave one spare half unused", "Rejected: cannot guarantee ACT-04"),
    ],
    widths=[3.4, 5.4, 4.0, 4.2],
    caption="H-bridge driver trade study",
    font=8.2,
)

d.h2("Electrical operating point")
d.p("With 5 V on VM and 3.3 V logic, the bridge drops 280 mOhm end to end, so conduction loss is "
    "quadratic in coil current. The DRV8837 junction-to-ambient resistance is 60.9 C/W in still air "
    "[R4] Section 6.4 - a number that is optimistic in vacuum and should be read as a lower bound.")
d.table(
    ["Coil current", "Conduction loss (2 x R_{DS(on)})", "Junction rise (60.9 C/W)", "Comment"],
    [
        ("0.10 A", "2.8 mW", "0.2 C", "Typical fine-pointing / holding"),
        ("0.30 A", "25 mW", "1.5 C", "Budget allocation per axis at 5 W total"),
        ("0.50 A", "70 mW", "4.3 C", "Aggressive detumble"),
        ("1.00 A", "280 mW", "17 C", "Upper practical continuous limit in vacuum"),
        ("1.80 A", "907 mW", "55 C", "Datasheet peak - short bursts only"),
    ],
    widths=[3.2, 5.4, 4.4, 4.0],
    caption="DRV8837 dissipation versus coil current (V_{M} = 5 V, T_{J} = 25 C)",
    font=8.4,
    align_center_cols=(0, 1, 2),
)
d.p("This table is the argument for the 0.3 A per-axis budget: at that current the driver is thermally "
    "invisible, and the whole 5 W allowance goes to the coils rather than to heating the board.")

d.h2("Shoot-through and dead time (ADCS-ACT-04)")
d.p("The DRV8837 has no external dead-time pin because it does not need one. The internal gate drive "
    "sequences the high-side and low-side devices so that a half-bridge is never conducting through "
    "both switches, and the input logic is decoded such that the four valid states are forward, reverse, "
    "coast (both inputs low) and brake (both inputs high). In the brake state the two low-side FETs are "
    "on and the coil current recirculates through them - this is a legitimate state, not a fault.")
d.p("The verification that ADCS-ACT-04 asks for is therefore a logic test rather than a timing "
    "measurement: drive IN1 = IN2 = 1 and confirm both outputs go low (brake) with no cross-conduction "
    "current spike on VM; then inject a PWM edge that arrives simultaneously on both inputs and confirm "
    "the same. The output rise and fall times (30 to 188 ns) and the 160 to 300 ns input-to-output "
    "delays [R4] Section 6.6 bound how fast the bridge can be driven, which is what sets the practical "
    "PWM ceiling below.")

d.h2("Inductive flyback and recirculation (ADCS-ACT-02)")
d.p("A magnetorquer is an inductor of order 1 to 10 mH carrying up to 1 A; interrupting that current "
    "instantaneously would produce a large voltage spike. The DRV8837 handles this in two ways: the "
    "body diodes of the FETs clamp any excursion beyond VM and below ground, and the brake/coast states "
    "provide a deliberate recirculation path through the low-side FETs (slow decay) or through the body "
    "diodes (fast decay). No external Schottky diodes are required at 5 V.")
d.p("The requirement allows 'integrated or external' freewheeling diodes, so this is compliant. The "
    "energy that is not dissipated in the bridge is pushed back into the 5 V bulk capacitance, which is "
    "one more reason the bulk bank in Section 3.9 must be sized from the coil inductance and current "
    "rather than left at 10 uF.")

d.h2("PWM strategy and frequency (ADCS-ACT-03)")
d.p("Each channel is driven by an MCU timer in PWM mode: one input held low and the other pulse-width "
    "modulated, which gives unidirectional current with a duty-proportional average. Reversing the "
    "dipole means swapping which input is modulated, with a coast or brake interval between the two to "
    "let the coil current reach zero before the bridge reverses. That sequencing is a firmware "
    "requirement and should be enforced by the timer configuration, not by software delays.")
d.p("The PWM frequency has a hard lower bound set by the coil inductance: if the period is comparable "
    "to L/R, the current never reaches steady state and the average torque becomes a function of "
    "frequency as well as duty. It also has an upper bound of 250 kHz from the device [R4] Section 6.3, "
    "and a practical upper bound from switching loss.")
d.eq("delta_I = V_{M} x D x (1 - D) / (L x f_{PWM})", "peak-to-peak current ripple, D = duty")
d.table(
    ["Coil inductance", "Ripple at 1 kHz", "Ripple at 10 kHz", "Ripple at 20 kHz", "Ripple at 50 kHz"],
    [
        ("0.5 mH", "2.50 A", "0.25 A", "0.125 A", "0.050 A"),
        ("1 mH", "1.25 A", "0.125 A", "0.063 A", "0.025 A"),
        ("5 mH", "0.25 A", "0.025 A", "0.013 A", "0.005 A"),
        ("10 mH", "0.125 A", "0.013 A", "0.006 A", "0.003 A"),
    ],
    widths=[3.6, 3.4, 3.4, 3.4, 3.4],
    caption="Peak-to-peak current ripple versus PWM frequency (V_{M} = 5 V, D = 0.5)",
    font=8.4,
    align_center_cols=(1, 2, 3, 4),
)
d.p("A default of **20 kHz** is recommended. It keeps ripple below 10% of a 0.3 A setpoint for any "
    "coil above about 1 mH, stays far below the 250 kHz device limit, avoids audible structure-borne "
    "noise during ground testing, and puts the switching fundamental above the bandwidth of the current "
    "telemetry so the INA226 averaging has something well-behaved to average. The frequency must be "
    "re-confirmed once the flight coil inductance is measured; if the coils turn out to be air-core "
    "planar windings in the tens of microhenry, 20 kHz is not enough and the design has to move to "
    "50-100 kHz with a correspondingly larger bulk bank.")

d.h2("Per-axis independence and the current-sense insertion point (ADCS-ACT-01)")
d.p("Three separate DRV8837 packages are placed, one per axis, which is the right partitioning for "
    "independence: a failure in one bridge cannot take out the other two, and each has its own thermal "
    "pad. However, in the schematic as drawn **all three channels are wired in parallel** - U27, U28 and "
    "U29 share the same `IN1`, `IN2`, `SLEEP`, `OUT1`, `OUT2` and `VM` nets. Electrically that is one "
    "bridge replicated three times, not three independent channels, and it does not satisfy ADCS-ACT-01. "
    "Section 8 lists this as the highest-priority finding.")
d.p("The same drawing issue affects the current-sense path. The intended topology is one INA226 per "
    "axis, with its internal shunt terminals in series between the protected 5 V rail and that axis's "
    "`VM` pin. That gives a true per-axis current measurement and a true per-axis dipole estimate. In "
    "the current schematic the three INA226 IN+ pins all sit on `+5V`, the three IN- pins terminate in "
    "an unvalued resistor to `+5V`, and all three drivers share one `VM` net - so there is no completed "
    "current path and no way to separate the axes. The corrected connection is shown conceptually below.")
d.table(
    ["Node", "As drawn", "Required for per-axis sensing"],
    [
        ("U4 OUT (protected 5 V)", "+5V net", "Unchanged"),
        ("INA226 U21 IN+ (pin 10)", "+5V", "Unchanged"),
        ("INA226 U21 IN- (pin 9)", "R32 to +5V (placeholder)", "To U27 VM only, via a 50 mOhm shunt between IN+ and IN-"),
        ("U27 VM (pin 1)", "/Actuator/VM shared by U27-U29", "Separate net VM_X"),
        ("IN1/IN2/SLEEP", "Shared by U27-U29", "Separate nets per axis, from separate timer channels"),
        ("OUT1/OUT2", "Shared by U27-U29", "Separate nets to the axis connector"),
    ],
    widths=[4.4, 6.0, 6.2],
    caption="Per-axis partitioning: current wiring versus required wiring",
    font=8.4,
)
d.figure(
    "One H-bridge channel (Driver_X) with its gate decoupling and the coil interface.",
    "Insert: KiCad screenshot of Actuator.kicad_sch, block 'Driver_X' (U27, C37, C38).",
    height_cm=7.0,
)
d.figure(
    "All three H-bridge channels side by side, showing the shared net labels that break independence.",
    "Insert: KiCad screenshot of Actuator.kicad_sch, full page (all three driver blocks).",
    height_cm=8.0,
)

d.h2("Thermal path (ADCS-MECH-05)")
d.p("In vacuum there is no convection, so the WSON thermal pad is the component's only meaningful heat "
    "path. The pad must be soldered to a copper island with a via array into the ground plane, and that "
    "plane must be bonded to the chassis through the PC/104 standoffs. At the 0.3 A operating point the "
    "dissipation is only 25 mW per driver and the thermal design is trivial; the requirement matters for "
    "the fault case, where a driver in current limit can dissipate several watts for the milliseconds "
    "before the eFuse latches off. The thermal vias are what keep that transient from destroying the "
    "die.")

d.page_break()

# ---------------------------------------------------------------- 5
d.h1("Sensing and telemetry")

d.h2("Requirements")
d.p("ADCS-SEN-01 asks for dedicated current-sense amplifiers on each of the three coil channels; "
    "ADCS-SEN-02 for rail voltage monitoring; ADCS-SEN-03 for at least one digital temperature sensor "
    "next to the H-bridges. ADCS-SEN-04 constrains magnetometer placement and is addressed in "
    "ADCS-HW-DD-003.")

d.h2("Coil current telemetry - INA226 (ADCS-SEN-01)")

d.h3("Why this part")
d.p("Three properties of the magnetorquer load drive the choice, and the INA226 happens to satisfy all "
    "three at once:")
d.bullets([
    "**Bidirectional current.** The bridge reverses the coil current to reverse the dipole. The INA226 "
    "reports a signed shunt voltage over a +/-81.92 mV range [R3] Section 5.5, so direction comes for "
    "free. A unidirectional amplifier would need an offset bias network and a calibration step.",
    "**PWM, not DC.** The current is a 20 kHz square wave. The INA226 integrates over a programmable "
    "conversion window (140 us to 8.2 ms) and can average 1 to 1024 conversions in hardware, so the "
    "value the MCU reads is already the mean current rather than a random sample of the ripple.",
    "**It does the arithmetic.** The calibration register converts shunt volts to amps and the power "
    "register multiplies by bus volts, so firmware reads engineering units directly and the MCU ADC is "
    "left free for other uses.",
])
d.table(
    ["Parameter", "Value", "Relevance here"],
    [
        ("Shunt input range", "+/-81.92 mV", "Sets the shunt value for the desired full-scale current"),
        ("ADC resolution", "16 bit, 2.5 uV/LSB", "50 uA/LSB with a 50 mOhm shunt"),
        ("Gain error", "0.1% max", "Better than the shunt tolerance; shunt dominates the budget"),
        ("Offset", "10 uV max (2.5 uV typ.)", "200 uA equivalent error at 50 mOhm"),
        ("CMRR", "126 dB min", "Rejects the 5 V common mode as the bridge switches"),
        ("Bus voltage input", "0 - 36 V, 1.25 mV/LSB", "Also used for rail telemetry (Section 5.3)"),
        ("Supply", "2.7 - 5.5 V, 330 uA", "Runs from +3V3"),
        ("Interface", "I2C, 16 addresses", "Three devices on one bus, no multiplexer"),
        ("Averaging", "1 - 1024 samples", "Hardware smoothing of PWM ripple"),
        ("Alert", "Programmable, open drain", "Hardware over-current flag, independent of firmware"),
    ],
    widths=[4.2, 5.0, 7.4],
    caption="INA226 key specifications [R3]",
    font=8.4,
)

d.h3("Shunt sizing")
d.p("The shunt value is the only real design choice. It trades full-scale current against resolution "
    "and burden voltage:")
d.table(
    ["R_{shunt}", "Full-scale current", "Resolution (1 LSB)", "Burden at full scale", "Loss at 0.5 A"],
    [
        ("10 mOhm", "8.19 A", "250 uA", "81.9 mV", "2.5 mW"),
        ("25 mOhm", "3.28 A", "100 uA", "81.9 mV", "6.3 mW"),
        ("**50 mOhm**", "**1.64 A**", "**50 uA**", "**81.9 mV**", "**12.5 mW**"),
        ("100 mOhm", "0.82 A", "25 uA", "81.9 mV", "25 mW"),
    ],
    widths=[3.0, 4.0, 3.6, 4.0, 3.0],
    caption="Shunt trade-off (INA226 full-scale shunt voltage = 81.92 mV)",
    font=8.4,
    align_center_cols=(0, 1, 2, 3, 4),
)
d.p("**50 mOhm is recommended.** It puts full scale at 1.64 A, just below the DRV8837's 1.8 A rating, "
    "so the sensor saturates at about the same point the driver gives up - which is the property you "
    "want from a telemetry channel. Resolution is 50 uA, or 0.017% of full scale, far finer than the "
    "shunt's own tolerance. Burden voltage at 0.3 A is only 15 mV (0.3% of the 5 V rail), and the "
    "resistor dissipates 4.5 mW. Use a 1% or better, low-TCR (<50 ppm/C) part in a 1206 or larger "
    "package, Kelvin-connected.")
d.p("The calibration register follows directly:")
d.eq("CAL = 0.00512 / (R_{shunt} x I_{LSB}) = 0.00512 / (0.05 x 50 x 10^{-6}) = 2048", "[R3] Section 7.5")
d.p("A round 2048 is a pleasant side effect of choosing 50 mOhm and a 50 uA current LSB. The power LSB "
    "is then 25 x I_{LSB} = 1.25 mW.")

d.h3("Accuracy budget")
d.table(
    ["Error source", "Magnitude", "At 0.3 A (15 mV shunt)", "At 1.0 A (50 mV shunt)"],
    [
        ("Shunt offset (max)", "10 uV", "0.067%", "0.020%"),
        ("Shunt offset (typ.)", "2.5 uV", "0.017%", "0.005%"),
        ("Gain error (max)", "0.1%", "0.100%", "0.100%"),
        ("Shunt resistor tolerance", "1.0%", "1.000%", "1.000%"),
        ("ADC quantisation", "2.5 uV", "0.017%", "0.005%"),
        ("**Worst case (RSS)**", "", "**~1.01%**", "**~1.01%**"),
        ("**Typical**", "", "**~1.00%**", "**~1.00%**"),
    ],
    widths=[4.6, 3.2, 4.4, 4.4],
    caption="Current telemetry error budget - the shunt tolerance dominates everything else",
    font=8.4,
    align_center_cols=(1, 2, 3),
)
d.p("The conclusion is that a 0.1% shunt is only worth buying if the dipole estimate needs better than "
    "1%. For a B-dot detumble law, 1% current knowledge is far more than adequate; the dominant "
    "uncertainty in the dipole is the coil geometry, not the current measurement. A 1% shunt is the "
    "right cost/benefit point.")

d.h3("Conversion time and the 'one at a time' concern")
d.p("The INA226 measures one channel at a time, and with three devices on one bus the MCU reads them "
    "sequentially. With a 1.1 ms conversion time and 16-sample averaging, each device updates at about "
    "57 Hz and a full three-axis sweep takes roughly 53 ms. That sounds slow, and it would be for a "
    "motor controller - but the ADCS control loop operates on a timescale of seconds to hours. A 20 Hz "
    "per-axis update is two to three orders of magnitude faster than the dynamics being controlled. "
    "The discrete sampling is a non-issue, and the hardware averaging buys noise immunity that is worth "
    "far more than the latency costs.")
d.figure(
    "Three INA226 channels with their shunt connections and alert outputs.",
    "Insert: KiCad screenshot of Sensing.kicad_sch, block 'MTQ Voltage & Current Sensing' "
    "(U21, U23, U26, R32-R34, C31/C33/C36).",
    height_cm=7.5,
)

d.h2("Rail voltage telemetry (ADCS-SEN-02) - a documented deviation")
d.p("ADCS-SEN-02 asks for the 3.3 V and 5.0 V rails to be monitored 'using MCU ADC divider networks'. "
    "The board does something better for the 5 V rail and something incomplete for the 3.3 V rail, and "
    "both should be recorded as deviations rather than quietly ignored.")
d.p("**5 V rail.** The INA226 VBUS pin is tied to `+5V` on all three devices. That pin has a 16-bit "
    "converter with a 1.25 mV LSB, 0.1% gain error and an 830 kOhm input impedance [R3] Section 5.5. "
    "It is a better voltmeter than a 12-bit MCU ADC behind a resistor divider, it costs no additional "
    "pins, and it is already on the I2C bus. Keeping it is the right call; the requirement text should "
    "be amended to say 'digital bus-voltage monitor' rather than 'ADC divider network'.")
d.p("**3.3 V rail.** Nothing currently measures it. The INA226 devices all sense the 5 V bus, and the "
    "eFuse PGOOD comparators only give a threshold, not a value. Either a fourth INA226 (expensive for "
    "one channel) or the originally specified divider is needed. If the divider route is taken, the "
    "following values work with a 3.3 V ADC reference:")
d.table(
    ["Rail", "R_{top}", "R_{bottom}", "Tap voltage", "Divider current", "ADC resolution at rail"],
    [
        ("5 V", "100 k", "68 k", "2.02 V", "29.8 uA", "2.0 mV/LSB"),
        ("3V3", "100 k", "220 k", "2.27 V", "10.3 uA", "1.2 mV/LSB"),
    ],
    widths=[2.2, 2.4, 2.8, 3.0, 3.6, 4.2],
    caption="Proposed rail-monitor dividers (1% resistors, 1 nF at the tap)",
    font=8.4,
    align_center_cols=(1, 2, 3, 4, 5),
)
d.p("A 1 nF capacitor at each tap gives a 40 us time constant: fast enough to catch a PWM-related sag "
    "on the 5 V rail, slow enough to keep the ADC source impedance from mattering. Note that this option "
    "is **blocked in the current schematic** because the STM32's VDDA pin (pin 13) is unconnected - the "
    "ADC has no analogue supply and no reference. That is finding F-05 in Section 8.")

d.h2("Actuator thermal telemetry - MCP9808 (ADCS-SEN-03)")
d.p("A single MCP9808 sits adjacent to the H-bridge cluster. The requirement names the TMP100 as an "
    "example, so any I2C digital sensor is compliant; the MCP9808 was chosen for its accuracy "
    "(+/-0.25 C typical, +/-0.5 C max over -20 to +100 C), its 0.0625 C resolution, its integrated "
    "critical-temperature shutdown output, and its 0.65 mm MSOP package, which is comfortable to hand "
    "solder. It draws 200 uA active and 0.1 uA in shutdown.")
d.p("Two implementation notes. First, the address pins A0/A1/A2 are all tied high, which places the part "
    "at 0x1F - legal, but it leaves no room to add a second sensor at a different address without "
    "rework. Second, the ALERT output is brought out to a net (`/Sensing/TEMP_SENSE`) that currently goes "
    "nowhere; it should be routed to an MCU GPIO so that an over-temperature condition can shut the "
    "bridges down in hardware, independently of the control loop. That is the whole point of having an "
    "alert pin.")
d.p("Placement matters more than the part. The sensor measures its own die temperature, which is only "
    "meaningful if it is thermally coupled to what it is supposed to be watching. Put it on the same "
    "copper island as the DRV8837 thermal pads (or immediately adjacent, on the same side of the board), "
    "not on the opposite side of the board where it will report the chassis temperature.")
d.figure(
    "MCP9808 thermal sensor with address straps and alert output.",
    "Insert: KiCad screenshot of Sensing.kicad_sch, block 'Temperature Sensing' (U3).",
    height_cm=5.5,
)

d.h2("eFuse status and current monitor")
d.p("Both eFuses expose FLT (open-drain fault), PGOOD (open-drain, 0.99 V reference on PGTH) and IMON "
    "(52 uA/A current source). In the current schematic each of these has a pull-up or load resistor "
    "but is not connected to the MCU, so the information exists on the board and never leaves it. The "
    "fix is three GPIOs per rail (or two, if IMON is multiplexed into an ADC channel) and is worth doing: "
    "FLT tells the controller that the actuator rail has latched off, PGOOD tells it the rail is valid "
    "before it starts PWM, and IMON gives a coarse, radiation-hard-ish cross-check on the INA226 "
    "readings.")

d.h2("The I2C telemetry bus")
d.p("Two separate I2C buses exist in the schematic: `/Sensing/` (three INA226 plus the MCP9808) and "
    "`/Telemetry/` (the LIS3MDL). Neither is currently connected to the MCU, and only the telemetry bus "
    "has pull-up resistors. Both need to be fixed before the telemetry requirements can be verified.")
d.table(
    ["Device", "Ref", "7-bit address", "Address pins", "Bus"],
    [
        ("INA226 - X axis", "U21", "0x40", "A1 = GND, A0 = GND", "/Sensing/"),
        ("INA226 - Y axis", "U23", "0x41", "A1 = GND, A0 = VS", "/Sensing/"),
        ("INA226 - Z axis", "U26", "0x42", "A1 = VS, A0 = GND", "/Sensing/"),
        ("MCP9808", "U3", "0x1F", "A2 = A1 = A0 = VDD", "/Sensing/"),
        ("LIS3MDL", "U20", "0x1C", "SA1 = GND", "/Telemetry/"),
    ],
    widths=[4.4, 1.6, 3.0, 4.6, 3.0],
    caption="I2C address map - all five devices are unique, so a single bus would also work",
    font=8.4,
    align_center_cols=(1, 2),
)
d.p("Because all five addresses are distinct, the two buses can be merged into one, which halves the "
    "pin count and removes a class of 'which bus is stuck' bugs. If they are kept separate, each needs "
    "its own pull-up pair. The pull-up value is not arbitrary:")
d.eq("R_{p(max)} = t_{r} / (0.8473 x C_{b}),   R_{p(min)} = (V_{DD} - V_{OL}) / I_{OL}")
d.p("At 400 kHz the fast-mode rise-time budget is 300 ns. With an estimated 100 pF of bus capacitance "
    "(five devices plus 100 mm of trace), R_{p(max)} is about 3.5 kOhm, so the 4.7 kOhm fitted on the "
    "telemetry bus is marginal - it only meets the 300 ns limit below about 75 pF. **2.2 kOhm is the "
    "safer choice** for a merged five-device bus, and the bus capacitance should be measured on the "
    "first article rather than assumed.")
d.figure(
    "I2C pull-up network on the telemetry bus.",
    "Insert: KiCad screenshot of Telemetry.kicad_sch, bottom-left (R30, R31 and the SDA/SCL labels).",
    height_cm=5.0,
)

d.h2("Sensor placement and magnetic cleanliness (ADCS-SEN-04)")
d.p("The magnetometer shares a board with three coils that generate deliberately large magnetic fields. "
    "ADCS-SEN-04 acknowledges this and requires either maximum physical separation or a boom interface. "
    "The quantitative case, the placement rules and the compensation strategy are developed in "
    "ADCS-HW-DD-003 Section 5; the power-side conclusion is simply that the H-bridge cluster, the coil "
    "connector and the 5 V traces must be confined to one region of the board, with the magnetometer at "
    "the diagonally opposite corner and no copper pour beneath it.")

d.page_break()

# ---------------------------------------------------------------- 6
d.h1("Verification and test plan")

d.h2("Approach")
d.p("The requirement set assigns 'Test', 'Inspection' or 'Analysis' to each item. The matrix below "
    "turns those into concrete bench activities with pass criteria, so that the verification campaign "
    "can be planned and the results recorded against requirement IDs. Tests marked (A) require analysis "
    "or simulation rather than hardware.")

d.h2("Test matrix")
d.table(
    ["ID", "Test", "Method / equipment", "Pass criterion", "Req."],
    [
        ("T-01", "Power-on ramp and inrush", "Scope, 5 V rail, 10 mA/div current probe, 1 ms/div", "Ramp 0.4-0.7 ms, inrush < 150 mA, no overshoot > 5.5 V", "PWR-03"),
        ("T-02", "3V3/5V UVLO and OVP thresholds", "Programmable supply sweep, 10 mV steps", "UV 2.97-3.03 V / 4.45-4.53 V; OV 3.55-3.63 V / 5.44-5.54 V", "PWR-01/02"),
        ("T-03", "Over-current trip and latch", "Electronic load, 0 -> 4 A step, 100 us rise", "Limits at 3.0 +/-0.25 A, fast-trips < 5 us, latches, recovers only on EN cycle", "PWR-04"),
        ("T-04", "Reverse current blocking", "Back-feed OUT from a second supply, raise above IN", "Current < 1 mA within 5 us of V_{OUT} > V_{IN} + 66 mV", "PWR-04"),
        ("T-05", "5 V bus transient at max PWM step", "Scope 20 MHz, 1:10 probe at input header; 0->100% duty step on one axis", "Droop < 5% of 5 V, ringing settles < 50 us, no eFuse trip", "PWR-03"),
        ("T-06", "Bulk capacitor ripple temperature", "Thermal camera or thermocouples, 30 min at max duty", "Case rise < 10 C above ambient", "PWR-03"),
        ("T-07", "Axis independence and polarity", "Gaussmeter or compass at fixed distance, both polarities per axis", "Each axis produces a field of the correct sign and no cross-axis response > 5%", "ACT-01"),
        ("T-08", "Shoot-through / conflicting inputs", "Drive IN1 = IN2 = 1 and simultaneous edges; scope VM current", "Both outputs low (brake), no VM current spike above quiescent", "ACT-04"),
        ("T-09", "Inductive clamp at turn-off", "Scope OUT1-OUT2 and VM, 100% duty -> coast", "Peak < 12 V (device abs max), no oscillation > 1 us", "ACT-02"),
        ("T-10", "Duty-to-current linearity", "Duty 10-90% in 10% steps, INA226 readout vs precision shunt", "Linearity error < 2% of reading, monotonic", "ACT-03"),
        ("T-11", "Current telemetry calibration", "4-wire precision shunt + DMM, 0-1.5 A, both directions", "Error < 1.5% of reading, offset < 1 mA", "SEN-01"),
        ("T-12", "Rail voltage telemetry", "DMM vs INA226 VBUS / divider reading over 4.5-5.5 V", "Error < 0.5% of reading", "SEN-02"),
        ("T-13", "Thermal telemetry accuracy", "Chamber, 3 points (-20, +25, +70 C) against a calibrated probe", "Error < 1.0 C", "SEN-03"),
        ("T-14", "I2C integrity", "400 kHz, all five addresses, 24 h soak with PWM active", "Zero NAKs, zero bus hangs, no clock stretching beyond spec", "SEN-01/03"),
        ("T-15", "Thermal-vacuum cycling", "10 cycles, -40 to +80 C, functional test at each plateau", "No functional degradation, no latch-up", "MECH-01"),
        ("T-16", "Vibration", "Launch provider qualification profile, 3 axes", "No mechanical damage, no intermittent continuity, post-test functional pass", "MECH-06"),
        ("T-17", "Thermal analysis (A)", "FEA or hand calculation, vacuum, 0.3 A per axis", "Junction temperatures < 100 C with 20 C margin", "MECH-05"),
    ],
    widths=[1.2, 4.0, 5.4, 5.6, 1.8],
    caption="Verification matrix",
    font=8.0,
)

d.h2("Instrumentation notes")
d.bullets([
    "Current measurements at the 50 uA level need a 4-wire connection and a shielded twisted pair; a "
    "clip-on probe will not do.",
    "When scoping the 5 V bus, probe at the input header with the shortest possible ground lead. A long "
    "ground clip will show ringing that is an artefact of the probe, not the board.",
    "The magnetic tests must be done with the board in its flight orientation and with a fixed "
    "gaussmeter distance; record the distance with each measurement or the data is not comparable "
    "between builds.",
])

d.page_break()

# ---------------------------------------------------------------- 7
d.h1("Requirement compliance summary")

req_table(d, [
    ("ADCS-SYS-01", "Board < 5 W active, < 1 W standby",
     "Housekeeping ~150 mW; remaining budget allocated to coil drive. Standby ~0.13 mW.",
     "Compliant (analysis)"),
    ("ADCS-PWR-01", "Regulated 3V3 rail direct from EPS for MCU, CAN, sensors",
     "VBUS_3V3 -> TPS25940L (U2) -> +3V3. Series eFuse is a deviation from 'direct'; justified by OCP and reverse blocking.",
     "Compliant, deviation"),
    ("ADCS-PWR-02", "Regulated 5V rail direct from EPS for the H-bridges",
     "VBUS_5V -> TPS25940L (U4) -> +5V. No 5 V input connector pin exists yet (F-02).",
     "Partial"),
    ("ADCS-PWR-03", "Low-ESR bulk capacitance and bidirectional TVS at the 5 V input",
     "C5 (10 uF) + C6 (100 nF) + D5 at the input. Bulk value is a floor, not a design value; TVS part unassigned.",
     "Partial"),
    ("ADCS-PWR-04", "Latching or auto-retry current limiting below the EPS shutdown limit",
     "TPS25940L (latch-off), 3.0 A limit, 4.9 A fast trip. EPS limit not yet known; R_{ILIM} unvalued.",
     "Partial"),
    ("ADCS-ACT-01", "Three independent full H-bridge channels, bidirectional",
     "Three DRV8837 placed, but all share IN/OUT/VM nets in the current schematic.",
     "**Not met** (F-01)"),
    ("ADCS-ACT-02", "Integrated or external fast-recovery freewheeling diodes",
     "DRV8837 body diodes plus synchronous low-side recirculation; no external diodes needed at 5 V.",
     "Compliant"),
    ("ADCS-ACT-03", "Hardware PWM from MCU timers at programmable frequency",
     "TIM1/TIM8 advanced timers available; 20 kHz recommended. PWM pins not yet assigned in the schematic.",
     "Partial"),
    ("ADCS-ACT-04", "Hardware dead time and shoot-through protection",
     "Internal break-before-make in the DRV8837; no external logic can create cross-conduction.",
     "Compliant"),
    ("ADCS-SEN-01", "Current-sense amplifier per coil channel",
     "3 x INA226 with 50 mOhm shunts (proposed); current path not yet completed (F-03).",
     "Partial"),
    ("ADCS-SEN-02", "3.3 V and 5.0 V rail monitoring via ADC dividers",
     "5 V via INA226 VBUS (better than the requirement). 3.3 V not measured; VDDA unconnected (F-05).",
     "Deviation"),
    ("ADCS-SEN-03", "Digital temperature sensor adjacent to the H-bridges",
     "MCP9808 at 0x1F. ALERT not routed to the MCU; placement to be fixed at layout.",
     "Partial"),
    ("ADCS-SEN-04", "Magnetometer far from coils, or boom interface",
     "Addressed in ADCS-HW-DD-003 Section 5.",
     "See DD-003"),
    ("ADCS-MECH-01", "-40 to +80 C on all critical power-path parts",
     "TPS25940-Q1 (-40/+125), DRV8837 (-40/+85), INA226 (-40/+125), MCP9808 (-40/+125), STM32 (-40/+85).",
     "Compliant"),
    ("ADCS-MECH-02", "Positive-latching connectors; friction-fit prohibited",
     "P1 is a 2.54 mm 2x7 friction-fit header. No latching coil or power connector yet.",
     "**Not met** (F-09)"),
    ("ADCS-MECH-03", "Harness staking at connector entry",
     "Assembly note only; no design impact.",
     "Open (assembly)"),
    ("ADCS-MECH-04", "PC/104 90 x 96 mm outline, standard mounting holes",
     "No PCB layout exists yet; cannot be verified.",
     "Open"),
    ("ADCS-MECH-05", "Thermal vias from high-power parts to the structure",
     "Required for U2, U4, U27-U29 at layout; noted in Sections 3.9 and 4.8.",
     "Open (layout)"),
    ("ADCS-MECH-06", "No ceramic capacitors larger than 0603",
     "All 10 uF parts must be 0603 or replaced by polymer tantalum; DC-bias derating to be checked.",
     "Open (BOM)"),
])

d.page_break()

# ---------------------------------------------------------------- 8
d.h1("Open items and design-review findings")

d.p("The findings below were produced by reading the netlist exported from the schematic "
    "(`kicad-cli sch export netlist`) and cross-checking it against the requirements. Severity: "
    "**Critical** blocks a requirement and must be fixed before layout; **Major** will cause a functional "
    "or verification failure if left; **Minor** is a quality or consistency issue; **Info** needs a "
    "decision but is not a defect.")

d.table(
    ["ID", "Sev.", "Finding", "Recommended action"],
    [
        ("F-01", "Critical",
         "All three DRV8837 channels share IN1, IN2, SLEEP, OUT1, OUT2 and VM. The board therefore has one "
         "bridge replicated three times, not three independent channels (ADCS-ACT-01).",
         "Give each axis its own nets and its own timer channel; bring OUT1/OUT2 of each to a dedicated "
         "coil connector."),
        ("F-02", "Critical",
         "There is no 5 V input path from the EPS: VBUS_5V connects only to C5, C6, D5, R10 and U4 IN. "
         "P1 carries 3V3, SWD and GND only.",
         "Add the 5 V feed to the stack connector (or a dedicated latching power connector) with the "
         "bulk/TVS network at the entry point."),
        ("F-03", "Critical",
         "The coil current path is incomplete: each INA226 IN- terminates in an unvalued resistor to +5V, "
         "and /Actuator/VM has no source. No current can flow through any coil.",
         "Insert the 50 mOhm shunt between IN+ and IN-, connect IN- to that axis's VM, and feed VM from "
         "the protected 5 V rail through the shunt."),
        ("F-04", "Major",
         "DRV8837 VCC (pin 8) is on a net called +3.3V which is electrically separate from +3V3. The "
         "drivers' logic supply is floating.",
         "Rename/merge to +3V3, or add the intended filter (ferrite + local decoupling) explicitly."),
        ("F-05", "Major",
         "STM32 VDDA (pin 13) and VDDUSB (pin 48) are unconnected. The ADC has no analogue supply or "
         "reference, which blocks the ADCS-SEN-02 divider option and degrades any analogue measurement.",
         "Tie VDDA to +3V3 through a ferrite with 100 nF + 1 uF local decoupling; tie VDDUSB to +3V3 or "
         "leave with a documented justification."),
        ("F-06", "Major",
         "Neither I2C bus reaches the MCU, and the /Sensing/ bus has no pull-ups at all.",
         "Assign I2C1/I2C2 pins, add 2.2 kOhm pull-ups per bus (or merge the buses - all five addresses "
         "are unique), and route the ALERT lines."),
        ("F-07", "Major",
         "eFuse FLT, PGOOD and IMON are terminated in resistors but not connected to the MCU.",
         "Route FLT and PGOOD to GPIOs and IMON to two ADC channels (or a mux)."),
        ("F-08", "Major",
         "MCP9808 ALERT is on /Sensing/TEMP_SENSE with no destination, so the thermal trip cannot act.",
         "Route to an MCU GPIO; consider a hardware path to the DRV8837 nSLEEP pins for a "
         "firmware-independent shutdown."),
        ("F-09", "Major",
         "P1 is a 2.54 mm 2x7 friction-fit header, which ADCS-MECH-02 explicitly prohibits. There is no "
         "latching magnetorquer connector on the board at all.",
         "Replace with a latching connector (Molex Micro-Fit or Harwin Datamate) and add the three coil "
         "connectors."),
        ("F-10", "Minor",
         "TCAN337 VCC is taken from VBUS_3V3 (before the eFuse) while the rest of the logic runs from "
         "+3V3, so the transceivers are outside the protection domain. FAULT (pin 5) is tied to GND, "
         "which is an output, and S (pin 8) floats.",
         "Move VCC to +3V3; pull FAULT up to VCC and route to a GPIO (or leave open); tie S low through "
         "a resistor for normal mode."),
        ("F-11", "Minor",
         "R1/R2/R3, R9, R14, R19 (eFuse thresholds and current limits) and R32-R34 are unvalued, so "
         "ADCS-PWR-04 cannot be verified.",
         "Enter the values from Table 3-2."),
        ("F-12", "Minor",
         "D4 and D5 carry the literal value 'VALUE'; no TVS part number is assigned. A 5 V-class TVS on "
         "the 3V3 rail cannot clamp below the MCU's 4.0 V absolute maximum.",
         "Specify D5 as a 5 V bidirectional TVS (SMBJ5.0CA class) and D4 as a 3.6 V-standoff part, with "
         "the eFuse OVP as the primary clamp."),
        ("F-13", "Info",
         "ADCS-SYS-01 does not define whether the 5 W limit is average or instantaneous. Three bridges "
         "at rated current would draw 27 W.",
         "Clarify with Systems; document the per-axis current cap in the firmware requirements."),
        ("F-14", "Info",
         "No PCB layout exists (the .kicad_pcb file is empty), so MECH-04/05/06 are design intent only.",
         "Start layout with the mechanical constraints as fixed inputs."),
        ("F-15", "Info",
         "ADCS-SEN-02 specifies ADC dividers; the design uses the INA226 bus-voltage channel instead.",
         "Amend the requirement text or add the dividers (Table 5-4)."),
    ],
    widths=[1.2, 1.8, 8.2, 5.4],
    caption="Design-review findings",
    font=8.0,
)

d.page_break()

# ---------------------------------------------------------------- appendices
d.h1_plain("Appendix A - Net and interface summary")
d.p("Extracted from the KiCad netlist at the revision shown on the title page. Only nets with more than "
    "one connection are listed; single-node nets are dangling by definition and are captured in "
    "Section 8.")
d.table(
    ["Net", "Connections", "Function"],
    [
        ("VBUS_3V3", "P1.3, C3, C4, C18, C20, D4, U2 IN, U15/U16 VCC", "Raw 3.3 V from EPS"),
        ("+3V3", "U2 OUT, MCU, sensors, INA226 VS, MCP9808 VDD, pull-ups", "Protected logic rail"),
        ("VBUS_5V", "C5, C6, D5, U4 IN (no connector)", "Raw 5 V from EPS - no source yet"),
        ("+5V", "U4 OUT, INA226 IN+/VBUS, R32-R34", "Protected actuator rail"),
        ("/Actuator/VM", "U27-U29 VM, C38/C40/C42", "Bridge motor supply - no source yet"),
        ("/Actuator/IN1, IN2, SLEEP", "U27-U29 (shared)", "Bridge control - must be split per axis"),
        ("/Actuator/OUT1, OUT2", "U27-U29 (shared)", "Coil drive - must be split per axis"),
        ("/Sensing/SCL, SDA", "U21, U23, U26, U3", "Telemetry bus - no MCU, no pull-ups"),
        ("/Telemetry/SCL, SDA", "U20, R30, R31", "Magnetometer bus - no MCU"),
        ("/Sensing/MTQ_X_IN, Y, Z", "U21.9, U23.9, U26.9, R32-R34", "Shunt low side - path incomplete"),
        ("/Communications/CAN1_P/N", "U15, R22/R23, C19", "Primary CAN with split termination"),
        ("/Communications/CAN2_P/N", "U16, R24/R25, C21", "Redundant CAN with split termination"),
    ],
    widths=[4.4, 6.4, 5.8],
    caption="Principal nets",
    font=8.2,
)

d.h1_plain("Appendix B - Proposed component values to enter in the schematic")
d.table(
    ["Ref", "Function", "Proposed value", "Note"],
    [
        ("R1 / R10", "eFuse UVLO top", "243 k / 432 k", "1%, Table 3-2"),
        ("R2 / R11", "eFuse UVLO-OVP", "20.0 k / 22.1 k", "1%"),
        ("R3 / R12", "eFuse OVP bottom", "100 k / 100 k", "1%"),
        ("R9 / R14", "eFuse ILIM", "44.2 k / 29.4 k", "1%, sets 2.0 A / 3.0 A"),
        ("R7 / R16", "eFuse IMON", "10 k / 16.9 k", "1%, sets monitor scale"),
        ("R4 / R5 / R6", "FLT and PGOOD pull-ups", "10 k", "to +3V3 / +5V as appropriate"),
        ("R8 / R13 / R17 / R19", "PGTH dividers", "TBD", "set PGOOD threshold to 90% of nominal"),
        ("R32-R34", "Coil shunt (as drawn: pull-up)", "50 mOhm", "replace with Kelvin-connected shunt"),
        ("R30 / R31", "I2C pull-ups", "2.2 k", "4.7 k only valid below ~75 pF bus capacitance"),
        ("C3 / C5", "Input bulk", "4 x 10 uF 0603 + 47 uF polymer", "see Section 3.9"),
        ("D4", "3V3 TVS", "3.6 V standoff, V_{clamp} < 4.0 V", "must protect the MCU"),
        ("D5", "5V TVS", "SMBJ5.0CA class", "bidirectional, at the input header"),
        ("C_{dVdT}", "eFuse ramp", "1.5 nF", "0.41 ms / 0.62 ms ramp"),
    ],
    widths=[3.0, 4.4, 5.0, 4.2],
    caption="Proposed values for the unvalued passives",
    font=8.4,
)

d.h1_plain("Appendix C - Screenshot checklist")
d.p("Use this list to confirm the document is complete. Each row corresponds to one placeholder.")
d.table(
    ["Figure", "Sheet", "Crop"],
    [
        ("1-1", "-", "Power tree block diagram (drawn, not a screenshot)"),
        ("2-1", "Root", "Full page, six sheet instances"),
        ("3-1", "Sensing", "3.3 V eFuse block, U2 and R1-R9, C1"),
        ("3-2", "Sensing", "5 V eFuse block, U4 and R10-R19, C2"),
        ("3-3", "Root", "Input bulk capacitance and TVS, C3-C6, D4, D5"),
        ("4-1", "Actuator", "Driver_X block, U27, C37, C38"),
        ("4-2", "Actuator", "Full page, all three drivers"),
        ("5-1", "Sensing", "MTQ sensing block, U21, U23, U26"),
        ("5-2", "Sensing", "Temperature Sensing block, U3"),
        ("5-3", "Telemetry", "I2C pull-ups, R30, R31"),
    ],
    widths=[2.0, 3.0, 11.6],
    caption="Screenshot checklist",
    font=8.6,
    align_center_cols=(0,),
)

path = d.save(OUT)
print("wrote", path)
