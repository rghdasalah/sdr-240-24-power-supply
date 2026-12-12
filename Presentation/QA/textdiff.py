"""Compare slide text (not layout) between two unzipped decks. Usage: textdiff.py dirA dirB"""
import sys, re, difflib
a, b = sys.argv[1], sys.argv[2]
for i in range(1, 71):
    ta = re.findall(r'<a:t>([^<]*)</a:t>', open(f'{a}/ppt/slides/slide{i}.xml', encoding='utf-8').read())
    tb = re.findall(r'<a:t>([^<]*)</a:t>', open(f'{b}/ppt/slides/slide{i}.xml', encoding='utf-8').read())
    if ta != tb:
        for l in difflib.unified_diff(ta, tb, lineterm='', n=0):
            if l[:1] in '+-' and not l.startswith(('+++', '---')):
                print(f'S{i:02d} {l[:160]}')
