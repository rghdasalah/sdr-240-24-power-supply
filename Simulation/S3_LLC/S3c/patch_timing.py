p = "timing_S3c.py"; s = open(p).read()
a = '''                if (prev[1][i] - 0.5) * (r[i] - 0.5) < 0:
                    ev[k].append((round(t, 7), "rise" if r[i] > prev[1][i] else "fall"))'''
b = '''                a_, b_ = prev[1][i], r[i]          # half-open test: a sample exactly at 0.5 is not missed
                if a_ < 0.5 <= b_ or a_ >= 0.5 > b_:
                    ev[k].append((round(t, 7), "rise" if b_ > a_ else "fall"))'''
assert s.count(a) == 1; s = s.replace(a, b)
a2 = '''    srcs = [f"VRISE RISE 0 PWL file={d.replace(chr(92), '/')} Trigger=V(SD)<0.5",'''
b2 = '''    srcs = ["BARM ARM 0 V=time>0.5",          # the recorded rise starts at 0.5 s and restarts at every restart
            f"VRISE RISE 0 PWL file={d.replace(chr(92), '/')} Trigger=(V(ARM)>0.5)&(V(SD)<0.5)",'''
assert s.count(a2) == 1; s = s.replace(a2, b2)
a3 = '''            "BHLD 0 HOLDV I=if(V(SD)>0.5, 0, 1e3*(V(OVS)-V(HOLDV)))", "CHLD HOLDV 0 1m",'''
b3 = a3 + '''
            "RTSD TSD 0 1T", "RHLD HOLDV 0 1T",   # DC paths for the .op (both nodes are fed by current sources only)'''
assert s.count(a3) == 1; s = s.replace(a3, b3)
open(p, "w").write(s); print("patched")
