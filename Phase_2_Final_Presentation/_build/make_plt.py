"""make_plt.py - LTspice plot-settings files (.plt) for the live demos, so the waveform window opens with the
right traces. Format follows the LTspice example files (lib/examples/*.plt): trace id 524288+k = voltage trace,
34603008+k = current trace (k = colour index). LTspice loads <name>.plt automatically when <name>.raw is opened."""
import os
HERE = os.path.dirname(os.path.abspath(__file__)); PRES = os.path.dirname(HERE)
V, I = 524288, 34603008


def pane(traces, x, y, amps=False):
    tr = " ".join("{%d,0,\"%s\"}" % ((I if a else V) + k + 2, n) for k, (n, a) in enumerate(traces))
    x0, xs, x1 = x; y0, ys, y1 = y
    unit = "Amps" if amps else "Volts"
    return ("   {\n"
            f"      traces: {len(traces)} {tr}\n"
            f"      X: (' ',0,{x0},{xs},{x1})\n"
            f"      Y[0]: (' ',1,{y0},{ys},{y1})\n"
            "      Y[1]: ('_',0,1e+308,0,-1e+308)\n"
            f"      {unit}: (' ',0,0,0,{y0},{ys},{y1})\n"
            "      Log: 0 0 0\n"
            "      GridStyle: 1\n"
            "   }")


def write(path, panes):
    s = "[Transient Analysis]\n{\n   Npanes: %d\n   Active Pane: 0\n" % len(panes) + ",\n".join(panes) + "\n}\n"
    open(path, "w", encoding="latin-1", newline="\r\n").write(s)
    print("wrote", os.path.relpath(path, PRES))


D = os.path.join(PRES, "Live_Demo_Files")
write(os.path.join(D, "01_Overload_Protection_13A", "SDR240_Demo1_Overload_13A.plt"), [
    pane([("V(rtns)/3m", False)], (0, 1, 8.5), (0, 2, 16)),
    pane([("V(xs:tmr)", False)], (0, 1, 8.5), (0, 0.5, 3)),
    pane([("V(delay)", False), ("V(xu1:run)", False)], (0, 1, 8.5), (0, 0.5, 5))])
write(os.path.join(D, "02_Overvoltage_Protection", "SDR240_Demo2_OVP.plt"), [
    pane([("V(out1)", False)], (0, 0.5, 5), (0, 4, 36)),
    pane([("V(xs:ovo)", False)], (0, 0.5, 5), (0, 2, 12)),
    pane([("V(delay)", False), ("V(xu1:run)", False)], (0, 0.5, 5), (0, 0.5, 5))])
write(os.path.join(D, "03_LLC_Stage_400V_10A", "SDR240_Demo3_LLC_400V_10A.plt"), [
    pane([("V(out)-V(sgnd)", False)], (0, 0.005, 0.05), (18, 1, 26)),
    pane([("I(Lr)", True)], (0, 0.005, 0.05), (-5, 1, 5), amps=True),
    pane([("V(xu1:fsw)", False)], (0, 0.005, 0.05), (80, 20, 260))])
write(os.path.join(D, "04_Integrated_System_230VAC", "SDR240_Final_Integrated_System.plt"), [
    pane([("V(out)-V(sgnd)", False)], (0, 0.01, 0.12), (19, 1, 26)),
    pane([("V(bus)", False)], (0, 0.01, 0.12), (360, 10, 430)),
    pane([("V(l)-V(neut)", False)], (0, 0.01, 0.12), (-400, 100, 400)),
    pane([("I(Lsrc)", True)], (0, 0.01, 0.12), (-2, 0.5, 2), amps=True)])
