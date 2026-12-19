#!/usr/bin/env python3
"""afd_cards.py: draws the real card set (Germany's AfD in the State Department's records on its Global Engagement Center)
from the record's record (adapted by build/adapt.py with the set 'afd') and the record's cuts.

  python3 -I build/afd_cards.py <input folder> <output folder> <cuts folder>

The input folder holds documents.tsv and passages.tsv (the record's DOCUMENTS.tsv and PASSAGES_final.tsv, columns renamed by
adapt.py, values letter for letter), and the set's own tables card.tsv, blocks.tsv, pieces.tsv and groups.tsv (columns: COLUMNS
below). The cuts folder holds the record's cuts (card_materials/cuts); pieces.tsv names a cut by its file name only.
Writes: card_<n>.png, elements.tsv (every drawn string with its source), layout.tsv (every mark; every piece with its cut file, its
box inside the cut and its scale; every wash and underline), counts.tsv, cards.tsv, edges.tsv (the ink found on the four edges of
every piece: must be 0).
Exit 0 drawn; exit 2 REFUSED (the table, row and column); exit 3 CANNOT DRAW (a piece under 70 px a line, or a card over 3750 px).

Every word on a card is a cell of the input tables, a part of a cell found letter for letter (an excerpt; a pertains cell cut at a
sentence end), a count computed here, or a fixed label of card.py's LABELS. This script types no sentence of its own.
(Round 1, 2026-12-18; uses card.py's drawing table, colours and fonts.)"""
import csv, os, re, sys
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import card as K  # noqa: E402
from card import (Card, F, LABELS, W, MAXH, MARGIN, SIZE, INK, SECOND, MUTED, PANEL, ACCENT, ACCENT_TEXT, PAPER,  # noqa: E402
                  Refused, CannotDraw, write_tsv, part)

COLUMNS = {
    'documents.tsv': ('doc_id', 'counted', 'title', 'kind', 'date_as_printed', 'year', 'whose', 'writer_as_shown', 'copies', 'places', 'platform',
                      'pertains'),
    'passages.tsv': ('passage_id', 'doc_id', 'date_as_printed', 'file', 'pdf_page', 'whose_words', 'pertains_to', 'role', 'excerpt',
                     'is_copy_of'),
    'card.tsv': ('card', 'kind', 'kicker', 'headline', 'number_label', 'foot'),
    'blocks.tsv': ('card', 'block', 'order', 'label_head', 'label', 'ground', 'typeset', 'key'),
    'pieces.tsv': ('block', 'order', 'cut', 'x0', 'y0', 'x1', 'y1', 'key_x0', 'key_x1', 'gap_after', 'scale'),
    'groups.tsv': ('order', 'leading_words', 'drawn', 'after'),   # drawn: the record's words for the group (round 2, change 1); after: its bracket
    'lead_words.tsv': ('cut', 'words'),   # LEAD.md's exact words for a cut, copied letter for letter (tests/quote_check.py finds them there)
}
OURS = ('card.tsv', 'blocks.tsv', 'groups.tsv')   # lead_words.tsv keeps LEAD.md's characters   # our words: straight quotes only
NO_YEAR = 'no date printed'                       # the record's own cell for a document whose pages print no date
PLATFORM_NONE = 'no page shows it'                # the record's own cell: nothing sent to or asked of a platform
LINE_MIN = 70                                     # a piece's printed line (its ink rows) at least this tall on the card
WASH = (243, 220, 207)                            # the accent #c96442 at 22% on white: darken-blended, so no letter is covered
GAPS = {'small': 22, 'large': 56}
INK_LIGHT, INK_DARK = 160, 150                    # ink: darker than 160 on a light page, lighter than 150 on the dark page


