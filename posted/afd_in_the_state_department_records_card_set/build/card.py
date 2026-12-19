#!/usr/bin/env python3
"""card.py: draws the cards (the party in the State Department records) from an INPUT FOLDER.

  python3 -I build/card.py <input folder> <output folder>

The input folder holds documents.tsv, passages.tsv, crops.tsv, rows.tsv (may be absent when no card is of kind rows), card.tsv
(INPUT_FORMAT.md, column by column), the page images crops.tsv names, and, for stand-in input only, a file named STAND_IN.
Writes to the output folder: card_<n>.png (one a row of card.tsv), elements.tsv (every drawn string with its source), layout.tsv
(every drawn mark, crop, rule, band), counts.tsv (the counts this script computed from documents.tsv and passages.tsv),
entry_claims.tsv and entry_elements.tsv (the same strings in the columns of check_state_pack.py, ENTRY_FORM.md).
Exit 0: drawn. Exit 2: REFUSED (a line names the table, the row and the column). Exit 3: a crop or a card cannot be drawn within the
rules (legible at 390 px; at most 3750 px high); nothing is written for that card set.

Every word and number on a card is a cell of the input tables, a part of a cell (the excerpt of a passage, found letter for
letter), a count computed below from documents.tsv and passages.tsv, or a fixed label of LABELS. Nothing else is drawn.
(Prep round 1, 2026-12-18.)"""
import csv, os, re, sys
from PIL import Image, ImageDraw, ImageFont

# ======================= THE ONE TABLE: colours, type, fixed labels =======================
# Colours: LOOK.md section 2 (the member cards' values). No other colour is drawn; the crops keep the pages' own pixels.
PAPER, INK, SECOND, MUTED, HAIR, PANEL, ACCENT, ACCENT_TEXT = '#faf9f5', '#141413', '#4a4843', '#77736a', '#e1dcd0', '#eeebe2', '#c96442', '#9a3e20'
PALETTE = (PAPER, INK, SECOND, MUTED, HAIR, PANEL, ACCENT, ACCENT_TEXT)
# Type: Newsreader (headline about 650, big number 700) and Inter (400, 600, 700), from build/fonts only.
FONT_FILES = {'inter': 'inter.woff2', 'newsreader': 'newsreader.woff2'}
WEIGHTS = {'r': ('inter', 400), 'b': ('inter', 600), 'x': ('inter', 700), 'h': ('newsreader', 650), 'N': ('newsreader', 700)}
W, MAXH, MARGIN, SMALLEST = 3000, 3750, 135, 70      # 70 px at 3000 = 9 px at 390
SIZE = {'kicker': 70, 'headline': 104, 'headline2': 92, 'number': 300, 'label': 76, 'body': 72, 'small': 70}
# The fixed labels: the only words drawn that are typed in this file.
LABELS = {
    'by_year': 'DOCUMENTS, BY YEAR',
    'by_role': 'PASSAGES, BY WHAT THE PARTY IS IN THEM',
    'whose': 'Whose documents:',
    'class:center': 'Global Engagement Center',
    'class:contractor_or_grantee': 'contractor or grantee',
    'class:outside_study': 'outside study the Center held',
    'class:other': 'other',
    'role:subject_of_the_analysis': 'subject of the analysis',
    'role:its_accounts_counted': 'its accounts counted',
    'role:said_to_be_promoted_by_others': 'said to be promoted by others',
    'role:named_in_a_list': 'named in a list',
    'role:citation_only': 'citation only',
    'platform': 'Of these, documents that report something sent to a platform or asked of one:',
    'copies_left_out': 'Copies of a document are counted once.',
    'about': 'What it is about:',
    'typeset': 'The same words, typeset:',
    'sep': '  ·  ',
    'of': ' / ',
    'q': '"',
    'band': 'DESIGN ONLY: STAND-IN ROWS, NOT THE RECORD',
    # Round 1 (the real set; build/afd_cards.py): the set's fixed labels, Dec. 18, 2026
    'afd_by_year': 'DOCUMENTS, BY THE YEAR THEIR PAGES PRINT',
    'afd_whose': 'Whose documents:',
    'afd_platform': 'No page shows anything about the party sent to a platform or asked of one.',
    'afd_copies': 'Copies of a document are counted once.',
    'afd_typeset': 'The same words, typeset:',
    'afd_trunc': ' ...',
    'afd_all_a': 'ALL ',
    'afd_all_b': ' DOCUMENTS',
    'afd_places': 'Where:',
    'afd_about': 'What the mention pertains to:',
    'afd_apart_a': 'NOT COUNTED: ',
    'afd_apart_b': ' MORE DOCUMENTS THAT DO NOT NAME THE PARTY IN THEIR OWN TEXT',
    'afd_why': 'Not counted:',
    # Round 2: the record check's sentence for the foot of every card that shows a cut (round 2, change 3), letter for letter
    'afd_cut_foot': 'Cut from the page images; lines re-broken to fit, no word changed.',
}
CLASSES = ('center', 'contractor_or_grantee', 'outside_study', 'other')
ROLES = ('subject_of_the_analysis', 'its_accounts_counted', 'said_to_be_promoted_by_others', 'named_in_a_list', 'citation_only')
KINDS = ('count', 'crops', 'rows')
COLUMNS = {
    'documents.tsv': ('doc_id', 'date_as_printed', 'year', 'writer_class', 'writer_as_printed', 'recipients', 'file', 'pdf_page_first',
                      'pdf_page_last', 'state_first', 'state_last', 'in_the_page_words', 'reports_platform_action', 'platform_action_words',
                      'is_copy_of'),
    'passages.tsv': ('passage_id', 'doc_id', 'date_as_printed', 'file', 'pdf_page', 'number_printed', 'whose_words', 'pertains_to', 'role',
                     'excerpt', 'is_copy_of'),
    'crops.tsv': ('crop_id', 'card', 'order', 'passage_id', 'page_image', 'x0', 'y0', 'x1', 'y1', 'underline_boxes', 'label',
                  'typeset_first_words', 'typeset_last_words', 'key_first_words', 'key_last_words'),
    'rows.tsv': ('card', 'order', 'passage_id', 'first_words', 'last_words'),
    'card.tsv': ('card', 'kind', 'kicker', 'headline', 'number_label', 'foot'),
}
# ==========================================================================================
FD = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fonts')
LINE_390 = SMALLEST  # a crop's text line (an underline box's height) must be at least this tall on the card


