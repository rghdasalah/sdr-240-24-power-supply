# SDR-240-24 bill of materials (generated from `Hardware/parts.py`)

167 placed parts, 129 line items. 'simulated' = the part (or its model) is in the validated LTspice netlists; 'hardware addition' = needed on a real board but not simulated.

## AC input / EMI / bridge

| Qty | References | Value | Part | Footprint | Evidence | Notes |
|---|---|---|---|---|---|---|
| 1 | BR1 | GBU8J | Vishay GBU8J (8 A, 600 V, IFSM 200 A) | Diode_Bridge_Vishay_GBU | simulated | Phase B §1.1: replaces 4x RR2LAM6S (2 A, IFSM 50 A) |
| 1 | CIN1 | 0.47u 450V | Vishay MKP1848 0.47uF 450V | C_Rect_L18.0mm_W8.0mm_P15.00mm_FKS3_FKP3 | simulated |  |
| 1 | CX1 | 0.47u X2 | TDK B32922C3474K (X2 305VAC) | C_Rect_L18.0mm_W8.0mm_P15.00mm_FKS3_FKP3 | simulated |  |
| 2 | CY1 CY2 | 2.2n Y1 | Vishay VY1222M47Y5UQ63V0 | C_Disc_D12.0mm_W4.4mm_P7.75mm | simulated |  |
| 1 | DBYP1 | 1N5408 | 1N5408 (3 A, 1 kV, IFSM 200 A) | D_DO-201AD_P15.24mm_Horizontal | simulated | bulk pre-charge bypass; Phase B surge rating |
| 1 | F1 | T5AH 250V | Schurter 0034.3122 (5x20 T5A H) | Fuseholder_Cylinder-5x20mm_Schurter_0031_8201_Horizontal_Open | hardware addition (not simulated) | internal fuse [A: datasheet lists it, rating D] |
| 1 | J1 | AC IN | MKDS 1,5/3-5,08 | TerminalBlock_Phoenix_MKDS-1,5-3-5.08_1x03_P5.08mm_Horizontal | hardware addition (not simulated) | L / N / PE |
| 1 | LCM1 | 2x10mH | Wurth 7448031002 (2x10 mH, 2 A) | L_CMC_20x22 | simulated | common-mode choke, k = 0.99 |
| 1 | NTC1 | 5R | TDK B57237S0509M000 (S237, 5 ohm, 3.7 A) | RV_Disc_D12mm_W4.2mm_P7.5mm | simulated |  |
| 2 | RDIS1 RDIS2 | 510k | 510k 1% 1206 | R_1206_3216Metric | simulated | X-cap discharge, 2 x 510k = 1.02M (sim 1M) |
| 1 | RSENSE1 | 0.1 | Vishay WSL2512R1000FEA (0.1 ohm, 1 W) | R_2512_6332Metric | simulated | PFC current sense |

## PFC (LT1248)

