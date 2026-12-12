"""reevents.py - re-extract timing-bench events with the corrected half-open crossing test (no re-simulation)"""
import sys, os, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import timing_S3c as T
out = os.path.join(HERE, "timing_S3c.json"); res = json.load(open(out))
for n in sys.argv[1:]:
    res[n]["events"] = T.events(os.path.join(HERE, n + ".net")); res[n]["events_reextracted"] = "half-open crossing test"
    print(n, {k: len(v) for k, v in res[n]["events"].items() if v}, flush=True)
json.dump(res, open(out, "w"), indent=1)