class Refused(Exception):
    pass


class CannotDraw(Exception):
    pass


_fc = {}


def F(k, s):
    if (k, s) not in _fc:
        fam, wt = WEIGHTS[k]
        f = ImageFont.truetype(os.path.join(FD, FONT_FILES[fam]), s)
        f.set_variation_by_axes([32, wt] if fam == 'inter' else [wt, 72])
        _fc[(k, s)] = f
    return _fc[(k, s)]


# ---------------- reading and checking the input ----------------
def read(indir, name, need=True):
    p = os.path.join(indir, name)
    if not os.path.exists(p):
        if need:
            raise Refused(f'{name}: missing')
        return []
    with open(p, encoding='utf-8', newline='') as f:
        rd = csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE)
        cols = rd.fieldnames or []
        rows = list(rd)
    for c in COLUMNS[name]:
        if c not in cols:
            raise Refused(f'{name}: missing column {c!r}')
    for i, r in enumerate(rows, 2):
        for k, v in r.items():
            if v is None:
                raise Refused(f'{name} line {i}: fewer cells than columns')
            if re.search('[\u2018\u2019\u201c\u201d]', v):
                raise Refused(f'{name} line {i} column {k}: a curly quotation mark (straight quotes only)')
    return rows


def norm(t):
    return re.sub(r'\s+', ' ', t).strip()


def part(excerpt, first, last, where):
    """The run of the excerpt from `first` to the end of `last` (after it), letter for letter; whole excerpt when both empty."""
    if not first and not last:
        return excerpt
    i = excerpt.find(first)
    if i < 0 or not first:
        raise Refused(f'{where}: first words {first!r} are not in the excerpt letter for letter')
    if excerpt.find(first, i + 1) >= 0:
        raise Refused(f'{where}: first words {first!r} stand more than once in the excerpt: give more words')
    j = excerpt.find(last, i)
    while j >= 0 and j + len(last) < i + len(first):
        j = excerpt.find(last, j + 1)
    if j < 0 or not last:
        raise Refused(f'{where}: last words {last!r} are not in the excerpt after the first words')
    if excerpt.find(last, j + 1) >= 0:
        raise Refused(f'{where}: last words {last!r} stand more than once after the first words: give more words')
    return excerpt[i:j + len(last)]