| Qty | References | Value | Part | Footprint | Evidence | Notes |
|---|---|---|---|---|---|---|
| 1 | C1 | 180u 450V | Nichicon LGN2W181MELB30 (180 uF 450 V snap-in) | CP_Radial_D30.0mm_P10.00mm_SnapIn | simulated | bulk, sets hold-up 39 ms |
| 1 | CENA1 | 270n | 270n X7R 0805 | C_0805_2012Metric | simulated |  |
| 1 | CF1 | 1.5u | 1.5u X7R 1206 | C_1206_3216Metric | simulated |  |
| 3 | CIAC1 CPK1 CSET1 | 1n | 1n X7R 0805 | C_0805_2012Metric | simulated |  |
| 1 | CP1 | 150p | 150p X7R 0805 | C_0805_2012Metric | simulated |  |
| 1 | CPV1 | 150n | 150n X7R 0805 | C_0805_2012Metric | simulated |  |
| 1 | CREF1 | 100n | 100n X7R 0805 | C_0805_2012Metric | simulated |  |
| 1 | CSS1 | 0.1u | 0.1u X7R 0805 | C_0805_2012Metric | simulated |  |
| 1 | CVCC1 | 1u | 1u X7R 1206 | C_1206_3216Metric | simulated |  |
| 1 | CZ1 | 1.5n | 1.5n X7R 0805 | C_0805_2012Metric | simulated |  |
| 1 | D1 | RFUH10TF6S | ROHM RFUH10TF6S (600 V, 10 A) | TO-220F-2_Vertical | simulated | on heatsink HS1 |
| 2 | DLS1 DLS2 | S1M | S1M (1 A, 1 kV) | D_SMA | simulated |  |
| 1 | DVAC1 | 1N4148W | 1N4148W | D_SOD-123 | simulated | B1b anti-wind-up (adopted) |
| 1 | L1 | 700u | Custom: 700 uH, Isat >= 6 A, Kool Mu 77083 toroid | L_Toroid_33mm | simulated | winding spec in doc 13 §4 |
| 1 | Q1 | SPA11N60C3 | Infineon SPA11N60C3 (650 V, 11 A) | TO-220F-3_Vertical | simulated | on heatsink HS1 |
| 2 | RBOT1 ROVB1 | 19.1k | 19.1k 1% 0805 | R_0805_2012Metric | simulated |  |
| 1 | RF1 | 22k | 22k 1% 0805 | R_0805_2012Metric | simulated |  |
| 1 | RG1 | 10 | 10 1% 0805 | R_0805_2012Metric | simulated |  |
| 2 | RGPD1 RPA1 | 10k | 10k 1% 0805 | R_0805_2012Metric | simulated | gate pull-down (B2 emulation companion) |
| 3 | RIAC1 ROVT1 RTOP1 | 1M | 1M 1% 1206 | R_1206_3216Metric | simulated | 2x 499k 1206 in series for voltage rating; 3x 330k 1206 (+10k); 3x 330k 1206 (+10k) for 400 V rating |
| 1 | RIN1 | 20k | 20k 1% 0805 | R_0805_2012Metric | simulated |  |
| 2 | RISN1 RMO1 | 3k | 3k 1% 0805 | R_0805_2012Metric | simulated |  |
| 1 | RLS1 | 3M | 3M 1% 1206 | R_1206_3216Metric | simulated | 3x 1M 1206 in series |
| 1 | RLS2 | 116k | 116k 1% 0805 | R_0805_2012Metric | simulated |  |
| 1 | RPB1 | 866 | 866 1% 0805 | R_0805_2012Metric | simulated |  |
| 1 | RSET1 | 15k | 15k 1% 0805 | R_0805_2012Metric | simulated |  |
| 1 | RZ1 | 37.4k | 37.4k 1% 0805 | R_0805_2012Metric | simulated |  |
| 1 | U1 | LT1248 | Analog Devices LT1248CS (SO-16) | SOIC-16_3.9x9.9mm_P1.27mm | simulated |  |

## LLC primary (L6599A)

