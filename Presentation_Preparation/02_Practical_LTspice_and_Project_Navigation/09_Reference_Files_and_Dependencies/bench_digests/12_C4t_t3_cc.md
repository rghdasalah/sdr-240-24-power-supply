# C4t_t3_cc — Protection timing: CC 16 A

- **Status:** FINAL   |   **Phase 1 package folder:** 12
- **Netlist (original):** `Simulation/S3_LLC/C/C4t_t3_cc.net`
- **Log (original, from the recorded run):** `Simulation/S3_LLC/C/C4t_t3_cc.log` — elapsed 0.0 min, 0 warning lines
- **RAW waveform file:** `Simulation/S3_LLC/C/C4t_t3_cc.raw` (1 MB)

Extracted read-only from the original files. Text is verbatim (continuation lines joined); `.ic`/`.nodeset` lines may be long.

## Header comments
```
* C4t timing bench t3_cc: 10 A -> 16 A at 0.5 s (R20 CC timer)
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
VIP IP 0 PWL(0 10 0.5 10 0.5001 16)
BRT RTNS SGND V=3m*V(IP)*V(xu1:run)
BO1 O1S SGND V=24*V(xu1:run)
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
.meas TRAN t_ol1 WHEN V(xs:olb)=6 FALL=1
.meas TRAN t_ccd1 WHEN V(xs:ccd)=6 RISE=1
.meas TRAN t_ol2 WHEN V(xs:olb)=6 FALL=2
.meas TRAN tmr_max MAX V(xs:tmr)
.meas TRAN t_to1 WHEN V(xs:to)=6 RISE=1
.meas TRAN t_tooff1 WHEN V(xs:to)=6 FALL=1
.meas TRAN t_dokoff1 WHEN V(DOK)=6 FALL=1 TD=0.05
.meas TRAN t_dokon1 WHEN V(DOK)=6 RISE=1 TD=0.05
.meas TRAN if_on FIND V(xs:if) AT 0.6
.meas TRAN d_trip1 PARAM t_stop1-t_ol1
.meas TRAN d_off1 PARAM t_run1-t_stop1
.meas TRAN d_trip2 PARAM t_stop2-t_run1
.meas TRAN vk_cc FIND V(K) AT 1.0
.meas TRAN vcco_cc FIND V(CCO) AT 1.0
.tran 0 6.5 0 1m uic
```
## Recorded .meas results (from the log)
```
vref: AVG(V(xs:vr))=2.50016069412 FROM 0.01 TO 0.1
t_stop1: V(xu1:dst)=0.5 AT 2.53978321677
t_run1: V(xu1:dst)=0.5 AT 3.59846616591
t_stop2: V(xu1:dst)=0.5 AT 5.63886358048
Measurement "t_run2" FAIL'ed
vdel_max: MAX(V(DELAY))=4.09443569183 FROM 0 TO 6.5
vfc_max: MAX(V(FC))=4.59124851227 FROM 0 TO 6.5
t_ol1: V(xs:olb)=6 AT 0.500241375873
t_ccd1: V(xs:ccd)=6 AT 2.17742895031e-05
t_ol2: V(xs:olb)=6 AT 3.59963642429
tmr_max: MAX(V(xs:tmr))=2.71309351921 FROM 0 TO 6.5
t_to1: V(xs:to)=6 AT 2.53784667422
t_tooff1: V(xs:to)=6 AT 2.54021629418
t_dokoff1: V(DOK)=6 AT 2.53989187117
t_dokon1: V(DOK)=6 AT 3.61103613997
if_on: V(xs:if)=1.60217165947 at 0.6
d_trip1: t_stop1-t_ol1=2.03954184089
d_off1: t_run1-t_stop1=1.05868294914
d_trip2: t_stop2-t_run1=2.04039741457
vk_cc: V(K)=0.590123593807 at 1
vcco_cc: V(CCO)=0.0272302050347 at 1
```
