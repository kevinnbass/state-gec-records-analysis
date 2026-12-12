"""check_card.py [--control] [--names <file>]: checks the card's strings (data/card.json, and the strings as drawn in elements.tsv) against the items table
(data/items.tsv) and the page table (data/pages.tsv). With --control, plants a fault of each kind in a copy held in memory and shows that each
is reported. With --names, every file of this folder is also searched for each name in that file (one a line; the file is read, never
written here). Reads only this folder and the names file. exit 0 when every check passes (and, with --control, every plant is caught)."""
import copy, csv, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
csv.field_size_limit(10**9)
def tsv(p): return list(csv.DictReader(open(os.path.join(HERE, p), encoding='utf-8'), delimiter='\t'))
C0 = json.load(open(os.path.join(HERE, 'data', 'card.json'), encoding='utf-8'))
IT = {r['item']: r for r in tsv('data/items.tsv')}
EL = tsv('elements.tsv')
PT = {r['page']: json.loads(r['file_text_as_json_string']) for r in tsv('data/pages.tsv')}
IMGS = sorted(os.listdir(os.path.join(HERE, 'pages')))
NAMES = [l.strip() for l in open(sys.argv[sys.argv.index('--names') + 1], encoding='utf-8')] if '--names' in sys.argv else []
NAMES = [n for n in NAMES if n]
def folder_text():   # every file of this folder as text (PNG text chunks only; fonts left out)
    out = {}
    for d, _, fs in os.walk(HERE):
        for f in fs:
            p = os.path.join(d, f); b = open(p, 'rb').read()
            if f.endswith('.ttf'): continue
            out[os.path.relpath(p, HERE)] = b''.join(re.findall(rb'(?:tEXt|iTXt|zTXt)(.{0,400})', b, re.S)).decode('latin-1') if f.endswith('.png') else b.decode('utf-8', 'replace')
    return out
def fold(s):
    s = s.replace('’', "'").replace('‘', "'").replace('“', '"').replace('”', '"')
    return re.sub(r'\s+', ' ', s).strip()
