"""check_card.py [--control]: checks the card's strings (data/card.json, elements.tsv) against data/messages.tsv and
data/pages.tsv. Reads only this folder. --control plants a fault of each kind in a copy held in memory and shows that each
is reported. Exit 0 when every check holds (or, with --control, when every plant is caught)."""
import copy, csv, datetime, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
csv.field_size_limit(10 ** 9)
def rows(p): return list(csv.DictReader(open(os.path.join(HERE, p), encoding='utf-8'), delimiter='\t'))
MSG = {r['key']: r for r in rows('data/messages.tsv')}
PAGES = rows('data/pages.tsv')
def fold(s):
    s = s.replace('’', "'").replace('‘', "'").replace('“', '"').replace('”', '"')
    return re.sub(r'\s+', ' ', s).strip()
def items(key): return [fold(x) for x in MSG[key]['sentences_as_read'].split(' | ')]
MON = {m: i for i, m in enumerate(['jan', 'feb', 'mar', 'apr', 'may', 'jun', 'jul', 'aug', 'sep', 'oct', 'nov', 'dec'], 1)}
def header_day(h):
    m = re.search(r'\b([A-Z][a-z]+)\.? (\d{1,2}), (\d{4})', h) or None
    if m and m.group(1)[:3].lower() in MON: return datetime.date(int(m.group(3)), MON[m.group(1)[:3].lower()], int(m.group(2)))
    m = re.search(r'\b(\d{1,2}) ([A-Z][a-z]{2}) (\d{4})', h)
    if m: return datetime.date(int(m.group(3)), MON[m.group(2).lower()], int(m.group(1)))
    return None
def drawn_day(s):
    m = re.fullmatch(r'([A-Z][a-z]{2})\.? (\d{1,2}), (\d{4})', s); return datetime.date(int(m.group(3)), MON[m.group(1).lower()], int(m.group(2))) if m else None
FORBID = [r'censor', r'asked\s+Twitter\s+to', r'at\s+the\s+request\s+of', r'meeting\s+took\s+place', r'exchange\s+took\s+place', r'took\s+place',
          r'USAID\s+(sent|flagged|funded)', r'Trust\s*(&|and)\s*Safety', r'23,?908', r'USAID\s+Files', r'as\s+the\s+State\s+Department\s+released',
          r'\b(he|she|him|her|his|hers|himself|herself)\b']