def read(indir, name):
    p = os.path.join(indir, name)
    if not os.path.exists(p):
        raise Refused(f'{name}: missing')
    with open(p, encoding='utf-8', newline='') as f:
        rd = csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE)
        cols, rows = rd.fieldnames or [], list(rd)
    for c in COLUMNS[name]:
        if c not in cols:
            raise Refused(f'{name}: missing column {c!r}')
    for i, r in enumerate(rows, 2):
        for k, v in r.items():
            if v is None:
                raise Refused(f'{name} line {i}: fewer cells than columns')
            if name in OURS and re.search('[\u2018\u2019\u201c\u201d]', v):
                raise Refused(f'{name} line {i} column {k}: a curly quotation mark (straight quotes only in our words)')
    return rows


def sentences_upto(text, limit):
    """The cell cut at a sentence end: whole sentences from its start while they stay within `limit` characters (at least one)."""
    ends = [m.end() for m in re.finditer(r'[.!?]["\)]?(?=\s+[A-Z("])', text)] + [len(text)]
    best = ends[0]
    for e in ends:
        if e <= limit:
            best = e
    return text[:best].strip()


def load(indir, cutdir):
    T = {n: read(indir, n) for n in COLUMNS}
    docs = {}
    for r in T['documents.tsv']:
        if r['doc_id'] in docs:
            raise Refused(f'documents.tsv: doc_id {r["doc_id"]} twice')
        if not (re.fullmatch(r'\d{4}', r['year']) or r['year'] == NO_YEAR):
            raise Refused(f'documents.tsv {r["doc_id"]} column year: {r["year"]!r} (four digits or {NO_YEAR!r})')
        if not (r['counted'] == 'yes' or r['counted'] == 'no' or r['counted'].startswith('no: ')):
            raise Refused(f'documents.tsv {r["doc_id"]} column counted (the record\'s names_the_party_in_its_own_text): {r["counted"]!r} is '
                          'neither yes nor no (stop)')
        docs[r['doc_id']] = r
    pas = {}
    for r in T['passages.tsv']:
        if r['passage_id'] in pas:
            raise Refused(f'passages.tsv: passage_id {r["passage_id"]} twice')
        pas[r['passage_id']] = r
    cards = T['card.tsv']
    for i, r in enumerate(cards, 1):
        if r['card'] != str(i) or r['kind'] not in ('count', 'crops', 'list', 'extra'):
            raise Refused(f'card.tsv line {i + 1}: card must be {i} and kind count, crops, list or extra')
    blocks = sorted(T['blocks.tsv'], key=lambda r: (int(r['card']), int(r['order'])))
    for b in blocks:
        w = f'blocks.tsv {b["block"]}'
        if b['ground'] not in ('light', 'dark'):
            raise Refused(f'{w} column ground: {b["ground"]!r}')
        parts = []
        lead = {r['cut']: r['words'] for r in T['lead_words.tsv']}
        for spec in [s for s in b['typeset'].split(';') if s.strip()]:
            pid, first, last = (spec.split('|') + ['', ''])[:3]
            if pid.startswith('lead:'):
                if pid[5:] not in lead:
                    raise Refused(f'{w} column typeset: {pid!r} is no row of lead_words.tsv')
                parts.append((pid, part(lead[pid[5:]], first, last, f'{w} (typeset {pid})')))
                continue
            if pid not in pas:
                raise Refused(f'{w} column typeset: {pid!r} is no passage_id')
            parts.append((pid, part(pas[pid]['excerpt'], first, last, f'{w} (typeset {pid})')))
        b['_parts'] = parts
        b['_key'] = ''
        if b['key']:   # <number of the typeset part, from 1>|first words|last words
            n_, first, last = (b['key'].split('|') + ['', ''])[:3]
            if not n_.isdigit() or not 1 <= int(n_) <= len(parts):
                raise Refused(f'{w} column key: {n_!r} is no number of a typeset part')
            b['_key'] = (int(n_) - 1, part(parts[int(n_) - 1][1], first, last, f'{w} (key)'))
    pieces = sorted(T['pieces.tsv'], key=lambda r: (r['block'], int(r['order'])))
    names = {b['block'] for b in blocks}
    imgs = {}
    for p in pieces:
        w = f'pieces.tsv {p["block"]}.{p["order"]}'
        if p['block'] not in names:
            raise Refused(f'{w} column block: no such block')
        if '/' in p['cut']:
            raise Refused(f'{w} column cut: a file name only')
        path = os.path.join(cutdir, p['cut'])
        if not os.path.exists(path):
            raise Refused(f'{w} column cut: {p["cut"]!r} not in the cuts folder')
        imgs.setdefault(p['cut'], Image.open(path).convert('RGB'))
        try:
            box = tuple(int(p[k]) for k in ('x0', 'y0', 'x1', 'y1'))
            kx = (int(p['key_x0']), int(p['key_x1'])) if p['key_x0'] else None
        except ValueError:
            raise Refused(f'{w}: the box or the key range is not whole numbers')
        im = imgs[p['cut']]
        if not (0 <= box[0] < box[2] <= im.width and 0 <= box[1] < box[3] <= im.height):
            raise Refused(f'{w}: box {box} outside the cut {im.size}')
        if kx and not (box[0] <= kx[0] < kx[1] <= box[2]):
            raise Refused(f'{w}: key range {kx} outside its box')
        if p['gap_after'] not in GAPS:
            raise Refused(f'{w} column gap_after: {p["gap_after"]!r}')
        p['_box'], p['_kx'], p['_im'] = box, kx, im
    ground = {b['block']: b['ground'] for b in blocks}
    for p in pieces:   # each box drawn trimmed to its ink rows, 5 px above and 6 below (inside the box given); layout.tsv has the drawn box
        p['_given'] = p['_box']
        rows = np.where(piece_ink(p, ground[p['block']]).any(1))[0]
        if len(rows):
            x0, y0, x1, y1 = p['_box']
            p['_box'] = (x0, max(y0, y0 + int(rows[0]) - 5), x1, min(y1, y0 + int(rows[-1]) + 7))
    for b in blocks:
        if not any(p['block'] == b['block'] for p in pieces):
            raise Refused(f'blocks.tsv {b["block"]}: no piece in pieces.tsv')
    return dict(docs=docs, pas=pas, cards=cards, blocks=blocks, pieces=pieces, groups=T['groups.tsv'])