def sentences(i): return [fold(x) for x in IT[i]['sentences_as_read'].split(' | ')]
def low(s): return re.sub(r'\s+', ' ', s).strip().lower()
# names that must never be drawn: the account names the paper prints (item 6)
ACCOUNTS = sorted(set(re.findall(r'@(\w+)', IT['6']['sentences_as_read'])))
COPY_PAGES = ['157', '158', '159']
LEAD = "The GEC's readout of its call with Twitter, Dec. 9, 2021: "
def run(C, E, PTk=None, IM=None, FT=None):
    PTk = list(PT) if PTk is None else PTk; IM = IMGS if IM is None else IM
    bad = []
    # c1 every quotation of a row is one whole sentence of ONE item
    for r in C['rows']:
        for q in r['quotes']:
            i = q.get('item', r['item'])
            if fold(q['text']) not in sentences(i): bad.append(f"c1 {r['id']}: not a whole sentence of item {i}: {q['text'][:70]!r}")
    # c3 who-lines
    for r in C['rows']:
        if r['who'] != "The GEC's readout:": bad.append(f"c3 {r['id']}: the who-line is not \"The GEC's readout:\"")
        for q in r['quotes']:
            if q.get('item', r['item']) != r['item'] and q.get('who') != "The GEC's readout:": bad.append(f"c3 {r['id']}: a quotation of item {q.get('item')} without its who-line \"The GEC's readout:\"")
    for e in E:
        if e['kind'] == 'who' and e['text'] != "The GEC's readout:": bad.append(f"c3 {e['id']}: a drawn who-line is not \"The GEC's readout:\"")
    # c4 pages
    for r in C['rows']:
        for i in [r['item']] + [q['item'] for q in r['quotes'] if q.get('item')]:
            p = IT[i]['pages']; want = ('p. ' + p) if '-' not in p else ('pp. ' + p)
            if r['page'] != want: bad.append(f"c4 {r['id']}: page {r['page']!r} is not {want!r} (item {i})")
    # c5 the title and the date line as printed
    if C['doc']['title'] != sentences('T')[0]: bad.append('c5 the title is not item T as printed')
    if C['doc']['date_line'] != IT['D']['sentences_as_read'].split(' | ')[1]: bad.append('c5 the date line is not item D as printed')
    # c6 the headline
    h = C['headline']['text']
    if not h.startswith(LEAD) or not (h.endswith('"') and h[len(LEAD)] == '"'): bad.append('c6 headline: not the lead-in and one quotation')
    else:
        q = fold(h[len(LEAD) + 1:-1])
        if not any(q in sentences(i) for i in IT if IT[i]['kind'] == 'item'): bad.append('c6 headline: the quotation is not one whole sentence of an item')
        mm = re.search(r'Thu Dec (\d+), (\d{4})', C['doc']['date_line'])
        if not mm or f'Dec. {mm.group(1)}, {mm.group(2)}' not in h: bad.append("c6 headline: its day is not the date line's")
    # c7 drawn strings are the card's strings; each row's strings name its item
    for r in C['rows']:
        drawn = ' '.join(e['text'] for e in E if e['id'].startswith(r['id'] + '.q') and e['kind'] == 'quote')
        spec = ' '.join('"' + q['text'] + '"' for q in r['quotes'])
        if fold(drawn) != fold(spec): bad.append(f"c7 {r['id']}: the drawn quotation differs from the card's string")
        whod = [e['text'] for e in E if e['id'].startswith(r['id'] + '.who')]
        if whod != [r['who']] + [q['who'] for q in r['quotes'] if q.get('who')]: bad.append(f"c7 {r['id']}: the drawn who-lines differ from the card's strings")
        for qn, q in enumerate(r['quotes'], 1):
            i = q.get('item', r['item'])
            for e in E:
                if e['id'].startswith(f"{r['id']}.q{qn}.") and f"item {i} of" not in e['rests_on']: bad.append(f"c7 {e['id']}: rests_on does not name item {i}")
        for e in E:
            if (e['id'] == r['id'] + '.who' or e['id'] == r['id'] + '.page') and f"item {r['item']} of" not in e['rests_on']: bad.append(f"c7 {e['id']}: rests_on does not name item {r['item']}")
    head = ' '.join(e['text'] for e in E if e['kind'] == 'headline')
    if fold(head) != fold(h): bad.append("c7 the drawn headline differs from the card's string")
    for k, kind in (('title', 'doc_title'), ('date_line', 'doc_date')):
        if fold(' '.join(e['text'] for e in E if e['kind'] == kind)) != fold(C['doc'][k]): bad.append(f'c7 the drawn {kind} differs from the card string')
    # c9 rows in the paper's order
    order = [int(IT[q.get('item', r['item'])]['order']) for r in C['rows'] for q in r['quotes']]
    if order != sorted(order) or len(set(order)) != len(order): bad.append("c9 the rows (or the quotations of a row) are not in the paper's order")
    # c10 no account name in any string of the card; item 5 by its first sentence only; the pages are the copy on pp. 157 to 159 only;
    # with --names, no such name in any file of this folder
    allstr = [h, C['subhead']['text'], C['doc']['title'], C['doc']['date_line']] + [r['who'] for r in C['rows']] + [q['text'] for r in C['rows'] for q in r['quotes']] + C['foot']['lines'] + [e['text'] for e in E]
    for s in allstr:
        for a in ACCOUNTS:
            if a.lower() in s.lower(): bad.append(f'c10 an account name of the paper stands in a string of the card'); break
    s5 = sentences('5')
    for r in C['rows']:
        for q in r['quotes']:
            if q.get('item', r['item']) == '5' and fold(q['text']) != s5[0]: bad.append("c10 item 5 is drawn beyond its first sentence")
    if sorted(PTk) != COPY_PAGES: bad.append(f'c10 the page table holds pages other than pp. 157 to 159: {sorted(PTk)}')
    if IM != [f'State2_Part_15_p-{p}.png' for p in COPY_PAGES]: bad.append(f'c10 pages/ holds images other than pp. 157 to 159: {IM}')
    if not any('pp. 157 to 159 (STATE-2025-00004-0003469 to 0003471)' in l for l in C['foot']['lines']): bad.append('c10 the source line does not name pp. 157 to 159')
    if NAMES:
        for rel, t in (FT if FT is not None else folder_text()).items():
            for n in NAMES:
                if low(n) in low(t): bad.append(f'c10 a name of the --names file stands in {rel}'); break
    # c11 margins and overlaps
    W, Mg = C['size'], C['margin']; boxes = []
    for e in E:
        x0, y0, x1, y1 = (float(e[k]) for k in ('x0', 'y0', 'x1', 'y1'))
        if x0 < Mg - 1 or y0 < Mg - 1 or x1 > W - Mg + 1 or y1 > W - Mg + 1: bad.append(f"c11 {e['id']}: past the margin")
        boxes.append((e['id'], x0, y0, x1, y1))
    for i in range(len(boxes)):
        for j in range(i + 1, len(boxes)):
            a, b = boxes[i], boxes[j]
            if a[1] < b[3] and b[1] < a[3] and a[2] < b[4] and b[2] < a[4]: bad.append(f'c11 {a[0]} and {b[0]} overlap')
    # c12 no month and day, and no person's name, broken across two drawn lines
    MONTH = r'(?:Jan\.|Feb\.|March|April|May|June|July|Aug\.|Sept\.|Oct\.|Nov\.|Dec\.)'
    for a, b in zip(E, E[1:]):
        if a['kind'] != b['kind']: continue
        x, y = a['text'].strip(), b['text'].strip()
        if (re.search(MONTH + r'$', x) and re.match(r'\d', y)) or (re.search(r'\b(Neema|Todd|John|Lara)$', x) and re.match(r"(Guliani|O'Boyle|Hughes|Quint)", y)):
            bad.append(f"c12 {a['id']} / {b['id']}: a date or a name broken across lines")
    return bad
