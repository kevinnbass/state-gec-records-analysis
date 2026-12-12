"""check_card.py [--control]: checks the card's strings (data/card.json, and the strings as drawn in elements.tsv) against the messages
table (data/messages.tsv). With --control, plants a fault of each kind in a copy held in memory and shows that each is reported.
Reads only this folder. exit 0 when every check passes (and, with --control, every plant is caught)."""
import copy, csv, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
def tsv(p): return list(csv.DictReader(open(os.path.join(HERE, p), encoding='utf-8'), delimiter='\t'))
C0 = json.load(open(os.path.join(HERE, 'data', 'card.json'), encoding='utf-8'))
MS = {r['msg']: r for r in tsv('data/messages.tsv')}
EL = tsv('elements.tsv')
def fold(s):
    s = s.replace('’', "'").replace('‘', "'").replace('“', '"').replace('”', '"')
    return re.sub(r'\s+', ' ', s).strip()
def sentences(m): return [fold(x) for x in MS[m]['sentences_as_read'].split(' | ')]
MON = ['Jan.', 'Feb.', 'March', 'April', 'May', 'June', 'July', 'Aug.', 'Sept.', 'Oct.', 'Nov.', 'Dec.']
FULL = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December']
def header_day(h):
    """the day a header prints, parsed here from the header as printed (not from the table's day column)."""
    m = re.search(r'(?:Sent: \w+, |On \w+, )([A-Z][a-z]+) (\d{1,2}), (\d{4})', h)
    if m: mo, dd, yy = m.group(1), m.group(2), m.group(3)
    else:
        m = re.search(r'Sent: \w+, (\d{1,2}) ([A-Z][a-z]+) (\d{4})', h); dd, mo, yy = m.group(1), m.group(2), m.group(3)
    k = [i for i, f in enumerate(FULL) if f.startswith(mo[:3])][0]
    return f'{MON[k]} {int(dd)}, {yy}'
