# D5_p0_smoke — Integrated final design, 2 ms smoke

- **Status:** FINAL   |   **Phase 1 package folder:** 01
- **Netlist (original):** `Simulation/S4_System/D/D5_p0_smoke.net`
- **Log (original, from the recorded run):** `Simulation/S4_System/D/D5_p0_smoke.log` — elapsed 1.0 min, 0 warning lines
- **RAW waveform file:** `Simulation/S4_System/D/D5_p0_smoke.raw` (40 MB)

Extracted read-only from the original files. Text is verbatim (continuation lines joined); `.ic`/`.nodeset` lines may be long.

## Header comments
```
* Phase D rev 5 (pre-charged, merged solved operating points + Gmin stepping) integrated bench p0_smoke: FINAL PFC (doc 14) + FINAL L6599A LLC + protection board (doc 15)
* 230 VAC / 50 Hz, full load RL 2.4 Ohm (10 A), pre-charged start (bus 400 V, output 24 V, L6599A soft start)
* assembled by Simulation/S4_System/D/build_D.py; node 0 = bus minus (PGND), NEUT = line neutral / PE
* C4_secprot.sub sha256 62d02b1d5b12dd09
* ---- PFC + front end (final Phase B design) ----
```
## Includes / libraries (dependencies)
```
.include C:/Users/pc/Desktop/SDR-240-24-Project/Simulation/Models/SDR240_models.lib
.lib LT1248.sub
.lib C:\Users\pc\AppData\Local\LTspice\lib\cmp\standard.dio
.lib C:\Users\pc\AppData\Local\LTspice\lib\cmp\standard.mos
.lib C:/Users/pc/AppData/Local/LTspice/lib/sub/LT1431.sub
.lib C:/Users/pc/AppData/Local/LTspice/lib/sub/PC817.sub
.include C:/Users/pc/Desktop/SDR-240-24-Project/Simulation/S4_System/D/bias/merged.nodeset
.include C:/Users/pc/Desktop/SDR-240-24-Project/Simulation/Models/L6599A_macro.sub
.lib LTC.lib
.lib LTC3.lib
.include C:/Users/pc/Desktop/SDR-240-24-Project/Simulation/S3_LLC/C/C4_secprot.sub
```
Subcircuits / models instantiated (X lines): C4SEC, GND)PKlim)CAout)Isense)Mout)Iac)VAout)OVP)Ref)Enable)Vsense)Rset)SSP)Cset)Vcc)GTDR, L6599A, LT1431, PC817, a)b)T