bad = run(C0, EL)
names = ['c1 whole sentences', 'c3 who-lines', 'c4 pages', 'c5 title and date line', 'c6 headline', 'c7 drawn strings', 'c9 order', 'c10 names and pages', 'c11 layout', 'c12 no break']
for n in names:
    k = n.split()[0]; hit = [b for b in bad if b.startswith(k + ' ')]
    print(('PASS ' if not hit else 'FAIL ') + n + ('' if not hit else ': ' + hit[0]))
if '--control' in sys.argv:
    plants = []
    def plant(label, fn, **kw):
        C = copy.deepcopy(C0); E = copy.deepcopy(EL); fn(C, E); got = run(C, E, **kw); plants.append((label, bool(got), got[:1]))
    def drop_word(C, E): q = C['rows'][0]['quotes'][0]; w = q['text'].split(' '); q['text'] = ' '.join(w[:5] + w[6:])
    def slip(C, E): r = [r for r in C['rows'] if r['item'] == '7'][0]; r['quotes'][0]['text'] = r['quotes'][0]['text'].replace('voilations', 'violations')
    def join_two(C, E): C['rows'][-1]['quotes'][0]['text'] += ' ' + C['rows'][-2]['quotes'][0]['text']
    def twitter_said(C, E): C['rows'][1]['who'] = 'Twitter said:'
    def page_wrong(C, E): C['rows'][0]['page'] = 'p. 154'
    def title(C, E): C['doc']['title'] = C['doc']['title'].replace('&', 'and')
    def head_cut(C, E): C['headline']['text'] = C['headline']['text'].replace(' of 2021.', '')
    def drawn_differs(C, E): [e.__setitem__('text', e['text'].replace('Birdwatch', 'Community Notes')) for e in E if e['kind'] == 'quote']
    def order(C, E): C['rows'][0], C['rows'][1] = C['rows'][1], C['rows'][0]
    def account(C, E): C['foot']['lines'][1] += ' The accounts: @' + ACCOUNTS[0] + '.'
    def item5(C, E): [q.__setitem__('text', IT['5']['sentences_as_read'].split(' | ')[1]) for r in C['rows'] for q in r['quotes'] if r['item'] == '5']
    def mislabel(C, E): [q.pop('item') for r in C['rows'] for q in r['quotes'] if q.get('item') == '12']
    def margin(C, E): E[0]['x1'] = str(C['size'] - 10)
    def overlap(C, E): E[1]['y0'] = E[0]['y0']; E[1]['y1'] = E[0]['y1']; E[1]['x0'] = E[0]['x0']
    def broken(C, E):
        i = [k for k, e in enumerate(E) if e['kind'] == 'subhead'][0]; E[i]['text'] += ' Neema'; E[i + 1]['text'] = 'Guliani ' + E[i + 1]['text']
    for lab, fn in [('a word dropped from a quotation', drop_word), ('a slip of the page corrected', slip), ('two items joined in one quotation', join_two),
                    ('a who-line "Twitter said"', twitter_said), ('a wrong page', page_wrong), ('a title not as printed', title), ('the headline cut inside its sentence', head_cut),
                    ('a drawn string unlike the card string', drawn_differs), ('rows out of the paper order', order), ('an account name of the paper in a string', account),
                    ('item 5 drawn beyond its first sentence', item5), ('a quotation of item 12 labelled as item 10', mislabel),
                    ('a string past the margin', margin), ('two strings overlapping', overlap), ('a name broken across lines', broken)]:
        plant(lab, fn)
    plant('a page of the first copy in the page table', lambda C, E: None, PTk=list(PT) + ['154'])
    plant('an image of the first copy in pages/', lambda C, E: None, IM=sorted(IMGS + ['State2_Part_15_p-154.png']))
    if NAMES:
        ft = folder_text(); ft['LIMITS.md'] = ft.get('LIMITS.md', '') + ' ' + NAMES[0]
        plant('a name of the --names file in LIMITS.md', lambda C, E: None, FT=ft)
    for lab, caught, first in plants: print(('caught: ' if caught else 'NOT CAUGHT: ') + lab + (' (' + first[0][:80] + ')' if first else ''))
    ok = all(c for _, c, _ in plants)
    print(f'controls: {sum(c for _, c, _ in plants)} of {len(plants)} planted faults reported')
    sys.exit(0 if (ok and not bad) else 1)
print('ALL CHECKS PASS' if not bad else f'{len(bad)} FAULTS'); sys.exit(1 if bad else 0)