def counted(docs):
    """The documents counted: the record's column names_the_party_in_its_own_text is yes (LEAD.md, Amendment 1)."""
    return [d for d in docs.values() if d['counted'] == 'yes']


def apart(docs):
    return [d for d in docs.values() if d['counted'] != 'yes']


def compute_counts(D):
    docs = counted(D['docs'])
    C = {'distinct_documents': len(docs)}
    ys = sorted({int(d['year']) for d in docs if d['year'] != NO_YEAR})
    for y in range(ys[0], ys[-1] + 1):
        C[f'year:{y}'] = sum(d['year'] == str(y) for d in docs)
    C[f'year:{NO_YEAR}'] = sum(d['year'] == NO_YEAR for d in docs)
    grouped = set()
    for g in sorted(D['groups'], key=lambda g: int(g['order'])):
        mem = [d['doc_id'] for d in docs if d['whose'].startswith(g['leading_words']) and d['doc_id'] not in grouped]
        if not mem:
            raise Refused(f'groups.tsv {g["leading_words"]!r}: no document begins its whose with these words')
        grouped.update(mem)
        C[f'group:{g["leading_words"]}'] = len(mem)
    left = [d['doc_id'] for d in docs if d['doc_id'] not in grouped]
    if left:
        raise Refused(f'groups.tsv: documents in no group: {left}')
    if sum(v for k, v in C.items() if k.startswith('group:')) != C['distinct_documents']:
        raise Refused('groups.tsv: the groups do not sum to the count (stop)')
    C['platform_not_none'] = sum(d['platform'] != PLATFORM_NONE for d in D['docs'].values())
    C['not_counted'] = len(apart(D['docs']))
    return C


def piece_ink(p, ground):
    a = np.array(p['_im'].convert('L').crop(p['_box']))
    return a > INK_DARK if ground == 'dark' else a < INK_LIGHT