def load(indir):
    T = {n: read(indir, n, need=(n != 'rows.tsv')) for n in COLUMNS}
    docs = {}
    for r in T['documents.tsv']:
        if r['doc_id'] in docs:
            raise Refused(f'documents.tsv: doc_id {r["doc_id"]} twice')
        if r['writer_class'] not in CLASSES:
            raise Refused(f'documents.tsv {r["doc_id"]} column writer_class: {r["writer_class"]!r} is not one of {CLASSES}')
        if not re.fullmatch(r'\d{4}', r['year']):
            raise Refused(f'documents.tsv {r["doc_id"]} column year: {r["year"]!r}')
        if r['reports_platform_action'] not in ('yes', 'no'):
            raise Refused(f'documents.tsv {r["doc_id"]} column reports_platform_action: {r["reports_platform_action"]!r} (yes or no)')
        docs[r['doc_id']] = r
    for r in docs.values():
        if r['is_copy_of'] and (r['is_copy_of'] not in docs or docs[r['is_copy_of']]['is_copy_of']):
            raise Refused(f'documents.tsv {r["doc_id"]} column is_copy_of: {r["is_copy_of"]!r} is no original doc_id')
    pas = {}
    for r in T['passages.tsv']:
        if r['passage_id'] in pas:
            raise Refused(f'passages.tsv: passage_id {r["passage_id"]} twice')
        if r['doc_id'] not in docs:
            raise Refused(f'passages.tsv {r["passage_id"]} column doc_id: {r["doc_id"]!r} is no row of documents.tsv')
        if r['role'] not in ROLES:
            raise Refused(f'passages.tsv {r["passage_id"]} column role: {r["role"]!r} is not one of {ROLES}')
        pas[r['passage_id']] = r
    for r in pas.values():
        if r['is_copy_of'] and r['is_copy_of'] not in pas:
            raise Refused(f'passages.tsv {r["passage_id"]} column is_copy_of: {r["is_copy_of"]!r} is no passage_id')
    standin = any(k.startswith('STANDIN') for k in list(docs) + list(pas))
    if standin and not os.path.exists(os.path.join(indir, 'STAND_IN')):
        raise Refused('rows with STANDIN ids and no file STAND_IN in the input folder: the stand-in band would not be drawn')
    cards = T['card.tsv']
    for i, r in enumerate(cards, 1):
        if r['card'] != str(i) or r['kind'] not in KINDS:
            raise Refused(f'card.tsv line {i + 1}: card must be {i} and kind one of {KINDS}')
    if not cards or cards[0]['kind'] != 'count':
        raise Refused('card.tsv: card 1 must be of kind count')
    crops = sorted(T['crops.tsv'], key=lambda r: (int(r['card']), int(r['order'])))
    for r in crops:
        w = f'crops.tsv {r["crop_id"]}'
        if r['passage_id'] not in pas:
            raise Refused(f'{w} column passage_id: {r["passage_id"]!r} is no row of passages.tsv')
        if not r['card'].isdigit() or not (1 <= int(r['card']) <= len(cards)) or cards[int(r['card']) - 1]['kind'] not in ('count', 'crops'):
            raise Refused(f'{w} column card: {r["card"]!r} is no card of kind count or crops')
        try:
            box = tuple(int(r[k]) for k in ('x0', 'y0', 'x1', 'y1'))
            ubs = [tuple(int(v) for v in b.split(',')) for b in r['underline_boxes'].split(';') if b.strip()]
        except ValueError:
            raise Refused(f'{w}: the crop box or underline_boxes are not whole numbers (x0,y0,x1,y1;...)')
        if not (box[0] < box[2] and box[1] < box[3]):
            raise Refused(f'{w}: the crop box is empty')
        if not ubs or any(len(b) != 4 for b in ubs):
            raise Refused(f'{w} column underline_boxes: give one or more boxes x0,y0,x1,y1 separated by ;')
        for b in ubs:
            if not (box[0] <= b[0] < b[2] <= box[2] and box[1] <= b[1] < b[3] <= box[3]):
                raise Refused(f'{w}: underline box {b} lies outside its crop box {box}')
        img = r['page_image'] if os.path.isabs(r['page_image']) else os.path.join(indir, r['page_image'])
        if not os.path.exists(img):
            raise Refused(f'{w} column page_image: {r["page_image"]!r} not found')
        r['_box'], r['_ubs'], r['_img'] = box, ubs, img
        ex = pas[r['passage_id']]['excerpt']
        r['_typeset'] = part(ex, r['typeset_first_words'], r['typeset_last_words'], w + ' (typeset)')
        r['_key'] = part(r['_typeset'], r['key_first_words'], r['key_last_words'], w + ' (key)') if (r['key_first_words'] or r['key_last_words']) else ''
        if not r['label'].strip():
            raise Refused(f'{w} column label: empty')
    rows = sorted(T['rows.tsv'], key=lambda r: (int(r['card']), int(r['order'])))
    for r in rows:
        w = f'rows.tsv card {r["card"]} order {r["order"]}'
        if r['passage_id'] not in pas:
            raise Refused(f'{w} column passage_id: {r["passage_id"]!r} is no row of passages.tsv')
        if not r['card'].isdigit() or not (1 <= int(r['card']) <= len(cards)) or cards[int(r['card']) - 1]['kind'] != 'rows':
            raise Refused(f'{w} column card: {r["card"]!r} is no card of kind rows')
        r['_line'] = part(pas[r['passage_id']]['excerpt'], r['first_words'], r['last_words'], w)
    for c in cards:
        if c['kind'] == 'crops' and not any(r['card'] == c['card'] for r in crops):
            raise Refused(f'card.tsv card {c["card"]}: kind crops and no row of crops.tsv')
        if c['kind'] == 'rows' and not any(r['card'] == c['card'] for r in rows):
            raise Refused(f'card.tsv card {c["card"]}: kind rows and no row of rows.tsv')
    return dict(docs=docs, pas=pas, cards=cards, crops=crops, rows=rows, standin=os.path.exists(os.path.join(indir, 'STAND_IN')))


