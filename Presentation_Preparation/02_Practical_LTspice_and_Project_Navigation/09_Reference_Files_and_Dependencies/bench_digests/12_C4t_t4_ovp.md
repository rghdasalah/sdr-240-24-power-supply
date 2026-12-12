# C4t_t4_ovp — Protection timing: OVP

- **Status:** FINAL   |   **Phase 1 package folder:** 12
- **Netlist (original):** `Simulation/S3_LLC/C/C4t_t4_ovp.net`
- **Log (original, from the recorded run):** `Simulation/S3_LLC/C/C4t_t4_ovp.log` — elapsed 0.0 min, 0 warning lines
- **RAW waveform file:** `Simulation/S3_LLC/C/C4t_t4_ovp.raw` (1 MB)

Extracted read-only from the original files. Text is verbatim (continuation lines joined); `.ic`/`.nodeset` lines may be long.

## Header comments
```
* C4t timing bench t4_ovp: OVP 31 V trip, release, 1 s off, re-trip (R21)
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
BOU SGND OUT1 I=V(xu1:run)*(8+V(OUT1)/3.47)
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
.meas TRAN t_ovp1 WHEN V(xs:ovo)=6 RISE=1
.meas TRAN v_trip1 FIND V(OUT1) WHEN V(xs:ovo)=6 RISE=1
.meas TRAN t_ovr1 WHEN V(xs:ovo)=6 FALL=1
.meas TRAN v_rel1 FIND V(OUT1) WHEN V(xs:ovo)=6 FALL=1
.meas TRAN d_off1 PARAM t_run1-t_stop1
.meas TRAN d_stop PARAM t_stop1-t_ovp1
.meas TRAN v_trip2 FIND V(OUT1) WHEN V(xs:ovo)=6 RISE=2
.meas TRAN dok_min MIN V(DOK) FROM 0.1 TO 5
.ic V(OUT1)=24
.tran 0 5.0 0 1m uic
```
## Recorded .meas results (from the log)
```
vref: AVG(V(xs:vr))=2.50016069412 FROM 0.01 TO 0.1
t_stop1: V(xu1:dst)=0.5 AT 0.869241695001
t_run1: V(xu1:dst)=0.5 AT 2.20956929347
t_stop2: V(xu1:dst)=0.5 AT 3.44943019927
t_run2: V(xu1:dst)=0.5 AT 4.78975713236
vdel_max: MAX(V(DELAY))=4.56473350525 FROM 0 TO 5
vfc_max: MAX(V(FC))=4.59130620956 FROM 0 TO 5
t_ovp1: V(xs:ovo)=6 AT 2.21968732628e-08
v_trip1: V(OUT1)=24 at 2.21968732628e-08
t_ovr1: V(xs:ovo)=6 AT 5.3260815493e-05
v_rel1: V(OUT1)=24.000415802 at 5.3260815493e-05
d_off1: t_run1-t_stop1=1.34032759847
d_stop: t_stop1-t_ovp1=0.869241672804
v_trip2: V(OUT1)=30.9380264282 at 0.867312808391
dok_min: MIN(V(DOK))=-0.00550621701404 FROM 0.1 TO 5
```