def edges_of(p, ground):
    ink = piece_ink(p, ground)
    return dict(top=int(ink[0].sum()), bottom=int(ink[-1].sum()), left=int(ink[:, 0].sum()), right=int(ink[:, -1].sum()))


def block_scale(ps, ground, avail):
    """One scale for every piece of one cut file in a block: the median ink height of its pieces (a printed line from its ascenders
    to its descenders, about the type's size; a piece without descenders is shorter, one with a redaction box or a superscript taller)
    reaches LINE_MIN px on the card;
    a larger scale when the row gives one in `scale`; never wider than the room."""
    hs = []
    for p in ps:
        ink = piece_ink(p, ground)
        rows = np.where(ink.any(1))[0]
        if not len(rows):
            raise CannotDraw(f'pieces.tsv {p["block"]}.{p["order"]}: no ink in its box')
        hs.append(rows[-1] - rows[0] + 1)
    for p in ps:
        p['_med'] = float(np.median(hs))
    need = LINE_MIN / float(np.median(hs))
    want = max([need] + [float(p['scale']) for p in ps if p['scale']])
    fit = avail / max(p['_box'][2] - p['_box'][0] for p in ps)
    if fit < need:
        raise CannotDraw(f'block {ps[0]["block"]}, cut {ps[0]["cut"]}: a piece is too wide to stand {LINE_MIN} px a line '
                         f'({fit:.2f} < {need:.2f}): cut it at a word gap')
    return min(want, fit)


def block_height(D, b, width):
    s = Card(0, 1, False)
    return draw_block(s, D, b, MARGIN, 0, width)


def draw_block(c, D, b, x, y, width):
    """The label (its head in the accent's text colour), the pieces on the soft mat (each piece a strip of its cut, at one scale a
    cut; the key range washed (light page) and underlined in the gap under the strip), then 'The same words, typeset:'."""
    src_l = f'cell:blocks.tsv:{b["block"]}'
    runs = []
    if b['label_head']:
        runs.append((b['label_head'] + ' ', f'{src_l}:label_head', 'x', SIZE['small'], ACCENT_TEXT))
    runs.append((b['label'], f'{src_l}:label', 'b', SIZE['small'], SECOND))
    y = round(c.text(x + 4, y, runs, width - 4, lh=1.2) + 18)   # 4 px in: a bold capital's overhang stays inside the margin
    mat, inner = 24, 20
    avail = width - 2 * mat - 2 * inner
    ps = [p for p in D['pieces'] if p['block'] == b['block']]
    scales = {}
    for cut in dict.fromkeys(p['cut'] for p in ps):
        scales[cut] = block_scale([p for p in ps if p['cut'] == cut], b['ground'], avail)
    sizes = [(round((p['_box'][2] - p['_box'][0]) * scales[p['cut']]), round((p['_box'][3] - p['_box'][1]) * scales[p['cut']])) for p in ps]
    tot = sum(h for _, h in sizes) + sum(GAPS[p['gap_after']] for p in ps[:-1]) + 2 * inner
    c.mark('panel', (x, y, x + width, y + tot + 2 * mat), PANEL)
    wmax = max(w2 for w2, _ in sizes)
    if b['ground'] == 'light':
        c.mark('sheet', (x + mat, y + mat, x + mat + wmax + 2 * inner, y + mat + tot), '#ffffff', 'the page white under the pieces')
    yy, X0 = y + mat + inner, x + mat + inner
    for p, (w2, h), i in zip(ps, sizes, range(len(ps))):
        sc = scales[p['cut']]
        bx = p['_box']
        tile = p['_im'].crop(bx).resize((w2, h), Image.LANCZOS)
        if p['_kx'] and b['ground'] == 'light':
            a0, a1 = round((p['_kx'][0] - bx[0]) * sc), round((p['_kx'][1] - bx[0]) * sc)
            arr = np.array(tile)
            arr[:, a0:a1] = np.minimum(arr[:, a0:a1], np.array(WASH, dtype=arr.dtype))
            tile = Image.fromarray(arr)
            c.lay.append(dict(card=c.num, kind='wash', x0=X0 + a0, y0=yy, x1=X0 + a1, y1=yy + h, color='#f3dccf',
                              detail=f'{p["cut"]} key_x={p["_kx"][0]}-{p["_kx"][1]} darken-blend (no letter covered)'))
        c.im.paste(tile, (X0, yy))
        c.lay.append(dict(card=c.num, kind='crop', x0=X0, y0=yy, x1=X0 + w2, y1=yy + h, color='',
                          detail=f'{p["cut"]} box_in_cut={bx[0]},{bx[1]},{bx[2]},{bx[3]} scale={sc:.4f} block={b["block"]} piece={p["order"]}'))
        if p['_kx']:
            a0, a1 = round((p['_kx'][0] - bx[0]) * sc), round((p['_kx'][1] - bx[0]) * sc)
            ih = np.where(piece_ink(p, b['ground']).any(1))[0]
            c.mark('underline', (X0 + a0, yy + h + 5, X0 + a1, yy + h + 14), ACCENT,
                   f'{p["cut"]} key_x={p["_kx"][0]}-{p["_kx"][1]} under the strip line_px_on_card={round(p["_med"] * sc)} '
                   f'(the median printed line of its cut) this_piece_ink_px={round((ih[-1] - ih[0] + 1) * sc)}')
        yy += h + (GAPS[p['gap_after']] if i < len(ps) - 1 else 0)
    y = y + tot + 2 * mat + 34
    if not b['_parts']:
        return y - 34
    runs = [(LABELS['afd_typeset'] + ' ', 'label:afd_typeset', 'b', SIZE['body'], SECOND)]
    for j, (pid, txt) in enumerate(b['_parts']):
        src = f'part:lead_words.tsv:{pid[5:]}:words' if pid.startswith('lead:') else f'part:passages.tsv:{pid}:excerpt'
        if j:
            runs.append((LABELS['sep'], 'label:sep', 'r', SIZE['body'], SECOND))
        if b['_key'] and b['_key'][0] == j:
            k = b['_key'][1]; i0 = txt.find(k)
            for t, f in ((txt[:i0], 'r'), (k, 'x'), (txt[i0 + len(k):], 'r')):
                if t.strip():
                    runs.append((t, src, f, SIZE['body'], INK))
        else:
            runs.append((txt, src, 'r', SIZE['body'], INK))
    return c.text(x, y, runs, width, lh=1.24)


