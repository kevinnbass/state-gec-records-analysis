"""build_card.py --out <folder>: draws the card from data/card.json with the fonts in build/fonts/, and writes card.png and
card_elements.tsv (every drawn string with its place and type size). Reads only this folder; writes only into --out."""
import argparse, csv, json, os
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
def wrap_runs(text, reds, size, width, allbold=False):
    """words with a red flag (a word is red when it lies inside one of the red substrings); greedy wrap on spaces."""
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
def draw_runs(lines, sp, x0, y, size, base_bold, ink, kind, idp, rests, pitch):
    for k, ln in enumerate(lines):
        x = x0
        for w, b, ww in ln:
            d.text((x, y), w, font=font(b or base_bold, size), fill=(RED if b else ink)); x += ww + sp
        el(f'{idp}.{k+1}', kind, ' '.join(w for w, _, _ in ln), base_bold, size, (x0, y, x - sp, y + size), rests); y += pitch
    return y
y = M
H = C['headline']
hl, hsp = wrap_runs(H['text'], H.get('red', []), H['size'], W - 2 * M, allbold=True)
y = draw_runs(hl, hsp, M, y, H['size'], True, INK, 'headline', 'H1', H['rests_on'], int(H['size'] * 1.18)) + 8
S = C['subhead']; fs = font(False, S['size'])
for k, ln in enumerate(wrap_plain(S['text'], fs, W - 2 * M)):
    d.text((M, y), ln, font=fs, fill=GREY); el(f'H2.{k+1}', 'subhead', ln, False, S['size'], (M, y, M + fs.getlength(ln), y + S['size']), S['rests_on']); y += int(S['size'] * 1.25)
top_rows = y + 30
FT = C['foot']; ff = font(False, FT['size']); foot_lines = []
for t in FT['lines']: foot_lines += wrap_plain(t, ff, W - 2 * M)
fp_ = FT['pitch']; foot_h = len(foot_lines) * fp_
AP = C['apart']; ap_w = W - 2 * M - 80
ap_title = wrap_plain(AP['title'], font(True, AP['title_size']), ap_w)
ap_q = []
for q in AP['quotes']:
    ls, sp = wrap_runs('"' + q['text'] + '"', q.get('red', []), AP['size'], ap_w); ap_q.append((ls, sp))
ap_h = 40 + len(ap_title) * int(AP['title_size'] * 1.3) + 10 + sum(len(ls) * int(AP['size'] * 1.25) + 8 for ls, _ in ap_q) + 30
foot_y = W - M - foot_h; ap_y = foot_y - 36 - ap_h
R = C['rows']; QS, WS, DS, PS = C['quote_size'], C['who_size'], C['day_size'], C['page_size']
qx = M + C['day_col']; qw = W - M - qx
plan = []
for r in R:
    blocks = []; h = len(wrap_plain(r['who'], font(True, WS), qw)) * int(WS * 1.35)
    for q in r['quotes']:
        t = (q['label'] + ' ' if q.get('label') else '') + '"' + q['text'] + '"'
        lines, sp = wrap_runs(t, q.get('red', []), QS, qw); blocks.append((lines, sp, q)); h += len(lines) * int(QS * 1.22) + 10
    if r.get('note'):
        nl = wrap_plain(r['note'], font(False, WS), qw); h += len(nl) * int(WS * 1.3) + 4
    plan.append((r, blocks, max(h, DS + PS + 40)))
need = sum(p[2] for p in plan); room = ap_y - 30 - top_rows
assert need <= room, ('the rows do not fit', need, room)
gap = (room - need) / len(plan)
y = top_rows
for n, (r, blocks, h) in enumerate(plan):
    y0 = y + gap * 0.3; col = ACC[r['party']]
    d.rectangle((M, y0, M + 12, y0 + h - 6), fill=col)
    fd = font(True, DS); d.text((M + 34, y0), r['day'], font=fd, fill=INK)
    el(f'{r["id"]}.day', 'day', r['day'], True, DS, (M + 34, y0, M + 34 + fd.getlength(r['day']), y0 + DS), r['rests_on'])
    fp = font(False, PS); pl = wrap_plain(r['page'], fp, C['day_col'] - 60)
    for k, ln in enumerate(pl):
        yy = y0 + DS + 18 + k * int(PS * 1.25)
        d.text((M + 34, yy), ln, font=fp, fill=GREY); el(f'{r["id"]}.page.{k+1}', 'page', ln, False, PS, (M + 34, yy, M + 34 + fp.getlength(ln), yy + PS), r['rests_on'])
    yy = y0; fw = font(True, WS)
    for k, ln in enumerate(wrap_plain(r['who'], fw, qw)):
        d.text((qx, yy), ln, font=fw, fill=col); el(f'{r["id"]}.who.{k+1}', 'who', ln, True, WS, (qx, yy, qx + fw.getlength(ln), yy + WS), r.get('who_rests_on', r['rests_on'])); yy += int(WS * 1.35)
    for qn, (lines, sp, q) in enumerate(blocks, 1):
        yy = draw_runs(lines, sp, qx, yy, QS, False, INK, 'quote', f'{r["id"]}.q{qn}', r['rests_on'], int(QS * 1.22)) + 10
    if r.get('note'):
        fn = font(False, WS)
        for k, ln in enumerate(wrap_plain(r['note'], fn, qw)):
            d.text((qx, yy), ln, font=fn, fill=GREY); el(f'{r["id"]}.note.{k+1}', 'note', ln, False, WS, (qx, yy, qx + fn.getlength(ln), yy + WS), r['rests_on']); yy += int(WS * 1.3)
    y = y + h + gap
    if n < len(plan) - 1: d.line((M, y - gap * 0.35, W - M, y - gap * 0.35), fill='#d4d4d4', width=3)
# set apart: its own ground, joined to no row by any line or arrow
d.rounded_rectangle((M, ap_y, W - M, ap_y + ap_h), radius=24, fill=AP['ground'])
yy = ap_y + 40; ft = font(True, AP['title_size'])
for k, ln in enumerate(ap_title):
    d.text((M + 40, yy), ln, font=ft, fill=INK); el(f'AP.title.{k+1}', 'apart', ln, True, AP['title_size'], (M + 40, yy, M + 40 + ft.getlength(ln), yy + AP['title_size']), AP['rests_on']); yy += int(AP['title_size'] * 1.3)
yy += 10
for qn, (ls, sp) in enumerate(ap_q, 1):
    yy = draw_runs(ls, sp, M + 40, yy, AP['size'], False, INK, 'apart', f'AP.q{qn}', AP['rests_on'], int(AP['size'] * 1.25)) + 8
yy = foot_y
for k, ln in enumerate(foot_lines):
    d.text((M, yy), ln, font=ff, fill=GREY); el(f'F.{k+1}', 'foot', ln, False, FT['size'], (M, yy, M + ff.getlength(ln), yy + FT['size']), FT['rests_on']); yy += fp_
os.makedirs(a.out, exist_ok=True)
im.save(os.path.join(a.out, 'card.png'), optimize=False)
with open(os.path.join(a.out, 'card_elements.tsv'), 'w', encoding='utf-8', newline='') as fh_:
    w = csv.writer(fh_, delimiter='\t', lineterminator='\n')
    w.writerow(['id', 'kind', 'text', 'font', 'size_px', 'x0', 'y0', 'x1', 'y1', 'rests_on']); w.writerows(EL)
print('card written:', len(EL), 'strings; rows', len(R), '; spare height per row', int(gap))
