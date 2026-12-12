"""Phase C1 - unit benches of the L6599A macro-model (Simulation/Models/L6599A_macro.sub) against the datasheet
(ST DocID15308 Rev 8, typical values [A]). Standard library only.  py -3.14 -I build_C1.py
Each case: (netlist text, expected-value dict used by check_C1.py)."""
import os
HERE = os.path.dirname(os.path.abspath(__file__))

HARNESS = """* L6599A macro unit bench {name}: {title}
XU1 CSS DELAY CF RFMIN STBY ISEN LINE DIS PFS 0 LVG VCC OUT HVG VBOOT L6599A CFV={cf} TD=300n
VVCC VCC 0 {vcc}
VOUT OUT 0 0
CBOOT VBOOT OUT 100n
CLG LVG 0 1n
CHG HVG OUT 1n
RFMIN RFMIN 0 {rfmin}
RPFS VCC PFS 10k
CDEL DELAY 0 1u
RDEL DELAY 0 100k
{css}
{stby}
{line}
VISEN ISEN 0 {isen}
VDIS DIS 0 0
.include ../../Models/L6599A_macro.sub
.save V(LVG) V(HVG) V(OUT) V(VBOOT) V(DELAY) V(CSS) V(PFS) V(LINE) V(STBY) V(ISEN) V(VCC) V(xu1:fsw) V(xu1:uv) V(xu1:lok) V(xu1:bur) V(xu1:oc1) V(xu1:lat) V(xu1:dfx) V(xu1:dst) V(xu1:run) I(VVCC)
.options plotwinsize=0 solver=alt
{meas}
.tran 0 {tstop} 0 {tmax}
.end
"""
D = dict(cf="470p", vcc="15", rfmin="12k", isen="0", css="RCSS CSS 0 1G",
         stby="RSTB STBY RFMIN 1", line="VLINE LINE 0 2.5", tmax="50n")


def case(name, title, tstop, meas, **kw):
    p = dict(D); p.update(kw)
    return HARNESS.format(name=name, title=title, tstop=tstop, meas="\n".join(meas), **p)


TIMEOUT = {k: 180 for k in ("U1a", "U1b", "U3", "U4", "U5", "U6", "U7")}
TIMEOUT["U2"] = 600


