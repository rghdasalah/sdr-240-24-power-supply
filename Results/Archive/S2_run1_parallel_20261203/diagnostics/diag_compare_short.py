"""Compare the 0-2 ms alternate vs normal solver runs (same netlist and initial state): waveform consistency.
Reports, per signal, the cycle-averaged (10 us bins) difference and the peak values."""
import os, sys, struct, math
HERE = os.path.dirname(os.path.abspath(__file__))


def load(p, want):
    f = open(p, 'rb'); b = f.read(200000); h = b.decode('utf-16-le', 'ignore'); i = h.find('Binary:')
    hdr = h[:i].split('\n'); nv = int([l for l in hdr if l.startswith('No. Variables')][0].split(':')[1])
    vi = hdr.index('Variables:'); names = [hdr[vi + 1 + k].split('\t')[2].strip().lower() for k in range(nv)]
    fmt = '<d' + 'f' * (nv - 1); rec = struct.calcsize(fmt); f.seek((i + 8) * 2); buf = f.read()
    rows = list(struct.iter_unpack(fmt, buf[:len(buf) // rec * rec]))
    col = {w: names.index(w.lower()) for w in want}
    t = [abs(r[0]) for r in rows]
    return t, {w: [r[col[w]] for r in rows] for w in want}


def binavg(t, y, T=10e-6, tend=2e-3):
    n = int(tend / T); acc = [0.0] * n; w = [0.0] * n
    for k in range(1, len(t)):
        dt = t[k] - t[k - 1]; j = int(t[k - 1] / T)
        if j < n:
            acc[j] += 0.5 * (y[k] + y[k - 1]) * dt; w[j] += dt
    return [a / x if x else float('nan') for a, x in zip(acc, w)]


W = ['V(bus)', 'V(pgnd)', 'V(vaout)', 'V(caout)', 'I(Lboost)', 'I(Lsrc)', 'Id(Q1)', 'I(Dboost)']
FA, FN, TEND = (sys.argv[1], sys.argv[2], float(sys.argv[3])) if len(sys.argv) > 3 else ('DIAG_115_alt_2ms.raw', 'DIAG_115_norm_2ms.raw', 2e-3)
ta, A = load(os.path.join(HERE, FA), W)
tn, Nn = load(os.path.join(HERE, FN), W)
print(f'points: alt {len(ta)}  normal {len(tn)}; end time alt {ta[-1]*1e3:.3f} ms normal {tn[-1]*1e3:.3f} ms')
for w in W:
    if w == 'V(pgnd)':
        continue
    if w == 'V(bus)':
        ya = [a - b for a, b in zip(A[w], A['V(pgnd)'])]; yn = [a - b for a, b in zip(Nn[w], Nn['V(pgnd)'])]
    else:
        ya, yn = A[w], Nn[w]
    ba, bn = binavg(ta, ya, tend=TEND), binavg(tn, yn, tend=TEND)
    d = [abs(x - y) for x, y in zip(ba, bn) if not (math.isnan(x) or math.isnan(y))]
    scale = max(abs(x) for x in ba if not math.isnan(x)) or 1
    print(f'{w:10s} 10us-avg: max |diff| {max(d):.4g} ({100*max(d)/scale:.2f} % of max |avg| {scale:.4g}); '
          f'peaks alt {max(ya):.4g}/{min(ya):.4g}  normal {max(yn):.4g}/{min(yn):.4g}')
