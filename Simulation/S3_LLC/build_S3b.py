"""
build_S3b.py - Stage S3b closed-loop LLC bench (T08-T11). Design: Documentation/10 s7 (option B, approved
2026-12-03); values from Simulation/Calculations/llc_loop_design.py / llc_loop_options.py.

Power stage: the approved S3a stage (build_S3.py), unchanged, netlisted from its .asc; then edited as text
(same method as Characterization/char_plant.py):
  * VBUS: 400 V DC + 100 Hz sine, 19.1 Vp-p (S2 230 VAC bus ripple [Sim]) unless ripple=0 (FRA runs).
  * Gate PULSE sources -> behavioural VCO (phase integrator, as char_plant.py) with the fixed 250 ns dead time.
Feedback (secondary, SGND):  OUT1 -[Vinj 0 V or FRA sine]- FBT
  R_up 84.5k + VR (FBT->REF), R_low 10k (REF->SGND), R_lead 10k + C_lead 220p (FBT->REF)
  LT1431 shunt mode (K, REF), Z_f = (R_z 120k + C_z 3.3n) || C_p 22p from K to REF
    C_z = 3.3 nF ADOPTED 2026-12-03 (doc 10 s8.6); the original option B value 4.7 nF is passed explicitly by the
    4.7 nF cases in run_S3b.py / fra_S3b.py so that their archived results stay reproducible.
  V_bias 12 V [C] -> R_LED 2.7k -> PC817B LED (R_B 1k across) -> K
  Soft start: C_ss 0.33u from FBT to SS, D_ss 1N4148 SS->REF, R_ss 1 MOhm SS->SGND (reset).
    NOTE: the design text placed the 1 MOhm "across C_ss"; that would forward-bias D_ss in steady state
    (~22 uA into REF, ~1.9 V output error), so it is placed from SS to SGND here (correction, doc 10 s8).
Controller (primary, behavioural [C]): RT pin held at 2.0 V (V_RT); R_fmin 3.64k; PC817B collector on RT.
  f = 1e8 Hz/A x I_RT, lower floor 55 kHz (+145 kHz*exp(-t/5 ms) primary soft start when SSEN=1),
  upper clamp 200 kHz; burst: gates off when the demand exceeds 210 kHz, on again below 190 kHz.
Output termination for the ripple measurement: 47 uF (20 mOhm [C]) || 0.1 uF at OUT (datasheet Note 2).
"""
import os, sys, re
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "Tools")); sys.path.insert(0, HERE)
import build_S3  # noqa: E402

SUB = "C:/Users/pc/AppData/Local/LTspice/lib/sub/"
R_UPF, R_LOW = 84.5e3, 10e3


def vr_for(vo):
    """VR so that V(OUT1) = vo with the 2.500 V reference [Calc]."""
    return R_LOW * (vo / 2.5 - 1) - R_UPF


