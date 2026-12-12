"""build_figures.py --out <folder>: draws the two pictures of one entry from data/count.json and data/threads.json with the fonts in
build/fonts/: the count picture (headline, sub-line, the standing meetings, five bars to one scale, the two e-mails Twitter wrote first, the
strip of days, foot) and the threads picture (headline, sub-line, three column heads, three threads read left to right with arrows inside a
row, the band with no answer on a page read, the band of two more e-mails that name a suspension, foot). Writes count.png, threads.png,
count_elements.tsv and threads_elements.tsv (every drawn string with its place, type size and the reading it rests on; every bar, mark,
arrow and grey cell with its place). Reads only this folder; writes only into --out."""
import argparse, csv, datetime, json, os, re
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ap = argparse.ArgumentParser(); ap.add_argument('--out', required=True); ap.add_argument('--draft', action='store_true'); a = ap.parse_args()
FD = os.path.join(HERE, 'build', 'fonts')
_FC = {}
def font(bold, size):
    k = (bold, size)
    if k not in _FC: _FC[k] = ImageFont.truetype(os.path.join(FD, 'LiberationSans-Bold.ttf' if bold else 'LiberationSans-Regular.ttf'), size)
    return _FC[k]
NB = ' '
KEEP = re.compile(r"\b(?:Jan\.|Feb\.|March|April|May|June|July|Aug\.|Sept\.|Oct\.|Nov\.|Dec\.) \d{1,2}(?:, \d{4})?|Neema Guliani|Rand Paul|30-minute meeting|State3_Part_\d\d pp?\. [\d-]+|\(name blacked out\)")
def keep(t): return KEEP.sub(lambda m: m.group(0).replace(' ', NB), t)

class Pic:
    def __init__(self, C):
        self.C = C; self.W = C['size']; self.M = C['margin']
        self.im = Image.new('RGB', (self.W, self.W), '#ffffff'); self.d = ImageDraw.Draw(self.im); self.EL = []
    def el(self, i, kind, text, bold, size, box, rests=''):
        self.EL.append([i, kind, text, 'bold' if bold else 'regular', str(size), *[str(int(round(v))) for v in box], rests])
    def runs(self, text, reds):
        """words with a colour key: a word takes the key of the run (a substring) it lies inside; 0 = base."""
        text = keep(text); flag = [0] * len(text)
        for key, r in reds:
            r = keep(r); i = text.find(r); assert i >= 0, ('run not in its string', r, text)
            for k in range(i, i + len(r)): flag[k] = key
        out, pos = [], 0
        for w in text.split(' '):
            j = text.index(w, pos); core = w.strip('"(').rstrip('.,;:!?")'); k = j + w.index(core) if core else j
            ks = set(flag[k:k + len(core)]) if core else {0}
            out.append((w, ks.pop() if len(ks) == 1 else 0)); pos = j + len(w)
        return out
    def wrap(self, words, fonts, width):
        sp = fonts[0].getlength(' '); lines, cur, cw = [], [], 0
        for w, b in words:
            ww = fonts[b].getlength(w.replace(NB, ' '))
            if cur and cw + sp + ww > width:
                while cur and cur[-1][0] == '': cur.pop()
                lines.append(cur); cur, cw = [], 0
            if not cur and w == '': continue
            cw = cw + (sp if cur else 0) + ww; cur.append((w, b, ww))
        if cur: lines.append(cur)
        return lines, sp
    def block(self, idp, kind, text, size, width, x, y, cols, bolds, reds=(), pitch=1.25, rests='', measure=False, center=False):
        """draws (or only measures) a wrapped block; cols and bolds map a run key to a colour and a weight. Returns the y below it."""
        fonts = {k: font(bolds[k], size) for k in bolds}
        lines, sp = self.wrap(self.runs(text, reds), fonts, width)
        p = int(size * pitch)
        if measure: return y + len(lines) * p
        for n, ln in enumerate(lines):
            lw = sum(ww for _, _, ww in ln) + sp * (len(ln) - 1); xx = x + ((width - lw) / 2 if center else 0); x0 = xx
            for w, b, ww in ln:
                self.d.text((xx, y), w.replace(NB, ' '), font=fonts[b], fill=cols[b]); xx += ww + sp
            self.el(f'{idp}.{n+1}', kind, ' '.join(w for w, _, _ in ln).replace(NB, ' '), bolds[0], size, (x0, y, xx - sp, y + size), rests); y += p
        return y
    def arrow(self, idp, x1, y, x2, rests):
        c = self.C['line']; self.d.line((x1, y, x2 - 26, y), fill=c, width=8)
        self.d.polygon([(x2 - 30, y - 18), (x2 - 30, y + 18), (x2, y)], fill=c)
        self.EL.append([idp, 'arrow', rests, '', '0', str(int(x1)), str(int(y - 18)), str(int(x2)), str(int(y + 18)), rests])
    def save(self, out, name):
        self.im.save(os.path.join(out, name + '.png'), optimize=False)
        with open(os.path.join(out, name + '_elements.tsv'), 'w', encoding='utf-8', newline='') as fh:
            w = csv.writer(fh, delimiter='\t', lineterminator='\n')
            w.writerow(['id', 'kind', 'text', 'font', 'size_px', 'x0', 'y0', 'x1', 'y1', 'rests_on']); w.writerows(self.EL)

