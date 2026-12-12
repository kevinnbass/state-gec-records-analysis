"""check_card.py [--control]: checks the card's strings (data/card.json, and the strings as drawn in elements.tsv) against the messages
table (data/messages.tsv) and the page table (data/pages.tsv). With --control, plants a fault of each kind in a copy held in memory
and shows that each is reported. Reads only this folder. exit 0 when every check passes (and, with --control, every plant is caught)."""
import copy, csv, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
def tsv(p): return list(csv.DictReader(open(os.path.join(HERE, p), encoding='utf-8'), delimiter='\t'))
C0 = json.load(open(os.path.join(HERE, 'data', 'card.json'), encoding='utf-8'))
MS = {r['msg']: r for r in tsv('data/messages.tsv')}
PAGES = tsv('data/pages.tsv')
OL = {r['id']: r for r in tsv('data/other_lines.tsv')}
TITLE = OL['T193']['words_as_read'].split(' | ')[1]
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
OFFICE_WORDS = re.compile(r'Global Engagement Center|GEC|Bureau|East Africa|Mission|United Nations|USUN|office', re.I)
def run(C, E):
    bad = []
    # c1 every drawn quotation is one whole sentence of ONE message, word for word
    for r in C['rows']:
        ss = sentences(r['msg'])
        for q in r['quotes']:
            if fold(q['text']) not in ss: bad.append(f"c1 {r['id']}: not a whole sentence of message {r['msg']}: {q['text'][:70]!r}")
    # c2 every drawn day is the day of that row's own header
    for r in C['rows']:
        if r['day'] != header_day(MS[r['msg']]['header_as_printed']): bad.append(f"c2 {r['id']}: day {r['day']!r} is not the day of message {r['msg']}'s header")
    # c3 an office only where that message's own signature prints one, and then only that office
    for r in C['rows']:
        off = MS[r['msg']]['office_in_own_signature']
        if r['party'] == 'twitter':
            if not (r['who'].startswith('John Hughes, Twitter') or r['who'].startswith('John Hughes, ' + TITLE + ', Twitter')): bad.append(f"c3 {r['id']}: a Twitter row not by John Hughes, or a title not as p. 193 prints it")
            if MS[r['msg']]['from_as_printed'].find('John Hughes') < 0: bad.append(f"c3 {r['id']}: message {r['msg']} is not from John Hughes")
            continue
        if not r['who'].startswith('A State Department writer (name blacked out)'): bad.append(f"c3 {r['id']}: the State writer is not named as the form says")
        rest = r['who'][len('A State Department writer (name blacked out)'):]
        rest = re.sub(r', to John Hughes$', '', rest)
        if off:
            want = ', ' + off.replace(' / ', ', ')
            if rest != want: bad.append(f"c3 {r['id']}: office {rest!r} is not the signature's {want!r}")
        elif OFFICE_WORDS.search(rest): bad.append(f"c3 {r['id']}: an office is drawn for message {r['msg']}, whose signature prints none")
    # c4 the page under each day is the message's page(s)
    for r in C['rows']:
        p = MS[r['msg']]['pages']; want = ('p. ' + p) if '-' not in p else ('pp. ' + p)
        if r['page'] != want: bad.append(f"c4 {r['id']}: page {r['page']!r} is not {want!r}")
    # c5 the invitation's strings equal the invitation row of p. 170, and its day is the day its header prints
    inv = [p for p in PAGES if p['page'] == '170'][0]['words_as_read']
    for t in C['invitation']['lines']:
        for qt in re.findall(r'"([^"]+)"', t['text']):
            if fold(qt) not in fold(inv): bad.append(f"c5 invitation: {qt!r} is not on p. 170 as read")
    hdr = re.search(r'Sent: [^|]+', inv).group(0).strip()
    wd = re.search(r'Sent: (\w+),', hdr).group(1) + '.'
    if C['invitation']['lines'][0]['text'] != 'Invitation sent ' + wd + ' ' + header_day(hdr): bad.append('c5 invitation: the day is not the header\'s')
    if re.search(r'Friday|Nov\. 19|1 ?pm', json.dumps(C['invitation'])): bad.append('c5 invitation: a meeting day or hour is drawn')
    # c6 the headline: Twitter's words of Nov. 15, a contiguous run of one sentence of message 3, said as Twitter to the State Department
    h = C['headline']['text']; m = re.match(r'Twitter to the State Department, (Nov\. 15, 2021): "([^"]+)"$', h)
    if not m: bad.append('c6 headline: not in the form Twitter to the State Department, day: "words"')
    else:
        if m.group(1) != header_day(MS['3']['header_as_printed']): bad.append('c6 headline: the day is not message 3\'s')
        if not any(fold(m.group(2)) in s for s in sentences('3')): bad.append('c6 headline: the words are not a contiguous run of one sentence of message 3')
        clause = 'getting any additional insights on dangerous narratives that are taking hold in/focused on Ethiopia that risk fueling ethnic violence'
        if clause not in fold(m.group(2)) and not any(clause in fold(q['text']) for r in C['rows'] for q in r['quotes']): bad.append('c6 headline: the run stops before which narratives, and no row carries the clause whole')
    # c7 the strings as drawn (elements.tsv) are the card's strings, and every quotation line rests on its row's message
    for r in C['rows']:
        drawn = ' '.join(e['text'] for e in E if e['id'].startswith(r['id'] + '.q') and e['kind'] == 'quote')
        spec = ' '.join('"' + q['text'] + '"' for q in r['quotes'])
        if fold(drawn) != fold(spec): bad.append(f"c7 {r['id']}: the drawn quotation differs from the card's string")
        for e in E:
            if e['id'].startswith(r['id'] + '.') and f"message {r['msg']}" not in e['rests_on']: bad.append(f"c7 {e['id']}: rests_on does not name message {r['msg']}")
    head = ' '.join(e['text'] for e in E if e['kind'] == 'headline')
    if fold(head) != fold(h): bad.append('c7 the drawn headline differs from the card\'s string')
    # c8 no hour is drawn anywhere
    for e in E:
        if re.search(r'\b\d{1,2}:\d\d\b|\b[AP]M\b|\+0000', e['text']): bad.append(f"c8 {e['id']}: an hour is drawn")
    # c9 rows stand in the thread's own order of time
    order = [int(r['msg']) for r in C['rows']]
    if order != sorted(order): bad.append('c9 the rows are not in the thread\'s order')
    # c10 the first row's title stands on p. 193 as read and in the file's own text; the who-line and the foot name the page
    p193 = [p for p in PAGES if p['page'] == '193' and p['file'].startswith('State3_Part_03')]
    r1 = C['rows'][0] if C['rows'][0]['id'] == 'R1' else [r for r in C['rows'] if r['id'] == 'R1'][0]
    if len(p193) != 1: bad.append('c10 p. 193 is not in data/pages.tsv')
    else:
        m = re.match(r'John Hughes, (.+), Twitter, to the State Department$', r1['who'])
        if not m or m.group(1) not in p193[0]['words_as_read'] or m.group(1) not in p193[0]['file_text_as_json_string']: bad.append('c10 R1: the title is not on p. 193')
        if not os.path.isfile(os.path.join(HERE, p193[0]['image_in_this_folder'])): bad.append('c10 the image of p. 193 is not in pages/')
    if 'p. 193' not in r1.get('who_rests_on', ''): bad.append('c10 R1: the who-line does not rest on p. 193')
    if any(e['id'] == 'R1.who' and 'p. 193' not in e['rests_on'] for e in E): bad.append('c10 R1.who as drawn does not rest on p. 193')
    if 'pp. 185 to 193 ' not in C['foot']['lines'][0]: bad.append('c10 the first foot line does not name p. 193')
    return bad