## Sources and loads (V, B, I elements and load elements)
```
B1 SRC NEUT V=Vline(time)
Vcc VCCP 0 PWL(0 0 {tcc+1u} 0 {tcc+11u} 18)
Bens ENSN 0 V=if(V(ENA,0)>2.6, 1, if(V(ENA,0)<2.2, 0, V(ENS,0)>0.5))
Bssd SSP 0 I=V(SSP,0)/100*(1-limit(V(ENS,0),0,1))
RL OUT RTNS {RL}
Vinj FBT OUT1 0
Vbias VB SGND 12
Vledc LEDC SGND 1
Vscc SCC SGND 0
Ssc OUT RTNS SCC SGND SWSC
VVCC VCC 0 15
RLN1 BUS LN1 2.05Meg
RLN2 LN1 LN2 2.05Meg
RLN3 LN2 LINE 2.05Meg
RLN4 LINE 0 25.5k
VTMP TMP 0 25
Bload OUT RTNS I=V(OUT,RTNS)*{GLOAD}
```
## Simulation directives (.tran, .param, .ic, .options, .step, .save, .meas, .four ...)
```
.param Vpk=Vrms*sqrt(2)
.func Vline(t) Vpk*sin(2*pi*fline*t)*limit((t-ton)/1e-6,0,1)
.param case=2
.param Vrms=table(case,1,115,2,230,3,88,4,264) fline=table(case,1,60,2,50,3,60,4,50) Pload=table(case,1,250,2,250,3,225,4,250)
.param VA0=table(case,1,5.6,2,3.5,3,6.6,4,3.2)
.param T0=table(case,1,126,2,85,3,138,4,78)
.param Rline=0.05 Lline=20e-6 ton=0 tload=0 Vmin=200 tcc=0 kstep=1 tstep=1
.param fsw=100k
.param Vb=400 RL=2.4 Td=2.5e-07 tr=2e-08 T=1/fsw ton_llc=T/2-Td-tr
.param Vo0=24
.param GLOAD=0
.param TST=0.05 TW=0.01
.param TSC=1
.param N=0 tstop=2m tm1=1m tm0=0
.options plotwinsize=0
.options solver=alt
.ic V(BUS)=400 V(VRECT)=0 V(RTN)=0 V(VAOUT)={VA0} V(VAZ)={VA0} V(VSNS)=7.5 V(VDIV)=7.5 V(SSP)=15 V(T_NTC)={T0} V(ENS)=1 V(ENA)=7.706 V(SW)={Vb/2} V(A)={Vb/2} V(P)={Vb/2} V(OUT1)=24 V(OUT)=24 V(FBT)=24 V(SGND)=0 V(RTNS)=0 V(SS)=0 V(K)=7.25 V(CSS)=0
.save V(L) V(NEUT) I(Lsrc) V(BUS) V(VAOUT) V(OUT) V(OUT1) V(SGND) V(RTNS) V(K) V(CSS) V(ISEN) V(LINE) V(DELAY) V(FLA) V(DOK) V(xu1:fsw) V(xu1:bur) V(xu1:lat) V(xu1:dst) I(Lr) Id(Q1) I(Lboost) I(Vcc) I(VVCC) I(Vbias) V(VCCP) V(VCC) V(PFC_SW) V(SW) V(S1) V(S2) V(P) V(VREF) V(SSP) V(OVPS)
.meas TRAN Pin AVG V(L,NEUT)*I(Lsrc) FROM {tm1} TO {tstop}
.meas TRAN Vin_rms RMS V(L,NEUT) FROM {tm1} TO {tstop}
.meas TRAN Iin_rms RMS I(Lsrc) FROM {tm1} TO {tstop}
.meas TRAN PF PARAM Pin/(Vin_rms*Iin_rms)
.meas TRAN Iin_pk MAX abs(I(Lsrc)) FROM {tm1} TO {tstop}
.meas TRAN Vbus_avg AVG V(BUS) FROM {tm1} TO {tstop}
.meas TRAN Vbus_avg0 AVG V(BUS) FROM {tm0} TO {tm1}
.meas TRAN Vbus_max MAX V(BUS) FROM {tm1} TO {tstop}
.meas TRAN Vbus_min MIN V(BUS) FROM {tm1} TO {tstop}
.meas TRAN Vbus_max_all MAX V(BUS) FROM 0 TO {tstop}
.meas TRAN VA_avg AVG V(VAOUT) FROM {tm1} TO {tstop}
.meas TRAN Vo AVG V(OUT)-V(SGND) FROM {tm1} TO {tstop}
.meas TRAN Vo_avg0 AVG V(OUT)-V(SGND) FROM {tm0} TO {tm1}
.meas TRAN Vo_pp PP V(OUT)-V(SGND) FROM {tm1} TO {tstop}
.meas TRAN Vo_max MAX V(OUT)-V(SGND) FROM {tm1} TO {tstop}
.meas TRAN Vo_min MIN V(OUT)-V(SGND) FROM {tm1} TO {tstop}
.meas TRAN Io AVG (V(OUT)-V(RTNS))/RL FROM {tm1} TO {tstop}
.meas TRAN Po AVG (V(OUT)-V(RTNS))*(V(OUT)-V(RTNS))/RL FROM {tm1} TO {tstop}
.meas TRAN Pllc AVG V(BUS)*Id(Q1) FROM {tm1} TO {tstop}
.meas TRAN eta PARAM Po/Pin
.meas TRAN eta_llc PARAM Po/Pllc
.meas TRAN eta_fe_pfc PARAM Pllc/Pin
.meas TRAN fsw AVG V(xu1:fsw) FROM {tm1} TO {tstop}
.meas TRAN fsw_min MIN V(xu1:fsw) FROM {tm1} TO {tstop}
.meas TRAN fsw_max MAX V(xu1:fsw) FROM {tm1} TO {tstop}
.meas TRAN bur_max MAX V(xu1:bur) FROM {tm1} TO {tstop}
.meas TRAN ilr_pk MAX abs(I(Lr)) FROM {tm1} TO {tstop}
.meas TRAN visen_max MAX V(ISEN) FROM {tm1} TO {tstop}
.meas TRAN vline_min MIN V(LINE) FROM {tm1} TO {tstop}
.meas TRAN lat_max MAX V(xu1:lat) FROM 0 TO {tstop}
.meas TRAN dst_max MAX V(xu1:dst) FROM 0 TO {tstop}
.meas TRAN vdelay_max MAX V(DELAY) FROM 0 TO {tstop}
.meas TRAN fla_max MAX V(FLA)-V(SGND) FROM {tm1} TO {tstop}
.meas TRAN dok_min MIN V(DOK)-V(SGND) FROM {tm1} TO {tstop}
.meas TRAN P_vcc_pfc AVG -V(VCCP)*I(Vcc) FROM {tm1} TO {tstop}
.meas TRAN P_vcc_llc AVG -V(VCC)*I(VVCC) FROM {tm1} TO {tstop}
.meas TRAN P_vb_sec AVG -12*I(Vbias) FROM {tm1} TO {tstop}
.meas TRAN vsgnd_pp PP V(SGND) FROM {tm1} TO {tstop}
.four {fline} 40 2 I(Lsrc)
.meas TRAN t_bus380 WHEN V(BUS)=380 RISE=1
.meas TRAN t_reg WHEN V(OUT,SGND)=23.76 RISE=1
.meas TRAN vo_peak_all MAX V(OUT,SGND)
.meas TRAN vds_pfc_max MAX V(PFC_SW)
.meas TRAN vds_llc_hi_max MAX V(BUS,SW) FROM {tm1} TO {tstop}
.meas TRAN vds_llc_lo_max MAX V(SW) FROM {tm1} TO {tstop}
.meas TRAN vr_d1_max MAX V(OUT1,S1) FROM {tm1} TO {tstop}
.meas TRAN vr_d2_max MAX V(OUT1,S2) FROM {tm1} TO {tstop}
.meas TRAN vcr_pp PP V(P) FROM {tm1} TO {tstop}
.meas TRAN vds_pfc_max_w MAX V(PFC_SW) FROM {tm1} TO {tstop}
.meas TRAN vref_min MIN V(VREF) FROM {tm1} TO {tstop}
.tran 0 {tstop} 0 40n
```
## Recorded .meas results (from the log)
```
pin: AVG(V(L,NEUT)*I(Lsrc))=97.3364796309 FROM 0.001 TO 0.002
vin_rms: RMS(V(L,NEUT))=149.332685066 FROM 0.001 TO 0.002
iin_rms: RMS(I(Lsrc))=0.674213298551 FROM 0.001 TO 0.002
pf: Pin/(Vin_rms*Iin_rms)=0.966770626151
iin_pk: MAX(abs(I(Lsrc)))=1.0590480566 FROM 0.001 TO 0.002
vbus_avg: AVG(V(BUS))=399.730002376 FROM 0.001 TO 0.002
vbus_avg0: AVG(V(BUS))=399.96479897 FROM 0 TO 0.001
vbus_max: MAX(V(BUS))=400.692565918 FROM 0.001 TO 0.002
vbus_min: MIN(V(BUS))=396.217346191 FROM 0.001 TO 0.002
vbus_max_all: MAX(V(BUS))=400.692565918 FROM 0 TO 0.002
va_avg: AVG(V(VAOUT))=3.50037457459 FROM 0.001 TO 0.002
vo: AVG(V(OUT)-V(SGND))=20.6334418372 FROM 0.001 TO 0.002
vo_avg0: AVG(V(OUT)-V(SGND))=22.5878432076 FROM 0 TO 0.001
vo_pp: PP(V(OUT)-V(SGND))=1.14318725912 FROM 0.001 TO 0.002
vo_max: MAX(V(OUT)-V(SGND))=21.3450801113 FROM 0.001 TO 0.002
vo_min: MIN(V(OUT)-V(SGND))=20.2018928522 FROM 0.001 TO 0.002
io: AVG((V(OUT)-V(RTNS))/RL)=8.58653426424 FROM 0.001 TO 0.002
po: AVG((V(OUT)-V(RTNS))*(V(OUT)-V(RTNS))/RL)=176.994586611 FROM 0.001 TO 0.002
pllc: AVG(V(BUS)*Id(Q1))=94.6541293654 FROM 0.001 TO 0.002
eta: Po/Pin=1.81837875462
eta_llc: Po/Pllc=1.86990876993
eta_fe_pfc: Pllc/Pin=0.972442497657
fsw: AVG(V(xu1:fsw))=162.45876324 FROM 0.001 TO 0.002
fsw_min: MIN(V(xu1:fsw))=152.288955688 FROM 0.001 TO 0.002
fsw_max: MAX(V(xu1:fsw))=173.323686487 FROM 0.001 TO 0.002
bur_max: MAX(V(xu1:bur))=0 FROM 0.001 TO 0.002
ilr_pk: MAX(abs(I(Lr)))=1.81358230114 FROM 0.001 TO 0.002
visen_max: MAX(V(ISEN))=0.00281829549931 FROM 0.001 TO 0.002
vline_min: MIN(V(LINE))=1.65035510063 FROM 0.001 TO 0.002
lat_max: MAX(V(xu1:lat))=0 FROM 0 TO 0.002
dst_max: MAX(V(xu1:dst))=0 FROM 0 TO 0.002
vdelay_max: MAX(V(DELAY))=2.67032032752e-06 FROM 0 TO 0.002
fla_max: MAX(V(FLA)-V(SGND))=3.87324247017e-06 FROM 0.001 TO 0.002
dok_min: MIN(V(DOK)-V(SGND))=3.24115188355e-07 FROM 0.001 TO 0.002
p_vcc_pfc: AVG(-V(VCCP)*I(Vcc))=0.174664920244 FROM 0.001 TO 0.002
p_vcc_llc: AVG(-V(VCC)*I(VVCC))=0.0999994148224 FROM 0.001 TO 0.002
p_vb_sec: AVG(-12*I(Vbias))=0.0175104943217 FROM 0.001 TO 0.002
vsgnd_pp: PP(V(SGND))=1.74825996869e-10 FROM 0.001 TO 0.002
Measurement "t_bus380" FAIL'ed
t_reg: V(OUT,SGND)=23.76 AT 5.37674842412e-05
vo_peak_all: MAX(V(OUT,SGND))=24 FROM 0 TO 0.002
vds_pfc_max: MAX(V(PFC_SW))=401.965332031 FROM 0 TO 0.002
vds_llc_hi_max: MAX(V(BUS,SW))=400.92410171 FROM 0.001 TO 0.002
vds_llc_lo_max: MAX(V(SW))=401.401519775 FROM 0.001 TO 0.002
vr_d1_max: MAX(V(OUT1,S1))=44.1068515778 FROM 0.001 TO 0.002
vr_d2_max: MAX(V(OUT1,S2))=44.0471630096 FROM 0.001 TO 0.002
vcr_pp: PP(V(P))=84.5343322754 FROM 0.001 TO 0.002
vds_pfc_max_w: MAX(V(PFC_SW))=401.965332031 FROM 0.001 TO 0.002
vref_min: MIN(V(VREF))=7.49262809753 FROM 0.001 TO 0.002
```
