"""Print selected measurements of run_state_B.json."""
import json, os, sys
st = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "run_state_B.json")))
keys = sys.argv[1].split(",") if len(sys.argv) > 1 else None
for c, d in st.items():
    if "meas" not in d:
        print(c, "FAILED"); continue
    m = d["meas"]
    sel = {k: (round(v, 4) if isinstance(v, float) else v) for k, v in m.items() if keys is None or k in keys}
    print(c, f"wall {d['wall']:.0f}s relaxed {d['relaxed']}", sel)
