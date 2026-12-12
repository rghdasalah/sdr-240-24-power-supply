"""placement.py - hand placement of every part of the final design on one A0 sheet (grid unit = 2.54 mm).

PLACE[ref] = (x, y, rotation, mirror_y, text_mode). Centres are snapped automatically so pins land on the grid.
text_mode: R = fields right of a vertical part, L = left, A = above/below a horizontal part, B = below a box, T = above.
Power flows left -> right: AC input -> PFC -> LLC primary | isolation barrier | secondary -> 24 V output.
"""
SHEET_W, SHEET_H = 468, 331          # A0 landscape 1189 x 841 mm
BARRIER_X = 224                      # barrier line at x = 224.5 (between grid columns 224 and 225)
BARRIER_Y = (8, 262)

PLACE = {
    # ------------------------------------------------------------ 1  AC input / EMI / inrush / bridge
    "J1": (10.5, 36, 0, True, "B"),
    "F1": (20, 30, 90),
    "CX1": (28, 38, 0),
    "RDIS1": (36, 34, 0), "RDIS2": (36, 43, 0),
    "LCM1": (49, 38.5, 0, False, "B"),
    "CY1": (60, 34, 0), "CY2": (60, 44, 180),
    "NTC1": (69, 30, 90),
    "BR1": (80, 38.5, 0, False, "B"),
    "CIN1": (89, 42, 0),
    "RSENSE1": (95, 52, 180),
    "DBYP1": (104, 18, 270),
    # ------------------------------------------------------------ 2  PFC power stage
    "L1": (111, 30, 90),
    "Q1": (122.5, 40.5, 0, False, "B"),
    "D1": (133, 30, 270),
    "C1": (143, 40, 0),
    "RG1": (114, 55, 180),
    "RGPD1": (118, 50, 0),
    # ------------------------------------------------------------ 2  LT1248 controller
    "U1": (100, 95.5, 0, False, "B"),
    "DLS1": (53, 70, 180), "DLS2": (47, 70, 180),
    "RLS1": (50, 80, 0), "RLS2": (50, 91, 0), "CENA1": (56, 91, 0),
    "RMO1": (72, 72, 180), "RPB1": (79, 72, 180), "CPK1": (85, 77, 0),
    "RPA1": (91, 70, 270), "CREF1": (98, 77, 0),
    "CZ1": (78, 84, 270), "RF1": (87, 84, 270), "CP1": (82, 89, 270),
    "RISN1": (73, 92, 0),
    "RIAC1": (64, 85, 0), "CIAC1": (88, 105, 0),
    "ROVT1": (80, 111, 180), "ROVB1": (73, 109, 0),
    "RZ1": (97, 106, 90), "CF1": (104, 106, 90), "CPV1": (100.5, 111, 90), "DVAC1": (100.5, 116, 270),
    "RIN1": (113, 112, 270), "RTOP1": (112, 121, 180), "RBOT1": (120, 117, 0),
    "RSET1": (111, 103, 0), "CSS1": (117, 103, 0), "CSET1": (123, 103, 0), "CVCC1": (130, 103, 0),
    # ------------------------------------------------------------ 3  LLC half bridge + resonant tank
    "Q2": (164.5, 40.5, 0, False, "B"), "Q3": (164.5, 52.5, 0, False, "B"),
    "RGH2": (155, 40, 90), "RGL2": (155, 52, 90),
    "L2": (187, 45, 90),
    "T1": (224.5, 46, 0, False, "BW"),
    "CR1": (214, 55, 0),
    "CSN2": (207, 64, 0), "RSN2": (207, 72, 0), "DSN2": (201, 72, 0),
    "DSN1": (214, 70, 180), "RISF2": (214, 78, 0),
    # ------------------------------------------------------------ 3  L6599A controller
    "U2": (180, 92.5, 0, True, "B"),
    "CBOOT2": (169, 82, 0), "CVCC2": (166, 106, 0), "RPFS2": (172, 107, 180),
    "CSS2": (190, 81, 0), "RSS2": (196, 81, 180), "CDLY2": (202, 81, 0), "RDLY2": (208, 81, 0),
    "CF2": (209, 93, 0), "RFMN2": (193, 103, 0), "RFMX2": (201, 98, 90),
    "CISF2": (188, 112, 0), "RISD2": (194, 112, 0),
    "RLN4": (190, 124, 0), "CLN2": (196, 124, 0), "TS1": (202, 124, 0), "RTH2": (202, 133, 0),
    "RLN3": (210, 123, 180), "RLN2": (210, 131, 180), "RLN1": (210, 139, 180),
    "U3": (225, 100.5, 0, True, "BW"), "RFC2": (216, 94, 0), "DZFC2": (213, 105, 0),
    "U5": (225, 78.5, 0, True, "BW"),
    "CYISO1": (224, 135, 270, False, "AW"),
    # ------------------------------------------------------------ 4  secondary rectifier / output filter
    "D3": (236.5, 40, 0, False, "T"), "D4": (236.5, 52, 0, False, "B"),
    "C20": (249, 44, 0), "C21": (256, 44, 0), "C22": (263, 44, 0),
    "L3": (273, 36, 90),
    "C23": (285, 42, 0),
    "J2": (455.5, 40.5, 0, False, "B"),
    "RSH3": (446, 50, 0),
    # ------------------------------------------------------------ 4  output voltage feedback
    "RFBX3": (297, 49, 180),
    "RUP3": (297, 65, 0), "RV1": (297, 74, 0, False, "L"), "RLOW3": (297, 84, 0),
    "RLEAD3": (285, 65, 0), "CLEAD3": (285, 74, 0),
    "CSSF3": (308, 65, 0), "DSS3": (308, 74, 180), "RSS3": (314, 70, 0),
    "RLED3": (237, 70, 0), "RB3": (241, 82, 0),
    "U4": (262, 95.5, 0, False, "B"),
    "CP3": (250, 106, 0), "RZ3": (243, 101, 0), "CZ3": (243, 111, 0),
    "DCC3": (276, 91, 270),
    # ------------------------------------------------------------ 5  protection board
    "RRF5": (331, 79, 0), "U6": (331, 90.5, 270, False, "R"),
    "RCR15": (346, 71, 0), "RCR1B5": (346, 80, 0), "RCR25": (340, 86, 0),
    "U7": (360, 90.5, 0, False, "B"),
    "RCCIN5": (350, 101, 0), "RCCF5": (348, 110, 90), "CCCF5": (356, 110, 90),
    "RIM15": (371, 99, 0), "RIM25": (377, 82, 90), "RIF5": (383, 96, 90), "CIF5": (388, 101, 0),
    "U8": (410, 90.5, 0, False, "B"),
    "ROR15": (397, 74, 0), "ROR25": (397, 83, 0), "ROH5": (399, 101, 90),
    "RKD15": (422, 76, 0), "RKD25": (428, 84, 0),
    "U9": (380, 140.5, 0, False, "B"),
    "RTA5": (362, 126, 0), "DT25": (369, 119, 0), "RTB5": (369, 128, 0),
    "Q4": (360.5, 151.5, 0, False, "B"), "CT5": (370, 152, 0),
    "DTL5": (365, 162, 90), "RTLT5": (357, 164, 0),
    "ROV15": (397, 127, 0), "ROV25": (403, 136, 0), "ROVH5": (397, 148, 90),
    "DF15": (410, 158, 270), "DF25": (410, 152, 270), "RFL5": (421, 164, 0),
    "RDK15": (360, 172, 0), "RDK1B5": (360, 180, 0), "RDK25": (354, 188, 0),
    "RDKH5": (366, 201, 90), "RDD5": (391, 200, 90), "CDD5": (398, 205, 0), "DDD5": (391, 208, 90),
    "U10": (380, 190.5, 0, False, "B"),
    "RDOK5": (398, 192, 0), "Q5": (408.5, 195.5, 0, False, "B"),
    "K1": (432.5, 185, 0, False, "B"), "DK5": (420, 180, 0),
    "J3": (448.5, 184.5, 0, True, "B"),
    # ------------------------------------------------------------ 6  auxiliary standby supply
    "T2": (224.5, 220.5, 0, False, "BW"),
    "U11": (200.5, 222, 0, False, "B"),
    "CBP11": (192, 228, 0),
    "DA11": (213, 232, 90), "C30": (200, 240, 0),
    "DA12": (236.5, 219, 270), "C31": (245, 225, 0),
    "U12": (225, 242.5, 0, True, "BW"),
    "RA1": (239, 237, 0), "DZA1": (234, 249, 0),
}
# J3 must face the circuit (pins on the left): mirrored flag above is wrong for that, fix:
PLACE["J3"] = (448.5, 184.5, 0, False, "B")