def compute_counts(docs, pas):
    """The counts the card prints. A document with is_copy_of is not counted; a passage with is_copy_of, or of a document that is a
    copy, is not counted."""
    orig = [d for d in docs.values() if not d['is_copy_of']]
    op = [p for p in pas.values() if not p['is_copy_of'] and not docs[p['doc_id']]['is_copy_of']]
    C = {'distinct_documents': len(orig), 'distinct_passages': len(op), 'copies_left_out': len(docs) - len(orig),
         'platform_yes': sum(d['reports_platform_action'] == 'yes' for d in orig)}
    ys = sorted({int(d['year']) for d in orig})
    for y in range(ys[0], ys[-1] + 1) if ys else []:
        C[f'year:{y}'] = sum(int(d['year']) == y for d in orig)
    for k in CLASSES:
        C[f'class:{k}'] = sum(d['writer_class'] == k for d in orig)
    for k in ROLES:
        C[f'role:{k}'] = sum(p['role'] == k for p in op)
    return C


# ---------------- drawing ----------------
class Card:
    def __init__(self, num, of, standin):
        self.num, self.of = num, of
        self.im = Image.new('RGB', (W, MAXH + 1500), PAPER)
        self.dr = ImageDraw.Draw(self.im)
        self.el, self.lay = [], []
        self.top = 0
        if standin:
            self.band(0)
            self.top = 150

    def put(self, x, y, text, src, k, s, col, base=None):
        """One string with the top of its line at y (base: the size whose baseline the line shares). Every drawn string passes here."""
        if s < SMALLEST:
            raise CannotDraw(f'a string under {SMALLEST} px: {text[:40]!r}')
        base = base or s
        xy = (round(x), round(y + base * 0.95))
        self.dr.text(xy, text, font=F(k, s), fill=col, anchor='ls')
        bb = self.dr.textbbox(xy, text, font=F(k, s), anchor='ls')
        self.el.append(dict(card=self.num, element=f'c{self.num}.e{len(self.el) + 1}', text=text, source=src, font=k, size=s, color=col,
                            x0=bb[0], y0=bb[1], x1=bb[2], y1=bb[3]))

    def text(self, x, y, runs, width, lh=1.22):
        """runs: (text, src, font, size, colour). Wrapped at spaces to `width`; a run's words on one line are drawn as one string."""
        toks = []
        for ri, (t, src, k, s, col) in enumerate(runs):
            if t[:1].isspace() and toks:
                toks[-1] = (toks[-1][0], True, toks[-1][2])
            for m in re.finditer(r'(\S+)(\s*)', t):
                toks.append((m.group(1), bool(m.group(2)), ri))
        lines, cur, cw = [], [], 0.0
        for w_, sp, ri in toks:
            k, s = runs[ri][2], runs[ri][3]
            wl = F(k, s).getlength(w_)
            if cur and cw + wl > width:
                lines.append(cur); cur, cw = [], 0.0
            cur.append((w_, sp, ri)); cw += wl + (F(k, s).getlength(' ') if sp else 0)
        if cur:
            lines.append(cur)
        for ln in lines:
            size = max(runs[ri][3] for _, _, ri in ln)
            xx, i = x, 0
            while i < len(ln):
                j = i
                while j + 1 < len(ln) and ln[j + 1][2] == ln[i][2] and ln[j][1]:
                    j += 1
                seg = ' '.join(w_ for w_, _, _ in ln[i:j + 1])
                t, src, k, s, col = runs[ln[i][2]]
                self.put(xx, y, seg, src, k, s, col, size)
                xx += F(k, s).getlength(seg) + (F(k, s).getlength(' ') if ln[j][1] else 0)
                i = j + 1
            y += size * lh
        return y

    def mark(self, kind, box, col, detail=''):
        x0, y0, x1, y1 = (round(v) for v in box)
        if col:
            self.dr.rectangle([x0, y0, x1 - 1, y1 - 1], fill=col)
        self.lay.append(dict(card=self.num, kind=kind, x0=x0, y0=y0, x1=x1, y1=y1, color=col or '', detail=detail))

    def rule(self, y):
        self.mark('rule', (MARGIN, y, W - MARGIN, y + 4), HAIR)

    def band(self, y):
        self.mark('band', (0, y, W, y + 130), ACCENT_TEXT)
        self.put(MARGIN, y + 30, LABELS['band'], 'label:band', 'x', 72, PAPER)

    def kicker(self, text, src):
        y = self.top + 110
        f = F('b', SIZE['kicker'])
        x = MARGIN
        if self.of > 1:
            s = f'{self.num}{LABELS["of"]}{self.of}'
            xr = W - MARGIN - f.getlength(s)
            self.put(xr, y, s, f'kicker_count:{self.num}/{self.of}', 'b', SIZE['kicker'], SECOND)
            width = xr - 60 - x
        else:
            width = W - 2 * MARGIN
        if f.getlength(text) > width:
            raise CannotDraw(f'card {self.num}: the kicker is wider than its line: {text!r}')
        self.put(x, y, text, src, 'b', SIZE['kicker'], MUTED)
        self.rule(y + 120)
        return y + 120 + 64

    def finish(self, y, standin):
        y = round(y + 70)
        if standin:
            self.band(y); y += 130
        if y > MAXH:
            raise CannotDraw(f'card {self.num} is {y} px high; the rule allows {MAXH}: shorten its cells, or move a crop to another card')
        self.H = y
        self.im = self.im.crop((0, 0, W, y))