SW = 'A State Department writer (name blacked out)'
def run(C, E):
    bad = []
    # c1 every quotation of a row is one whole sentence of ONE message, word for word
    for r in C['rows']:
        ss = sentences(r['msg'])
        for q in r['quotes']:
            if fold(q['text']) not in ss: bad.append(f"c1 {r['id']}: not a whole sentence of message {r['msg']}: {q['text'][:70]!r}")
    # c2 every drawn day is the day of that row's own header
    for r in C['rows']:
        if r['day'] != header_day(MS[r['msg']]['header_as_printed']): bad.append(f"c2 {r['id']}: day {r['day']!r} is not the day of message {r['msg']}'s header")
    # c3 who-lines: Twitter's rows "Neema Guliani, Twitter" with no title; the GEC's rows the office as the message's own signature prints it
    for r in C['rows']:
        m = MS[r['msg']]
        if r['party'] == 'twitter':
            if not re.fullmatch(r'Neema Guliani, Twitter, to a State Department address', r['who']): bad.append(f"c3 {r['id']}: the Twitter who-line is not \"Neema Guliani, Twitter, to a State Department address\" (a title or another name)")
            if 'state.gov' not in m['to_as_printed']: bad.append(f"c3 {r['id']}: message {r['msg']}'s To line prints no state.gov address")
            if 'Neema Gulian' not in m['from_as_printed']: bad.append(f"c3 {r['id']}: message {r['msg']} is not from Neema Guliani")
            continue
        if not r['who'].startswith(SW): bad.append(f"c3 {r['id']}: the State writer is not named as the form says"); continue
        rest = r['who'][len(SW):]
        rest = re.sub(r", to (Neema Guliani|Neema Guliani and Todd O'Boyle)$", '', rest)
        off = m['office_in_own_signature']
        want = (', ' + off.replace(' / ', ', ')) if off else ''
        if rest != want: bad.append(f"c3 {r['id']}: office {rest!r} is not the signature's {want!r}")
        to = re.search(r", to (.+)$", r['who'])
        def named(n): return n in m['to_as_printed'] or (m['to_as_printed'] == '(not printed)' and n.split()[0] + ',' in sentences(r['msg'])[0])
        if not to or not all(named(n) for n in to.group(1).split(' and ')): bad.append(f"c3 {r['id']}: the addressee is not in message {r['msg']}'s To line")
    # c4 the page under each day is the message's page(s)
    for r in C['rows']:
        p = MS[r['msg']]['pages']; want = ('p. ' + p) if '-' not in p else ('pp. ' + p)
        if r['page'] != want: bad.append(f"c4 {r['id']}: page {r['page']!r} is not {want!r}")
    # c6 the headline: Twitter to the State Department, the day of M1, item 1 of M1's list whole but for its number "1. "
    h = C['headline']['text']; m = re.match(r"Twitter to the State Department, (July 14, 2021): \"([^\"]+)\"$", h)
    if not m: bad.append('c6 headline: not in the form Twitter to the State Department, day: "line"')
    else:
        if m.group(1) != header_day(MS['M1']['header_as_printed']): bad.append("c6 headline: the day is not message M1's")
        if '1. ' + fold(m.group(2)) != sentences('M1')[4] or not m.group(2).startswith('This account which your team flag was suspended'): bad.append("c6 headline: not item 1 of M1's list, whole but for its number, as printed")
    # c13 two rows of one day stand in the order of their own headers' times (+0000), read from the headers as printed
    def utc(msg):
        mm = MS[msg]; hs = [mm['header_as_printed'], mm.get('own_header_elsewhere', '')]
        for x in hs:
            k = re.search(r'(\d\d):(\d\d):(\d\d) \+0000', x)
            if k: return ('+0000', k.group(0))
        k = re.fullmatch(r'Sent: \w+, \w+ \d{1,2}, \d{4} (\d{1,2}):(\d\d) ([AP]M)', mm['header_as_printed'])
        if k: return ('local', '%02d:%s' % (int(k.group(1)) % 12 + (12 if k.group(3) == 'PM' else 0), k.group(2)))
        return None
    for a, b in zip(C['rows'], C['rows'][1:]):
        if a['day'] == b['day']:
            ta, tb = utc(a['msg']), utc(b['msg'])
            if not ta or not tb or ta[0] != tb[0]: bad.append(f"c13 {a['id']}/{b['id']}: same day, but the two headers print no times of one form to compare")
            elif ta >= tb: bad.append(f"c13 {a['id']}/{b['id']}: same day, out of the order of their headers' times ({ta} then {tb})")
    # c7 the strings as drawn (elements.tsv) are the card's strings, and every row's string rests on its row's message
    for r in C['rows']:
        drawn = ' '.join(e['text'] for e in E if e['id'].startswith(r['id'] + '.q') and e['kind'] == 'quote')
        spec = ' '.join('"' + q['text'] + '"' for q in r['quotes'])
        if fold(drawn) != fold(spec): bad.append(f"c7 {r['id']}: the drawn quotation differs from the card's string")
        whod = ' '.join(e['text'] for e in E if e['id'].startswith(r['id'] + '.who'))
        if fold(whod) != fold(r['who']): bad.append(f"c7 {r['id']}: the drawn who-line differs from the card's string")
        for e in E:
            if e['id'].startswith(r['id'] + '.') and f"message {r['msg']}," not in e['rests_on']: bad.append(f"c7 {e['id']}: rests_on does not name message {r['msg']}")
    head = ' '.join(e['text'] for e in E if e['kind'] == 'headline')
    if fold(head) != fold(h): bad.append("c7 the drawn headline differs from the card's string")
    # c8 no hour is drawn anywhere
    for e in E:
        if re.search(r'\b\d{1,2}:\d\d\b|\b[AP]M\b|\+0000|-0700', e['text']): bad.append(f"c8 {e['id']}: an hour is drawn")
    # c9 rows stand in order of time
    order = [int(MS[r['msg']]['order']) for r in C['rows']]
    if order != sorted(order): bad.append('c9 the rows are not in order of time')
    # c11 inside the margins, no two strings overlapping
    W, Mg = C['size'], C['margin']
    boxes = []
    for e in E:
        x0, y0, x1, y1 = (float(e[k]) for k in ('x0', 'y0', 'x1', 'y1'))
        if x0 < Mg - 1 or y0 < Mg - 1 or x1 > W - Mg + 1 or y1 > W - Mg + 1: bad.append(f"c11 {e['id']}: past the margin")
        boxes.append((e['id'], x0, y0, x1, y1))
    for i in range(len(boxes)):
        for j in range(i + 1, len(boxes)):
            a, b = boxes[i], boxes[j]
            if a[1] < b[3] and b[1] < a[3] and a[2] < b[4] and b[2] < a[4]: bad.append(f'c11 {a[0]} and {b[0]} overlap')
    # c12 a month and day, or a person's name, never break across two drawn lines
    MONTH = r'(?:Jan\.|Feb\.|March|April|May|June|July|Aug\.|Sept\.|Oct\.|Nov\.|Dec\.)'
    for a, b in zip(E, E[1:]):
        if a['kind'] != b['kind'] or a['id'].rsplit('.', 1)[0] != b['id'].rsplit('.', 1)[0] and a['kind'] not in ('quote', 'headline', 'subhead', 'foot', 'who'): continue
        if (re.search(MONTH + r'$', a['text'].strip()) and re.match(r'\d', b['text'].strip())) or \
           (re.search(r'\b(Neema|Todd)$', a['text'].strip()) and re.match(r"(Guliani|O'Boyle)", b['text'].strip())):
            bad.append(f"c12 {a['id']} / {b['id']}: a date or a name broken across lines")
    return bad
