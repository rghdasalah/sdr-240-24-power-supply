import os, re, glob, sys, html
sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../.."))
for doc in ("doc1", "doc2"):
    h = html.unescape(open(doc + ".html", encoding="utf-8").read())
    h = re.sub(r"<[^>]+>", " ", h)
    cands = set(re.findall(r"((?:Simulation|Results|Documentation|Presentation|Datasheet)/[A-Za-z0-9_./\-*…{}, ]+?\.(?:md|asc|net|py|lib|sub|json|svg|png|log|txt|pdf|raw))", h))
    cands |= set(re.findall(r"((?:Simulation|Results|Documentation|Presentation)/[A-Za-z0-9_./\-]+/)", h))
    bad = []
    for c in sorted(cands):
        c = c.strip()
        pat = c.replace("…", "*").replace("{", "").replace("}", "")
        if "," in pat:
            continue
        if not glob.glob(os.path.join(ROOT, pat)):
            bad.append(c)
    print(doc, "paths checked:", len(cands), "missing:", bad)
# log names mentioned bare
for doc in ("doc1", "doc2"):
    h = html.unescape(re.sub(r"<[^>]+>", " ", open(doc + ".html", encoding="utf-8").read()))
    logs = set(re.findall(r"(S[0-9][A-Za-z0-9_]*_\d{8}-\d{4}\.log)", h))
    miss = [l for l in logs if not os.path.exists(os.path.join(ROOT, "Results/Logs", l))]
    print(doc, "logs:", len(logs), "missing:", miss)
# netlist coverage
net = open(os.path.join(ROOT, "Simulation/S4_System/s4_0_smoke.net"), encoding="utf-8", errors="replace").read().splitlines()
names = []
for l in net:
    l = l.strip()
    if not l or l[0] in "*.+;":
        continue
    n = l.split()[0]
    n = n.replace("X§", "").replace("M§", "").replace("§", "")
    names.append(n)
reg = open("doc1.html", encoding="utf-8").read()
reg = reg[reg.index('id="sA"'):reg.index('id="sB"')]
reg = re.sub(r"<[^>]+>", " ", reg)
toks = set(re.findall(r"[A-Za-z][A-Za-z0-9_]*", reg))
for m in re.finditer(r"([A-Za-z]+)(\d+)\s*–\s*[A-Za-z]+(\d+)", reg):
    for k in range(int(m.group(2)), int(m.group(3)) + 1):
        toks.add(m.group(1) + str(k))
miss = [n for n in names if n not in toks and n.upper() not in {t.upper() for t in toks}]
print("netlist elements:", len(names), "not in register:", miss)