def build(name, rl, vb=400.0, ripple=19.1, vset=24.0, tst=50e-3, tw=10e-3, ssen=0, ic=True,
          step=None, inj=None, save="", meas=True, k0=6.8, extra=None, cz=3.3e-9):
    """step = (RL2, t_on, t_off): second load switched in parallel; inj = (amp, f): FRA sine in Vinj."""
    case = ("s3b", name, vb, rl, [100.0])
    asc, net, w, vo0 = build_S3.build(case)
    t = open(net, encoding="latin-1").read()
    t = re.sub(r"^VBUS .*$", f"VBUS BUS 0 SINE({vb:g} {ripple/2:g} 100) Rser=10m", t, flags=re.M)
    t = re.sub(r"^VGH .*$", "BGH GHB SW V=if(V(BST)<0.5 & (V(PHI)-floor(V(PHI)))>Td*V(FSW)*1e3 & "
               "(V(PHI)-floor(V(PHI)))<0.5, 12, 0) tripdv=1 tripdt=5n\nRGH GHB GH 5", t, flags=re.M)
    t = re.sub(r"^VGL .*$", "BGL GLB 0 V=if(V(BST)<0.5 & (V(PHI)-floor(V(PHI)))>0.5+Td*V(FSW)*1e3, 12, 0) "
               "tripdv=1 tripdt=5n\nRGL GLB GL 5", t, flags=re.M)
    t = re.sub(r"^\.step param fsw list .*$", ".param fsw=100k", t, flags=re.M)
    t = re.sub(r"^\.param TST=.*$", f".param TST={tst:g} TW={tw:g}", t, flags=re.M)
    t = re.sub(r"^\.param Vo0=.*$", f".param Vo0={vset:g}", t, flags=re.M)
    t = re.sub(r"^\.save .*\n", "", t, flags=re.M)
    t = re.sub(r"^\.meas .*\n", "", t, flags=re.M)
    t = re.sub(r"^\.tran .*$", ".tran 0 {TST} 0 40n", t, flags=re.M)
    vr = vr_for(vset)
    inj_src = f"SINE(0 {inj[0]:g} {inj[1]:g})" if inj else "0"
    fb = [
        "* ---- S3b feedback network (secondary, SGND reference) ----",
        f"Vinj FBT OUT1 {inj_src}",
        f"Rup FBT REF {R_UPF + vr:.1f}",
        f"Rlow REF SGND {R_LOW:g}",
        "Rlead FBT LD 10k", "Clead LD REF 220p",
        "X2 K NCOMP K NRT SGND SGND NRM REF LT1431",
        "Rnc NCOMP SGND 1G", "Rnt NRT SGND 1G", "Rnm NRM SGND 1G",
        "Rz K ZZ 120k", f"Cz ZZ REF {cz*1e9:g}n", "Cp K REF 22p",
        "Vbias VB SGND 12", "Rled VB LA 2.7k", "Rb LA K 1k",
        "X1 LA K RT 0 PC817 Igain=1.5m",
        "Css FBT SS 0.33u", "Dss SS REF 1N4148", "Rss SS SGND 1Meg",
        "Cm1 OUT SGND 47u Rser=20m", "Cm2 OUT SGND 0.1u",
        "* ---- behavioural controller (primary) [C] ----",
        "VRT RT 0 2", "Rfmin RT 0 3.64k",
        f".param SSEN={ssen}",
        "BF FSW 0 V=min(max(1e5*(-I(VRT)), 55+145*SSEN*exp(-time/5m)), 200)",   # kHz
        "BBN BN 0 V=if(1e5*(-I(VRT))>210, 1, if(1e5*(-I(VRT))<190, 0, V(BST)))",
        "RBS BN BST 1k", "CBS BST 0 1n",
        "Bphi 0 PHI I=V(FSW)*1e3", "Cphi PHI 0 1", "Rphi PHI 0 1e15",
        f".lib {SUB}LT1431.sub", f".lib {SUB}PC817.sub",
        ".options solver=alt",
    ]
    if step:
        rl2, ton, toff = step
        fb += [f"RL2 OUT RL2N {rl2:g}", "SLS RL2N RTNS SWC SGND SWL",
               ".model SWL SW(Ron=1m Roff=10Meg Vt=0.5 Vh=0.1)",
               f"VSWC SWC SGND PWL(0 0 {ton:g} 0 {ton+10e-6:g} 1 {toff:g} 1 {toff+10e-6:g} 0)"]
    t = t.replace(".options plotwinsize=0", "\n".join(fb) + "\n.options plotwinsize=0")
    if ic:
        t = re.sub(r"^\.ic .*$", f".ic V(PHI)=0 V(SW)={{Vb/2}} V(A)=0 V(OUT1)={vset:g} V(OUT)={vset:g} V(FBT)={vset:g} "
                   f"V(SGND)=0 V(RTNS)=0 V(SS)=0 V(K)={k0:g} V(BST)=0", t, flags=re.M)
    else:
        t = re.sub(r"^\.ic .*$", ".ic V(PHI)=0 V(SW)={Vb/2} V(A)=0 V(OUT1)=0 V(OUT)=0 V(FBT)=0 V(SGND)=0 "
                   "V(RTNS)=0 V(SS)=0 V(BST)=0", t, flags=re.M)
    sv = ".save V(OUT1) V(OUT) V(FBT) V(SGND) V(RTNS) V(REF) V(K) V(FSW) V(BST) V(BUS) I(VRT) I(Rled) I(Lr) I(Dss) I(VBUS)" + \
         (" " + save if save else "")
    m = [sv] + (extra or [])
    if meas:
        a, b, c = "{TST-2*TW}", "{TST-TW}", "{TST}"
        m += [f".meas TRAN vo AVG V(OUT)-V(SGND) FROM {b} TO {c}",
              f".meas TRAN vo_prev AVG V(OUT)-V(SGND) FROM {a} TO {b}",
              f".meas TRAN vo1 AVG V(OUT1)-V(SGND) FROM {b} TO {c}",
              f".meas TRAN vo_pp PP V(OUT)-V(SGND) FROM {b} TO {c}",
              f".meas TRAN vo_max MAX V(OUT)-V(SGND) FROM {b} TO {c}",
              f".meas TRAN vo_min MIN V(OUT)-V(SGND) FROM {b} TO {c}",
              f".meas TRAN io AVG (V(OUT)-V(RTNS))/RL FROM {b} TO {c}",
              f".meas TRAN fsw AVG V(FSW) FROM {b} TO {c}",
              f".meas TRAN fsw_min MIN V(FSW) FROM {b} TO {c}",
              f".meas TRAN fsw_max MAX V(FSW) FROM {b} TO {c}",
              f".meas TRAN bst_max MAX V(BST) FROM {b} TO {c}",
              f".meas TRAN bst_avg AVG V(BST) FROM {b} TO {c}",
              f".meas TRAN ik AVG I(Rled) FROM {b} TO {c}",
              f".meas TRAN vk AVG V(K)-V(SGND) FROM {b} TO {c}",
              f".meas TRAN vk_min MIN V(K)-V(SGND) FROM {b} TO {c}",
              f".meas TRAN vk_max MAX V(K)-V(SGND) FROM {b} TO {c}",
              f".meas TRAN ibus AVG I(VBUS) FROM {b} TO {c}",
              f".meas TRAN pbus AVG -V(BUS)*I(VBUS) FROM {b} TO {c}",
              f".meas TRAN ilr_pk MAX abs(I(Lr)) FROM 0 TO {c}",
              f".meas TRAN idss_max MAX I(Dss) FROM {b} TO {c}"]
    t = t.replace(".options plotwinsize=0", "\n".join(m) + "\n.options plotwinsize=0")
    t = t.replace("S3a T04 open-loop LLC gain sweep, case s3b", "S3b closed-loop LLC bench").replace("Behavioural (ideal) gate drive, open loop.", "Behavioural controller, closed loop.")
    out = os.path.join(HERE, "S3b", name + ".net")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, "w", encoding="latin-1", newline="\n").write(t)
    return out, w


if __name__ == "__main__":
    p, w = build("probe", 2.4)
    print(p, w or "")
    print(open(p, encoding="latin-1").read())
