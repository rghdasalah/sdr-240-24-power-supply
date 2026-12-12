"""Final verification of both PDFs (standard library only).
Checks: header/EOF, page count, extractable text per page, TOC entries vs the actual page of each heading,
PDF outline (bookmark) count. Run: py -3.14 -I final_verify.py < /dev/null"""
import os, re, sys, zlib, importlib
sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import build, common

def objects(raw):
    """Yield decompressed content of all streams, plus the raw file (outline dicts may sit in object streams)."""
    yield raw
    for m in re.finditer(rb"stream\r?\n", raw):
        s = m.end()
        e = raw.find(b"endstream", s)
        try:
            yield zlib.decompress(raw[s:e])
        except Exception:
            pass

for key, (mod_name, pdf_name, _) in build.DOCS.items():
    pdf = os.path.join(build.OUT, pdf_name)
    raw = open(pdf, "rb").read()
    ok_hdr = raw[:5] == b"%PDF-" and b"%%EOF" in raw[-1024:]
    pages = build.page_texts(pdf)
    empty = [i + 1 for i, p in enumerate(pages) if len(p.strip()) < 50]
    # headings from the source, pages actually found in the built PDF
    mod = importlib.import_module(mod_name)
    _, heads = common.assemble(mod.TITLE, mod.FRONT, mod.build())
    found, n, missing = build.find_pages(pdf, heads)
    # TOC page numbers as printed: read TOC pages' text, entries end with a page number
    html = open(os.path.join(HERE, mod_name + ".html"), encoding="utf-8").read()
    toc_nums = dict(re.findall(r'<a href="#([^"]+)" class="l\d">(?:(?!</a>).)*?<span class="pg">(\d*)</span></a>', html, re.S))
    mism = [(h, toc_nums.get(h), found.get(h)) for _, h, _ in heads if h in found and str(found[h]) != toc_nums.get(h)]
    # outline count
    blob = b"".join(objects(raw))
    n_outline = len(re.findall(rb"/Parent\s+\d+\s+0\s+R", blob))
    has_outlines = b"/Outlines" in blob
    print(f"== {pdf_name}")
    print(f"   size {len(raw)//1024} KB, valid header/EOF: {ok_hdr}, pages: {len(pages)}")
    print(f"   pages without extractable text: {empty}; total chars: {sum(len(p) for p in pages)}")
    print(f"   headings: {len(heads)}, missing in PDF: {missing}, TOC numbers parsed: {len(toc_nums)}, TOC mismatches: {mism[:10]}")
    print(f"   /Outlines present: {has_outlines}; outline items (approx, /Parent refs): {n_outline}")
