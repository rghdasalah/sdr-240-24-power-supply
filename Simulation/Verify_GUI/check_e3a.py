"""check_e3a.py - GUI verification 2026-12-04: same event extraction on the GUI re-run and on the archived E3a raw.
Reads only; writes nothing except stdout."""
import sys
sys.path.insert(0, r"C:\Users\pc\Desktop\SDR-240-24-Project\Simulation\Tools")
import rawstream

for raw in (r"C:\Users\pc\Desktop\SDR-240-24-Project\Simulation\S3_LLC\S3c\e3a_ovp0.raw",
            r"C:\Users\pc\Desktop\SDR-240-24-Project\Simulation\Verify_GUI\e3a_ovp0.raw"):
    h = rawstream.header(raw); c = h["col"]
    sd, o1, sg, ovs = c["v(sd)"], c["v(out1)"], c["v(sgnd)"], c["v(ovs)"]
    t_sd = t_rs = None; v1max = -1e9; v1_at = ovs_at = None; prev_sd = 0
    for t, r in rawstream.stream(raw, hdr=h):
        v1 = r[o1] - r[sg]; s = r[sd] - r[sg]
        v1max = max(v1max, v1)
        if t_sd is None and s > 0.5 and prev_sd <= 0.5:
            t_sd, v1_at, ovs_at = t, v1, r[ovs] - r[sg]
        if t_sd is not None and t_rs is None and s <= 0.5 and prev_sd > 0.5:
            t_rs = t
        prev_sd = s
    print(f"{raw.split(chr(92))[-2]}: points {h['npoints']}, t_sd {t_sd*1e3:.4f} ms, V_OUT1 at trip {v1_at:.4f} V, "
          f"OVS at trip {ovs_at:.5f} V, V_OUT1 max {v1max:.4f} V, restart {t_rs*1e3 if t_rs else float('nan'):.4f} ms")
