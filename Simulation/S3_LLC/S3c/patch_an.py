import re
p = "analyze_S3c.py"; s = open(p).read()
s = s.replace('''def load(case, sigs, t0=0.0, t1=1e9):
    raw = ST[case]["raw"]''', '''def load(case, sigs, t0=0.0, t1=1e9, dec=None):
    raw = ST[case]["raw"]''')
s = s.replace('''    out = []
    for t, r in stream(raw, t0, t1, h):
        row = [t]''', '''    out = []
    last = -1.0
    for t, r in stream(raw, t0, t1, h):
        if dec and t - last < dec:
            continue
        last = t
        row = [t]''')
s = s.replace('''def base(case, t0=0.0, t1=1e9, extra=()):
    rows = load(case, SIG + list(extra), t0, t1)''', '''def pk(case, sig, t0, t1, mode="absmax"):
    """full-resolution streaming peak (no decimation)"""
    raw = ST[case]["raw"]; h = header(raw); c = h["col"]; g = c["v(sgnd)"]
    best = None
    for t, r in stream(raw, t0, t1, h):
        if sig == "IOUT":
            v = (r[c["v(rtns)"]] - r[g]) / 3e-3
        else:
            v = r[c[sig.lower()]] - (r[g] if sig.startswith("V(") else 0.0)
        if mode == "absmax":
            v = abs(v)
        if best is None or (v < best if mode == "min" else v > best):
            best = v
    return best


def base(case, t0=0.0, t1=1e9, extra=()):
    rows = load(case, SIG + list(extra), t0, t1, dec=1e-6)''')
# full-resolution peaks
s = re.sub(r'wmax\(rows, K\["I\(Lr\)"\], ([^,]+), ([^,]+?), lambda v: max\(abs\(x\) for x in v\)\)', r'pk(case, "I(Lr)", \1, \2)', s)
s = re.sub(r'wmax\(rows, io, (t_step|t_sc), (t_step \+ 2e-3|t_sc \+ 2e-3)\)', r'pk(case, "IOUT", \1, \2, "max")', s)
s = re.sub(r'wmax\(rows, K\["V\(OUT\)"\], (t_step|t_sc), (t_step \+ 2e-3|t_sc \+ 2e-3), min\)', r'pk(case, "V(OUT)", \1, \2, "min")', s)
s = s.replace('"iout_pk": wmax(rows, io, 0, tst)', '"iout_pk": pk(case, "IOUT", 0, tst, "max")')
open(p, "w").write(s)
print("pk calls:", s.count("pk(case"))
