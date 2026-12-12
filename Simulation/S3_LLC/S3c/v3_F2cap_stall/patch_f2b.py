p = "S3c/S3c_prot.sub"; s = open(p).read()
a = "BQ G CQ I=if(V(CCI,G)>20u, if(V(CQ,G)<1.2, 1u/100u, 0), -1*V(CQ,G))"
b = "BQ G CQ I=if(V(CCI,G)>20u, 1u/100u*min(1, max(0, (1.2-V(CQ,G))/0.1)), -1*V(CQ,G))"
assert s.count(a) == 1; s = s.replace(a, b)
a2 = "*     cycles; qualifier ramp CQ 0 -> 1 V, reset within ~1 us when the current falls to 20 uA or below);"
b2 = ("*     cycles; qualifier ramp CQ 0 -> 1 V at 10 kV/s, then a smooth approach to 1.2 V (tau 10 us; a hard on/off\n"
      "*     cap stalled the solver in the first F2 run); reset within ~1 us when the current falls to 20 uA or below);")
assert s.count(a2) == 1; s = s.replace(a2, b2)
open(p, "w").write(s)
q = "run_S3c.py"; t = open(q).read()
a3 = "log, wall = simulate(net, timeout=7200)"
assert t.count(a3) == 1
t = t.replace(a3, "log, wall = simulate(net, timeout=2400)   # ~4.5x the longest normal case (539 s); a stall fails fast")
open(q, "w").write(t); print("patched")