| Qty | References | Value | Part | Footprint | Evidence | Notes |
|---|---|---|---|---|---|---|
| 1 | CBOOT2 | 220n | 220n X7R 1206 | C_1206_3216Metric | simulated |  |
| 2 | CDLY2 CSS2 | 2.2u | 2.2u X7R 1206 | C_1206_3216Metric | simulated | 2.2 uF as simulated; 0.47u/0.22u did not cure the dead-short latch (doc 15 §4.6) |
| 1 | CF2 | 1n | 1n X7R 0805 | C_0805_2012Metric | simulated | timing capacitor (model parameter CFV = 1 nF) |
| 1 | CISF2 | 4.7n | 4.7n X7R 0805 | C_0805_2012Metric | simulated |  |
| 1 | CLN2 | 10n | 10n X7R 0805 | C_0805_2012Metric | simulated |  |
| 1 | CR1 | 39n 630V | KEMET R76QN3390SE00K (39 nF 630 V PP) | C_Rect_L26.5mm_W8.5mm_P22.50mm_MKS4 | simulated |  |
| 1 | CSN2 | 220p 1kV | 220 pF 1 kV C0G 1206 | C_1206_3216Metric | simulated |  |
| 1 | CVCC2 | 1u | 1u X7R 1206 | C_1206_3216Metric | hardware addition (not simulated) |  |
| 2 | DSN1 DSN2 | 1N4148W | 1N4148W | D_SOD-123 | simulated |  |
| 1 | DZFC2 | BZX84C4V7 | BZX84C4V7 (4.7 V) | SOT-23 | simulated | DELAY abs. max 5 V (sim 1N750) |
| 1 | L2 | 65u | Custom: 65 uH, Isat >= 12 A (doc 15 §4.1), PQ26/25 | L_PQ26 | simulated | discrete resonant inductor |
| 2 | Q2 Q3 | IPB65R420CFD | Infineon IPB65R420CFD (650 V, 8.7 A, D2PAK) | TO-263-2 | simulated | high side; low side |
| 1 | RDLY2 | 191k | 191k 1% 0805 | R_0805_2012Metric | simulated |  |
| 1 | RFC2 | 3.3k | 3.3k 1% 0805 | R_0805_2012Metric | simulated |  |
| 1 | RFMN2 | 6.04k | 6.04k 1% 0805 | R_0805_2012Metric | simulated |  |
| 1 | RFMX2 | 1.69k | 1.69k 1% 0805 | R_0805_2012Metric | simulated | burst point 130 kHz (G5) |
| 2 | RGH2 RGL2 | 2.2 | 2.2 1% 0805 | R_0805_2012Metric | simulated |  |
| 1 | RISD2 | 47k | 47k 1% 0805 | R_0805_2012Metric | simulated |  |
| 2 | RISF2 RTH2 | 1k | 1k 1% 0805 | R_0805_2012Metric | simulated |  |
| 3 | RLN1 RLN2 RLN3 | 2.05M | 2.05M 1% 1206 | R_1206_3216Metric | simulated |  |
| 1 | RLN4 | 25.5k | 25.5k 1% 0805 | R_0805_2012Metric | simulated |  |
| 1 | RPFS2 | 10k | 10k 1% 0805 | R_0805_2012Metric | simulated | PFC_STOP pull-up |
| 1 | RSN2 | 24.9 | 24.9 1% 0805 | R_0805_2012Metric | simulated |  |
| 1 | RSS2 | 2.32k | 2.32k 1% 0805 | R_0805_2012Metric | simulated |  |
| 1 | T1 | LLC 8:1:1 | Custom: PQ35/35, Lm 320 uH, n = 8, centre-tapped, TIW secondary (3 kVAC) | T_PQ35_LLC | simulated | winding spec doc 13 §4; secondary on sheet 4 |
| 1 | TS1 | 95C NO | Bimetal KSD301 95 C normally open (on heatsink HS2) | PinHeader_1x02_P2.54mm_Vertical | simulated | OTP: pulls LINE low (not latched) |
| 1 | U2 | L6599A | ST L6599ATD (SO-16) | SOIC-16_3.9x9.9mm_P1.27mm | simulated | DIS (pin 8) tied to GND: not used |
| 1 | U3 | PC817 | Sharp PC817 (fault opto) | DIP-4_W7.62mm | simulated | secondary fault -> DELAY (hiccup) |

## LLC secondary / output / feedback

| Qty | References | Value | Part | Footprint | Evidence | Notes |
|---|---|---|---|---|---|---|
| 3 | C20 C21 C22 | 1000u 35V | Panasonic EEU-FR1V102 (1000 uF 35 V low-ESR) | CP_Radial_D12.5mm_P5.00mm | simulated | 3x = 3000 uF (Co1) |
| 1 | C23 | 470u 35V | Panasonic EEU-FR1V471 (470 uF 35 V) | CP_Radial_D10.0mm_P5.00mm | simulated |  |
| 1 | CLEAD3 | 220p | 220p X7R 0805 | C_0805_2012Metric | simulated |  |
| 1 | CP3 | 22p | 22p X7R 0805 | C_0805_2012Metric | simulated |  |
| 1 | CSSF3 | 0.33u | 0.33u X7R 1206 | C_1206_3216Metric | simulated |  |
| 1 | CYISO1 | 2.2n Y1 | Vishay VY1222M47Y5UQ63V0 | C_Disc_D12.0mm_W4.4mm_P7.75mm | simulated | isolation Y-cap (L-S4-1) |
| 1 | CZ3 | 3.3n | 3.3n X7R 0805 | C_0805_2012Metric | simulated |  |
| 2 | D3 D4 | RB238NS100 | ROHM RB238NS100 (100 V Schottky) | TO-263-2 | simulated | on heatsink HS3 |
| 2 | DCC3 DSS3 | 1N4148W | 1N4148W | D_SOD-123 | simulated | CC OR-diode into the TL431 cathode |
| 1 | J2 | OUTPUT | MKDS 1,5/4-5,08 | TerminalBlock_Phoenix_MKDS-1,5-4-5.08_1x04_P5.08mm_Horizontal | hardware addition (not simulated) | +V +V -V -V |
| 1 | L3 | 1u | Wurth 7447709001 (1 uH, 15 A class) | L_Drum_10mm | simulated |  |
| 1 | RB3 | 1.65k | 1.65k 1% 0805 | R_0805_2012Metric | simulated |  |
| 1 | RFBX3 | 0 | 0 1% 0805 | R_0805_2012Metric | simulated | 0 ohm link = loop-injection point (sim Vinj) |
| 2 | RLEAD3 RLOW3 | 10k | 10k 1% 0805 | R_0805_2012Metric | simulated |  |
| 1 | RLED3 | 4.53k | 4.53k 1% 0805 | R_0805_2012Metric | simulated |  |
| 1 | RSH3 | 3m | Vishay WSLP2512R0030FEA (3 mohm, 3 W) | R_2512_6332Metric | simulated | current shunt (CC and monitor) |
| 1 | RSS3 | 1M | 1M 1% 0805 | R_0805_2012Metric | simulated |  |
| 1 | RUP3 | 82k | 82k 1% 0805 | R_0805_2012Metric | simulated | 82k + RV1 20k: 24-28 V adjust (R6) |
| 1 | RV1 | 20k | Bourns 3296W-1-203LF | Potentiometer_Bourns_3296W_Vertical | hardware addition (not simulated) | V adj; sim: Rup 86k (24 V) / 102k (28 V) |
| 1 | RZ3 | 120k | 120k 1% 0805 | R_0805_2012Metric | simulated |  |
| 1 | U4 | LT1431 | Analog Devices LT1431CS8 | SOIC-8_3.9x4.9mm_P1.27mm | simulated | pinout to verify against datasheet (generated from model node order) |
| 1 | U5 | PC817 | Sharp PC817 (feedback opto) | DIP-4_W7.62mm | simulated | collector to L6599A STBY / RFmax |

