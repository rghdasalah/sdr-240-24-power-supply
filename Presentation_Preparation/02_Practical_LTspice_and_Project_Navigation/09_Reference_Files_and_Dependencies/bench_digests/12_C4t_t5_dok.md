# C4t_t5_dok — Protection timing: DC OK

- **Status:** FINAL   |   **Phase 1 package folder:** 12
- **Netlist (original):** `Simulation/S3_LLC/C/C4t_t5_dok.net`
- **Log (original, from the recorded run):** `Simulation/S3_LLC/C/C4t_t5_dok.log` — elapsed 0.1 min, 0 warning lines
- **RAW waveform file:** `Simulation/S3_LLC/C/C4t_t5_dok.raw` (3 MB)

Extracted read-only from the original files. Text is verbatim (continuation lines joined); `.ic`/`.nodeset` lines may be long.

## Header comments
```
* C4t timing bench t5_dok: DC OK 0.90/0.92 and 10 ms close delay; ripple near 22 V (G2)
```
## Includes / libraries (dependencies)
```
.lib C:/Users/pc/AppData/Local/LTspice/lib/cmp/standard.dio
.lib C:/Users/pc/AppData/Local/LTspice/lib/cmp/standard.mos
.lib C:/Users/pc/AppData/Local/LTspice/lib/sub/PC817.sub
.lib LTC.lib
.lib LTC3.lib
.include C:/Users/pc/Desktop/SDR-240-24-Project/Simulation/Models/L6599A_macro.sub
.include C:/Users/pc/Desktop/SDR-240-24-Project/Simulation/S3_LLC/C/C4_secprot.sub
```
Subcircuits / models instantiated (X lines): C4SEC, L6599A, PC817

## Sources and loads (V, B, I elements and load elements)
```
VVCC VCC 0 15
VLIN LINE 0 2.5
VSG SGND 0 0
VB VB SGND 12
VKS KS SGND 6.8
VRTN RTNS SGND 0
VOB OB SGND PWL(0 24 0.05 24 0.15 20 0.2 20 0.3 24 0.35 24 0.36 22.0)
BO1 OUT1 SGND V=V(OB)+if(time>0.36, 0.5*sin(2*pi*100*time), 0)
```
## Simulation directives (.tran, .param, .ic, .options, .step, .save, .meas, .four ...)
```
.options plotwinsize=0 solver=alt
.save V(DELAY) V(CSS) V(xu1:run) V(xu1:dst) V(xu1:dfx) V(RTNS) V(OUT1) V(K) V(CCO) V(FLA) V(FC) V(DOK) V(xs:if) V(xs:olb) V(xs:ccd) V(xs:tmr) V(xs:to) V(xs:ovo) V(xs:ovs) V(xs:dkc) V(xs:dkd) V(xs:vr) I(RFC)
.meas TRAN vref AVG V(xs:vr) FROM 0.01 TO 0.1
.meas TRAN t_stop1 WHEN V(xu1:dst)=0.5 RISE=1
.meas TRAN t_run1 WHEN V(xu1:dst)=0.5 FALL=1
.meas TRAN t_stop2 WHEN V(xu1:dst)=0.5 RISE=2
.meas TRAN t_run2 WHEN V(xu1:dst)=0.5 FALL=2
.meas TRAN vdel_max MAX V(DELAY)
.meas TRAN vfc_max MAX V(FC)
.meas TRAN dok_rip_max MAX V(DOK) FROM 0.38 TO 0.5
.meas TRAN dkc_rip_max MAX V(xs:dkc) FROM 0.38 TO 0.5
.meas TRAN dkc_rip_min MIN V(xs:dkc) FROM 0.38 TO 0.5
.meas TRAN dkd_rip_max MAX V(xs:dkd) FROM 0.38 TO 0.5
.meas TRAN v_open FIND V(OUT1) WHEN V(xs:dkc)=6 FALL=1 TD=0.05
.meas TRAN v_close FIND V(OUT1) WHEN V(xs:dkc)=6 RISE=1 TD=0.05
.meas TRAN t_close_c WHEN V(xs:dkc)=6 RISE=1 TD=0.05
.meas TRAN t_close_o WHEN V(DOK)=6 RISE=1 TD=0.05
.meas TRAN d_close PARAM t_close_o-t_close_c
.meas TRAN t_open_c WHEN V(xs:dkc)=6 FALL=1 TD=0.05
.meas TRAN t_open_o WHEN V(DOK)=6 FALL=1 TD=0.05
.meas TRAN d_open PARAM t_open_o-t_open_c
.tran 0 0.5 0 20u uic
```
## Recorded .meas results (from the log)
```
vref: AVG(V(xs:vr))=2.50016069412 FROM 0.01 TO 0.1
Measurement "t_stop1" FAIL'ed
Measurement "t_run1" FAIL'ed
Measurement "t_stop2" FAIL'ed
Measurement "t_run2" FAIL'ed
vdel_max: MAX(V(DELAY))=0.124750055373 FROM 0 TO 0.5
vfc_max: MAX(V(FC))=4.59124469757 FROM 0 TO 0.5
dok_rip_max: MAX(V(DOK))=3.24115205785e-07 FROM 0.38 TO 0.5
dkc_rip_max: MAX(V(xs:dkc))=12.0213432312 FROM 0.38 TO 0.5
dkc_rip_min: MIN(V(xs:dkc))=-0.00103090703487 FROM 0.38 TO 0.5
dkd_rip_max: MAX(V(xs:dkd))=1.92005813122 FROM 0.38 TO 0.5
v_open: V(OUT1)=21.5569702702 at 0.111075745222
v_close: V(OUT1)=22.0680065155 at 0.251700184204
t_close_c: V(xs:dkc)=6 AT 0.251700184204
t_close_o: V(DOK)=6 AT 0.261725787389
d_close: t_close_o-t_close_c=0.0100256031852
t_open_c: V(xs:dkc)=6 AT 0.111075745222
t_open_o: V(DOK)=6 AT 0.111076583242
d_open: t_open_o-t_open_c=8.38019561994e-07
```