def top(P, C):
    M, W = P.M, P.W; IW = W - 2 * M
    H = C['headline']
    y = P.block('H1', 'headline', H['text'], H['size'], IW, M, M, {0: C['ink'], 1: C['red']}, {0: True, 1: True}, [(1, r) for r in H['red']], 1.15)
    y += 12
    S = C['subhead']
    y = P.block('H2', 'subhead', S['text'], S['size'], IW, M, y, {0: C['grey']}, {0: False}, (), 1.28)
    return y
def foot(P, C):
    M, W = P.M, P.W; IW = W - 2 * M; FT = C['foot']
    hs = [P.block('', 'foot', t, FT['size'], IW, M, 0, {0: C['grey']}, {0: False}, (), 1.3, measure=True) for t in FT['lines']]
    y = W - M - (sum(hs) + 10 * (len(hs) - 1)); y0 = y
    for n, t in enumerate(FT['lines']):
        y = P.block(f'F{n+1}', 'foot', t, FT['size'], IW, M, y, {0: C['grey']}, {0: False}, (), 1.3) + 10
    return y0
def who_q(P, C, idp, q, x, y, width, measure=False):
    """a who-line (day · who · page) over a quotation; returns the y below."""
    col = C['party'][q['party']]
    who = f"{q['day']}  ·  {q['who']}  ·  {q['page']}" + (f"  ·  {q['tail']}" if q.get('tail') else '')
    rest = f"{q['box']} {q['row']} {q['page']}"
    y = P.block(f'{idp}.who', 'who', who, C['who_size'], width, x, y, {0: col, 1: C['grey']}, {0: True, 1: False}, [(1, q['page'])], 1.3, rest, measure)
    y += 6
    for k, t in enumerate(q['texts']):
        y = P.block(f'{idp}.quote' + (f'{k+1}' if len(q['texts']) > 1 else ''), 'quote', '"' + t['text'] + '"', C['quote_size'], width, x, y,
                    {0: C['ink'], 1: C['red']}, {0: False, 1: True}, [(1, r) for r in t['red']], 1.2, rest + (f" ({t['box']})" if 'box' in t else ''), measure)
        y += 8
    return y