def foot(c, y, cd, with_cut=False):
    """The source line; on a card that shows a cut, then the record's sentence (round 2, change 3)."""
    c.rule(y); y += 38
    runs = [(cd['foot'], f'cell:card.tsv:{cd["card"]}:foot', 'r', SIZE['small'], MUTED)]
    if with_cut:
        runs.append((' ' + LABELS['afd_cut_foot'], 'label:afd_cut_foot', 'r', SIZE['small'], MUTED))
    return c.text(MARGIN, y, runs, W - 2 * MARGIN, lh=1.2)


def foot_h(cd):
    return foot(Card(0, 1, False), 0, cd) + 70


def count_card(D, C, cd, n, N, with_after=True):
    c = Card(n, N, False)
    nums = re.findall(r'\d+', cd['headline'] + ' ' + cd['number_label'])
    if nums[:1] != [str(C['distinct_documents'])] or len(nums) > 1:
        raise Refused(f'card.tsv {n}: the headline and number label may hold one number, the count {C["distinct_documents"]}: {nums}')
    y = c.kicker(cd['kicker'], f'cell:card.tsv:{n}:kicker')
    y = c.text(MARGIN, y, [(cd['headline'], f'cell:card.tsv:{n}:headline', 'h', 98, INK)], W - 2 * MARGIN, lh=1.06) + 40
    top = y; num = str(C['distinct_documents'])
    c.put(MARGIN + 60, top - 60, num, 'count:distinct_documents', 'N', SIZE['number'], INK)
    nw = F('N', SIZE['number']).getlength(num)
    lx = MARGIN + 60 + nw + 60
    ly = c.text(lx, top + 20, [(cd['number_label'], f'cell:card.tsv:{n}:number_label', 'b', SIZE['label'], INK)], W - MARGIN - lx, lh=1.14)
    # by year: one column a year from the first to the last (zeros drawn), then the documents whose pages print no date
    keys = [k for k in C if k.startswith('year:')]
    rx = MARGIN + 60
    yt = c.text(rx, max(ly, top + 250) + 6, [(LABELS['afd_by_year'], 'label:afd_by_year', 'b', SIZE['small'], MUTED)], W - MARGIN - rx) + 6
    hmax = 120; vmax = max(C[k] for k in keys) or 1
    cw = (W - MARGIN - rx) / len(keys); bw = min(120, cw * 0.5)
    base = yt + 90 + hmax
    ybot = base
    for i, k in enumerate(keys):
        v = C[k]; cx = rx + i * cw + cw / 2; h = round(hmax * v / vmax)
        col = MUTED if k == f'year:{NO_YEAR}' else INK
        c.mark('track', (cx - bw / 2, base, cx + bw / 2, base + 4), K.HAIR, k)
        if v:
            c.mark('bar', (cx - bw / 2, base - h, cx + bw / 2, base), col, f'{k} value={v} scale={hmax / vmax:.4f}')
        s = str(v); c.put(cx - F('x', SIZE['small']).getlength(s) / 2, base - h - 88, s, f'count:{k}', 'x', SIZE['small'], INK)
        lab = k[5:]
        if lab == NO_YEAR:
            src = 'part:documents.tsv:' + next(d['doc_id'] for d in counted(D['docs']) if d['year'] == NO_YEAR) + ':year'
            ww = [lab[:lab.rindex(' ')], lab[lab.rindex(' ') + 1:]]   # 'no date' / 'printed', two lines under its bar
            for j, wd in enumerate(ww):
                c.put(cx - F('b', SIZE['small']).getlength(wd) / 2, base + 16 + j * 80, wd, src, 'b', SIZE['small'], SECOND)
            ybot = max(ybot, base + 16 + len(ww) * 80)
        else:
            c.put(cx - F('b', SIZE['small']).getlength(lab) / 2, base + 16, lab, f'count_key:{k}', 'b', SIZE['small'], SECOND)
            ybot = max(ybot, base + 100)
    ly = ybot + 36
    wide = W - 2 * MARGIN - 60
    runs = [(LABELS['afd_whose'] + ' ', 'label:afd_whose', 'b', SIZE['small'], SECOND)]
    gs = sorted(D['groups'], key=lambda g: int(g['order']))
    for i, g in enumerate(gs):
        if i:
            runs.append((LABELS['sep'], 'label:sep', 'r', SIZE['small'], SECOND))
        # Round 2 (round 2, change 1): the record's words for each group, then its count; the bracket only where there is room
        runs.append((g['drawn'] + ' ', f'cell:groups.tsv:{g["order"]}:drawn', 'r', SIZE['small'], SECOND))
        runs.append((str(C[f'group:{g["leading_words"]}']), f'count:group:{g["leading_words"]}', 'x', SIZE['small'], INK))
        if g['after'] and with_after:
            runs.append((' ' + g['after'], f'cell:groups.tsv:{g["order"]}:after', 'r', SIZE['small'], SECOND))
    ly = c.text(MARGIN + 60, ly, runs, wide, lh=1.22) + 10
    if C['platform_not_none']:   # the sentence on platforms stands in LIMITS.md only (round 2, change 2); a row that says otherwise is a stop
        raise Refused('documents.tsv: a row whose platform cell is not "no page shows it": LIMITS.md would not hold (stop)')
    runs = [(LABELS['afd_copies'], 'label:afd_copies', 'r', SIZE['small'], SECOND)]
    ly = c.text(MARGIN + 60, ly, runs, wide, lh=1.22)
    c.mark('bar', (MARGIN, top + 4, MARGIN + 20, ly), ACCENT, 'the accent bar of the number')
    y = ly + 40
    c.rule(y); y += 44
    for b in [b for b in D['blocks'] if b['card'] == str(n)]:
        y = draw_block(c, D, b, MARGIN, y, W - 2 * MARGIN) + 44
    y = foot(c, y, cd, any(b['card'] == str(n) for b in D['blocks']))
    c.finish(y, False)
    return c


