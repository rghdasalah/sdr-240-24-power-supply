"""Build the Final Project Report v2: HTML -> PDF (Edge headless), two passes for TOC page numbers.
Reuses printpdf/find_pages from the Phase 1 build (Documentation/Final_Reports/_build/build.py, read only).
Usage: py -3.14 -I build_v2.py   (from any folder)"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
P1 = os.path.abspath(os.path.join(HERE, "..", "..", "Final_Reports", "_build"))
sys.path.insert(0, HERE); sys.path.insert(0, P1)
import common  # noqa: E402
import build as b1  # noqa: E402
import doc3  # noqa: E402

OUT = os.path.join(os.path.dirname(HERE), "SDR240_Final_Project_Report_v2.pdf")
FOOT = "SDR-240-24 type supply  |  Final Project Report v2 (Phase 1 + Phase 2)  |  academic"

if __name__ == "__main__":
    main = doc3.build()
    hp = os.path.join(HERE, "doc3.html"); tmp = os.path.join(HERE, "doc3_pass1.pdf")
    html, heads = common.assemble(doc3.TITLE, doc3.FRONT, main)
    open(hp, "w", encoding="utf-8").write(html)
    b1.printpdf(hp, tmp, FOOT)
    pages, n1, miss = b1.find_pages(tmp, heads)
    html, heads = common.assemble(doc3.TITLE, doc3.FRONT, main, pages)
    open(hp, "w", encoding="utf-8").write(html)
    b1.printpdf(hp, OUT, FOOT)
    pages2, n2, miss2 = b1.find_pages(OUT, heads)
    os.remove(tmp)
    print(f"{OUT}: {n2} pages, figures {doc3.F.n}; TOC stable: {pages == pages2}; missing headings: {miss2}")
