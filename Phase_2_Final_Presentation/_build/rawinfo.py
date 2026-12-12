import sys
for p in sys.argv[1:]:
    b = open(p, "rb").read(60000)
    key = "Binary:\n".encode("utf-16-le")
    i = b.find(key)
    hdr = b[:i].decode("utf-16-le").split("\n")
    vi = hdr.index("Variables:")
    meta = [l for l in hdr[:vi] if l.split(":")[0] in ("No. Variables", "No. Points", "Flags")]
    names = [l.split("\t")[2] for l in hdr[vi+1:] if l.count("\t") >= 3]
    print("==", p.split("/")[-1], meta)
    print("  ", " ".join(names))