def crops_card(D, cd, n, N):
    c = Card(n, N, False)
    y = c.kicker(cd['kicker'], f'cell:card.tsv:{n}:kicker')
    if cd['headline']:
        y = c.text(MARGIN, y, [(cd['headline'], f'cell:card.tsv:{n}:headline', 'h', SIZE['headline2'], INK)], W - 2 * MARGIN, lh=1.06) + 44
    mine = [b for b in D['blocks'] if b['card'] == str(n)]
    for i, b in enumerate(mine):
        y = draw_block(c, D, b, MARGIN, y, W - 2 * MARGIN) + 40
        if i < len(mine) - 1:
            c.rule(y); y += 50
    y = foot(c, y, cd, bool(mine))
    c.finish(y, False)
    return c


def list_rows(D):
    key = lambda d: (d['year'] == NO_YEAR, d['year'], d['doc_id'])
    return sorted(counted(D['docs']), key=key) + [None] + sorted(apart(D['docs']), key=key)   # None: the head of the part apart


def draw_apart_head(c, C, y):
    return c.text(MARGIN, y, [(LABELS['afd_apart_a'], 'label:afd_apart_a', 'x', SIZE['small'], ACCENT_TEXT),
                              (str(C['not_counted']), 'count:not_counted', 'x', SIZE['small'], ACCENT_TEXT),
                              (LABELS['afd_apart_b'], 'label:afd_apart_b', 'x', SIZE['small'], ACCENT_TEXT)], W - 2 * MARGIN, lh=1.18) + 10


