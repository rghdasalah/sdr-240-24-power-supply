"""Script-level QA of the deck: text-fit estimate, off-slide shapes, image aspect/crop, picture/text overlap.
Usage: py -3.14 -I qa_check.py <deck.pptx>   (stdlib only; prints only flagged items)"""
import sys, zipfile, re, struct, math
import xml.etree.ElementTree as ET

NS = {'a': 'http://schemas.openxmlformats.org/drawingml/2006/main',
      'p': 'http://schemas.openxmlformats.org/presentationml/2006/main',
      'r': 'http://schemas.openxmlformats.org/officeDocument/2006/relationships'}
EMU_IN = 914400
z = zipfile.ZipFile(sys.argv[1])
pres = ET.fromstring(z.read('ppt/presentation.xml'))
sz = pres.find('p:sldSz', NS); SW, SH = int(sz.get('cx')), int(sz.get('cy'))

def png_size(b):
    if b[:8] == b'\x89PNG\r\n\x1a\n':
        return struct.unpack('>II', b[16:24])
    return None

def xfrm(el):
    x = el.find('.//a:xfrm', NS)
    if x is None: return None
    o, e = x.find('a:off', NS), x.find('a:ext', NS)
    return int(o.get('x')), int(o.get('y')), int(e.get('cx')), int(e.get('cy'))

def est_height_pt(txBody, w_emu):
    bp = txBody.find('a:bodyPr', NS)
    l = int(bp.get('lIns', 91440)); r = int(bp.get('rIns', 91440))
    t = int(bp.get('tIns', 45720)); b = int(bp.get('bIns', 45720))
    w_pt = (w_emu - l - r) / 12700
    total = (t + b) / 12700
    for p in txBody.findall('a:p', NS):
        runs = p.findall('.//a:r', NS)
        txt = ''.join((r_.findtext('a:t', '', NS) or '') for r_ in runs)
        sizes = [int(r_.find('a:rPr', NS).get('sz', 1800)) for r_ in runs if r_.find('a:rPr', NS) is not None]
        end = p.find('a:endParaRPr', NS)
        s_pt = (max(sizes) if sizes else int(end.get('sz', 1800)) if end is not None else 1800) / 100
        bold = any(r_.find('a:rPr', NS) is not None and r_.find('a:rPr', NS).get('b') == '1' for r_ in runs)
        ppr = p.find('a:pPr', NS); marl = int(ppr.get('marL', 0)) / 12700 if ppr is not None else 0
        cw = s_pt * (0.53 if bold else 0.49)
        cpl = max(1, (w_pt - marl) / cw)
        lines = max(1, math.ceil(len(txt) / cpl)) if txt else 1
        lsp = 1.2
        sb = p.find('.//a:spcBef/a:spcPts', NS); sa = p.find('.//a:spcAft/a:spcPts', NS)
        extra = (int(sb.get('val')) if sb is not None else 0) / 100 + (int(sa.get('val')) if sa is not None else 0) / 100
        total += lines * s_pt * lsp + extra
    return total

slides = sorted([n for n in z.namelist() if re.match(r'ppt/slides/slide\d+\.xml$', n)],
                key=lambda n: int(re.findall(r'\d+', n)[-1]))