def own_words(s): return re.sub(r'"[^"]*"', '""', s)
def check(C, EL):
    bad = []
    R = C['rows']
    # c1 quotations: whole sentences or whole lines of ONE row of the messages table
    for r in R:
        it = items(r['msg'])
        for q in r['quotes']:
            t = fold((q['label'] + ' ' if q.get('label') else '') + q['text'])
            if t not in it: bad.append(f'c1 {r["id"]}: not a whole sentence or line of {r["msg"]}: {q["text"][:60]!r}')
    hq = fold(C['headline']['quote'])
    if hq not in items(C['headline']['msg']): bad.append('c1 headline: not a whole sentence of its message')
    for q in C['apart']['quotes']:
        if fold(q['text']) not in items(C['apart']['msg']): bad.append(f'c1 apart: not a whole sentence of p. 357: {q["text"][:50]!r}')
    # c2 days: the day the message's own header prints
    for r in R:
        m = MSG[r['msg']]; hd = header_day(m['header_as_printed'])
        if hd is None or drawn_day(r['day']) != hd or hd.isoformat() != m['day_of_header']: bad.append(f'c2 {r["id"]}: day {r["day"]!r} is not its header\'s')
    hm = MSG[C['headline']['msg']]; party = 'Twitter to the State Department' if hm['from_as_printed'].startswith('John Hughes') else 'The State Department to Twitter'
    d = header_day(hm['header_as_printed']); dd = f'{d.strftime("%b")}. {d.day}, {d.year}'
    if C['headline']['text'] != f'{party}, {dd}: "{C["headline"]["quote"]}"': bad.append('c2 headline: party, day or form not its message\'s')
    # c3 writers and offices
    for r in R:
        m = MSG[r['msg']]; who = r['who']
        if r.get('kind') == 'calendar': continue
        if r['party'] == 'twitter':
            if not (who.startswith('John Hughes') and m['from_as_printed'].startswith('John Hughes')): bad.append(f'c3 {r["id"]}: Twitter row not John Hughes\'s message')
            extra = who[len('John Hughes'):].split(', to ')[0].replace(' of Twitter', '').replace(', Twitter', '').strip(', ')
            if 'under the chain: ' in who: extra = (extra + ' ' + who.split('under the chain: ', 1)[1]).strip()
            if r['id'] == 'R2' and extra: bad.append('c3 R2: a title on the row of Jan. 5')
            if extra and extra not in m['signature_as_printed']: bad.append(f'c3 {r["id"]}: a title not in that message\'s own signature: {extra!r}')
        else:
            pre = 'A State Department writer (name blacked out)'
            if not who.startswith(pre): bad.append(f'c3 {r["id"]}: State writer not named as the rule says')
            if 'state.gov' not in m['header_as_printed'] + m['from_as_printed']: bad.append(f'c3 {r["id"]}: its own header prints no state.gov')
            off = who[len(pre):].split(', to ')[0].strip(', ')
            for part in [p.strip() for p in off.split(',') if p.strip()]:
                if part not in m['office_in_own_signature']: bad.append(f'c3 {r["id"]}: office {part!r} not in its own signature')
        if r['id'] == 'R1' and 'Foreign Affairs Officer' in who: bad.append('c3 R1: "Foreign Affairs Officer" on row 1')
    # c4 pages
    for r in R:
        m = MSG[r['msg']]; part = re.search(r'Part_(\d+)', m['file']).group(1)
        want = f'Part_{part}, ' + ('pp. ' + m['pages'] if '-' in m['pages'] else 'p. ' + m['pages'])
        if r['page'] != want and not (r['id'] == 'R5' and r['page'] == want.replace('p. 330', 'pp. 330-331')):
            bad.append(f'c4 {r["id"]}: page {r["page"]!r} is not {want!r}')
    # c5 the calendar row: its note's facts as the page prints them
    for r in R:
        if r.get('kind') != 'calendar': continue
        m = MSG[r['msg']]; nf = r['note_facts']; who_line = [x for x in m['sentences_as_read'].split(' | ') if x.startswith('Who:')][0]
        n = re.search(r'\((\d+) of (\d+) end', who_line)
        if not n or int(n.group(2)) != nf['listed'] or int(n.group(1)) != nf['at_twitter']: bad.append('c5 calendar: counts not as the page prints them')
        if nf['signature'] not in m['signature_as_printed']: bad.append('c5 calendar: signature not as printed')
        if f'{nf["listed"]} entries under "Who", {nf["at_twitter"]} of them ending "@twitter.com"' not in r['note'] or nf['signature'] not in r['note']: bad.append('c5 calendar: the note does not say what the facts say')
    # c6 the set-apart block: its own ground, no line or arrow to any row
    if any(k in C['apart'] for k in ('joins', 'arrow', 'link')): bad.append('c6 apart: joined to a row')
    # c7 the strings as drawn are the card's strings
    byp = {}
    for e in EL: byp.setdefault(e['id'].rsplit('.', 1)[0] if re.search(r'\.\d+$', e['id']) else e['id'], []).append(e['text'])
    want = {'H1': C['headline']['text'], 'H2': C['subhead']['text'], 'AP.title': C['apart']['title']}
    for r in R:
        want[f'{r["id"]}.who'] = r['who']; want[f'{r["id"]}.day'] = r['day']; want[f'{r["id"]}.page'] = r['page']
        for qn, q in enumerate(r['quotes'], 1): want[f'{r["id"]}.q{qn}'] = (q['label'] + ' ' if q.get('label') else '') + '"' + q['text'] + '"'
        if r.get('note'): want[f'{r["id"]}.note'] = r['note']
    for qn, q in enumerate(C['apart']['quotes'], 1): want[f'AP.q{qn}'] = '"' + q['text'] + '"'
    for k, v in want.items():
        if ' '.join(byp.get(k, [])) != v: bad.append(f'c7 {k}: drawn string differs from the card\'s')
    # c8 no hour from a header is drawn (the calendar row's quoted "When" line is the page's own line)
    for e in EL:
        if e['id'].startswith('R3.q2'): continue
        if re.search(r'\b\d{1,2}:\d{2}\b|\b\d{1,2}\s?(am|pm|AM|PM)\b', e['text']): bad.append(f'c8 {e["id"]}: an hour drawn')
    # c9 order of time
    days = [drawn_day(r['day']) for r in R]
    if days != sorted(days): bad.append('c9 rows not in order of time')
    # c10 CARD said once in the sub-line, in the page's own words
    if C['subhead']['card_quote'] not in MSG[C['subhead']['card_msg']]['sentences_as_read'] or '"' + C['subhead']['card_quote'] + '"' not in C['subhead']['text']:
        bad.append('c10 sub-line: CARD not in the page\'s words')
    # c11 forbidden words in the card's own words (outside quotation marks) and anywhere for the planted list
    own = [C['headline']['text'], C['subhead']['text'], C['apart']['title']] + C['foot']['lines'] + [r['who'] for r in R] + [r.get('note', '') for r in R]
    for s in own:
        for rx in FORBID:
            if re.search(rx, own_words(s), re.I): bad.append(f'c11 own words hold {rx!r}: {s[:60]!r}')
    # c13 every drawn line stands inside the card's margins
    for e in EL:
        if int(e['x0']) < 60 or int(e['x1']) > 2940 or int(e['y0']) < 60 or int(e['y1']) > 2960: bad.append(f'c13 {e["id"]}: drawn outside the margins')
    # c12 the foot names every page a row rests on, and says which are pictures
    foot = ' '.join(C['foot']['lines'])
    for p in PAGES:
        if not re.search(r'\b' + p['page'] + r'\b', foot): bad.append(f'c12 foot: p. {p["page"]} not named')
    pics = [p['page'] for p in PAGES if p['text_source'] == 'read_by_eye_from_the_page_image']
    if 'Pages ' + ' and '.join(pics) + ' are pictures, read by eye.' not in foot: bad.append('c12 foot: the picture pages not named as read by eye')
    return bad