def draw_row(c, d, y, C=None):
    if d is None:
        return draw_apart_head(c, C, y)
    x = MARGIN + 60; wd = W - MARGIN - x
    i = d['doc_id']
    c.mark('bullet', (MARGIN, y + 24, MARGIN + 24, y + 48), ACCENT)
    y = c.text(x, y, [(d['date_as_printed'], f'cell:documents.tsv:{i}:date_as_printed', 'x', SIZE['small'], INK),
                      (LABELS['sep'], 'label:sep', 'r', SIZE['small'], SECOND),
                      (d['whose'], f'cell:documents.tsv:{i}:whose', 'b', SIZE['small'], ACCENT_TEXT)], wd, lh=1.18) + 4
    y = c.text(x, y, [(d['title'], f'cell:documents.tsv:{i}:title', 'b', SIZE['small'], INK),
                      (LABELS['sep'], 'label:sep', 'r', SIZE['small'], SECOND),
                      (d['places'], f'cell:documents.tsv:{i}:places', 'r', SIZE['small'], MUTED)], wd, lh=1.18) + 4
    y = c.text(x, y, [(sentences_upto(d['pertains'], 330), f'part:documents.tsv:{i}:pertains', 'r', SIZE['small'], SECOND)], wd, lh=1.18)
    if d['counted'] != 'yes':
        why = d['counted'][4:] if d['counted'].startswith('no: ') else d['counted']
        y = c.text(x, y + 4, [(LABELS['afd_why'] + ' ', 'label:afd_why', 'x', SIZE['small'], ACCENT_TEXT),
                              (why, f'part:documents.tsv:{i}:counted', 'b', SIZE['small'], ACCENT_TEXT)], wd, lh=1.18)
    return y


