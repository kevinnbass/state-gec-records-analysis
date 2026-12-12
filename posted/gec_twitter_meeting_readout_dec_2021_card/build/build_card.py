"""build_card.py --out <folder>: draws the card (a headline, a sub-line, the paper's title and date line as printed, one row per item of the
paper in its order, a foot; a row may hold a second quotation of another item under its own who-line) from data/card.json with the fonts in build/fonts/, and writes card.png and card_elements.tsv (every drawn string
with its place and type size). Where a quotation holds [blacked out], a black bar is drawn in the line, as the page shows it.
Reads only this folder; writes only into --out."""
import argparse, csv, json, os, re
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ap = argparse.ArgumentParser(); ap.add_argument('--out', required=True); a = ap.parse_args()
C = json.load(open(os.path.join(HERE, 'data', 'card.json'), encoding='utf-8'))
FD = os.path.join(HERE, 'build', 'fonts')
def font(bold, size): return ImageFont.truetype(os.path.join(FD, 'LiberationSans-Bold.ttf' if bold else 'LiberationSans-Regular.ttf'), size)
W = C['size']; M = C['margin']; INK = '#111111'; GREY = '#555555'; ACC = C['accent']; RED = C['bold_ink']
im = Image.new('RGB', (W, W), '#ffffff'); d = ImageDraw.Draw(im)
EL = []
def el(i, kind, text, bold, size, box, rests_on=''):
    EL.append([i, kind, text, 'bold' if bold else 'regular', str(size), *[str(int(v)) for v in box], rests_on])
NB = ' '; BOX = '█'; BT = '[blacked out]'
KEEP = re.compile(r"\b(?:Jan\.|Feb\.|March|April|May|June|July|Aug\.|Sept\.|Oct\.|Nov\.|Dec\.) \d{1,2}(?:, \d{4})?|Neema Guliani|Todd O'Boyle|John Hughes|Lara Quint|p\. \d+")
def keep(text):
    """a month and day (with its year), a person's name and a page never break across lines."""
    return KEEP.sub(lambda m: m.group(0).replace(' ', NB), text).replace(BT, BOX)
def back(t): return t.replace(NB, ' ').replace(BOX, BT)
def wordlen(w, f, size): return size * 3.0 if w.strip('"').rstrip('.,;:') == BOX else f.getlength(w)
def wrap_runs(text, reds, size, width, allbold=False):
    """words with a red flag (a word is red when it lies inside one of the red runs); greedy wrap."""
    text = keep(text); reds = [keep(b) for b in reds]
    flag = [False] * len(text)
    for b in reds:
        i = text.find(b); assert i >= 0, ('red run not in its sentence', b)
        for k in range(i, i + len(b)): flag[k] = True
    words, pos = [], 0
    for w in text.split(' '):
        j = text.index(w, pos); core = w.strip('"').rstrip('.,;:!?'); k = j + w.index(core) if core else j
        words.append((w, bool(core) and all(flag[k:k + len(core)]))); pos = j + len(w)
    fr, fb = font(allbold, size), font(True, size); sp = fr.getlength(' ')
    lines, cur, cw = [], [], 0
    for w, b in words:
        ww = wordlen(w, fb if b else fr, size)
        if cur and cw + sp + ww > width: lines.append(cur); cur, cw = [], 0
        cw = cw + (sp if cur else 0) + ww; cur.append((w, b, ww))
    if cur: lines.append(cur)
    return lines, sp
def draw_words(ln, x, y, size, sp, allbold, ink):
    for w, b, ww in ln:
        f = font(b or allbold, size); col = RED if b else ink
        if BOX in w:
            pre, post = w.split(BOX, 1)
            if pre: d.text((x, y), pre.replace(NB, ' '), font=f, fill=col); x += f.getlength(pre)
            bw = size * 3.0 - f.getlength(pre) - f.getlength(post)
            d.rectangle((x, y + size * 0.05, x + bw, y + size * 1.02), fill='#000000'); x += bw
            if post: d.text((x, y), post.replace(NB, ' '), font=f, fill=col); x += f.getlength(post)
            x += sp
        else:
            d.text((x, y), w.replace(NB, ' '), font=f, fill=col); x += ww + sp
    return x - sp
def wrap_plain(text, f, width):
    lines, cur = [], ''
    for w in keep(text).split(' '):
        t = (cur + ' ' + w) if cur else w
        if cur and f.getlength(t) > width: lines.append(cur); cur = w
        else: cur = t
    if cur: lines.append(cur)
    return [back(l) for l in lines]
y = M
# headline: the lead-in and a whole sentence of the paper
H = C['headline']
hl, hsp = wrap_runs(H['text'], H.get('red', []), H['size'], W - 2 * M, allbold=True)
for k, ln in enumerate(hl):
    x1 = draw_words(ln, M, y, H['size'], hsp, True, INK)
    el(f'H1.{k+1}', 'headline', back(' '.join(w for w, _, _ in ln)), True, H['size'], (M, y, x1, y + H['size'])); y += int(H['size'] * 1.18)