def strips_of(page, box, k=2):
    """The text lines of a crop (rows with dark pixels), each cut in k pieces at the word gaps nearest its k-th parts: page boxes."""
    import numpy as np
    a = np.array(page.convert('L').crop(box)) < 140
    rows = np.where(a.any(1))[0]
    if not len(rows):
        raise CannotDraw('a crop with no dark pixels')
    bands, s0, prev = [], rows[0], rows[0]
    for r in rows[1:]:
        if r > prev + 3:
            bands.append((s0, prev)); s0 = r
        prev = r
    bands.append((s0, prev))
    bands = [b for b in bands if b[1] - b[0] >= 6]   # a sliver of a neighbouring line at the crop's edge is no line
    out = []
    for b0, b1 in bands:
        y0, y1 = box[1] + max(0, b0 - 6), box[1] + min(a.shape[0], b1 + 8)
        cols = np.where(a[b0:b1 + 1].any(0))[0]
        gaps = [(cols[i - 1] + cols[i]) // 2 for i in range(1, len(cols)) if cols[i] - cols[i - 1] > 7]
        c0, c1 = box[0] + max(0, cols[0] - 6), box[0] + min(a.shape[1], cols[-1] + 7)
        cuts = []
        for q in range(1, k):
            want = cols[0] + (cols[-1] - cols[0]) * q / k
            free = [v for v in gaps if box[0] + v not in cuts]
            if free:
                cuts.append(box[0] + int(min(free, key=lambda v: abs(v - want))))
        edges = [c0] + sorted(set(cuts)) + [c1]
        out += [(edges[i], y0, edges[i + 1], y1) for i in range(len(edges) - 1)]
    return out


def crop_block(c, x, y, r, pas, max_bottom):
    """Label, the crop on the soft mat with the key sentence underlined, what it is about, the same words typeset. Returns the new y.
    The crop is enlarged until each underlined line is at least LINE_390 px tall on the card; if it is too wide for that, each line
    is cut in two (the Bill Clinton excerpt card); if it cannot be drawn so within the card, CannotDraw."""
    p = pas[r['passage_id']]
    width = W - MARGIN - x
    y = c.text(x, y, [(r['label'], f'cell:crops.tsv:{r["crop_id"]}:label', 'b', SIZE['small'], SECOND)], width, lh=1.18) + 14
    y = round(y)
    page = Image.open(r['_img']).convert('RGB')
    box, ubs = r['_box'], r['_ubs']
    mat, inner, gap = 32, 20, 16
    avail_w = width - 2 * mat - 2 * inner
    need = LINE_390 / min(b[3] - b[1] for b in ubs)
    # after the crop: what it is about and the typeset words (measured by drawing on a scratch card)
    after = measure_after(r, p, width)
    room = max_bottom - y - 2 * mat - 2 * inner - after
    pieces = [box]
    sc = min(avail_w / (box[2] - box[0]), room / (box[3] - box[1]), 3.6)
    for k in (2, 3):
        if sc >= need:
            break
        ps = strips_of(page, box, k)
        s2 = min(avail_w / max(b[2] - b[0] for b in ps), (room - gap * (len(ps) - 1)) / sum(b[3] - b[1] for b in ps), 3.6)
        if s2 > sc:
            pieces, sc = ps, s2
    if sc < need:
        if True:
            raise CannotDraw(f'crops.tsv {r["crop_id"]}: at the largest scale that fits ({sc:.2f}) its underlined lines stand under '
                             f'{LINE_390} px on the card (9 px at 390): give a tighter crop, or move it to a card of its own')
    hts = [round((b[3] - b[1]) * sc) for b in pieces]
    tot = sum(hts) + gap * (len(pieces) - 1) + 2 * inner
    c.mark('panel', (x, y, W - MARGIN, y + tot + 2 * mat), PANEL)
    wmax = max(round((b[2] - b[0]) * sc) for b in pieces)
    c.mark('sheet', (x + mat, y + mat, x + mat + wmax + 2 * inner, y + mat + tot), '#ffffff', 'the page white under the crop')
    yy, X0 = y + mat + inner, x + mat + inner
    for b, h in zip(pieces, hts):
        w2 = round((b[2] - b[0]) * sc)
        c.im.paste(page.crop(b).resize((w2, h), Image.LANCZOS), (X0, yy))
        c.lay.append(dict(card=c.num, kind='crop', x0=X0, y0=yy, x1=X0 + w2, y1=yy + h, color='',
                          detail=f'{r["crop_id"]} page_box={b[0]},{b[1]},{b[2]},{b[3]} scale={sc:.3f}'))
        for u in ubs:
            if u[1] < b[3] and u[3] > b[1] and u[0] < b[2] and u[2] > b[0]:
                ux0, ux1 = max(u[0], b[0]), min(u[2], b[2])
                if len(pieces) > 1:   # cut line by line: the underline stands in the gap under the strip, off the page's pixels
                    ytop = yy + h + 2
                else:
                    ytop = min(yy + round((min(u[3], b[3]) - b[1]) * sc) + 2, yy + h + 1)
                c.mark('underline', (X0 + round((ux0 - b[0]) * sc), ytop, X0 + round((ux1 - b[0]) * sc), ytop + 9), ACCENT,
                       f'{r["crop_id"]} line_px_on_card={round((u[3] - u[1]) * sc)} page_box={u[0]},{u[1]},{u[2]},{u[3]}')
        yy += h + gap
    y = y + tot + 2 * mat + 40
    return draw_after(c, x, y, r, p, width)


def after_runs(r, p):
    src_t = f'part:passages.tsv:{p["passage_id"]}:excerpt'
    t = r['_typeset']; k = r['_key']
    if k:
        i = t.find(k)
        runs = [(t[:i], src_t, 'r', SIZE['body'], INK), (k, src_t, 'x', SIZE['body'], INK), (t[i + len(k):], src_t, 'r', SIZE['body'], INK)]
        runs = [z for z in runs if z[0].strip()]
    else:
        runs = [(t, src_t, 'r', SIZE['body'], INK)]
    return ([(LABELS['about'] + ' ', 'label:about', 'b', SIZE['body'], INK), (p['pertains_to'], f'cell:passages.tsv:{p["passage_id"]}:pertains_to', 'r', SIZE['body'], INK)],
            [(LABELS['typeset'] + ' ', 'label:typeset', 'b', SIZE['body'], SECOND)] + runs)


def draw_after(c, x, y, r, p, width):
    a, t = after_runs(r, p)
    y = c.text(x, y, a, width) + 18
    return c.text(x, y, t, width, lh=1.24)


def measure_after(r, p, width):
    s = Card(0, 1, False)
    return draw_after(s, MARGIN, 0, r, p, width) + 40


def foot(c, y, cd):
    c.rule(y); y += 38
    return c.text(MARGIN, y, [(cd['foot'], f'cell:card.tsv:{cd["card"]}:foot', 'r', SIZE['small'], MUTED)], W - 2 * MARGIN, lh=1.2)


def foot_height(cd):
    s = Card(0, 1, False)
    return foot(s, 0, cd) + 70 + 40


def count_card(D, C, cd, N):
    c = Card(1, N, D['standin'])
    y = c.kicker(cd['kicker'], 'cell:card.tsv:1:kicker')
    y = c.text(MARGIN, y, [(cd['headline'], 'cell:card.tsv:1:headline', 'h', SIZE['headline'], INK)], W - 2 * MARGIN, lh=1.06) + 44
    # the number, its accent bar, its label and the line of writer classes; at the right the bars by year
    top = y; num = str(C['distinct_documents'])
    c.put(MARGIN + 60, top - 60, num, 'count:distinct_documents', 'N', SIZE['number'], INK)
    nw = F('N', SIZE['number']).getlength(num)
    lx = MARGIN + 60 + nw + 50; rx = 1880
    ly = c.text(lx, top + 6, [(cd['number_label'], 'cell:card.tsv:1:number_label', 'b', SIZE['label'], INK)], rx - 80 - lx, lh=1.14)
    # by year: one column a year, on one scale, at the right of the number
    years = sorted(int(k[5:]) for k in C if k.startswith('year:'))
    yt = c.text(rx, top, [(LABELS['by_year'], 'label:by_year', 'b', SIZE['small'], MUTED)], W - MARGIN - rx) + 10
    hmax = 140; vmax = max(C[f'year:{v}'] for v in years) or 1
    cw = (W - MARGIN - rx) / max(len(years), 1); bw = min(150, cw * 0.6)
    base = yt + 86 + hmax
    for i, v in enumerate(years):
        n = C[f'year:{v}']; cx = rx + i * cw + cw / 2
        h = round(hmax * n / vmax)
        if n:
            c.mark('bar', (cx - bw / 2, base - h, cx + bw / 2, base), INK, f'year:{v} value={n} scale={hmax / vmax:.4f}')
        s = str(n); c.put(cx - F('x', SIZE['small']).getlength(s) / 2, base - h - 86, s, f'count:year:{v}', 'x', SIZE['small'], INK)
        s = str(v); c.put(cx - F('b', SIZE['small']).getlength(s) / 2, base + 12, s, f'count_key:year:{v}', 'b', SIZE['small'], SECOND)
    ly = max(ly + 12, top + 290, base + 100)
    # whose documents; how many report something sent to or asked of a platform; copies
    runs = [(LABELS['whose'] + ' ', 'label:whose', 'b', SIZE['small'], SECOND)]
    first = True
    for k in CLASSES:
        if not C[f'class:{k}']:
            continue
        if not first:
            runs.append((LABELS['sep'], 'label:sep', 'r', SIZE['small'], SECOND))
        runs += [(LABELS[f'class:{k}'] + ' ', f'label:class:{k}', 'r', SIZE['small'], SECOND), (str(C[f'class:{k}']), f'count:class:{k}', 'x', SIZE['small'], INK)]
        first = False
    wide = W - 2 * MARGIN - 60
    ly = c.text(MARGIN + 60, ly, runs, wide, lh=1.2) + 4
    runs = [(LABELS['platform'] + ' ', 'label:platform', 'r', SIZE['small'], SECOND), (str(C['platform_yes']), 'count:platform_yes', 'x', SIZE['small'], INK)]
    if C['copies_left_out']:
        runs += [(LABELS['sep'], 'label:sep', 'r', SIZE['small'], SECOND), (LABELS['copies_left_out'], 'label:copies_left_out', 'r', SIZE['small'], SECOND)]
    ly = c.text(MARGIN + 60, ly, runs, wide, lh=1.2)
    c.mark('bar', (MARGIN, top + 4, MARGIN + 20, ly), ACCENT, 'the accent bar of the number')
    y = ly + 40
    c.rule(y); y += 40
    # passages by role: one row of five, each a short bar on one scale with its number and label
    y = c.text(MARGIN, y, [(LABELS['by_role'], 'label:by_role', 'b', SIZE['small'], MUTED)], W - 2 * MARGIN) + 16
    vmax = max(C[f'role:{k}'] for k in ROLES) or 1
    colw = (W - 2 * MARGIN) / len(ROLES); bmax = colw - 60
    for i, k in enumerate(ROLES):
        x = MARGIN + i * colw; n = C[f'role:{k}']
        c.mark('track', (x, y + 14, x + bmax, y + 34), HAIR, k)
        if n:
            c.mark('bar', (x, y + 14, x + round(bmax * n / vmax), y + 34), INK, f'role:{k} value={n} scale={bmax / vmax:.4f}')
        c.put(x, y + 50, str(n), f'count:role:{k}', 'x', SIZE['small'], INK)
        yl = c.text(x + F('x', SIZE['small']).getlength(str(n)) + 22, y + 50, [(LABELS[f'role:{k}'], f'label:role:{k}', 'r', SIZE['small'], SECOND)],
                    colw - 70 - F('x', SIZE['small']).getlength(str(n)), lh=1.12)
        ybot = max(ybot, yl) if i else yl
    y = ybot + 30
    c.rule(y); y += 44
    mine = [r for r in D['crops'] if r['card'] == '1']
    fh = foot_height(cd)
    for r in mine:
        y = crop_block(c, MARGIN, y, r, D['pas'], MAXH - fh - (130 if D['standin'] else 0) - 6) + 40
    y = foot(c, y, cd)
    c.finish(y, D['standin'])
    return c


def crops_card(D, cd, N):
    c = Card(int(cd['card']), N, D['standin'])
    y = c.kicker(cd['kicker'], f'cell:card.tsv:{cd["card"]}:kicker')
    if cd['headline']:
        y = c.text(MARGIN, y, [(cd['headline'], f'cell:card.tsv:{cd["card"]}:headline', 'h', SIZE['headline2'], INK)], W - 2 * MARGIN, lh=1.06) + 40
    mine = [r for r in D['crops'] if r['card'] == cd['card']]
    fh = foot_height(cd)
    limit = MAXH - fh - (130 if D['standin'] else 0)
    for i, r in enumerate(mine):
        share = (limit - y) / (len(mine) - i)
        y = crop_block(c, MARGIN, y, r, D['pas'], y + share - 50) + 30
        if i < len(mine) - 1:
            c.rule(y); y += 44
    y = foot(c, y, cd)
    c.finish(y, D['standin'])
    return c


def rows_card(D, cd, N):
    c = Card(int(cd['card']), N, D['standin'])
    y = c.kicker(cd['kicker'], f'cell:card.tsv:{cd["card"]}:kicker')
    if cd['headline']:
        y = c.text(MARGIN, y, [(cd['headline'], f'cell:card.tsv:{cd["card"]}:headline', 'h', SIZE['headline2'], INK)], W - 2 * MARGIN, lh=1.06) + 30
    for r in [r for r in D['rows'] if r['card'] == cd['card']]:
        p = D['pas'][r['passage_id']]
        c.rule(y); y += 36
        pid = p['passage_id']
        c.mark('bullet', (MARGIN, y + 26, MARGIN + 26, y + 52), ACCENT)
        x = MARGIN + 60
        y = c.text(x, y, [(p['date_as_printed'], f'cell:passages.tsv:{pid}:date_as_printed', 'x', SIZE['small'], INK),
                          (LABELS['sep'], 'label:sep', 'r', SIZE['small'], SECOND),
                          (p['whose_words'], f'cell:passages.tsv:{pid}:whose_words', 'r', SIZE['small'], SECOND),
                          (LABELS['sep'], 'label:sep', 'r', SIZE['small'], SECOND),
                          (p['number_printed'], f'cell:passages.tsv:{pid}:number_printed', 'r', SIZE['small'], SECOND)], W - MARGIN - x, lh=1.18) + 6
        y = c.text(x, y, [(LABELS['q'] + r['_line'] + LABELS['q'], f'quoted_part:passages.tsv:{pid}:excerpt', 'r', SIZE['body'], INK)], W - MARGIN - x, lh=1.24) + 26
    y = foot(c, y, cd)
    c.finish(y, D['standin'])
    return c


def write_tsv(path, cols, rows):
    with open(path, 'w', encoding='utf-8', newline='') as f:
        f.write('\t'.join(cols) + '\n')
        for r in rows:
            f.write('\t'.join(str(r.get(k, '')).replace('\t', ' ').replace('\n', ' ') for k in cols) + '\n')


def entry_tables(D, cards, out):
    """The drawn strings in the columns of check_state_pack.py (claims: id kind value document page printed_as;
    elements: element kind text claims). A quotation claim is the typeset part (or the rows-card line) at its passage's file and pdf page."""
    claims, els = [], []
    for r in D['crops']:
        p = D['pas'][r['passage_id']]
        claims.append(dict(id=f'Q.{r["crop_id"]}', kind='quote', value=r['_typeset'], document=p['file'], page=p['pdf_page'], printed_as=''))
    for r in D['rows']:
        p = D['pas'][r['passage_id']]
        claims.append(dict(id=f'Q.row.{r["card"]}.{r["order"]}', kind='quote', value=r['_line'], document=p['file'], page=p['pdf_page'], printed_as=''))
    for p in D['pas'].values():
        claims.append(dict(id=f'D.{p["passage_id"]}', kind='date', value=p['date_as_printed'], document=p['file'], page=p['pdf_page'], printed_as=p['date_as_printed']))
    crop_by_pid = {}
    for r in D['crops']:
        crop_by_pid.setdefault(r['passage_id'], []).append(r)
    for c in cards:
        for e in c.el:
            src = e['source']; kind, cl = 'text', ''
            m = re.match(r'(part|quoted_part|cell):passages\.tsv:([^:]+):(\w+)', src)
            if m and m.group(3) == 'excerpt':
                pid = m.group(2); kind = 'quote'
                cands = [f'Q.{r["crop_id"]}' for r in crop_by_pid.get(pid, [])] + [f'Q.row.{r["card"]}.{r["order"]}' for r in D['rows'] if r['passage_id'] == pid]
                cl = ' '.join(cands)
            elif m and m.group(3) == 'date_as_printed':
                kind, cl = 'date', f'D.{m.group(2)}'
            elif src.startswith('count'):
                kind = 'count'
            elif src.endswith(':foot'):
                kind = 'foot'
            elif src.endswith(':headline'):
                kind = 'headline'
            els.append(dict(element=e['element'], kind=kind, text=e['text'], claims=cl))
    write_tsv(os.path.join(out, 'entry_claims.tsv'), ('id', 'kind', 'value', 'document', 'page', 'printed_as'), claims)
    write_tsv(os.path.join(out, 'entry_elements.tsv'), ('element', 'kind', 'text', 'claims'), els)


def main(argv):
    if len(argv) != 3:
        print(__doc__); return 2
    indir, out = argv[1], argv[2]
    try:
        D = load(indir)
        C = compute_counts(D['docs'], D['pas'])
        N = len(D['cards'])
        cards = []
        for cd in D['cards']:
            cards.append({'count': lambda: count_card(D, C, cd, N), 'crops': lambda: crops_card(D, cd, N), 'rows': lambda: rows_card(D, cd, N)}[cd['kind']]())
    except Refused as e:
        print('REFUSED:', e); return 2
    except CannotDraw as e:
        print('CANNOT DRAW:', e); return 3
    os.makedirs(out, exist_ok=True)
    els, lay = [], []
    for c in cards:
        c.im.save(os.path.join(out, f'card_{c.num}.png'))
        els += c.el; lay += c.lay
        print(f'card_{c.num}.png {W} x {c.H}')
    write_tsv(os.path.join(out, 'elements.tsv'), ('card', 'element', 'text', 'source', 'font', 'size', 'color', 'x0', 'y0', 'x1', 'y1'), els)
    write_tsv(os.path.join(out, 'layout.tsv'), ('card', 'kind', 'x0', 'y0', 'x1', 'y1', 'color', 'detail'), lay)
    write_tsv(os.path.join(out, 'counts.tsv'), ('count', 'value'), [dict(count=k, value=v) for k, v in C.items()])
    write_tsv(os.path.join(out, 'cards.tsv'), ('card', 'kind', 'width', 'height'), [dict(card=c.num, kind=D['cards'][c.num - 1]['kind'], width=W, height=c.H) for c in cards])
    entry_tables(D, cards, out)
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
