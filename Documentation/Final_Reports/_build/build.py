"""Build both reports: HTML -> PDF (Edge headless), two passes for TOC page numbers.
Usage: py -3.14 -I build.py [1|2|all]   (run from this folder)"""
import os, re, subprocess, sys, importlib
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
OUT = os.path.dirname(HERE)
PDFTOTEXT = r"C:\Program Files\Git\mingw64\bin\pdftotext.exe"
import common
sys.stdout.reconfigure(encoding='utf-8')

DOCS = {
    "1": ("doc1", "01_Final_Component_Selection_and_Design_Decisions.pdf", "SDR-240-24 Simulation Model  |  01 Final Component Selection & Design Decisions"),
    "2": ("doc2", "02_System_Testing_and_Performance_Evaluation.pdf", "SDR-240-24 Simulation Model  |  02 System Testing & Performance Evaluation"),
}


def printpdf(html_path, pdf_path, footer, tries=3):
    for k in range(tries):
        try:
            return _printpdf(html_path, pdf_path, footer)
        except SystemExit:
            if k == tries - 1:
                raise


def _printpdf(html_path, pdf_path, footer):
    if os.path.exists(pdf_path):
        os.remove(pdf_path)
    r = subprocess.run(["node", os.path.join(HERE, "print_pdf.mjs"), html_path, pdf_path, footer],
                       capture_output=True, text=True, timeout=180, stdin=subprocess.DEVNULL)
    if r.returncode != 0 or not os.path.exists(pdf_path):
        raise SystemExit("print failed: " + r.stdout + r.stderr)


def page_texts(pdf):
    txt = subprocess.run([PDFTOTEXT, "-enc", "UTF-8", pdf, "-"], capture_output=True, timeout=120,
                         stdin=subprocess.DEVNULL).stdout.decode("utf-8", "replace")
    pages = txt.split("\f")
    if pages and not pages[-1].strip():
        pages = pages[:-1]
    return pages


def norm(s):
    return re.sub(r"\s+", "", s).replace("\u2013", "-").replace("\u2011", "-")


def find_pages(pdf, heads):
    pages = [norm(p) for p in page_texts(pdf)]
    keys = [norm(re.sub("[✔◐✘?].*$", "", t))[:40] for _, _, t in heads]
    # TOC ends on the first page containing the last heading
    tl = next(i for i, p in enumerate(pages) if keys[-1] in p)
    res, cur, missing = {}, tl + 1, []
    for (lvl, hid, t), k in zip(heads, keys):
        for i in range(cur, len(pages)):
            if k in pages[i]:
                res[hid] = i + 1
                cur = i
                break
        else:
            missing.append(t)
    return res, len(pages), missing


def build(key):
    mod_name, pdf_name, footer = DOCS[key]
    mod = importlib.import_module(mod_name)
    main = mod.build()
    html_path = os.path.join(HERE, mod_name + ".html")
    tmp_pdf = os.path.join(HERE, mod_name + "_pass1.pdf")
    final_pdf = os.path.join(OUT, pdf_name)
    html, heads = common.assemble(mod.TITLE, mod.FRONT, main)
    open(html_path, "w", encoding="utf-8").write(html)
    printpdf(html_path, tmp_pdf, footer)
    pages, n1, missing = find_pages(tmp_pdf, heads)
    html, heads = common.assemble(mod.TITLE, mod.FRONT, main, pages)
    open(html_path, "w", encoding="utf-8").write(html)
    printpdf(html_path, final_pdf, footer)
    pages2, n2, missing2 = find_pages(final_pdf, heads)
    os.remove(tmp_pdf)
    print(f"{pdf_name}: {n2} pages, figures {mod.F.n}; TOC stable: {pages == pages2}; missing headings: {missing2}")


if __name__ == "__main__":
    which = sys.argv[1] if len(sys.argv) > 1 else "all"
    for k in (["1", "2"] if which == "all" else [which]):
        build(k)