## Secondary protection board

| Qty | References | Value | Part | Footprint | Evidence | Notes |
|---|---|---|---|---|---|---|
| 1 | CCCF5 | 390p | 390p X7R 0805 | C_0805_2012Metric | simulated |  |
| 2 | CDD5 CIF5 | 100n | 100n X7R 0805 | C_0805_2012Metric | simulated |  |
| 1 | CT5 | 10u | 10u X7R 1206 | C_1206_3216Metric | simulated |  |
| 6 | DDD5 DF15 DF25 DK5 DT25 DTL5 | 1N4148W | 1N4148W | D_SOD-123 | simulated |  |
| 1 | J3 | DC OK | MKDS 1,5/2-5,08 | TerminalBlock_Phoenix_MKDS-1,5-2-5.08_1x02_P5.08mm_Horizontal | hardware addition (not simulated) | relay contact, closed = OK |
| 1 | K1 | G5V-1 12V | Omron G5V-1-DC12 (1 A 30 VDC contact) | Relay_SPDT_Omron_G5V-1 | hardware addition (not simulated) | datasheet: DC OK relay contact |
| 2 | Q4 Q5 | 2N7002 | Nexperia 2N7002 | SOT-23 | simulated | timer reset to 0 V |
| 1 | RCCF5 | 390k | 390k 1% 0805 | R_0805_2012Metric | simulated |  |
| 6 | RCCIN5 RDK25 RIF5 ROR25 ROV25 RTLT5 | 10k | 10k 1% 0805 | R_0805_2012Metric | simulated |  |
| 1 | RCR15 | 52.3k | 52.3k 1% 0805 | R_0805_2012Metric | simulated |  |
| 2 | RCR25 RIM15 | 1k | 1k 1% 0805 | R_0805_2012Metric | simulated |  |
| 1 | RCR1B5 | 487 | 487 1% 0805 | R_0805_2012Metric | simulated |  |
| 1 | RDD5 | 430k | 430k 1% 0805 | R_0805_2012Metric | simulated |  |
| 1 | RDK15 | 76.8k | 76.8k 1% 0805 | R_0805_2012Metric | simulated |  |
| 1 | RDK1B5 | 1.0k | 1.0k 1% 0805 | R_0805_2012Metric | simulated |  |
| 1 | RDKH5 | 1.96M | 1.96M 1% 0805 | R_0805_2012Metric | simulated |  |
| 1 | RDOK5 | 100k | 100k 1% 0805 | R_0805_2012Metric | simulated |  |
| 1 | RFL5 | 2.2k | 2.2k 1% 0805 | R_0805_2012Metric | simulated | drives the fault-opto LED (U3) |
| 1 | RIM25 | 32.4k | 32.4k 1% 0805 | R_0805_2012Metric | simulated |  |
| 1 | RKD15 | 47k | 47k 1% 0805 | R_0805_2012Metric | simulated |  |
| 1 | RKD25 | 1M | 1M 1% 0805 | R_0805_2012Metric | simulated |  |
| 1 | ROH5 | 1.37M | 1.37M 1% 0805 | R_0805_2012Metric | simulated |  |
| 1 | ROR15 | 13.7k | 13.7k 1% 0805 | R_0805_2012Metric | simulated |  |
| 1 | ROV15 | 112k | 112k 1% 0805 | R_0805_2012Metric | simulated |  |
| 1 | ROVH5 | 680k | 680k 1% 0805 | R_0805_2012Metric | simulated |  |
| 1 | RRF5 | 22k | 22k 1% 0805 | R_0805_2012Metric | simulated |  |
| 1 | RTA5 | 1.33M | 1.33M 1% 0805 | R_0805_2012Metric | simulated |  |
| 1 | RTB5 | 2.43M | 2.43M 1% 0805 | R_0805_2012Metric | simulated |  |
| 1 | U6 | LT1004-2.5 | Analog Devices LT1004CS8-2.5 | SOIC-8_3.9x4.9mm_P1.27mm | simulated | pinout to verify against datasheet |
| 1 | U7 | LT1638 | Analog Devices LT1638CS8 (dual) | SOIC-8_3.9x4.9mm_P1.27mm | simulated | A = CC amplifier, B = current monitor |
| 3 | U8 U9 U10 | LTC6702 | Analog Devices LTC6702 (dual comparator) | SOIC-8_3.9x4.9mm_P1.27mm | simulated | A = level, B = 10 ms delay; A = overload flag, B = CC detect; dual pinout to verify; A = timer, B = OVP |