def count_picture(C):
    P = Pic(C); M, W = P.M, P.W; IW = W - 2 * M; G = 60
    y = top(P, C); fy = foot(P, C)
    # the standing meetings: band name, three columns
    y += C['gap']
    y = P.block('B1.name', 'band_name', C['meetings']['name'], C['band_size'], IW, M, y, {0: C['ink']}, {0: True}, (), 1.15, "this figure's own band name")
    y += 14; cw = (IW - 2 * G) / 3; ys = []
    for k, q in enumerate(C['meetings']['quotes']):
        ys.append(who_q(P, C, f'B1.q{k+1}', q, M + k * (cw + G), y, cw))
    y = max(ys) + C['gap']
    P.d.line((M, y - C['gap'] / 2, W - M, y - C['gap'] / 2), fill='#d6d6d6', width=3)
    # the bars
    B = C['bars']
    y = P.block('B2.title', 'panel_title', B['title'], C['band_size'], IW, M, y, {0: C['ink']}, {0: True}, (), 1.15, "the panel title as passed for these records")
    y = P.block('B2.note', 'panel_note', B['note'], C['subhead']['size'], IW, M, y + 4, {0: C['grey']}, {0: False}, (), 1.28, "words as passed for these records")
    y += 26
    LW = B['label_width']; bx = M + LW + 40; unit = B['unit_px']
    LH = [P.block('', 'bar_label', b['label'], B['label_size'], LW, M, 0, {0: C['ink']}, {0: False}, (), 1.15, measure=True) for b in B['bars']]
    rh = max(LH + [B['bar_h']])   # one row height for every bar
    for k, b in enumerate(B['bars']):
        lab_h = LH[k]; yc = y + rh / 2
        P.block(f'B2.bar{k+1}.label', 'bar_label', b['label'], B['label_size'], LW, M, yc - lab_h / 2, {0: C['ink']}, {0: False}, (), 1.15, b['rows'])
        L = b['n'] * unit; col = B['grey_bar'] if b['grey'] else B['bar']
        P.d.rectangle((bx, yc - B['bar_h'] / 2, bx + L, yc + B['bar_h'] / 2), fill=col)
        P.EL.append([f'B2.bar{k+1}.bar', 'bar', str(b['n']), '', '0', str(int(bx)), str(int(yc - B['bar_h'] / 2)), str(int(bx + L)), str(int(yc + B['bar_h'] / 2)), b['rows']])
        nf = font(True, B['num_size']); s = str(b['n'])
        P.d.text((bx + L + 28, yc - B['num_size'] * 0.56), s, font=nf, fill=C['ink'])
        P.el(f'B2.bar{k+1}.num', 'bar_number', s, True, B['num_size'], (bx + L + 28, yc - B['num_size'] * 0.56, bx + L + 28 + nf.getlength(s), yc + B['num_size'] * 0.44), b['rows'])
        y += rh + B['bar_gap']
    y += C['gap'] - B['bar_gap']
    P.d.line((M, y - C['gap'] / 2, W - M, y - C['gap'] / 2), fill='#d6d6d6', width=3)
    # the two e-mails Twitter wrote first, two columns
    T = C['twitter_first']
    y = P.block('B3.name', 'band_name', T['name'], C['band_size'], IW, M, y, {0: C['ink']}, {0: True}, (), 1.15, "the heading as passed for these records")
    y += 14; cw2 = (IW - G) / 2; ys = []
    for k, q in enumerate(T['quotes']):
        ys.append(who_q(P, C, f'B3.q{k+1}', q, M + k * (cw2 + G), y, cw2))
    y = max(ys) + C['gap']
    P.d.line((M, y - C['gap'] / 2, W - M, y - C['gap'] / 2), fill='#d6d6d6', width=3)
    # the strip: its label (the count in its one passed form, word for word), then the marks, then plain calendar ticks
    S = C['strip']
    y = P.block('B4.label', 'count_label', S['label'], S['label_size'], IW, M, y, {0: C['ink'], 1: C['party']['state'], 2: C['party']['twitter']},
                {0: False, 1: True, 2: True}, [(1, S['state_run']), (2, S['twitter_run'])], 1.28, "the count in its one passed form, word for word")
    y += 24
    d0 = datetime.date.fromisoformat(S['axis_from']); d1 = datetime.date.fromisoformat(S['axis_to'])
    span = (d1 - d0).days; x0, x1 = M + S['inset'], W - M - S['inset']
    def X(day): return x0 + (datetime.date.fromisoformat(day) - d0).days * (x1 - x0) / span
    mh, mw = S['mark_h'], S['mark_w']; ay = y + mh
    seen = {}
    for m in S['marks']:
        seen.setdefault(m['day'], []).append(m)
    for day, ms in sorted(seen.items()):
        xc = X(day); n = len(ms)
        for k, m in enumerate(ms):
            off = (k - (n - 1) / 2) * (mw + S['pair_gap'])
            col = C['party']['twitter'] if m['writer'] == 'Twitter' else C['party']['state']
            P.d.rectangle((xc + off - mw / 2, y, xc + off + mw / 2, ay), fill=col)
            P.EL.append([f"B4.mark.{m['row']}", 'mark', f"{m['row']} {day} {m['writer']}", '', '0', f'{xc + off - mw / 2:.1f}', str(int(y)), f'{xc + off + mw / 2:.1f}', str(int(ay)), f"{m['row']} {day}"])
    P.d.line((x0, ay + 4, x1, ay + 4), fill='#777777', width=3)
    for t in S['ticks']:
        xt = X(t['day']); P.d.line((xt, ay + 4, xt, ay + 26), fill='#777777', width=3)
        tf = font(False, S['tick_size']); tw = tf.getlength(t['label'])
        P.d.text((xt - tw / 2, ay + 32), t['label'], font=tf, fill=C['grey'])
        P.el(f"B4.tick.{t['day']}", 'tick', t['label'], False, S['tick_size'], (xt - tw / 2, ay + 32, xt + tw / 2, ay + 32 + S['tick_size']), 'calendar tick')
    yb = ay + 32 + S['tick_size']
    assert a.draft or yb <= fy - 30, ('the count picture does not fit', yb, fy)
    P.spare = fy - yb
    return P

