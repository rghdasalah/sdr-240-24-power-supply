"""parts.py - single source of truth for the SDR-240-24 hardware (schematic, BOM, PCB).

Transcribed from the final simulated netlists; simulation-only elements are excluded (list SIM_ONLY at the end):
  S1+S2 : Simulation/S2_PFC/B/B_T18b_brownout.net  (front end + LT1248 PFC + Phase B fixes B1b/B2)
  S3    : Simulation/S3_LLC/C/C4_p0_full.net + C4_secprot.sub  (L6599A LLC + real protection board)
Hardware-only additions (not in any simulation) are marked src="HW" (fuse, terminals, aux supply, DC OK relay, ...).

Each part: ref, value, mpn, footprint, sheet, block (sub-group on the sheet), symbol key, pins {pin: net}.
Pin numbers follow the KiCad symbol: R/C/L 1-2; D 1=K 2=A; Q_NMOS 1=G 2=D 3=S; IC pins = package pins.
Net names follow the netlists (PGND = primary ground, SGND = secondary ground, PE = protective earth).
"""

FP = {
    "R0805": "Resistor_SMD:R_0805_2012Metric", "R1206": "Resistor_SMD:R_1206_3216Metric",
    "R2512": "Resistor_SMD:R_2512_6332Metric", "C0805": "Capacitor_SMD:C_0805_2012Metric",
    "C1206": "Capacitor_SMD:C_1206_3216Metric", "D_SOD123": "Diode_SMD:D_SOD-123",
    "D_SMA": "Diode_SMD:D_SMA", "SOT23": "Package_TO_SOT_SMD:SOT-23", "SO8": "Package_SO:SOIC-8_3.9x4.9mm_P1.27mm",
    "SO16": "Package_SO:SOIC-16_3.9x9.9mm_P1.27mm", "DIP4": "Package_DIP:DIP-4_W7.62mm",
    "TO220F": "Package_TO_SOT_THT:TO-220F-3_Vertical", "TO263": "Package_TO_SOT_SMD:TO-263-2",
    "GBU": "Diode_THT:Diode_Bridge_Vishay_GBU", "DO201": "Diode_THT:D_DO-201AD_P15.24mm_Horizontal",
    "SNAPIN30": "Capacitor_THT:CP_Radial_D30.0mm_P10.00mm_SnapIn",
    "CP12_5": "Capacitor_THT:CP_Radial_D12.5mm_P5.00mm", "CP10": "Capacitor_THT:CP_Radial_D10.0mm_P5.00mm",
    "CFILM_X2": "Capacitor_THT:C_Rect_L18.0mm_W8.0mm_P15.00mm_FKS3_FKP3",
    "CFILM_Y": "Capacitor_THT:C_Disc_D12.0mm_W4.4mm_P7.75mm",
    "CFILM_CR": "Capacitor_THT:C_Rect_L26.5mm_W8.5mm_P22.50mm_MKS4",
    "CFILM_CIN": "Capacitor_THT:C_Rect_L18.0mm_W8.0mm_P15.00mm_FKS3_FKP3",
    "NTC": "Varistor:RV_Disc_D12mm_W4.2mm_P7.5mm",
    "FUSE": "Fuse:Fuseholder_Cylinder-5x20mm_Schurter_0031_8201_Horizontal_Open",
    "TB3": "TerminalBlock_Phoenix:TerminalBlock_Phoenix_MKDS-1,5-3-5.08_1x03_P5.08mm_Horizontal",
    "TB2": "TerminalBlock_Phoenix:TerminalBlock_Phoenix_MKDS-1,5-2-5.08_1x02_P5.08mm_Horizontal",
    "TB4": "TerminalBlock_Phoenix:TerminalBlock_Phoenix_MKDS-1,5-4-5.08_1x04_P5.08mm_Horizontal",
    "RELAY": "Relay_THT:Relay_SPDT_Omron_G5V-1", "TRIM": "Potentiometer_THT:Potentiometer_Bourns_3296W_Vertical",
    "THSW": "Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical",
    # custom magnetics footprints (generated into SDR240.pretty)
    "LCM": "SDR240:L_CMC_20x22", "LBOOST": "SDR240:L_Toroid_33mm", "LR": "SDR240:L_PQ26",
    "T1": "SDR240:T_PQ35_LLC", "LF": "SDR240:L_Drum_10mm", "TAUX": "SDR240:T_EE16_AUX", "DIP8": "Package_DIP:DIP-8_W7.62mm",
}

