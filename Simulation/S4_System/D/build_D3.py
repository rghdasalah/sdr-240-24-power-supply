"""build_D3.py - Phase D diagnostic cases (2026-12-09, approved plan step D). No design change; circuits identical
to build_D2 (integrated) / build_D.pfc_text (PFC section). 25 ms each, extended .save of the PFC control nodes.
  x0_int     : integrated netlist exactly as D2_d1_230_full (no DC op found -> all-zero start), 25 ms
  x1_pfc_uic : PFC section alone (same text, no LLC, no load), uic = all-zero start      -> isolates the LLC
  x2_pfc_op  : PFC section alone, normal DC operating point (no .ic), same t=0 sequencing -> isolates the zero start"""
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_D, build_D2
HERE = build_D.HERE
TIMEOUT = {"x0_int": 1200, "x1_pfc_uic": 600, "x2_pfc_op": 600, "x3_pfc_op_150": 1200, "x4_pfc_uic_ic": 600, "x5_llc_cold_op": 900, "x6_pfc_startup": 600}
SAVE = (".save V(BUS) V(L) V(NEUT) I(Lsrc) I(Lboost) V(VRECT) V(RTN) V(LS) V(ENA) V(ENSN) V(ENS) V(SSP) V(VSNS) V(VDIV) "
        "V(VREF) V(VAOUT) V(VAZ) V(CAOUT) V(MOUT) V(IAC) V(ISNS) V(PKLIM) V(OVPS) V(RSET) V(CSET) V(VCCP) V(GTDR) V(GATE) "
        "V(GATEX) V(PFC_SW) V(xup:*) V(LINE) V(OUT) V(SGND) V(CSS) V(DELAY)")


def x0():
    t = open(build_D2.build_all()["d1_230_full"], encoding="utf-8").read()
    a = ".param N=6 tstop=N/fline tm1=(N-2)/fline tm0=(N-4)/fline"
    assert t.count(a) == 1
    t = t.replace(a, ".param N=1.25 tstop=25m tm1=20m tm0=15m")
    t2, k = re.subn(r"\n\.save [^\n]*", "\n" + SAVE, t); assert k == 1, k
    p = os.path.join(HERE, "D3_x0_int.net"); open(p, "w", encoding="utf-8", newline="\n").write(t2); return p


def pfc_only(name, uic, tstop="25m", extra=(), tran_mod=""):
    L = [f"* Phase D diagnostic {name}: PFC section of the integrated netlist alone (build_D.pfc_text), no LLC, no load",
         "* node 0 = bus minus (PGND), NEUT = line neutral / PE, as in the integrated netlist"] + build_D.pfc_text() + [
         "Rcm NEUT 0 10Meg"] + list(extra) + [".lib C:/Users/pc/AppData/Local/LTspice/lib/cmp/standard.dio",
         ".lib C:/Users/pc/AppData/Local/LTspice/lib/cmp/standard.mos", ".options plotwinsize=0", ".options solver=alt", SAVE.replace(" V(xup:*) V(LINE) V(OUT) V(SGND) V(CSS) V(DELAY)", " V(xup:*)"),
         ".tran 0 " + tstop + " 0 40n" + (" uic" if uic else "") + tran_mod, ".backanno", ".end"]
    p = os.path.join(HERE, f"D3_{name}.net"); open(p, "w", encoding="utf-8", newline="\n").write("\n".join(L) + "\n"); return p


def llc_cold(name):
    """LLC half alone (build_D.llc_text, no .nodeset), BUS = 0 V source: its cold DC operating point, saved with .savebias."""
    L = [f"* Phase D diagnostic {name}: LLC half of the integrated netlist alone, bus at 0 V (cold state)"]
    L += [x for x in build_D.llc_text() if not x.startswith(".nodeset")]
    L += [".lib C:/Users/pc/AppData/Local/LTspice/lib/cmp/standard.dio", ".lib C:/Users/pc/AppData/Local/LTspice/lib/cmp/standard.mos",
          "VBUSC BUS 0 0", ".options plotwinsize=0", ".options solver=alt", ".save V(OUT) V(SGND) V(K) V(CSS) V(LINE)",
          ".tran 0 2u 0 40n", ".savebias " + os.path.join(HERE, "bias", "llc_cold.bias").replace("\\", "/") + " internal time=1u", ".backanno", ".end"]
    p = os.path.join(HERE, f"D3_{name}.net"); open(p, "w", encoding="utf-8", newline="\n").write("\n".join(L) + "\n"); return p


def build_all():
    return {"x0_int": x0(), "x1_pfc_uic": pfc_only("x1_pfc_uic", True), "x2_pfc_op": pfc_only("x2_pfc_op", False),
            "x3_pfc_op_150": pfc_only("x3_pfc_op_150", False, "150m"),   # x3: same as x2, 150 ms
            "x4_pfc_uic_ic": pfc_only("x4_pfc_uic_ic", True, "25m", [".include " + os.path.join(HERE, "bias", "pfc_cold.ic").replace("\\", "/")]),   # x4: all-zero start replaced by the solved cold OP of the same PFC section (.ic + uic)
            "x5_llc_cold_op": llc_cold("x5_llc_cold_op"),
            "x6_pfc_startup": pfc_only("x6_pfc_startup", False, "25m", tran_mod=" startup")}   # x6: .tran startup (OP with sources off, 20 us ramp)


if __name__ == "__main__":
    for k, v in build_all().items():
        print(k, v)
