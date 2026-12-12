"""build_card.py --out <folder>: draws the card from data/card.json with the fonts in build/fonts/, and writes card.png and
card_elements.tsv (every drawn string with its place and type size). Reads only this folder; writes only into --out."""
import argparse, csv, json, os
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ap = argparse.ArgumentParser(); ap.add_argument('--out', required=True); a = ap.parse_args()
C = json.load(open(os.path.join(HERE, 'data', 'card.json'), encoding='utf-8'))
FD = os.path.join(HERE, 'build', 'fonts')
def font(bold, size): return ImageFont.truetype(os.path.join(FD, 'LiberationSans-Bold.ttf' if bold else 'LiberationSans-Regular.ttf'), size)
W = C['size']; M = C['margin']; INK = '#111111'; GREY = '#555555'; ACC = C['accent']
im = Image.new('RGB', (W, W), '#ffffff'); d = ImageDraw.Draw(im)
EL = []
def el(i, kind, text, bold, size, box, rests_on=''):
    EL.append([i, kind, text, 'bold' if bold else 'regular', str(size), *[str(int(v)) for v in box], rests_on])
def wrap_runs(text, bolds, size, width, allbold=False):
    """words with a bold flag (a word is bold when it lies inside one of the bold substrings); greedy wrap."""
    flag = [False] * len(text)
    for b in bolds:
        i = text.find(b); assert i >= 0, ('bold run not in its sentence', b)
        for k in range(i, i + len(b)): flag[k] = True
    words, pos = [], 0
    for w in text.split(' '):
        j = text.index(w, pos); core = w.strip('"').rstrip('.,;:!?'); k = j + w.index(core) if core else j
        words.append((w, bool(core) and all(flag[k:k + len(core)]))); pos = j + len(w)
    fr, fb = font(allbold, size), font(True, size); sp = fr.getlength(' ')
    lines, cur, cw = [], [], 0
    for w, b in words:
        ww = (fb if b else fr).getlength(w)
        if cur and cw + sp + ww > width: lines.append(cur); cur, cw = [], 0
        cw = cw + (sp if cur else 0) + ww; cur.append((w, b, ww))
    if cur: lines.append(cur)
    return lines, sp
def wrap_plain(text, f, width):
    lines, cur = [], ''
    for w in text.split(' '):
        t = (cur + ' ' + w) if cur else w
        if cur and f.getlength(t) > width: lines.append(cur); cur = w
        else: cur = t
    if cur: lines.append(cur)
    return lines
y = M
# headline
H = C['headline']; fh = font(True, H['size'])
hl, hsp = wrap_runs(H['text'], H.get('red', []), H['size'], W - 2 * M, allbold=True)
for k, ln in enumerate(hl):
    x = M
    for w, b, ww in ln:
        d.text((x, y), w, font=fh, fill=(C['bold_ink'] if b else INK)); x += ww + hsp
    el(f'H1.{k+1}', 'headline', ' '.join(w for w, _, _ in ln), True, H['size'], (M, y, x - hsp, y + H['size'])); y += int(H['size'] * 1.18)
y += 8
S = C['subhead']; fs = font(False, S['size'])
for k, ln in enumerate(wrap_plain(S['text'], fs, W - 2 * M)):
    d.text((M, y), ln, font=fs, fill=GREY); el(f'H2.{k+1}', 'subhead', ln, False, S['size'], (M, y, M + fs.getlength(ln), y + S['size'])); y += int(S['size'] * 1.25)
top_rows = y + 30
# measure the foot and the invitation from the bottom
FT = C['foot']; ff = font(False, FT['size']); foot_lines = []
for t in FT['lines']: foot_lines += wrap_plain(t, ff, W - 2 * M)
fp_ = FT.get('pitch', int(FT['size'] * 1.3)); foot_h = len(foot_lines) * fp_
IV = C['invitation']; fi, fit = font(False, IV['size']), font(True, IV['title_size'])
iv_lines = []
for t in IV['lines']:
    for ln in wrap_plain(t['text'], font(t.get('bold', False), IV['size']), W - 2 * M - 80): iv_lines.append((ln, t.get('bold', False), t['id']))