P = []


def part(ref, value, mpn, fp, sheet, block, sym, pins, note="", src="SIM"):
    P.append(dict(ref=ref, value=value, mpn=mpn, fp=FP.get(fp, fp), sheet=sheet, block=block, sym=sym,
                  pins=pins, note=note, src=src))


def R(ref, a, b, val, sheet, block, fp="R0805", mpn="", note="", src="SIM"):
    part(ref, val, mpn or f"{val} 1% {fp[1:]}", fp, sheet, block, "R", {1: a, 2: b}, note, src)


def C(ref, a, b, val, sheet, block, fp="C0805", mpn="", note="", src="SIM", sym="C"):
    part(ref, val, mpn or f"{val} X7R {fp[1:]}", fp, sheet, block, sym, {1: a, 2: b}, note, src)


def D(ref, anode, cathode, val, sheet, block, fp="D_SOD123", mpn="", note="", src="SIM", sym="D"):
    part(ref, val, mpn or val, fp, sheet, block, sym, {1: cathode, 2: anode}, note, src)


# ============ Sheet 1: AC input, EMI filter, inrush limiter, bridge (S1) ============
S = "1_Input"
part("J1", "AC IN", "MKDS 1,5/3-5,08", "TB3", S, "Input", "Conn3", {1: "AC_L", 2: "N", 3: "PE"}, "L / N / PE", "HW")
part("F1", "T5AH 250V", "Schurter 0034.3122 (5x20 T5A H)", "FUSE", S, "Input", "Fuse", {1: "AC_L", 2: "L"},
     "internal fuse [A: datasheet lists it, rating D]", "HW")
C("CX1", "L", "N", "0.47u X2", S, "EMI filter", "CFILM_X2", "TDK B32922C3474K (X2 305VAC)")
R("RDIS1", "L", "XD", "510k", S, "EMI filter", "R1206", note="X-cap discharge, 2 x 510k = 1.02M (sim 1M)")
R("RDIS2", "XD", "N", "510k", S, "EMI filter", "R1206")
part("LCM1", "2x10mH", "Wurth 7448031002 (2x10 mH, 2 A)", "LCM", S, "EMI filter", "CMC",
     {1: "L", 2: "L1", 3: "N", 4: "N1"}, "common-mode choke, k = 0.99")
C("CY1", "L1", "PE", "2.2n Y1", S, "EMI filter", "CFILM_Y", "Vishay VY1222M47Y5UQ63V0")
C("CY2", "N1", "PE", "2.2n Y1", S, "EMI filter", "CFILM_Y", "Vishay VY1222M47Y5UQ63V0")
part("NTC1", "5R", "TDK B57237S0509M000 (S237, 5 ohm, 3.7 A)", "NTC", S, "Inrush", "Thermistor",
     {1: "L1", 2: "L2"})
part("BR1", "GBU8J", "Vishay GBU8J (8 A, 600 V, IFSM 200 A)", "GBU", S, "Bridge", "Bridge",
     {1: "VRECT", 2: "L2", 3: "N1", 4: "RTN"}, "Phase B §1.1: replaces 4x RR2LAM6S (2 A, IFSM 50 A)")
C("CIN1", "VRECT", "RTN", "0.47u 450V", S, "Bridge", "CFILM_CIN", "Vishay MKP1848 0.47uF 450V")
D("DBYP1", "VRECT", "BUS", "1N5408", S, "Bridge", "DO201", "1N5408 (3 A, 1 kV, IFSM 200 A)",
  "bulk pre-charge bypass; Phase B surge rating")
R("RSENSE1", "PGND", "RTN", "0.1", S, "Bridge", "R2512", "Vishay WSL2512R1000FEA (0.1 ohm, 1 W)",
  "PFC current sense")

# ============ Sheet 2: PFC (S2, LT1248) ============
S = "2_PFC"
part("L1", "700u", "Custom: 700 uH, Isat >= 6 A, Kool Mu 77083 toroid", "LBOOST", S, "Power", "L",
     {1: "VRECT", 2: "PFC_SW"}, "winding spec in doc 13 §4")
part("Q1", "SPA11N60C3", "Infineon SPA11N60C3 (650 V, 11 A)", "TO220F", S, "Power", "NMOS",
     {1: "GATE", 2: "PFC_SW", 3: "PGND"}, "on heatsink HS1")