bad = run(C0, EL)
names = ['c1 whole sentences', 'c2 days', 'c3 who-lines', 'c4 pages', 'c6 headline', 'c7 drawn strings', 'c8 no hour', 'c9 order', 'c11 layout', 'c12 no break', 'c13 same-day order']
for n in names:
    k = n.split()[0]; hit = [b for b in bad if b.startswith(k + ' ')]
    print(('PASS ' if not hit else 'FAIL ') + n + ('' if not hit else ': ' + hit[0]))
if '--control' in sys.argv:
    plants = []
    def plant(label, fn):
        global MS
        keep = MS; MS = copy.deepcopy(keep); C = copy.deepcopy(C0); E = copy.deepcopy(EL); fn(C, E); got = run(C, E); MS = keep; plants.append((label, bool(got), got[:1]))
    def R(C, msg): return [r for r in C['rows'] if r['msg'] == msg][0]
    def drop_word(C, E): q = C['rows'][0]['quotes'][-1]; w = q['text'].split(' '); q['text'] = ' '.join(w[:3] + w[4:])
    def join_two(C, E): C['rows'][-1]['quotes'][0]['text'] += ' ' + C['rows'][-2]['quotes'][0]['text']
    def tw_title(C, E): C['rows'][0]['who'] = 'Neema Guliani, Public Policy, Twitter, to a State Department address'
    def sameday(C, E): MS['M4']['own_header_elsewhere'] = 'Sent: Fri, 10 Sep 2021 20:07:26 +0000'   # an own header earlier than M3's: c13 alone must report it
    def office(C, E): r = R(C, 'M6'); r['who'] = r['who'].replace('Technology Engagement Team', 'Technology Engagement Team, Bureau of East Asian and Pacific Affairs')
    def wrong_day(C, E): R(C, 'M5')['day'] = 'Sept. 16, 2021'
    def head_cut(C, E): C['headline']['text'] = C['headline']['text'].replace(': https://twitter.com/knyrikks', '')
    def page_wrong(C, E): C['rows'][0]['page'] = 'p. 214'
    def drawn_differs(C, E): [e.__setitem__('text', e['text'].replace('suspended', 'removed')) for e in E if e['id'].startswith('R1.q')]
    def hour(C, E): E.append({'id': 'X', 'kind': 'foot', 'text': 'sent 7:54 AM', 'rests_on': '', 'x0': '100', 'y0': '2900', 'x1': '200', 'y1': '2910'})
    def order(C, E): C['rows'][0], C['rows'][1] = C['rows'][1], C['rows'][0]
    def margin(C, E): E[0]['x1'] = str(C['size'] - 10)
    def overlap(C, E): E[1]['y0'] = E[0]['y0']; E[1]['y1'] = E[0]['y1']; E[1]['x0'] = E[0]['x0']
    def to_wrong(C, E): r = R(C, 'M4'); r['who'] = r['who'].replace('to Neema Guliani', "to Neema Guliani and Todd O'Boyle")
    def broken(C, E):
        i = [k for k, e in enumerate(E) if e['kind'] == 'subhead'][0]; E[i]['text'] += ' July'; E[i + 1]['text'] = '14 ' + E[i + 1]['text']
    for lab, fn in [('a date broken across lines', broken), ('a word dropped from a quotation', drop_word), ('two messages joined in one quotation', join_two), ('a Twitter name given a title', tw_title),
                    ('a writer given an office the signature does not print', office), ('a day not of the header', wrong_day), ('the headline cut inside its line', head_cut),
                    ('a wrong page', page_wrong), ('a drawn string unlike the card string', drawn_differs), ('an hour drawn', hour), ('rows out of order', order),
                    ('a string past the margin', margin), ('two strings overlapping', overlap), ('an addressee not in the To line', to_wrong), ('an own header of a later row earlier than the row above', sameday)]:
        plant(lab, fn)
    for lab, caught, first in plants: print(('caught: ' if caught else 'NOT CAUGHT: ') + lab + (' (' + first[0][:80] + ')' if first else ''))
    ok = all(c for _, c, _ in plants)
    print(f'controls: {sum(c for _, c, _ in plants)} of {len(plants)} planted faults reported')
    sys.exit(0 if (ok and not bad) else 1)
print('ALL CHECKS PASS' if not bad else f'{len(bad)} FAULTS'); sys.exit(1 if bad else 0)