iv_h = 40 + int(IV['title_size'] * 1.3) + len(iv_lines) * int(IV['size'] * 1.32) + 34
foot_y = W - M - foot_h; iv_y = foot_y - 36 - iv_h
# rows
R = C['rows']; QS, WS, DS, PS = C['quote_size'], C['who_size'], C['day_size'], C['page_size']
qx = M + C['day_col']; qw = W - M - qx
plan = []
for r in R:
    blocks = []; h = int(WS * 1.35)
    for q in r['quotes']:
        lines, sp = wrap_runs('"' + q['text'] + '"', q.get('bold', []), QS, qw); blocks.append((lines, sp, q)); h += len(lines) * int(QS * 1.22) + 10
    plan.append((r, blocks, max(h, DS + PS + 40)))
need = sum(p[2] for p in plan); room = iv_y - 30 - top_rows
assert need <= room, ('the rows do not fit', need, room)
gap = (room - need) / len(plan)
y = top_rows
for n, (r, blocks, h) in enumerate(plan):
    y0 = y; col = ACC[r['party']]
    d.rectangle((M, y0 + gap * 0.3, M + 12, y0 + gap * 0.3 + h - 6), fill=col)
    fd = font(True, DS); d.text((M + 34, y0 + gap * 0.3), r['day'], font=fd, fill=INK)
    el(f'{r["id"]}.day', 'day', r['day'], True, DS, (M + 34, y0 + gap * 0.3, M + 34 + fd.getlength(r['day']), y0 + gap * 0.3 + DS), r['rests_on'])
    fp = font(False, PS); d.text((M + 34, y0 + gap * 0.3 + DS + 18), r['page'], font=fp, fill=GREY)
    el(f'{r["id"]}.page', 'page', r['page'], False, PS, (M + 34, y0 + gap * 0.3 + DS + 18, M + 34 + fp.getlength(r['page']), y0 + gap * 0.3 + DS + 18 + PS), r['rests_on'])
    yy = y0 + gap * 0.3; fw = font(True, WS)
    d.text((qx, yy), r['who'], font=fw, fill=col); el(f'{r["id"]}.who', 'who', r['who'], True, WS, (qx, yy, qx + fw.getlength(r['who']), yy + WS), r.get('who_rests_on', r['rests_on'])); yy += int(WS * 1.35)
    for qn, (lines, sp, q) in enumerate(blocks, 1):
        for k, ln in enumerate(lines):
            x = qx
            for w, b, ww in ln:
                d.text((x, yy), w, font=font(b, QS), fill=(INK if not b else C['bold_ink'])); x += ww + sp
            el(f'{r["id"]}.q{qn}.{k+1}', 'quote', ' '.join(w for w, _, _ in ln), False, QS, (qx, yy, x - sp, yy + QS), r['rests_on'])
            yy += int(QS * 1.22)
        yy += 10
    y = y0 + h + gap
    if n < len(plan) - 1: d.line((M, y - gap * 0.35, W - M, y - gap * 0.35), fill='#d4d4d4', width=3)
# the invitation: its own ground, joined to no row
d.rounded_rectangle((M, iv_y, W - M, iv_y + iv_h), radius=24, fill=IV['ground'])
yy = iv_y + 40; d.text((M + 40, yy), IV['title'], font=fit, fill=INK)
el('INV.title', 'invitation', IV['title'], True, IV['title_size'], (M + 40, yy, M + 40 + fit.getlength(IV['title']), yy + IV['title_size']), IV['rests_on']); yy += int(IV['title_size'] * 1.3)
cnt = {}
for ln, b, i in iv_lines:
    cnt[i] = cnt.get(i, 0) + 1; f = font(b, IV['size'])
    d.text((M + 40, yy), ln, font=f, fill=INK); el(f'{i}.{cnt[i]}', 'invitation', ln, b, IV['size'], (M + 40, yy, M + 40 + f.getlength(ln), yy + IV['size']), IV['rests_on']); yy += int(IV['size'] * 1.32)
yy = foot_y
for k, ln in enumerate(foot_lines):
    d.text((M, yy), ln, font=ff, fill=GREY); el(f'F.{k+1}', 'foot', ln, False, FT['size'], (M, yy, M + ff.getlength(ln), yy + FT['size'])); yy += fp_
os.makedirs(a.out, exist_ok=True)
im.save(os.path.join(a.out, 'card.png'), optimize=False)
with open(os.path.join(a.out, 'card_elements.tsv'), 'w', encoding='utf-8', newline='') as fh_:
    w = csv.writer(fh_, delimiter='\t', lineterminator='\n')
    w.writerow(['id', 'kind', 'text', 'font', 'size_px', 'x0', 'y0', 'x1', 'y1', 'rests_on']); w.writerows(EL)
print('card written:', len(EL), 'strings; rows', len(R), '; spare height per row', int(gap))