D("D1", "PFC_SW", "BUS", "RFUH10TF6S", S, "Power", "Package_TO_SOT_THT:TO-220F-2_Vertical", "ROHM RFUH10TF6S (600 V, 10 A)", "on heatsink HS1",
  sym="D_TO220")
part("C1", "180u 450V", "Nichicon LGN2W181MELB30 (180 uF 450 V snap-in)", "SNAPIN30", S, "Power", "CP",
     {1: "BUS", 2: "PGND"}, "bulk, sets hold-up 39 ms")
R("RG1", "GTDR", "GATE", "10", S, "Power")
R("RGPD1", "GATE", "PGND", "10k", S, "Power", note="gate pull-down (B2 emulation companion)")
part("U1", "LT1248", "Analog Devices LT1248CS (SO-16)", "SO16", S, "Controller", "LT1248",
     {1: "PGND", 2: "PKLIM", 3: "CAOUT", 4: "ISNS", 5: "MOUT", 6: "IAC", 7: "VAOUT", 8: "OVPS", 9: "VREF",
      10: "ENA", 11: "VSNS", 12: "RSET", 13: "SS", 14: "CSET", 15: "VCC", 16: "GTDR"})
R("RIAC1", "VRECT", "IAC", "1M", S, "Controller", "R1206", note="2x 499k 1206 in series for voltage rating")
C("CIAC1", "IAC", "PGND", "1n", S, "Controller")
R("RMO1", "MOUT", "RTN", "3k", S, "Controller")
R("RISN1", "ISNS", "PGND", "3k", S, "Controller")
R("RF1", "CAOUT", "CAZ", "22k", S, "Controller")
C("CZ1", "CAZ", "ISNS", "1.5n", S, "Controller")
C("CP1", "CAOUT", "ISNS", "150p", S, "Controller")
R("RPA1", "VREF", "PKLIM", "10k", S, "Controller")
R("RPB1", "PKLIM", "RTN", "866", S, "Controller")
C("CPK1", "PKLIM", "PGND", "1n", S, "Controller")
R("RSET1", "RSET", "PGND", "15k", S, "Controller")
C("CSET1", "CSET", "PGND", "1n", S, "Controller")
C("CSS1", "SS", "PGND", "0.1u", S, "Controller")
C("CREF1", "VREF", "PGND", "100n", S, "Controller")
C("CVCC1", "VCC", "PGND", "1u", S, "Controller", "C1206")
R("RTOP1", "BUS", "VDIV", "1M", S, "Voltage loop", "R1206", note="3x 330k 1206 (+10k) for 400 V rating")
R("RBOT1", "VDIV", "PGND", "19.1k", S, "Voltage loop")
R("RIN1", "VDIV", "VSNS", "20k", S, "Voltage loop")
R("RZ1", "VAOUT", "VAZ", "37.4k", S, "Voltage loop")
C("CF1", "VAZ", "VSNS", "1.5u", S, "Voltage loop", "C1206")
C("CPV1", "VAOUT", "VSNS", "150n", S, "Voltage loop")
D("DVAC1", "VAOUT", "VSNS", "1N4148W", S, "Voltage loop", note="B1b anti-wind-up (adopted)")
R("ROVT1", "BUS", "OVPS", "1M", S, "OVP", "R1206", note="3x 330k 1206 (+10k)")
R("ROVB1", "OVPS", "PGND", "19.1k", S, "OVP")
D("DLS1", "L2", "LS", "S1M", S, "Brown-out (B2)", "D_SMA", "S1M (1 A, 1 kV)")
D("DLS2", "N1", "LS", "S1M", S, "Brown-out (B2)", "D_SMA", "S1M (1 A, 1 kV)")
R("RLS1", "LS", "ENA", "3M", S, "Brown-out (B2)", "R1206", note="3x 1M 1206 in series")
R("RLS2", "ENA", "PGND", "116k", S, "Brown-out (B2)")
C("CENA1", "ENA", "PGND", "270n", S, "Brown-out (B2)")

# ============ Sheet 3: LLC primary + L6599A (S3) ============
S = "3_LLC_Primary"
part("Q2", "IPB65R420CFD", "Infineon IPB65R420CFD (650 V, 8.7 A, D2PAK)", "TO263", S, "Half bridge", "NMOS",
     {1: "GH", 2: "BUS", 3: "SW"}, "high side")
