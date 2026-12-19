#!/usr/bin/env python3
"""check_card.py: the checks of this card set (CHECKS.md). Reads only this folder; writes nothing.

  python3 -I -B check_card.py              # one line a check, last line `<n> failures`; exit 0 only with 0 failures
  python3 -I -B check_card.py --control    # plants a fault of each kind in a copy held in memory; each must be reported

Needs Python 3 with Pillow and numpy."""
import copy, csv, hashlib, json, os, re, sys

csv.field_size_limit(10 ** 9)
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, 'build'))
PLATFORM = 'No page shows anything about the party sent to a platform or asked of one.'
NO_YEAR = 'no date printed'


def norm(t):
    t = t.replace('\u2019', "'").replace('\u2018', "'").replace('\u201c', '"').replace('\u201d', '"')
    return re.sub(r'\s+', ' ', t).strip()


def tsv(*p):
    """claims.tsv and elements.tsv are csv-quoted (a cell with a quotation mark is wrapped and its marks doubled); the others are not."""
    q = csv.QUOTE_MINIMAL if p[-1] in ('claims.tsv', 'elements.tsv') else csv.QUOTE_NONE
    with open(os.path.join(HERE, *p), encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t', quoting=q))


def load():
    from card import LABELS
    S = dict(labels=dict(LABELS), claims=tsv('claims.tsv'), elements=tsv('elements.tsv'), layout=tsv('layout.tsv'),
             counts={r['count']: r['value'] for r in tsv('counts.tsv')}, pages=tsv('data', 'pages.tsv'),
             owner_docs=tsv('data', 'DOCUMENTS.tsv'), docs=tsv('data', 'input', 'documents.tsv'), groups=tsv('data', 'input', 'groups.tsv'),
             mapping=tsv('data', 'input', 'real_input_mapping.tsv'), limits=open(os.path.join(HERE, 'LIMITS.md'), encoding='utf-8').read(),
             sums=[l.rstrip('\n').split('  ', 1) for l in open(os.path.join(HERE, 'SHA256SUMS.txt'), encoding='utf-8') if l.strip()])
    S['input'] = {n: tsv('data', 'input', n) for n in ('card.tsv', 'blocks.tsv', 'groups.tsv', 'lead_words.tsv', 'documents.tsv', 'passages.tsv')}
    S['files'] = {f: hashlib.sha256(open(os.path.join(HERE, f), 'rb').read()).hexdigest() for _, f in S['sums'] if os.path.exists(os.path.join(HERE, f))}
    S['images'] = {p['image_in_this_folder']: hashlib.sha256(open(os.path.join(HERE, p['image_in_this_folder']), 'rb').read()).hexdigest()
                   for p in S['pages']}
    return S


def recount(S):
    yes = []
    for d in S['owner_docs']:
        v = d['names_the_party_in_its_own_text']
        if d['doc_id'].startswith('N'):
            continue
        if v == 'yes':
            yes.append(d)
        elif not (v == 'no' or v.startswith('no: ')):
            raise ValueError(f'{d["doc_id"]}: names_the_party_in_its_own_text is neither yes nor no')
    C = {'distinct_documents': str(len(yes))}
    ys = sorted({int(d['year_for_count']) for d in yes if d['year_for_count'] != NO_YEAR})
    for y in range(ys[0], ys[-1] + 1):
        C[f'year:{y}'] = str(sum(d['year_for_count'] == str(y) for d in yes))
    C[f'year:{NO_YEAR}'] = str(sum(d['year_for_count'] == NO_YEAR for d in yes))
    taken = set()
    for g in sorted(S['groups'], key=lambda g: int(g['order'])):
        mem = [d['doc_id'] for d in yes if d['whose'].startswith(g['leading_words']) and d['doc_id'] not in taken]
        taken |= set(mem)
        C['group:' + g['leading_words']] = str(len(mem))
    if len(taken) != len(yes):
        raise ValueError('a counted document in no group')
    return C


def c1_sums(S):
    return [f'SHA256SUMS.txt: {f} does not hold' for h, f in S['sums'] if S['files'].get(f) != h]


def c2_counts(S):
    F = []
    C = recount(S)
    for k, v in C.items():
        if S['counts'].get(k) != v:
            F.append(f'counts.tsv {k}: {S["counts"].get(k)}, the record gives {v}')
    for e in S['elements']:
        if e['source'].startswith('count:') and e['source'][6:] in C and C[e['source'][6:]] != e['text']:
            F.append(f'{e["element"]}: draws {e["text"]}, the record gives {C[e["source"][6:]]}')
    if sum(int(v) for k, v in C.items() if k.startswith('group:')) != int(C['distinct_documents']):
        F.append('the groups do not sum to the count')
    return F


def c3_quotes(S):
    text = {(p['file'], p['page']): norm(json.loads(p['file_text_as_json_string'])) for p in S['pages']}
    F, at = [], {}
    for c in S['claims']:
        if c['kind'] != 'quote':
            continue
        k = (c['document'], c['page'])
        if k not in text:
            F.append(f'{c["id"]}: {k} is no page of data/pages.tsv'); continue
        base = c['id'].split('.')[0]   # the pieces Qnn.1, Qnn.2 ... of one quotation stand in this order on the page
        i = text[k].find(norm(c['value']), at.get(base, 0) if c['id'].count('.') else 0)
        if i < 0:
            F.append(f'{c["id"]}: not on {k[0]} p. {k[1]} (in order): {c["value"][:70]!r}')
        else:
            at[base] = i + len(norm(c['value']))
    return F


def c4_mapping(S):
    F = []
    m = {r['ours']: r['theirs'] for r in S['mapping'] if r['table'] == 'documents.tsv' and r['ours'] != '_drop_when'}
    own = {d['doc_id']: d for d in S['owner_docs']}
    for d in S['docs']:
        o = own.get(d['doc_id'])
        if o is None:
            F.append(f'data/input/documents.tsv {d["doc_id"]}: no row of data/DOCUMENTS.tsv'); continue
        for col, v in d.items():
            if o.get(m.get(col, col)) != v:
                F.append(f'data/input/documents.tsv {d["doc_id"]} {col}: not the record\'s cell letter for letter')
    if len(S['docs']) != sum(1 for d in S['owner_docs'] if d['whose'] != 'not the party'):
        F.append('data/input/documents.tsv: not every row of the record that is the party')
    return F


KEYS = {'documents.tsv': 'doc_id', 'passages.tsv': 'passage_id', 'card.tsv': 'card', 'blocks.tsv': 'block', 'lead_words.tsv': 'cut',
        'groups.tsv': 'order'}


def c5_strings(S):
    F = []
    T = {t: {r[k]: r for r in S['input'][t]} for t, k in KEYS.items()}
    for e in S['elements']:
        s, t = e['source'], e['text']
        if s.startswith('label:'):
            v = S['labels'].get(s[6:])
        elif s.startswith('count:'):
            v = S['counts'].get(s[6:])
        elif s.startswith('count_key:year:'):
            v = s[15:]
        elif s.startswith(('kicker_count:', 'list_count:')):
            v = s.split(':', 1)[1].replace('/', S['labels']['of'])
        else:
            mm = re.match(r'(cell|part):([a-z_]+\.tsv):([^:]+):(\w+)$', s)
            r = T.get(mm.group(2), {}).get(mm.group(3)) if mm else None
            v = r.get(mm.group(4)) if r else None
        if v is None or norm(t) not in norm(v):
            F.append(f'{e["element"]}: {t[:50]!r} is not in its source {s}')
    return F


def c6_cites(S):
    F = []
    Q = {c['id']: norm(c['value']) for c in S['claims'] if c['kind'] == 'quote'}
    for e in S['elements']:
        if e['kind'] == 'quote':
            w = norm(e['text'])
            if not any(w in Q.get(c, '') or (Q.get(c) and Q[c] in w) for c in e['claims'].split()):
                F.append(f'{e["element"]}: a quotation whose words are in no quotation claim it cites: {w[:60]!r}')
    return F


def c7_pieces(S, pictures=None):
    import numpy as np
    from PIL import Image
    F = []
    names = {r['card']: r['picture'] for r in tsv('cards.tsv')}
    pics = pictures or {}
    for r in [r for r in S['layout'] if r['kind'] == 'crop']:
        m = re.match(r'(\S+) box_in_cut=(\d+),(\d+),(\d+),(\d+)', r['detail'])
        cut = Image.open(os.path.join(HERE, 'data', 'cuts', m.group(1))).convert('RGB')
        x0, y0, x1, y1 = (int(r[k]) for k in ('x0', 'y0', 'x1', 'y1'))
        want = np.array(cut.crop(tuple(int(m.group(i)) for i in range(2, 6))).resize((x1 - x0, y1 - y0), Image.LANCZOS)).astype(int)
        if r['card'] not in pics:
            pics[r['card']] = np.array(Image.open(os.path.join(HERE, names[r['card']])).convert('RGB')).astype(int)
        got = pics[r['card']][y0:y1, x0:x1]
        dark = want.mean() < 128
        letters = want.mean(2) > 170 if dark else want.mean(2) < 120
        diff = np.abs(want - got).max(2)
        inw = np.zeros(diff.shape, bool)
        for w in S['layout']:
            if w['kind'] == 'wash' and w['card'] == r['card']:
                a0, a1 = max(int(w['x0']), x0) - x0, min(int(w['x1']), x1) - x0
                b0, b1 = max(int(w['y0']), y0) - y0, min(int(w['y1']), y1) - y0
                if a1 > a0 and b1 > b0:
                    inw[b0:b1, a0:a1] = True
        if (diff[letters] > 2).any() or (diff[~inw] > 2).any():
            F.append(f'card {r["card"]} piece of {m.group(1)}: not the region of its cut (letters changed or a mark outside a wash)')
    return F


def c8_platform(S):
    F = []
    if PLATFORM not in S['limits']:
        F.append('LIMITS.md does not hold the platform sentence word for word')
    for e in S['elements']:
        if norm(PLATFORM)[:40] in norm(e['text']) or e['source'] == 'label:afd_platform':
            F.append(f'{e["element"]}: the platform sentence is drawn')
    if any(d['sent_to_or_asked_of_a_platform'] != 'no page shows it' for d in S['owner_docs'] if not d['doc_id'].startswith('N')):
        F.append('a row of data/DOCUMENTS.tsv does not say "no page shows it": LIMITS.md would not hold')
    return F


def c9_pages(S):
    return [f'data/pages.tsv {p["file"]} p. {p["page"]}: the image is not the sha256 given' for p in S['pages']
            if S['images'].get(p['image_in_this_folder']) != p['sha256_of_the_image']]


CHECKS = [('c1 SHA256SUMS.txt holds', c1_sums), ('c2 the counts are the record\'s', c2_counts),
          ('c3 every quotation stands on its page, its pieces in order', c3_quotes),
          ('c4 data/input/documents.tsv is the record letter for letter', c4_mapping),
          ('c5 every drawn string is in its source', c5_strings), ('c6 every drawn quotation cites a quotation claim', c6_cites),
          ('c7 every piece is the region of its cut; no letter changed', c7_pieces),
          ('c8 the platform sentence is in LIMITS.md and on no picture', c8_platform), ('c9 the page images are the sha256 given', c9_pages)]


def run(S, only=None):
    out = {}
    for name, f in CHECKS:
        if only and not name.startswith(only):
            continue
        try:
            out[name] = f(S)
        except Exception as ex:
            out[name] = [f'crash: {ex!r}']
    return out


def control(S):
    import numpy as np
    from PIL import Image

    def p_quote(T):
        c = next(c for c in T['claims'] if c['kind'] == 'quote'); c['value'] = re.sub(r'(\w{4,})', r'\1x', c['value'], count=1)
    def p_count(T):
        e = next(e for e in T['owner_docs'] if e['names_the_party_in_its_own_text'].startswith('no: ')); e['names_the_party_in_its_own_text'] = 'yes'
    def p_map(T):
        T['docs'][1]['title'] += ' (a word added)'
    def p_string(T):
        e = next(e for e in T['elements'] if e['source'].startswith('cell:blocks.tsv')); e['text'] += ' more'
    def p_cite(T):
        e = next(e for e in T['elements'] if e['kind'] == 'quote'); e['text'] = 'words that stand in no claim'
    def p_sum(T):
        T['sums'][0][0] = '0' * 64
    def p_platform(T):
        T['elements'][0]['text'] = PLATFORM
    def p_page(T):
        T['pages'][0]['sha256_of_the_image'] = '0' * 64
    plants = [('c1', p_sum), ('c2', p_count), ('c3', p_quote), ('c4', p_map), ('c5', p_string), ('c6', p_cite), ('c8', p_platform), ('c9', p_page)]
    hit = 0
    for rule, f in plants:
        T = copy.deepcopy(S); f(T)
        rep = any(v for k, v in run(T, rule).items())
        hit += rep; print(f'  {"reported" if rep else "MISSED"} under {rule}: {f.__name__}')
    # c7: a letter painted over on a copy of a picture held in memory
    r = next(r for r in S['layout'] if r['kind'] == 'crop' and r['card'] == '3')
    names = {x['card']: x['picture'] for x in tsv('cards.tsv')}
    a = np.array(Image.open(os.path.join(HERE, names['3'])).convert('RGB')).astype(int)
    x0, y0, y1 = int(r['x0']), int(r['y0']), int(r['y1'])
    a[y0:y1, x0 + 20:x0 + 200] = (243, 220, 207)
    rep = bool(c7_pieces(S, {'3': a})); hit += rep
    print(f'  {"reported" if rep else "MISSED"} under c7: a wash painted over letters')
    n = len(plants) + 1
    print(f'CONTROL: {hit} of {n} plants reported')
    return 0 if hit == n else 1


if __name__ == '__main__':
    S = load()
    if '--control' in sys.argv:
        sys.exit(control(S))
    res = run(S); nf = 0
    for name, F in res.items():
        print(('PASS ' if not F else 'FAIL ') + name + ('' if not F else ' :: ' + ' | '.join(F[:4])))
        nf += len(F)
    print(f'{nf} failures')
    sys.exit(1 if nf else 0)