## Auxiliary supply (not simulated)

| Qty | References | Value | Part | Footprint | Evidence | Notes |
|---|---|---|---|---|---|---|
| 1 | C30 | 47u 35V | 47 uF 35 V | CP_Radial_D10.0mm_P5.00mm | hardware addition (not simulated) | VCC 15 V (L6599A, LT1248) |
| 1 | C31 | 47u 25V | 47 uF 25 V | CP_Radial_D10.0mm_P5.00mm | hardware addition (not simulated) | VB 12 V (secondary) |
| 1 | CBP11 | 0.1u | 0.1u X7R 0805 | C_0805_2012Metric | hardware addition (not simulated) |  |
| 2 | DA11 DA12 | UF4004 | UF4004 | D_DO-201AD_P15.24mm_Horizontal | hardware addition (not simulated) |  |
| 1 | DZA1 | BZX84C11 | BZX84C11 | SOT-23 | hardware addition (not simulated) |  |
| 1 | RA1 | 1k | 1k 1% 0805 | R_0805_2012Metric | hardware addition (not simulated) |  |
| 1 | T2 | EE16 aux | Custom EE16 flyback: 15 V primary-side + 12 V secondary windings (per reference design) | T_EE16_AUX | hardware addition (not simulated) | standby flyback per Power Integrations TinySwitch-4 reference design; not simulated (ideal 15/12 V in sims) |
| 1 | U11 | TNY285DG | Power Integrations TNY285DG (TinySwitch-4, pinout to verify) | SOIC-8_3.9x4.9mm_P1.27mm | hardware addition (not simulated) | standby flyback per Power Integrations TinySwitch-4 reference design; not simulated (ideal 15/12 V in sims) |
| 1 | U12 | PC817 | Sharp PC817 (aux regulation) | DIP-4_W7.62mm | hardware addition (not simulated) | standby flyback per Power Integrations TinySwitch-4 reference design; not simulated (ideal 15/12 V in sims) |

## Simulation-only elements (not in the BOM)

- `B_T18b_brownout.net`: B1/Lsrc/Rline (AC source + line impedance), Bload (LLC load), Vcc PWL (ideal 15 V), Bel/Bens/Bssd/Cel/Cens/Rel/Rens/Sen/SWEN (LT1248 ENABLE + LLC UVLO emulation), .ic/.meas
- `C4_p0_full.net`: VBUS (bus source), RL/Bload (load), Riso (10 Meg solver ground), Vinj (FRA injection, 0 V), Vbias VB / VVCC (ideal aux supplies), Vledc/SLED (opto-fault injection), Vscc/Ssc (short injection), VTMP (temperature input of the thermal switch model), Cm1/Cm2 (ripple-measurement capacitors of the datasheet test fixture), RDOK load, Rnc/Rnt/Rnm (1G pin terminations)

## Not yet specified to part-number level

- Custom magnetics (L1 PFC choke, L2 resonant inductor, T1 LLC transformer, T2 aux transformer, LCM1 if not catalog): electrical specs given; winding specs are future work.
- Heatsinks HS1 (PFC: Q1, D1), HS2 (LLC: Q2, Q3), HS3 (D3, D4): sized from the loss budget (doc 07); mechanical parts, shown in the 3D model.
