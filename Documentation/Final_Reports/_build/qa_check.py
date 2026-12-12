import os, re, subprocess, sys, html
sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
PT = r"C:\Program Files\Git\mingw64\bin\pdftotext.exe"
for doc, pdf in [("doc1", "01_Final_Component_Selection_and_Design_Decisions.pdf"), ("doc2", "02_System_Testing_and_Performance_Evaluation.pdf")]:
    h = open(os.path.join(HERE, doc + ".html"), encoding="utf-8").read()
    for src in re.findall(r'<img src="([^"]+)"', h):
        p = os.path.normpath(os.path.join(HERE, src))
        if not os.path.exists(p):
            print(doc, "MISSING IMAGE", src)
    txt = subprocess.run([PT, "-enc", "UTF-8", "-layout", os.path.join(HERE, "..", pdf), "-"], capture_output=True, stdin=subprocess.DEVNULL).stdout.decode("utf-8", "replace")
    pages = txt.split("\f")[:-1]
    print(f"== {pdf}: {len(pages)} pages")
    for i, p in enumerate(pages, 1):
        lines = [l.strip() for l in p.splitlines() if l.strip()]
        body = [l for l in lines if not l.startswith("SDR-240-24 Simulation Model")]
        n = sum(len(l) for l in body)
        last = body[-1][:90] if body else ""
        flag = " <-- LOW" if n < 900 else ""
        print(f"p{i:2d} chars={n:5d}{flag} | last: {last}")