C0 = json.load(open(os.path.join(HERE, 'data', 'card.json'), encoding='utf-8'))
EL0 = rows('elements.tsv')
if '--control' not in sys.argv:
    b = check(C0, EL0)
    for x in b: print('FAIL', x)
    print('card checks: c1 to c13,', 'all hold' if not b else f'{len(b)} fail'); sys.exit(1 if b else 0)
def plant(name, f):
    C = copy.deepcopy(C0); EL = copy.deepcopy(EL0); f(C, EL); b = check(C, EL); return name, bool(b), (b[0] if b else '')
def drop_word(C, EL): q = C['rows'][1]['quotes'][1]; q['text'] = q['text'].replace('along ', '', 1)
def join_two(C, EL): C['rows'][1]['quotes'][1]['text'] += ' ' + C['rows'][4]['quotes'][1]['text']
def fao_r1(C, EL): C['rows'][0]['who'] = 'A State Department writer (name blacked out), Foreign Affairs Officer, to John Hughes of Twitter'
def wrong_day(C, EL): C['rows'][1]['day'] = 'Jan. 6, 2022'
def wrong_page(C, EL): C['rows'][1]['page'] = 'Part_08, p. 294'
def hour(C, EL): EL[0]['text'] = EL[0]['text'] + ' 8:25 AM'
def order(C, EL): C['rows'][0], C['rows'][1] = C['rows'][1], C['rows'][0]
def apart(C, EL): C['apart']['quotes'][1]['text'] = 'The Project is funded by the USAID.'
def censor(C, EL): C['rows'][3]['who'] += ' about censorship'
def title(C, EL): C['rows'][4]['who'] = C['rows'][4]['who'].replace('Global Head', 'Head')
def count(C, EL): C['rows'][2]['note_facts']['at_twitter'] = 5
def cardq(C, EL): C['subhead']['card_quote'] = 'an Ethiopian civil society organization'
def tands(C, EL): C['apart']['title'] += ' Trust & Safety'
def took_place(C, EL): C['foot']['lines'][1] += ' The meeting took place on Jan. 14.'
def usaid(C, EL): C['subhead']['text'] += ' USAID funded the sending.'
def pron(C, EL): C['rows'][2]['note'] += ' He accepted.'
def headline_day(C, EL): C['headline']['text'] = C['headline']['text'].replace('Feb. 1', 'Jan. 14')
def drawn_differs(C, EL):
    for e in EL:
        if e['id'] == 'R2.q2.1': e['text'] = e['text'].replace('passed', 'sent')
def r2_title(C, EL): C['rows'][1]['who'] = 'John Hughes of Twitter, to State Department addresses (names blacked out); as the page prints under the chain: Global Head of Geopolitical and Economic Public Policy Strategy'
def off_edge(C, EL): EL[-1]['x1'] = '3050'
def joined(C, EL): C['apart']['joins'] = 'R4'
def foot_page(C, EL): C['foot']['lines'][0] = C['foot']['lines'][0].replace('357', '356')
def released(C, EL): C['foot']['lines'][0] = 'Their own e-mails, as the State Department released them.'
P = [plant(n, f) for n, f in [('a word dropped', drop_word), ('two messages joined', join_two), ('Foreign Affairs Officer on row 1', fao_r1), ('a day not the header\'s', wrong_day), ('a title on row 2', r2_title), ('a line off the edge', off_edge),
     ('a wrong page', wrong_page), ('an hour drawn', hour), ('rows out of order', order), ('the acknowledgement changed', apart), ('censor in own words', censor),
     ('a title not as signed', title), ('a count not as printed', count), ('CARD not in the page\'s words', cardq), ('Trust & Safety spelled out', tands),
     ('the meeting took place', took_place), ('USAID funded', usaid), ('a pronoun', pron), ('headline day', headline_day), ('a drawn string unlike the card\'s', drawn_differs),
     ('the set-apart block joined', joined), ('a page missing from the foot', foot_page), ('as the State Department released', released)]]
ok = all(c for _, c, _ in P)
for n, c, w in P: print('caught' if c else 'MISSED', '-', n, '-', w[:90])
print('controls:', sum(c for _, c, _ in P), 'of', len(P), 'caught'); sys.exit(0 if ok else 1)