part("Q3", "IPB65R420CFD", "Infineon IPB65R420CFD (650 V, 8.7 A, D2PAK)", "TO263", S, "Half bridge", "NMOS",
     {1: "GL", 2: "SW", 3: "PGND"}, "low side")
part("L2", "65u", "Custom: 65 uH, Isat >= 12 A (doc 15 §4.1), PQ26/25", "LR", S, "Resonant tank", "L",
     {1: "SW", 2: "A"}, "discrete resonant inductor")
part("T1", "LLC 8:1:1", "Custom: PQ35/35, Lm 320 uH, n = 8, centre-tapped, TIW secondary (3 kVAC)", "T1", S,
     "Resonant tank", "Transformer_CT", {1: "A", 2: "P", 3: "S1", 4: "SGND", 5: "S2"},
     "winding spec doc 13 §4; secondary on sheet 4")
C("CR1", "P", "PGND", "39n 630V", S, "Resonant tank", "CFILM_CR", "KEMET R76QN3390SE00K (39 nF 630 V PP)")
part("U2", "L6599A", "ST L6599ATD (SO-16)", "SO16", S, "Controller", "L6599A",
     {1: "CSS", 2: "DELAY", 3: "CF", 4: "RFMIN", 5: "OPC", 6: "ISEN", 7: "LINE", 8: "PGND", 9: "PFS",
      10: "PGND", 11: "LVG", 12: "VCC", 13: "NC_U2", 14: "SW", 15: "HVG", 16: "VBOOT"},
     "DIS (pin 8) tied to GND: not used")
C("CF2", "CF", "PGND", "1n", S, "Controller", note="timing capacitor (model parameter CFV = 1 nF)")
R("RFMN2", "RFMIN", "PGND", "6.04k", S, "Controller")
R("RFMX2", "RFMIN", "OPC", "1.69k", S, "Controller", note="burst point 130 kHz (G5)")
R("RSS2", "RFMIN", "CSS", "2.32k", S, "Controller")
C("CSS2", "CSS", "PGND", "2.2u", S, "Controller", "C1206",
  note="2.2 uF as simulated; 0.47u/0.22u did not cure the dead-short latch (doc 15 §4.6)")
C("CDLY2", "DELAY", "PGND", "2.2u", S, "Controller", "C1206")
R("RDLY2", "DELAY", "PGND", "191k", S, "Controller")
R("RPFS2", "VCC", "PFS", "10k", S, "Controller", note="PFC_STOP pull-up")
R("RGH2", "HVG", "GH", "2.2", S, "Controller")
R("RGL2", "LVG", "GL", "2.2", S, "Controller")
C("CBOOT2", "VBOOT", "SW", "220n", S, "Controller", "C1206")
C("CVCC2", "VCC", "PGND", "1u", S, "Controller", "C1206", src="HW")
R("RLN1", "BUS", "LN1", "2.05M", S, "Line sense (B3)", "R1206")
R("RLN2", "LN1", "LN2", "2.05M", S, "Line sense (B3)", "R1206")
R("RLN3", "LN2", "LINE", "2.05M", S, "Line sense (B3)", "R1206")
R("RLN4", "LINE", "PGND", "25.5k", S, "Line sense (B3)")
C("CLN2", "LINE", "PGND", "10n", S, "Line sense (B3)")
C("CSN2", "P", "SNS", "220p 1kV", S, "Current sense", "C1206", "220 pF 1 kV C0G 1206")
R("RSN2", "SNS", "PGND", "24.9", S, "Current sense")
D("DSN1", "SNS", "IS1", "1N4148W", S, "Current sense")
D("DSN2", "PGND", "SNS", "1N4148W", S, "Current sense")
R("RISF2", "IS1", "ISEN", "1k", S, "Current sense")
C("CISF2", "ISEN", "PGND", "4.7n", S, "Current sense")
R("RISD2", "ISEN", "PGND", "47k", S, "Current sense")
part("U3", "PC817", "Sharp PC817 (fault opto)", "DIP4", S, "Fault input", "Opto",
     {1: "FLA", 2: "SGND", 3: "DELAY", 4: "FC"}, "secondary fault -> DELAY (hiccup)")
R("RFC2", "VCC", "FC", "3.3k", S, "Fault input")
D("DZFC2", "PGND", "FC", "BZX84C4V7", S, "Fault input", "SOT23", "BZX84C4V7 (4.7 V)", sym="DZ_SOT23",
  note="DELAY abs. max 5 V (sim 1N750)")