SECTIONS = [
    ("1  AC INPUT - FUSE, EMI FILTER, INRUSH NTC, BRIDGE", 4, 8, 99, 59),
    ("2  BOOST PFC POWER STAGE (400 V BUS)", 100, 8, 150, 59),
    ("2  LT1248 PFC CONTROLLER", 44, 61, 150, 147),
    ("3  LLC HALF BRIDGE + RESONANT TANK", 151, 8, 222, 59),
    ("3  L6599A LLC CONTROLLER, CURRENT / LINE SENSE, OTP", 151, 61, 222, 147),
    ("4  SECONDARY RECTIFIER + OUTPUT FILTER -> 24 V", 227, 8, 463, 59),
    ("4  OUTPUT VOLTAGE FEEDBACK (LT1431 + OPTO U5)", 227, 61, 320, 147),
    ("5  SECONDARY PROTECTION BOARD: CC, OVERLOAD TIMER, OVP, DC OK", 322, 61, 463, 215),
    ("6  AUXILIARY STANDBY SUPPLY", 178, 200, 262, 260),
]

KEEPOUT = [
    (392, 300, 467, 330),        # title block
    (4, 266, 380, 328),          # notes / legend panel
]

FLAGS = {"PGND": (12, 286), "SGND": (30, 286)}