y += 10
S = C['subhead']; fs = font(False, S['size'])
for k, ln in enumerate(wrap_plain(S['text'], fs, W - 2 * M)):
    d.text((M, y), ln, font=fs, fill=GREY); el(f'H2.{k+1}', 'subhead', ln, False, S['size'], (M, y, M + fs.getlength(ln), y + S['size'])); y += int(S['size'] * 1.25)
# the paper's title and date line, as printed, in a band
y += 26; DOC = C['doc']; ft_, fd_ = font(True, DOC['title_size']), font(False, DOC['date_size'])
band_h = DOC['title_size'] + DOC['date_size'] + 3 * DOC['pad']
d.rectangle((M, y, W - M, y + band_h), fill='#f1f1f1', outline='#c8c8c8', width=3)
ty = y + DOC['pad']; d.text((M + 36, ty), DOC['title'], font=ft_, fill=INK)
el('P.title', 'doc_title', DOC['title'], True, DOC['title_size'], (M + 36, ty, M + 36 + ft_.getlength(DOC['title']), ty + DOC['title_size']), DOC['rests_on'])
dy = ty + DOC['title_size'] + DOC['pad']; d.text((M + 36, dy), DOC['date_line'], font=fd_, fill=INK)
el('P.date', 'doc_date', DOC['date_line'], False, DOC['date_size'], (M + 36, dy, M + 36 + fd_.getlength(DOC['date_line']), dy + DOC['date_size']), DOC['rests_on'])
y += band_h
top_rows = y + 34
# the foot, measured from the bottom
FT = C['foot']; ff = font(False, FT['size']); foot_lines = []
for t in FT['lines']: foot_lines += wrap_plain(t, ff, W - 2 * M)
fp_ = FT.get('pitch', int(FT['size'] * 1.3)); foot_h = len(foot_lines) * fp_
foot_y = W - M - foot_h; rows_end = foot_y - 36
# rows
R = C['rows']; QS, WS, PS = C['quote_size'], C['who_size'], C['page_size']
qx = M + 40; qw = W - M - qx
plan = []
for r in R:
    blocks = []; h = int(WS * 1.45)
    for q in r['quotes']:
        if q.get('who'): h += int(WS * 1.45) + 14   # a quotation of another item of the paper stands under its own who-line
        lines, sp = wrap_runs('"' + q['text'] + '"', q.get('red', []), QS, qw); blocks.append((lines, sp, q)); h += len(lines) * int(QS * 1.22) + 10
    plan.append((r, blocks, h))
need = sum(p[2] for p in plan); room = rows_end - top_rows
assert need <= room, ('the rows do not fit', need, room)
gap = (room - need) / len(plan)
y = top_rows
for n, (r, blocks, h) in enumerate(plan):
    y0 = y + gap * 0.3
    d.rectangle((M, y0, M + 12, y0 + h - 6), fill=ACC)
    fw = font(True, WS); d.text((qx, y0), r['who'], font=fw, fill=ACC)
    el(f'{r["id"]}.who', 'who', r['who'], True, WS, (qx, y0, qx + fw.getlength(r['who']), y0 + WS), r['rests_on'])
    fp = font(False, PS); pw = fp.getlength(r['page']); px = W - M - pw; py = y0 + (WS - PS)
    d.text((px, py), r['page'], font=fp, fill=GREY)
    el(f'{r["id"]}.page', 'page', r['page'], False, PS, (px, py, px + pw, py + PS), r['rests_on'])
    yy = y0 + int(WS * 1.45)
    for qn, (lines, sp, q) in enumerate(blocks, 1):
        ro = q.get('rests_on', r['rests_on'])
        if q.get('who'):
            yy += 14; d.text((qx, yy), q['who'], font=fw, fill=ACC)
            el(f'{r["id"]}.who{qn}', 'who', q['who'], True, WS, (qx, yy, qx + fw.getlength(q['who']), yy + WS), ro); yy += int(WS * 1.45)
        for k, ln in enumerate(lines):
            x1 = draw_words(ln, qx, yy, QS, sp, False, INK)
            el(f'{r["id"]}.q{qn}.{k+1}', 'quote', back(' '.join(w for w, _, _ in ln)), False, QS, (qx, yy, x1, yy + QS), ro)
            yy += int(QS * 1.22)
        yy += 10
    y = y + h + gap
    if n < len(plan) - 1: d.line((M, y - gap * 0.35, W - M, y - gap * 0.35), fill='#d4d4d4', width=3)
yy = foot_y
for k, ln in enumerate(foot_lines):
    d.text((M, yy), ln, font=ff, fill=GREY); el(f'F.{k+1}', 'foot', ln, False, FT['size'], (M, yy, M + ff.getlength(ln), yy + FT['size'])); yy += fp_
os.makedirs(a.out, exist_ok=True)
im.save(os.path.join(a.out, 'card.png'), optimize=False)
with open(os.path.join(a.out, 'card_elements.tsv'), 'w', encoding='utf-8', newline='') as fh_:
    w = csv.writer(fh_, delimiter='\t', lineterminator='\n')
    w.writerow(['id', 'kind', 'text', 'font', 'size_px', 'x0', 'y0', 'x1', 'y1', 'rests_on']); w.writerows(EL)
print('card written:', len(EL), 'strings; rows', len(R), '; spare height per row', int(gap))