part("TS1", "95C NO", "Bimetal KSD301 95 C normally open (on heatsink HS2)", "THSW", S, "OTP", "Switch",
     {1: "LINE", 2: "LTH"}, "OTP: pulls LINE low (not latched)", "SIM")
R("RTH2", "LTH", "PGND", "1k", S, "OTP")

# ============ Sheet 4: LLC secondary, output, feedback ============
S = "4_LLC_Secondary"
part("D3", "RB238NS100", "ROHM RB238NS100 (100 V Schottky)", "TO263", S, "Rectifier", "D_TO263",
     {1: "OUT1", 2: "S1"}, "on heatsink HS3")
part("D4", "RB238NS100", "ROHM RB238NS100 (100 V Schottky)", "TO263", S, "Rectifier", "D_TO263",
     {1: "OUT1", 2: "S2"}, "on heatsink HS3")
for i in range(3):
    part(f"C{20+i}", "1000u 35V", "Panasonic EEU-FR1V102 (1000 uF 35 V low-ESR)", "CP12_5", S, "Output filter", "CP",
         {1: "OUT1", 2: "SGND"}, "3x = 3000 uF (Co1)")
part("L3", "1u", "Wurth 7447709001 (1 uH, 15 A class)", "LF", S, "Output filter", "L", {1: "OUT1", 2: "OUT"})
part("C23", "470u 35V", "Panasonic EEU-FR1V471 (470 uF 35 V)", "CP10", S, "Output filter", "CP",
     {1: "OUT", 2: "SGND"})
R("RSH3", "RTNS", "SGND", "3m", S, "Output filter", "R2512", "Vishay WSLP2512R0030FEA (3 mohm, 3 W)",
  "current shunt (CC and monitor)")
part("J2", "OUTPUT", "MKDS 1,5/4-5,08", "TB4", S, "Output", "Conn4", {1: "OUT", 2: "OUT", 3: "RTNS", 4: "RTNS"},
     "+V +V -V -V", "HW")
C("CYISO1", "SGND", "PGND", "2.2n Y1", S, "Output", "CFILM_Y", "Vishay VY1222M47Y5UQ63V0",
  "isolation Y-cap (L-S4-1)")
R("RUP3", "FBT", "RADJ", "82k", S, "Feedback", note="82k + RV1 20k: 24-28 V adjust (R6)")
part("RV1", "20k", "Bourns 3296W-1-203LF", "TRIM", S, "Feedback", "Trim", {1: "RADJ", 2: "REF", 3: "REF"},
     "V adj; sim: Rup 86k (24 V) / 102k (28 V)", "HW")
R("RLOW3", "REF", "SGND", "10k", S, "Feedback")
R("RLEAD3", "FBT", "LD", "10k", S, "Feedback")
C("CLEAD3", "LD", "REF", "220p", S, "Feedback")
part("U4", "LT1431", "Analog Devices LT1431CS8", "SO8", S, "Feedback", "LT1431",
     {1: "K", 2: "NCOMP", 3: "REF", 4: "SGND", 5: "SGND", 6: "NRM", 7: "NRT", 8: "K"},
     "pinout to verify against datasheet (generated from model node order)")
R("RZ3", "K", "ZZ", "120k", S, "Feedback")
C("CZ3", "ZZ", "REF", "3.3n", S, "Feedback")
C("CP3", "K", "REF", "22p", S, "Feedback")
R("RLED3", "VB", "LA", "4.53k", S, "Feedback")
R("RB3", "LA", "K", "1.65k", S, "Feedback")
part("U5", "PC817", "Sharp PC817 (feedback opto)", "DIP4", S, "Feedback", "Opto",
     {1: "LA", 2: "K", 3: "PGND", 4: "OPC"}, "collector to L6599A STBY / RFmax")
C("CSSF3", "FBT", "SS_SEC", "0.33u", S, "Soft start", "C1206")
D("DSS3", "SS_SEC", "REF", "1N4148W", S, "Soft start")
R("RSS3", "SS_SEC", "SGND", "1M", S, "Soft start")
D("DCC3", "K", "CCO", "1N4148W", S, "Soft start", note="CC OR-diode into the TL431 cathode")
R("RFBX3", "FBT", "OUT1", "0", S, "Feedback", note="0 ohm link = loop-injection point (sim Vinj)", src="SIM")