def list_cards(D, C, cd, first_n, N_total):
    rows = list_rows(D)
    out, i = [], 0
    while i < len(rows):
        out.append([])
        y = 540   # the kicker, its rule and the headline line of a list card end at 540 px or above (measured on the drawn cards)
        lim = MAXH - foot_h(cd) - 10
        while i < len(rows):
            h = draw_row(Card(0, 1, False), rows[i], 0, C) + 70
            if y + h > lim and out[-1]:
                break
            out[-1].append(rows[i]); y += h; i += 1
    cards = []
    for j, chunk in enumerate(out):
        n = first_n + j
        c = Card(n, 1, False)
        c.of = 1
        y = c.top + 110
        f = F('b', SIZE['kicker'])
        s = f'{j + 1}{LABELS["of"]}{len(out)}'
        c.put(W - MARGIN - f.getlength(s), y, s, f'list_count:{j + 1}/{len(out)}', 'b', SIZE['kicker'], SECOND)
        c.put(MARGIN, y, cd['kicker'], f'cell:card.tsv:{cd["card"]}:kicker', 'b', SIZE['kicker'], MUTED)
        c.rule(y + 120)
        y = y + 184
        y = c.text(MARGIN, y, [(LABELS['afd_all_a'], 'label:afd_all_a', 'h', SIZE['headline2'], INK),
                               (str(C['distinct_documents']), 'count:distinct_documents', 'h', SIZE['headline2'], INK),
                               (LABELS['afd_all_b'], 'label:afd_all_b', 'h', SIZE['headline2'], INK)], W - 2 * MARGIN, lh=1.06) + 30
        if cd['headline']:
            y = c.text(MARGIN, y, [(cd['headline'], f'cell:card.tsv:{cd["card"]}:headline', 'b', SIZE['label'], SECOND)], W - 2 * MARGIN, lh=1.14) + 30
        for d in chunk:
            c.rule(y); y += 34
            y = draw_row(c, d, y, C) + 30
        y = foot(c, y, cd)
        c.finish(y, False)
        c.list_rows = [d['doc_id'] if d else 'NOT_COUNTED_HEAD' for d in chunk]
        cards.append(c)
    return cards


def main(argv):
    if len(argv) != 4:
        print(__doc__); return 2
    indir, out, cutdir = argv[1], argv[2], argv[3]
    try:
        D = load(indir, cutdir)
        C = compute_counts(D)
        main_cards = [cd for cd in D['cards'] if cd['kind'] in ('count', 'crops')]
        N = len(main_cards)
        cards = []
        for cd in main_cards:
            n = int(cd['card'])
            if cd['kind'] == 'count':
                try:   # the record's bracket after "7" only if the card stays within MAXH (round 2, change 1)
                    c1 = count_card(D, C, cd, n, N); print('card 1: the bracket after the outside group is drawn')
                except CannotDraw:
                    c1 = count_card(D, C, cd, n, N, with_after=False); print('card 1: NO ROOM for the bracket within MAXH: not drawn')
                cards.append(c1)
            else:
                cards.append(crops_card(D, cd, n, N))
        for cd in [cd for cd in D['cards'] if cd['kind'] == 'extra']:
            cards.append(crops_card(D, cd, int(cd['card']), 1))
        for cd in [cd for cd in D['cards'] if cd['kind'] == 'list']:
            cards += list_cards(D, C, cd, len(cards) + 1, None)
        edges = []
        for p in D['pieces']:
            b = next(b for b in D['blocks'] if b['block'] == p['block'])
            e = edges_of(p, b['ground'])
            edges.append(dict(block=p['block'], piece=p['order'], cut=p['cut'], box=','.join(map(str, p['_box'])), **e))
            if any(e.values()):
                raise Refused(f'pieces.tsv {p["block"]}.{p["order"]} ({p["cut"]} {p["_box"]}): ink on its edges {e}: '
                              'a neighbouring line or a cut letter; move the box to a gap')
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
    write_tsv(os.path.join(out, 'cards.tsv'), ('card', 'kind', 'width', 'height', 'rows'),
              [dict(card=c.num, kind=('list' if hasattr(c, 'list_rows') else D['cards'][c.num - 1]['kind']), width=W, height=c.H,
                    rows=' '.join(getattr(c, 'list_rows', []))) for c in cards])
    write_tsv(os.path.join(out, 'edges.tsv'), ('block', 'piece', 'cut', 'box', 'top', 'bottom', 'left', 'right'), edges)
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