PRIORITY = {n: -1 for n in ("AC_L", "L", "N", "L1", "N1", "L2", "VRECT", "PFC_SW", "BUS", "SW", "A", "P", "S1", "S2",
                            "OUT1", "OUT", "RTNS")}

LABEL_NETS = ["AC_L", "L", "N", "L1", "N1", "L2", "PE", "XD", "VRECT", "RTN", "BUS", "PFC_SW", "GATE", "GTDR", "SW",
              "GH", "GL", "A", "P", "S1", "S2", "OUT1", "OUT", "RTNS", "VCC", "VB", "VR", "FBT", "REF", "K", "LA",
              "OPC", "DELAY", "FLA", "FC", "ISEN", "IS1", "SNS", "LINE", "ENA", "LS", "VSNS", "VAOUT", "OVPS", "IAC",
              "MOUT", "ISNS", "CAOUT", "PKLIM", "VREF", "VDIV", "CCO", "TMR", "OLB", "OVS", "OVO", "TO", "FL", "DKS",
              "DKC", "DOK", "RLY", "DCOK_COM", "DCOK_NO", "EN", "TAUX_P", "AUXP_A", "AUXS_A", "CSS", "RFMIN", "LN1",
              "LN2", "IF", "IMO", "IMN", "CCN", "CCR", "ORF", "KD", "CCD", "SS_SEC", "RADJ", "LD", "ZZ", "DKD", "DK1"]

NOTES = [
    "HOW TO READ THIS SHEET",
    "- Every connection is a drawn wire. Dots = junctions. Crossing wires without a dot are NOT connected.",
    "- Only the two ground nets use symbols:  PGND (primary ground, bar symbol)  and  SGND (secondary ground, triangle symbol).",
    "- PGND and SGND are different nets, isolated from each other; they meet only through the Y capacitor CYISO1 (2.2 nF Y1).",
    "- Small net-name labels on wires only name an already wired net (names = original design).",
    "- Red dash-dot line = primary / secondary isolation barrier (crossed only by T1, T2, opto U3, opto U5, opto U12, CYISO1).",
    "- Power flow (top row): AC IN -> F1 -> EMI filter -> NTC1 -> BR1 -> L1/Q1/D1 boost (BUS 400 V) -> Q2/Q3 half bridge -> L2 + CR1 + T1 -> D3/D4 -> C20-C23 + L3 -> J2 24 V.",
    "SOURCE",
    "- Derived 1:1 from the final hardware design Hardware/KiCad/SDR240 (six label-connected sheets, 167 parts): same parts, references,",
    "  values, footprints, MPNs and pin-to-net connectivity. See ../VERIFICATION_REPORT.md for the netlist comparison and ERC.",
]

TEXTS = [
    ("SDR-240-24  240 W / 24 V DIN-rail power supply - complete integrated schematic (one sheet, fully wired)", 6, 6.3, 3.5, True, "left"),
    ("PRIMARY SIDE (mains referenced, PGND)", 222, 7.0, 2.2, True, "right"),
    ("SECONDARY SIDE (SELV, SGND)", 227, 7.0, 2.2, True, "left"),
    ("ISOLATION BARRIER", 226, 258, 2.0, True, "left"),
    ("PGND  (primary ground)", 14, 283.6, 1.6, False, "left"),
    ("SGND  (secondary ground)", 32, 283.6, 1.6, False, "left"),
] + [(t, 6, 296 + i * 2.6, 1.9 if not t.startswith("-") and not t.startswith(" ") else 1.6,
      not t.startswith("-") and not t.startswith(" "), "left") for i, t in enumerate(NOTES)]

TITLE = ("SDR-240-24 - complete integrated schematic (single sheet, wired)", "SDR-240-24 academic project",
         "Electrically identical to Hardware/KiCad/SDR240 (final hardware design)",
         "Generated by Final_Integrated_KiCad_Schematic/_build/make_integrated.py")