def threads_picture(C):
    P = Pic(C); M, W = P.M, P.W; IW = W - 2 * M
    y = top(P, C); fy = foot(P, C)
    cols = C['columns']; G = C['col_gap']; xs = [M]
    for c in cols[:-1]: xs.append(xs[-1] + c + G)
    assert xs[-1] + cols[-1] <= W - M + 1, ('columns too wide', xs, cols)
    y += C['gap']
    hy = [P.block(f'C{k+1}.name', 'column_head', h, C['band_size'], cols[k], xs[k], y, {0: C['ink']}, {0: True}, (), 1.15, "this figure's own column head, as passed for these records")
          for k, h in enumerate(C['heads'])]
    y = max(hy) + 16
    P.d.line((M, y, W - M, y), fill='#bbbbbb', width=3); y += 30
    for t in C['threads']:
        tops, bots = [], []
        for k, cell in enumerate(t['cells']):
            idp = f"R{t['n']}.c{k+1}"
            if cell['kind'] == 'quote':
                bots.append(who_q(P, C, idp, cell, xs[k], y, cols[k])); tops.append(y)
            else:
                gy = y + 6; gh = P.block('', 'grey_cell', cell['text'], C['quote_size'], cols[k] - 48, xs[k] + 24, 0, {0: C['grey']}, {0: False}, (), 1.2, measure=True)
                P.d.rounded_rectangle((xs[k], gy, xs[k] + cols[k], gy + gh + 40), radius=18, fill='#eeeeee')
                P.EL.append([f'{idp}.cell', 'grey_box', cell['text'], '', '0', str(xs[k]), str(int(gy)), str(xs[k] + cols[k]), str(int(gy + gh + 40)), "this figure's own words, as passed for these records"])
                P.block(f'{idp}.grey', 'grey_cell', cell['text'], C['quote_size'], cols[k] - 48, xs[k] + 24, gy + 20, {0: C['grey']}, {0: False}, (), 1.2, "this figure's own words, as passed for these records")
                bots.append(gy + gh + 40); tops.append(y)
        for ar in t['arrows']:
            i, j = ar['from'], ar['to']
            ya = y + C['arrow_dy']
            x1, x2 = xs[i] + cols[i] + 14, xs[j] - 14
            if ar.get('label'):
                lf = font(True, C['who_size']); ly = ya - 22 - 2 * int(C['who_size'] * 1.2)
                for n, part in enumerate(ar['label']):
                    lw = lf.getlength(part); lx = (x1 + x2) / 2 - lw / 2
                    P.d.text((lx, ly + n * int(C['who_size'] * 1.2)), part, font=lf, fill=C['grey'])
                    P.el(f"R{t['n']}.arrow{i+1}{j+1}.label.{n+1}", 'arrow_label', part, True, C['who_size'], (lx, ly + n * int(C['who_size'] * 1.2), lx + lw, ly + n * int(C['who_size'] * 1.2) + C['who_size']), ar['rests'])
            P.arrow(f"R{t['n']}.arrow{i+1}{j+1}", x1, ya, x2, ar['rests'])
        y = max(bots) + C['row_gap']
        P.d.line((M, y - C['row_gap'] / 2, W - M, y - C['row_gap'] / 2), fill='#d6d6d6', width=3)
    # the band with no answer on a page read: one who-line, the quotations under it
    for bi, B in enumerate(C['bands']):
        y = P.block(f'N{bi+1}.name', 'band_name', B['name'], C['band_size'], IW, M, y, {0: C['ink']}, {0: True}, (), 1.15, "this figure's own band name, as passed for these records")
        y += 14
        n = len(B['quotes']); cw = (IW - C['col_gap'] * (n - 1)) / n; ys = []
        for k, q in enumerate(B['quotes']):
            ys.append(who_q(P, C, f'N{bi+1}.q{k+1}', q, M + k * (cw + C['col_gap']), y, cw))
        y = max(ys) + C['row_gap']
        if bi < len(C['bands']) - 1: P.d.line((M, y - C['row_gap'] / 2, W - M, y - C['row_gap'] / 2), fill='#d6d6d6', width=3)
    yb = y - C['row_gap']
    assert a.draft or yb <= fy - 30, ('the threads picture does not fit', yb, fy)
    P.spare = fy - yb
    return P

os.makedirs(a.out, exist_ok=True)
for name, fn in (('count', count_picture), ('threads', threads_picture)):
    C = json.load(open(os.path.join(HERE, 'data', name + '.json'), encoding='utf-8'))
    P = fn(C); P.save(a.out, name)
    print(f'{name}.png written: {len(P.EL)} elements; spare height above the foot {int(P.spare)} px')