media_use = {}
for name in slides:
    k = int(re.findall(r'\d+', name)[-1])
    root = ET.fromstring(z.read(name))
    rels = ET.fromstring(z.read(name.replace('slides/', 'slides/_rels/') + '.rels'))
    rmap = {r_.get('Id'): r_.get('Target') for r_ in rels}
    flags = []
    texts, pics = [], []
    for sp in root.iter('{%s}sp' % NS['p']):
        g = xfrm(sp); tb = sp.find('p:txBody', NS)
        if g is None: continue
        x, y, w, h = g
        if x < -1000 or y < -1000 or x + w > SW + 1000 or y + h > SH + 1000:
            flags.append('OFFSLIDE shape at (%.2f,%.2f %.2fx%.2f in)' % (x/EMU_IN, y/EMU_IN, w/EMU_IN, h/EMU_IN))
        if tb is None: continue
        txt = ''.join(tb.itertext()).strip()
        if not txt: continue
        need = est_height_pt(tb, w); have = h / 12700
        texts.append((x, y, w, h, txt[:40]))
        if need > have * 1.10 and need - have > 8:
            bottom = (y / 12700 + need) / 72
            flags.append('FIT %.0f%% (need %.0fpt/have %.0fpt, est bottom %.2fin%s) "%s"' % (
                100 * need / have, need, have, bottom, ' >SLIDE' if bottom * EMU_IN > SH else '', txt[:60]))
    for gf in root.iter('{%s}graphicFrame' % NS['p']):
        tbl = gf.find('.//a:tbl', NS)
        if tbl is None: continue
        o = gf.find('p:xfrm/a:off', NS); e = gf.find('p:xfrm/a:ext', NS)
        x, y = int(o.get('x')), int(o.get('y'))
        cols = [int(c.get('w')) for c in tbl.findall('a:tblGrid/a:gridCol', NS)]
        tot = 0
        for tr in tbl.findall('a:tr', NS):
            rh = int(tr.get('h')) / 12700
            est = 0
            for ci, tc in enumerate(tr.findall('a:tc', NS)):
                tb = tc.find('a:txBody', NS)
                if tb is None or ci >= len(cols): continue
                tcpr = tc.find('a:tcPr', NS)
                fake = ET.fromstring('<a:txBody xmlns:a="%s"><a:bodyPr lIns="%s" rIns="%s" tIns="%s" bIns="%s"/></a:txBody>' % (
                    NS['a'], tcpr.get('marL', 91440) if tcpr is not None else 91440, tcpr.get('marR', 91440) if tcpr is not None else 91440,
                    tcpr.get('marT', 45720) if tcpr is not None else 45720, tcpr.get('marB', 45720) if tcpr is not None else 45720))
                for p in tb.findall('a:p', NS): fake.append(p)
                est = max(est, est_height_pt(fake, cols[ci]))
            tot += max(rh, est)
        bottom = (y / 12700 + tot) / 72
        texts.append((x, y, sum(cols), int(tot * 12700), 'TABLE'))
        if bottom * EMU_IN > SH - 0.35 * EMU_IN:
            flags.append('TABLE est bottom %.2fin (slide %.2fin)' % (bottom, SH / EMU_IN))
    for pic in root.iter('{%s}pic' % NS['p']):
        g = xfrm(pic); blip = pic.find('.//a:blip', NS)
        tgt = rmap.get(blip.get('{%s}embed' % NS['r']))
        media = 'ppt/' + tgt.replace('../', '')
        media_use.setdefault(media, []).append(k)
        x, y, w, h = g
        pics.append((x, y, w, h))
        try:
            dim = png_size(z.read(media))
        except KeyError:
            flags.append('MISSING media ' + media); continue
        src = pic.find('.//a:srcRect', NS)
        cl = {s: int(src.get(s, 0)) / 1e5 for s in 'ltrb'} if src is not None else {s: 0 for s in 'ltrb'}
        if dim:
            iw, ih = dim[0] * (1 - cl['l'] - cl['r']), dim[1] * (1 - cl['t'] - cl['b'])
            ar_img, ar_box = iw / ih, w / h
            if abs(ar_img / ar_box - 1) > 0.03:
                flags.append('ASPECT distort %.2f vs %.2f %s' % (ar_img, ar_box, media.split('/')[-1]))
            dpi = dim[0] * (1 - cl['l'] - cl['r']) / (w / EMU_IN)
            if dpi < 90:
                flags.append('LOWRES %.0f dpi %s' % (dpi, media.split('/')[-1]))
        if any(v > 0 for v in cl.values()):
            flags.append('CROP %s %s' % ({k_: round(v, 3) for k_, v in cl.items() if v}, media.split('/')[-1]))
    # picture vs text overlap (text not inside picture = label boxes are allowed if small)
    for (px, py, pw, ph) in pics:
        for (tx, ty, tw, th, tt) in texts:
            ix = min(px + pw, tx + tw) - max(px, tx); iy = min(py + ph, ty + th) - max(py, ty)
            if ix > 0.1 * EMU_IN and iy > 0.1 * EMU_IN:
                frac = ix * iy / (tw * th)
                if frac > 0.5 and tw * th > 1.5 * EMU_IN * EMU_IN:
                    flags.append('OVERLAP text "%s" on picture (%.0f%%)' % (tt, 100 * frac))
    print('S%02d %s' % (k, 'ok' if not flags else ''))
    for f in flags: print('    ' + f)
print('media files:', len([n for n in z.namelist() if n.startswith('ppt/media/')]),
      '| picture placements:', sum(len(v) for v in media_use.values()))
for m, v in media_use.items():
    if len(v) > 1: print('  reused', m, v)
