"""Read-only feasibility check: recompute the lost S2 T01 .meas values from a finished .raw file.
Streams the file in chunks (constant memory) at IDLE CPU priority so running LTspice jobs are not starved."""
import sys, struct, math, cmath, time, ctypes
ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x40)  # IDLE
path, fline, N = sys.argv[1], float(sys.argv[2]), int(sys.argv[3])
tstop = N / fline; tm1 = (N - 4) / fline; tm0 = (N - 8) / fline
t0 = time.time()
f = open(path, 'rb'); head = f.read(200000)
h = head.decode('utf-16-le', errors='ignore'); i = h.find('Binary:')
hdr = h[:i].split('\n')
nv = int([l for l in hdr if l.startswith('No. Variables')][0].split(':')[1])
off0 = float([l for l in hdr if l.startswith('Offset')][0].split(':')[1])
vi = hdr.index('Variables:')
names = [hdr[vi + 1 + k].split('\t')[2].strip().lower() for k in range(nv)]
col = {n: k for k, n in enumerate(names)}
data_off = (i + 8) * 2
fmt = '<d' + 'f' * (nv - 1); rec = struct.calcsize(fmt)
f.seek(data_off)

def g(r, n):
    return r[col[n.lower()]]

V = lambda r, a, b=None: g(r, f'v({a})') - (g(r, f'v({b})') if b else 0.0)
I = lambda r, n: g(r, f'i({n})')
expr = {
 'Pin': lambda r: V(r,'l')*I(r,'lsrc'),
 'Vin2': lambda r: V(r,'l')**2, 'Iin2': lambda r: I(r,'lsrc')**2,
 'Pload': lambda r: V(r,'bus','pgnd')*I(r,'bload'),
 'Vbus': lambda r: V(r,'bus','pgnd'), 'VA': lambda r: V(r,'vaout','pgnd'),
 'Pbr_out': lambda r: V(r,'vrect','rtn')*(I(r,'d1')+I(r,'d3')),
 'P_Q1': lambda r: V(r,'pfc_sw','pgnd')*g(r,'id(q1)'),
 'P_Db': lambda r: V(r,'pfc_sw','bus')*I(r,'dboost'),
 'P_Dbyp': lambda r: V(r,'vrect','bus')*I(r,'dbyp'),
 'P_L': lambda r: V(r,'vrect','pfc_sw')*I(r,'lboost'),
 'P_Rs': lambda r: V(r,'rtn','pgnd')*I(r,'rsense'),
 'P_Cb': lambda r: V(r,'bus','pgnd')*I(r,'cbulk'),
 'P_Cin': lambda r: V(r,'vrect','rtn')*I(r,'cin'),
 'P_div': lambda r: V(r,'bus','pgnd')*I(r,'rtop'),
 'P_br': lambda r: V(r,'l2','vrect')*I(r,'d1')+V(r,'rtn','l2')*I(r,'d2')+V(r,'n1','vrect')*I(r,'d3')+V(r,'rtn','n1')*I(r,'d4'),
 'P_ntc': lambda r: V(r,'l1','l2')*I(r,'lcm1'),
 'P_cm (fixed: -V(N1))': lambda r: V(r,'l','l1')*I(r,'lcm1')+(-V(r,'n1'))*I(r,'lcm2'),
 'P_Rdis': lambda r: V(r,'l')**2/1e6,
 'P_bias': lambda r: -V(r,'vcc','pgnd')*I(r,'vcc'),
 'Tntc': lambda r: V(r,'t_ntc'),
 'Icb2': lambda r: I(r,'cbulk')**2, 'Id2': lambda r: g(r,'id(q1)')**2,
}
acc = {k: 0.0 for k in expr}; acc0 = {'Vbus': 0.0, 'VA': 0.0}
mx = {}; mn = {}
NH = 40; w1 = 2 * math.pi * fline; F = [0j] * (NH + 1)
prev = None; n_used = 0; T_last = None
while True:
    buf = f.read(rec * 65536)
    if len(buf) < rec: break
    for r in struct.iter_unpack(fmt, buf[:len(buf) - len(buf) % rec]):
        t = off0 + abs(r[0])
        if prev is not None:
            tp, vp, xp, yp = prev
            dt = t - tp
            vals = {k: e(r) for k, e in expr.items()}
            if tp >= tm1 - 1e-12:
                for k in acc: acc[k] += 0.5 * (vals[k] + vp[k]) * dt
                # DFT (trapezoid) of I(Lsrc)
                e1 = cmath.exp(-1j * w1 * t); ep = cmath.exp(-1j * w1 * tp)
                z = 1; zp = 1; y = I(r, 'lsrc')
                for n in range(1, NH + 1):
                    z *= e1; zp *= ep
                    F[n] += 0.5 * (y * z + yp * zp) * dt
                for k, v in (('Iin_pk', abs(y)), ('Vbus_max', vals['Vbus']), ('VA_max', vals['VA']), ('Vds_max', V(r,'pfc_sw','pgnd')),
                             ('Id_max', g(r,'id(q1)')), ('IL_max', I(r,'lboost')), ('IDb_max', I(r,'dboost')), ('VDb_rev', V(r,'bus','pfc_sw')),
                             ('Ibyp_max', I(r,'dbyp'))):
                    mx[k] = max(mx.get(k, -1e30), v)
                for k, v in (('Vbus_min', vals['Vbus']), ('VA_min', vals['VA']), ('IDb_min', I(r,'dboost'))):
                    mn[k] = min(mn.get(k, 1e30), v)
                n_used += 1
            elif tp >= tm0 - 1e-12:
                for k in acc0: acc0[k] += 0.5 * (vals[k] + vp[k]) * dt
            prev = (t, vals, None, I(r, 'lsrc'))
        else:
            prev = (t, {k: e(r) for k, e in expr.items()}, None, I(r, 'lsrc'))
        T_last = t
W = tstop - tm1
avg = {k: v / W for k, v in acc.items()}
Vrms = math.sqrt(avg.pop('Vin2')); Irms = math.sqrt(avg.pop('Iin2'))
amps = {n: 2 / W * abs(F[n]) for n in range(1, NH + 1)}
thd = 100 * math.sqrt(sum(amps[n] ** 2 for n in range(2, NH + 1))) / amps[1]
print(f'file {path}: last t = {T_last*1e3:.3f} ms, points in window {n_used}, runtime {time.time()-t0:.0f} s')
print(f'Vin_rms {Vrms:.3f} V  Iin_rms {Irms:.4f} A  PF {avg["Pin"]/(Vrms*Irms):.4f}  THD(DFT,40h) {thd:.3f} %')
for k, v in avg.items(): print(f'  {k:22s} {v:10.4f}')
print('  Vbus_avg0', acc0['Vbus'] / (tm1 - tm0), ' VA_avg0', acc0['VA'] / (tm1 - tm0))
print('  Icb_rms', math.sqrt(avg['Icb2']), ' Id_rms', math.sqrt(avg['Id2']))
for k in mx: print(f'  {k:10s} {mx[k]:.4f}')
for k in mn: print(f'  {k:10s} {mn[k]:.4f}')
losses = sum(avg[k] for k in ('P_br','P_ntc','P_cm (fixed: -V(N1))','P_Rdis','P_Q1','P_Db','P_Dbyp','P_L','P_Rs','P_Cb','P_Cin','P_div'))
print(f'  energy balance: Pin {avg["Pin"]:.3f} = Pload {avg["Pload"]:.3f} + listed losses {losses:.3f} + residual {avg["Pin"]-avg["Pload"]-losses:.3f} W')
print('  eta_pfc_total', avg['Pload'] / avg['Pin'])