# ============ Sheet 5: secondary protection board (C4_secprot.sub) ============
S = "5_Protection"
R("RRF5", "VB", "VR", "22k", S, "Reference")
part("U6", "LT1004-2.5", "Analog Devices LT1004CS8-2.5", "SO8", S, "Reference", "Vref",
     {8: "VR", 4: "SGND"}, "pinout to verify against datasheet")
R("RCR15", "VR", "CR1", "52.3k", S, "CC amplifier")
R("RCR1B5", "CR1", "CCR", "487", S, "CC amplifier")
R("RCR25", "CCR", "SGND", "1k", S, "CC amplifier")
R("RCCIN5", "RTNS", "CCN", "10k", S, "CC amplifier")
R("RCCF5", "CCO", "CCF1", "390k", S, "CC amplifier")
C("CCCF5", "CCF1", "CCN", "390p", S, "CC amplifier")
part("U7", "LT1638", "Analog Devices LT1638CS8 (dual)", "SO8", S, "CC amplifier", "OpAmpDual",
     {1: "CCO", 2: "CCN", 3: "CCR", 4: "SGND", 5: "RTNS", 6: "IMN", 7: "IMO", 8: "VB"},
     "A = CC amplifier, B = current monitor")
R("RIM15", "IMN", "SGND", "1k", S, "Current monitor")
R("RIM25", "IMO", "IMN", "32.4k", S, "Current monitor")
R("RIF5", "IMO", "IF", "10k", S, "Current monitor")
C("CIF5", "IF", "SGND", "100n", S, "Current monitor")
R("ROR15", "VR", "ORF", "13.7k", S, "Overload flag")
R("ROR25", "ORF", "SGND", "10k", S, "Overload flag")
R("ROH5", "OLB", "ORF", "1.37M", S, "Overload flag")
part("U8", "LTC6702", "Analog Devices LTC6702 (dual comparator)", "SO8", S, "Overload flag", "CompDual",
     {3: "ORF", 2: "IF", 1: "OLB", 5: "KD", 6: "CCO", 7: "CCD", 8: "VB", 4: "SGND"},
     "A = overload flag, B = CC detect; dual pinout to verify")
R("RKD15", "K", "KD", "47k", S, "CC detect")
R("RKD25", "KD", "SGND", "1M", S, "CC detect")
R("RTA5", "VB", "TMR", "1.33M", S, "Fault timer")
D("DT25", "CCD", "T2", "1N4148W", S, "Fault timer")
R("RTB5", "T2", "TMR", "2.43M", S, "Fault timer")
part("Q4", "2N7002", "Nexperia 2N7002", "SOT23", S, "Fault timer", "NMOS_SOT23", {1: "OLB", 2: "TMR", 3: "SGND"},
     "timer reset to 0 V")
C("CT5", "TMR", "SGND", "10u", S, "Fault timer", "C1206")
part("U9", "LTC6702", "Analog Devices LTC6702 (dual comparator)", "SO8", S, "Fault timer", "CompDual",
     {3: "TMR", 2: "VR", 1: "TO", 5: "OVS", 6: "VR", 7: "OVO", 8: "VB", 4: "SGND"}, "A = timer, B = OVP")
D("DTL5", "TO", "TL", "1N4148W", S, "Fault timer")
R("RTLT5", "TL", "TMR", "10k", S, "Fault timer")
R("ROV15", "OUT1", "OVS", "112k", S, "OVP")
R("ROV25", "OVS", "SGND", "10k", S, "OVP")
R("ROVH5", "OVO", "OVS", "680k", S, "OVP")
D("DF15", "TO", "FL", "1N4148W", S, "Fault OR")
D("DF25", "OVO", "FL", "1N4148W", S, "Fault OR")
R("RFL5", "FL", "FLA", "2.2k", S, "Fault OR", note="drives the fault-opto LED (U3)")
R("RDK15", "OUT1", "DK1", "76.8k", S, "DC OK")
R("RDK1B5", "DK1", "DKS", "1.0k", S, "DC OK")
R("RDK25", "DKS", "SGND", "10k", S, "DC OK")
R("RDKH5", "DKC", "DKS", "1.96M", S, "DC OK")
R("RDD5", "DKC", "DKD", "430k", S, "DC OK")
C("CDD5", "DKD", "SGND", "100n", S, "DC OK")
D("DDD5", "DKD", "DKC", "1N4148W", S, "DC OK")
part("U10", "LTC6702", "Analog Devices LTC6702 (dual comparator)", "SO8", S, "DC OK", "CompDual",
     {3: "DKS", 2: "VR", 1: "DKC", 5: "DKD", 6: "VR", 7: "DOK", 8: "VB", 4: "SGND"}, "A = level, B = 10 ms delay")