def build_all():
    c = {}
    # U1 oscillator: f = 1/(3 CF R) [A]: 12k/470p -> 59.1 kHz (table 60 typ, 58.2-61.8); 2.7k -> 262.7 (table 250, 240-260)
    for tag, r in (("U1a", "12k"), ("U1b", "2.7k")):
        c[tag] = case(tag, f"oscillator RFmin={r} CF=470p", "1m",
                      [".meas TRAN ta WHEN V(LVG)=7.5 RISE=10", ".meas TRAN tb WHEN V(LVG)=7.5 RISE=30",
                       ".meas TRAN f_khz PARAM 20/(tb-ta)/1k", ".meas TRAN fsw_int AVG V(xu1:fsw) FROM 0.5m TO 1m",
                       ".meas TRAN duty_l AVG V(LVG)/15 FROM ta TO tb", ".meas TRAN vboot_min MIN V(VBOOT,OUT) FROM ta TO tb"],
                      rfmin=r, tmax="50n")
    # U2 DELAY / hiccup: ISEN 0.85 V from 0.2 ms; C 1u // R 100k
    c["U2"] = case("U2", "ISEN 0.85 V -> DELAY charge, forced fmax, stop, restart", "0.6",
                   [".meas TRAN v1 FIND V(DELAY) AT 1.2m", ".meas TRAN v2 FIND V(DELAY) AT 2.2m",
                    ".meas TRAN ich PARAM 1u*(v2-v1)/1m+(v1+v2)/2/100k",
                    ".meas TRAN t205 WHEN V(DELAY)=2.05 RISE=1", ".meas TRAN t35 WHEN V(DELAY)=3.5 RISE=1",
                    ".meas TRAN t033 WHEN V(DELAY)=0.33 FALL=1", ".meas TRAN tpfs WHEN V(PFS)=7.5 FALL=1",
                    ".meas TRAN tpfsr WHEN V(PFS)=7.5 RISE=1",
                    ".meas TRAN lvg_off MAX V(LVG) FROM {t35+1m} TO {t033-1m}",
                    ".meas TRAN lvg_on MAX V(LVG) FROM {t033+1m} TO {t033+3m}",
                    ".meas TRAN fsw_pre AVG V(xu1:fsw) FROM 0.1m TO 0.2m", ".meas TRAN fsw_oc AVG V(xu1:fsw) FROM 5m TO 6m",
                    ".meas TRAN dmax MAX V(DELAY) FROM 0 TO 0.6"],
                   isen="PWL(0 0 0.2m 0 0.201m 0.85)", css="RSS CSS RFMIN 3k\nCSS CSS 0 1u", tmax="200n")
    # U3 LINE: source ramp through 100k: on at 1.24+13u*100k = 2.54 V (t 25.4 ms), off at 1.24 V (t 47.6 ms)
    c["U3"] = case("U3", "LINE threshold and 13 uA current hysteresis", "60m",
                   [".meas TRAN t_on WHEN V(xu1:lok)=0.5 RISE=1", ".meas TRAN t_off WHEN V(xu1:lok)=0.5 FALL=1",
                    ".meas TRAN vsrc_on PARAM 3*t_on/30m", ".meas TRAN vsrc_off PARAM 3*(60m-t_off)/30m",
                    ".meas TRAN lvg_run MAX V(LVG) FROM {t_on+0.5m} TO {t_off-0.5m}",
                    ".meas TRAN lvg_pre MAX V(LVG) FROM 0 TO {t_on-0.5m}"],
                   line="VLS LS 0 PWL(0 0 30m 3 60m 0)\nRLS LS LINE 100k\nCLINE LINE 0 1n", tmax="200n")
    # U4 STBY: 1.1 -> 1.4 V over 10 ms, back to 1.1 V at 20 ms: run above 1.29 V (6.33 ms), idle below 1.24 V (15.33 ms)
    c["U4"] = case("U4", "STBY burst thresholds 1.24 / 1.29 V", "20m",
                   [".meas TRAN t_run WHEN V(xu1:bur)=0.5 FALL=1", ".meas TRAN t_idle WHEN V(xu1:bur)=0.5 RISE=1",
                    ".meas TRAN v_run FIND V(STBY) AT t_run", ".meas TRAN v_idle FIND V(STBY) AT t_idle",
                    ".meas TRAN pfs_idle MAX V(PFS) FROM 0.1m TO 5m", ".meas TRAN pfs_run MIN V(PFS) FROM 8m TO 14m"],
                   stby="VSTB STBY 0 PWL(0 1.1 10m 1.4 20m 1.1)", tmax="200n")
    # U5 UVLO: VCC 0 -> 15 V over 10 ms, back to 0 at 20 ms: on 10.7 V, off 8.15 V
    c["U5"] = case("U5", "VCC UVLO 10.7 / 8.15 V", "20m",
                   [".meas TRAN t_on WHEN V(xu1:uv)=0.5 RISE=1", ".meas TRAN t_off WHEN V(xu1:uv)=0.5 FALL=1",
                    ".meas TRAN v_on FIND V(VCC) AT t_on", ".meas TRAN v_off FIND V(VCC) AT t_off",
                    ".meas TRAN icc_pre FIND I(VVCC) AT 5m", ".meas TRAN pfs_uvlo FIND V(PFS) AT 3m"],
                   vcc="PWL(0 0 10m 15 20m 0)", tmax="200n")
    # U6 latch: ISEN 1.6 V pulse 1-1.5 ms; VCC dip to 5 V 5-6 ms
    c["U6"] = case("U6", "ISEN 1.5 V latch, reset by UVLO", "10m",
                   [".meas TRAN t_lat WHEN V(xu1:lat)=0.5 RISE=1", ".meas TRAN lat_hold FIND V(xu1:lat) AT 4m",
                    ".meas TRAN t_clr WHEN V(xu1:lat)=0.5 FALL=1", ".meas TRAN lvg_lat MAX V(LVG) FROM 1.6m TO 4.9m",
                    ".meas TRAN pfs_lat MAX V(PFS) FROM 1.6m TO 4.9m", ".meas TRAN lvg_after MAX V(LVG) FROM 7m TO 10m"],
                   isen="PWL(0 0 1m 0 1.001m 1.6 1.5m 1.6 1.501m 0)", vcc="PWL(0 15 5m 15 5.01m 5 6m 5 6.01m 15)",
                   tmax="100n")
    # U7 soft start: RSS 3k / CSS 1u: f0 = (2/12k+2/3k)/(6*470p) = 295.5 kHz, decays (tau 3 ms) to 59.1 kHz;
    #    f(3 ms) = 59.1 + 236.4/e = 146.1 kHz. VCC steps 0 -> 15 V at 1-2 us: C_SS is discharged in UVLO (as at power-up)
    c["U7"] = case("U7", "soft-start network RSS/CSS", "30m",
                   [".meas TRAN f0 FIND V(xu1:fsw) AT 3u", ".meas TRAN f3 FIND V(xu1:fsw) AT 3.002m",
                    ".meas TRAN fend AVG V(xu1:fsw) FROM 25m TO 30m", ".meas TRAN vcss0 FIND V(CSS) AT 1u"],
                   css="RSS CSS RFMIN 3k\nCSS CSS 0 1u", vcc="PWL(0 0 1u 0 2u 15)", tmax="100n")
    out = {}
    for k, t in c.items():
        p = os.path.join(HERE, f"C1_{k}.net")
        with open(p, "w", encoding="utf-8") as f:
            f.write(t)
        out[k] = p
    return out


if __name__ == "__main__":
    for k, v in build_all().items():
        print(k, v)