bad = run(C0, EL)
names = ['c1 whole sentences', 'c2 days', 'c3 offices', 'c4 pages', 'c5 invitation', 'c6 headline', 'c7 drawn strings', 'c8 no hour', 'c9 order', 'c10 title page']
for n in names:
    k = n.split()[0]; hit = [b for b in bad if b.startswith(k + ' ')]
    print(('PASS ' if not hit else 'FAIL ') + n + ('' if not hit else ': ' + hit[0]))
if '--control' in sys.argv:
    plants = []
    def plant(label, fn):
        C = copy.deepcopy(C0); E = copy.deepcopy(EL); fn(C, E); got = run(C, E); plants.append((label, bool(got), got[:1]))
    def drop_word(C, E): q = C['rows'][0]['quotes'][0]; w = q['text'].split(' '); q['text'] = ' '.join(w[:3] + w[4:])
    def join_two(C, E): C['rows'][2]['quotes'][0]['text'] += ' ' + C['rows'][3]['quotes'][0]['text']
    def office23(C, E): r = [r for r in C['rows'] if r['msg'] == '23'][0]; r['who'] = 'A State Department writer (name blacked out), Global Engagement Center, to John Hughes'
    def wrong_day(C, E): C['rows'][1]['day'] = 'Nov. 17, 2021'
    def inv_label(C, E): C['invitation']['lines'][2]['text'] = C['invitation']['lines'][2]['text'].replace('TRANSTN', 'TRANSITION')
    def inv_day(C, E): C['invitation']['lines'].append({'id': 'X', 'text': 'Meeting Friday, Nov. 19, 2021'})
    def head_cut(C, E): C['headline']['text'] = C['headline']['text'].replace('any additional insights', 'any insights')
    def page_wrong(C, E): C['rows'][0]['page'] = 'p. 192'
    def drawn_differs(C, E): [e.__setitem__('text', e['text'].replace('process', 'effort')) for e in E if e['id'].startswith('R1.q')]
    def head_short(C, E): C['headline']['text'] = C['headline']['text'].split(' that are taking hold')[0] + '"'
    def title_wrong(C, E): C['rows'][0]['who'] = C['rows'][0]['who'].replace('Global Head', 'Head')
    def hour(C, E): E.append({'id': 'X', 'kind': 'foot', 'text': 'sent 3:14 PM', 'rests_on': ''})
    def order(C, E): C['rows'][0], C['rows'][1] = C['rows'][1], C['rows'][0]
    def no193(C, E): C['rows'][0]['who_rests_on'] = C['rows'][0]['rests_on']
    def foot193(C, E): C['foot']['lines'][0] = C['foot']['lines'][0].replace('185 to 193', '185 to 192')
    for lab, fn in [('a word dropped from a quotation', drop_word), ('two messages joined in one quotation', join_two), ('message 23 given an office', office23),
                    ('a day not of the header', wrong_day), ('the invitation label changed', inv_label), ('a meeting day drawn for the invitation', inv_day),
                    ('the headline cut inside its run', head_cut), ('a wrong page', page_wrong), ('a drawn string unlike the card string', drawn_differs),
                    ('an hour drawn', hour), ('rows out of order', order), ('the headline stopped before which narratives', head_short),
                    ('a title not as p. 193 prints it', title_wrong), ('the who-line no longer resting on p. 193', no193), ('p. 193 gone from the foot', foot193)]:
        plant(lab, fn)
    for lab, caught, first in plants: print(('caught: ' if caught else 'NOT CAUGHT: ') + lab + (' (' + first[0][:80] + ')' if first else ''))
    ok = all(c for _, c, _ in plants)
    print(f'controls: {sum(c for _, c, _ in plants)} of {len(plants)} planted faults reported')
    sys.exit(0 if (ok and not bad) else 1)
print('ALL CHECKS PASS' if not bad else f'{len(bad)} FAULTS'); sys.exit(1 if bad else 0)