R("RDOK5", "DOK", "SGND", "100k", S, "DC OK relay")
part("Q5", "2N7002", "Nexperia 2N7002", "SOT23", S, "DC OK relay", "NMOS_SOT23", {1: "DOK", 2: "RLY", 3: "SGND"},
     src="HW")
part("K1", "G5V-1 12V", "Omron G5V-1-DC12 (1 A 30 VDC contact)", "RELAY", S, "DC OK relay", "Relay",
     {1: "VB", 2: "RLY", 3: "DCOK_COM", 4: "DCOK_NO", 5: "DCOK_NC"}, "datasheet: DC OK relay contact", "HW")
D("DK5", "RLY", "VB", "1N4148W", S, "DC OK relay", src="HW")
part("J3", "DC OK", "MKDS 1,5/2-5,08", "TB2", S, "DC OK relay", "Conn2", {1: "DCOK_COM", 2: "DCOK_NO"},
     "relay contact, closed = OK", "HW")

# ============ Sheet 6: auxiliary (standby) supply - NOT simulated (doc 13 §4) ============
S = "6_Aux_Supply"
note_aux = "standby flyback per Power Integrations TinySwitch-4 reference design; not simulated (ideal 15/12 V in sims)"
part("U11", "TNY285DG", "Power Integrations TNY285DG (TinySwitch-4, pinout to verify)", "SO8", S, "Aux flyback", "TNY",
     {1: "BP", 2: "PGND", 3: "PGND", 4: "EN", 5: "TAUX_P", 7: "PGND", 8: "PGND"}, note_aux, "HW")
part("T2", "EE16 aux", "Custom EE16 flyback: 15 V primary-side + 12 V secondary windings (per reference design)",
     "TAUX", S, "Aux flyback", "Transformer_Aux",
     {1: "BUS", 2: "TAUX_P", 3: "AUXP_A", 4: "PGND", 5: "AUXS_A", 6: "SGND"}, note_aux, "HW")
C("CBP11", "BP", "PGND", "0.1u", S, "Aux flyback", src="HW")
D("DA11", "AUXP_A", "VCC", "UF4004", S, "Aux outputs", "DO201", "UF4004", src="HW")
part("C30", "47u 35V", "47 uF 35 V", "CP10", S, "Aux outputs", "CP", {1: "VCC", 2: "PGND"}, "VCC 15 V (L6599A, LT1248)", "HW")
D("DA12", "AUXS_A", "VB", "UF4004", S, "Aux outputs", "DO201", "UF4004", src="HW")
part("C31", "47u 25V", "47 uF 25 V", "CP10", S, "Aux outputs", "CP", {1: "VB", 2: "SGND"}, "VB 12 V (secondary)", "HW")
part("U12", "PC817", "Sharp PC817 (aux regulation)", "DIP4", S, "Aux outputs", "Opto",
     {1: "AUXLED", 2: "AUXFB", 3: "PGND", 4: "EN"}, note_aux, "HW")
R("RA1", "VB", "AUXLED", "1k", S, "Aux outputs", src="HW")
D("DZA1", "SGND", "AUXFB", "BZX84C11", S, "Aux outputs", "SOT23", "BZX84C11", sym="DZ_SOT23", src="HW")

# ---- simulation-only elements (excluded from hardware) ----
SIM_ONLY = {
    "B_T18b_brownout.net": "B1/Lsrc/Rline (AC source + line impedance), Bload (LLC load), Vcc PWL (ideal 15 V), "
                           "Bel/Bens/Bssd/Cel/Cens/Rel/Rens/Sen/SWEN (LT1248 ENABLE + LLC UVLO emulation), .ic/.meas",
    "C4_p0_full.net": "VBUS (bus source), RL/Bload (load), Riso (10 Meg solver ground), Vinj (FRA injection, 0 V), "
                      "Vbias VB / VVCC (ideal aux supplies), Vledc/SLED (opto-fault injection), Vscc/Ssc (short "
                      "injection), VTMP (temperature input of the thermal switch model), Cm1/Cm2 (ripple-measurement "
                      "capacitors of the datasheet test fixture), RDOK load, Rnc/Rnt/Rnm (1G pin terminations)",
}
