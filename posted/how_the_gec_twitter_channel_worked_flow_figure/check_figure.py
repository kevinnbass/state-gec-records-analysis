"""check_figure.py [--control]: checks both pictures of the entry (data/count.json with count_elements.tsv; data/threads.json with
threads_elements.tsv) against data/readings.tsv, data/counts_on_the_21.tsv and data/strip_days.tsv. CHECKS.md lists c1 to c15. With
--control, plants one fault of each kind in a copy held in memory and shows that each is reported. Run from this folder. Reads only; exit 0
when clean (or, with --control, when every planted fault is reported)."""
import copy, csv, datetime, json, os, re, sys
csv.field_size_limit(10**9)
H = os.path.dirname(os.path.abspath(__file__))
def tsv(p): return list(csv.DictReader(open(os.path.join(H, p), encoding='utf-8'), delimiter='\t'))
MON = ['Jan.', 'Feb.', 'March', 'April', 'May', 'June', 'July', 'Aug.', 'Sept.', 'Oct.', 'Nov.', 'Dec.']
def day(i): y, m, d = i.split('-'); return f'{MON[int(m) - 1]} {int(d)}, {y}'
MN = {m: i + 1 for i, m in enumerate(['jan', 'feb', 'mar', 'apr', 'may', 'jun', 'jul', 'aug', 'sep', 'oct', 'nov', 'dec'])}
def iso(s):
    m = re.search(r'([A-Z][a-z]+)\.? (\d{1,2}), (\d{4})', s)
    if m and m.group(1)[:3].lower() in MN: return f'{m.group(3)}-{MN[m.group(1)[:3].lower()]:02d}-{int(m.group(2)):02d}'
    m = re.search(r'(\d{1,2}) ([A-Z][a-z]+) (\d{4})', s)
    return f'{m.group(3)}-{MN[m.group(2)[:3].lower()]:02d}-{int(m.group(1)):02d}'
STATE = 'State Department writer (name blacked out)'
X2 = ("23 messages read on the released pages that raise accounts, reports or events with the other side (this figure's own sorting), Feb. 4, "
      "2021 to July 11, 2022: 21 from the State Department to Twitter, 2 from Twitter to the State Department. Answers to them are not counted. "
      "Not a complete list.")
TITLE = "Twitter's answer to each of the 21 State Department e-mails, on the pages read"
LABELS = ['no answer on a page read', 'Twitter writes that it has passed it on, or will', 'Twitter writes that the flagged account was suspended',
          'Twitter asks the State Department for the specific accounts', 'Twitter explains its labelling']
HEADS = ["The State Department's e-mail", "Twitter's answer, the same day", 'A later line of the same thread']
def norm(t): return re.sub(r'\s+', ' ', t.replace(' ', ' ')).strip()
def quotes_of(C, pic):
    """every quotation cell of a picture: (id prefix, cell)."""
    if pic == 'count':
        return [(f'B1.q{k+1}', q) for k, q in enumerate(C['meetings']['quotes'])] + [(f'B3.q{k+1}', q) for k, q in enumerate(C['twitter_first']['quotes'])]
    out = []
    for t in C['threads']:
        out += [(f"R{t['n']}.c{k+1}", c) for k, c in enumerate(t['cells']) if c['kind'] == 'quote']
    for bi, b in enumerate(C['bands']): out += [(f'N{bi+1}.q{k+1}', q) for k, q in enumerate(b['quotes'])]
    return out
def own_strings(C, pic):
    """the strings of the figure's own words, as the plan holds them (id prefix -> text)."""
    w = {'H1.': C['headline']['text'], 'H2.': C['subhead']['text']}
    for k, t in enumerate(C['foot']['lines'], 1): w[f'F{k}.'] = t
    if pic == 'count':
        w['B1.name.'] = C['meetings']['name']; w['B2.title.'] = C['bars']['title']; w['B2.note.'] = C['bars']['note']
        w['B3.name.'] = C['twitter_first']['name']; w['B4.label.'] = C['strip']['label']
        for k, b in enumerate(C['bars']['bars'], 1): w[f'B2.bar{k}.label.'] = b['label']; w[f'B2.bar{k}.num'] = str(b['n'])
    else:
        for k, h in enumerate(C['heads'], 1): w[f'C{k}.name.'] = h
        for t in C['threads']:
            for k, c in enumerate(t['cells'], 1):
                if c['kind'] == 'grey': w[f"R{t['n']}.c{k}.grey."] = c['text']
        for bi, b in enumerate(C['bands'], 1): w[f'N{bi}.name.'] = b['name']
    return w

def check(pics, R, CB, SD):
    bad = []; RB = {r['box']: r for r in R}
    for pic, (C, E) in pics.items():
        def joined(pre): return norm(' '.join(e['text'] for e in E if e['id'].startswith(pre) and e['kind'] not in ('bar', 'mark', 'arrow', 'grey_box')))
        for idp, q in quotes_of(C, pic):
            boxes = [t['box'] for t in q['texts']]
            for t in q['texts']:
                r = RB.get(t['box'])
                if r is None: bad.append(f"c1 {pic} {t['box']}: no reading"); continue
                if t['text'] != r['words_as_read_on_the_image'] or not r['beside_the_table'].startswith('EQUAL'):           # c1
                    bad.append(f"c1 {pic} {t['box']}: the quotation is not the reading: {t['text'][:50]!r}")
                if q['day'] != day(r['day_of_header']) or iso(r['header_as_printed']) != r['day_of_header']:                 # c2
                    bad.append(f"c2 {pic} {t['box']}: day {q['day']!r} is not the header's ({r['header_as_printed']!r})")
                if r['inside_jan_20_2021_to_oct_27_2022'] != 'yes' or not ('2021-01-20' <= r['day_of_header'] <= '2022-10-27'):  # c5
                    bad.append(f"c5 {pic} {t['box']}: day outside Jan. 20, 2021 to Oct. 27, 2022")
                if len(t['red']) > 1: bad.append(f"c14 {pic} {t['box']}: more than one red run")                              # c14
                for rr in t['red']:
                    if rr not in t['text']: bad.append(f"c14 {pic} {t['box']}: red run not in its quotation")
            r = RB[q['box']]; who = q['who']                                                                                  # c3
            if who.startswith('Neema Guliani'):
                if not who.startswith('Neema Guliani, Twitter') or 'Neema Guliani' not in 'Neema Guliani': bad.append(f'c3 {pic} {q["box"]}: {who!r}')
                for inner in re.findall(r'"([^"]+)"', who):
                    if not any(inner in x['words_as_read_on_the_image'] for x in R if x['row'] == r['row']): bad.append(f'c3 {pic} {q["box"]}: who-line words {inner!r} not read')
            else:
                sig = r.get('office_in_that_messages_own_signature', '')
                if not who.startswith(STATE): bad.append(f'c3 {pic} {q["box"]}: State writer {who!r}')
                if 'GEC Technology Engagement Team' in who and not ('Technology Engagement Team' in sig and 'Global Engagement Center' in sig):
                    bad.append(f'c3 {pic} {q["box"]}: office no signature prints ({who!r}; {sig!r})')
            rs = [RB[b] for b in boxes]; file = rs[0]['file']                                                                 # c4
            ps = sorted({int(x['page']) for x in rs} | {int(x['header_page'].split(' p. ')[1]) for x in rs})
            want = f'{file} p. {ps[0]}' if len(ps) == 1 else f'{file} pp. {ps[0]}-{ps[-1]}'
            if q['page'] != want: bad.append(f"c4 {pic} {q['box']}: page {q['page']!r}, the message's own {want!r}")
            whos = f"{q['day']}  ·  {q['who']}  ·  {q['page']}" + (f"  ·  {q['tail']}" if q.get('tail') else '')   # c6
            if joined(idp + '.who.') != norm(whos): bad.append(f'c6 {pic} {idp}: drawn who-line is not the plan')
            for k, t in enumerate(q['texts']):
                pre = idp + '.quote' + (f'{k+1}' if len(q['texts']) > 1 else '') + '.'
                if joined(pre) != norm('"' + t['text'] + '"'): bad.append(f'c6 {pic} {pre}: drawn quotation is not the plan')
        for pre, t in own_strings(C, pic).items():
            if joined(pre) != norm(t): bad.append(f'c6 {pic} {pre}: drawn {joined(pre)[:40]!r} is not {t[:40]!r}')
        drawn = ' '.join(e['text'] for e in E if e['kind'] not in ('bar', 'mark', 'arrow', 'grey_box'))
        if re.search(r'\b\d{1,2}:\d{2}\b|\b\d{1,2} ?(AM|PM)\b', drawn): bad.append(f'c7 {pic}: an hour is drawn')            # c7
        if re.search(r'\b29\b|%', drawn): bad.append(f'c9 {pic}: "29" or a per cent sign drawn')                              # c9
        if pic == 'threads' and re.search(r'\b(23|21)\s+(messages|e-mails)', drawn): bad.append('c9 threads: a count is drawn')
        if pic == 'count':
            if norm(drawn).count(norm(X2)) != 1: bad.append('c9 count: the X2 label is not drawn exactly once')
            if len(re.findall(r'\b23\b', drawn)) != 1: bad.append('c9 count: "23" stands outside the X2 label')
            if C['bars']['title'] != TITLE: bad.append('c9 count: the panel title is not the passed one')
            bars = C['bars']['bars']                                                                                          # c11
            if [b['label'] for b in bars] != LABELS: bad.append('c11 bar labels are not the passed ones')
            mine = {r['class_this_figures_own_sorting']: r for r in CB}
            for b in bars:
                r = mine.get(b['label'])
                if r is None or int(r['my_count']) != b['n'] or r['beside'] != 'EQUAL' or r['my_rows'] != b['rows']: bad.append(f"c11 bar {b['label']!r}: {b['n']} is not the recount")
            if sum(b['n'] for b in bars) != 21: bad.append('c11 the bars do not sum to 21')
            BE = [e for e in E if e['kind'] == 'bar']; x0s = {int(e['x0']) for e in BE}
            if len(BE) != 5 or len(x0s) != 1: bad.append('c11 the bars do not start at one base')
            for e, b in zip(BE, bars):
                if abs((int(e['x1']) - int(e['x0'])) - b['n'] * C['bars']['unit_px']) > 1 or int(e['text']) != b['n']: bad.append(f"c11 bar {e['id']}: length not to scale")
            S = C['strip']; ME = [e for e in E if e['kind'] == 'mark']                                                        # c12
            d0 = datetime.date.fromisoformat(S['axis_from']); d1 = datetime.date.fromisoformat(S['axis_to'])
            x0, x1 = C['margin'] + S['inset'], C['size'] - C['margin'] - S['inset']
            want = sorted((r['day_its_header_prints'], r['row'], r['writer']) for r in SD)
            got = sorted((e['text'].split(' ', 2)[1], e['text'].split(' ', 2)[0], e['text'].split(' ', 2)[2]) for e in ME)
            if len(ME) != 23 or got != want: bad.append(f'c12 the marks are not the 23 days of strip_days.tsv ({len(ME)})')
            byday = {}
            for e in ME: byday.setdefault(e['text'].split(' ')[1], []).append((float(e['x0']) + float(e['x1'])) / 2)
            for dd, xs in byday.items():
                X = x0 + (datetime.date.fromisoformat(dd) - d0).days * (x1 - x0) / (d1 - d0).days
                if abs(sum(xs) / len(xs) - X) > 1: bad.append(f'c12 marks of {dd} not on their day')
                if len(xs) > 1 and min(abs(xs[i] - xs[j]) for i in range(len(xs)) for j in range(i + 1, len(xs))) < S['mark_w']:
                    bad.append(f'c12 marks of {dd} stacked or not side by side')
            ticks = [e['text'] for e in E if e['kind'] == 'tick']
            if any(not re.fullmatch(r'(Jan\.|April|July|Oct\.) 20\d\d', t) for t in ticks): bad.append('c12 a tick is not a plain calendar tick')
            if re.search(r'\b(first|last|start|end|began|begins|ended|ends)\b', ' '.join(ticks + [S['label']]), re.I): bad.append('c12 a word at the strip says first, last, start or end')
        else:
            if C['heads'] != HEADS: bad.append('c13 the column heads are not the passed ones')
            AR = [e for e in E if e['kind'] == 'arrow']                                                                      # c13
            n_ar = sum(len(t['arrows']) for t in C['threads'])
            if len(AR) != n_ar: bad.append('c13 arrows drawn are not the plan\'s')
            for t in C['threads']:
                for ar in t['arrows']:
                    if t['cells'][ar['from']]['kind'] != 'quote' or t['cells'][ar['to']]['kind'] != 'quote': bad.append(f"c13 thread {t['n']}: an arrow touches a grey cell")
                    if ar['to'] != ar['from'] + 1: bad.append(f"c13 thread {t['n']}: an arrow skips a cell")
                    if ar.get('label') and ' '.join(ar['label']) != '6 days later': bad.append(f"c13 thread {t['n']}: an arrow carries words other than 6 days later")
                    if ar.get('label') and t['n'] != 1: bad.append('c13 a label on an arrow outside thread 1')
            labs = [e['text'] for e in E if e['kind'] == 'arrow_label']
            if ' '.join(labs) not in ('', '6 days later'): bad.append('c13 an arrow label other than "6 days later" is drawn')
            if sum(1 for e in E if e['kind'] == 'arrow' and e['id'].startswith('N')): bad.append('c13 an arrow in a band')
        M, S_ = C['margin'], C['size']                                                                                       # c10
        box = [(e['id'], float(e['x0']), float(e['y0']), float(e['x1']), float(e['y1'])) for e in E if e['kind'] not in ('grey_box',)]
        for i, a0, b0, a1, b1 in box:
            if a0 < M - 5 or b0 < M - 5 or a1 > S_ - M + 5 or b1 > S_ - M + 5: bad.append(f'c10 {pic} {i}: past the margin')
        txt = [b for b in box if not b[0].split('.')[-1].isdigit() or True]
        for a in range(len(box)):
            for b in range(a + 1, len(box)):
                A, B = box[a], box[b]
                if A[1] < B[3] and B[1] < A[3] and A[2] < B[4] and B[2] < A[4]: bad.append(f'c10 {pic} {A[0]} and {B[0]} overlap')
        if re.search(r'@\w|https?://|www\.|\.(com|org|gov|net)\b', drawn): bad.append(f'c15 {pic}: an address or handle is drawn')   # c15
    return bad

def load():
    pics = {}
    for p in ('count', 'threads'):
        pics[p] = (json.load(open(os.path.join(H, 'data', p + '.json'), encoding='utf-8')), tsv(p + '_elements.tsv'))
    return pics, tsv('data/readings.tsv'), tsv('data/counts_on_the_21.tsv'), tsv('data/strip_days.tsv')

def controls(pics, R, CB, SD):
    """one planted fault of each kind, each in a copy held in memory; returns (name, reported)."""
    out = []
    def run(name, fn, code):
        p2, R2, CB2, SD2 = copy.deepcopy((pics, R, CB, SD)); fn(p2, R2, CB2, SD2)
        b = check(p2, R2, CB2, SD2); out.append((name, any(x.startswith(code) for x in b)))
    T = lambda p: p['threads'][0]; Cn = lambda p: p['count'][0]
    run('a word dropped from a quotation', lambda p, *_: T(p)['threads'][0]['cells'][1]['texts'][0].__setitem__('text', T(p)['threads'][0]['cells'][1]['texts'][0]['text'].replace('that ', '', 1)), 'c1')
    run('a day that is not the header\'s', lambda p, *_: T(p)['threads'][1]['cells'][1].__setitem__('day', 'Oct. 21, 2021'), 'c2')
    run('an office no signature prints', lambda p, *_: T(p)['threads'][1]['cells'][0].__setitem__('who', STATE + ', GEC Technology Engagement Team'), 'c3')
    run('who-line words not read', lambda p, *_: T(p)['threads'][0]['cells'][2].__setitem__('who', 'Neema Guliani, Twitter, answering "a request to remove"'), 'c3')
    run('a wrong page', lambda p, *_: T(p)['threads'][2]['cells'][1].__setitem__('page', 'State3_Part_11 p. 232'), 'c4')
    run('a day outside the window', lambda p, R, *_: [r.__setitem__('inside_jan_20_2021_to_oct_27_2022', 'no') for r in R if r['box'] == 'O2'], 'c5')
    run('a drawn string unlike the plan', lambda p, *_: p['count'][1][0].__setitem__('text', 'How the channel was run:'), 'c6')
    run('an hour drawn', lambda p, *_: p['threads'][1].append({'id': 'Z', 'kind': 'who', 'text': 'at 9:14 AM', 'x0': '2000', 'y0': '2890', 'x1': '2001', 'y1': '2891'}), 'c7')
    run('a count on the threads picture', lambda p, *_: p['threads'][1].append({'id': 'Z', 'kind': 'foot', 'text': '21 e-mails', 'x0': '2000', 'y0': '2870', 'x1': '2001', 'y1': '2871'}), 'c9')
    run('the X2 label altered', lambda p, *_: Cn(p)['strip'].__setitem__('label', X2.replace('Not a complete list.', '')), 'c6')
    run('a bar that is not the recount', lambda p, *_: Cn(p)['bars']['bars'][1].__setitem__('n', 9), 'c11')
    run('a bar not to scale', lambda p, *_: [e.__setitem__('x1', str(int(e['x1']) + 6)) for e in p['count'][1] if e['id'] == 'B2.bar2.bar'], 'c11')
    run('a mark off its day', lambda p, *_: [e.__setitem__('x0', str(float(e['x0']) + 9)) or e.__setitem__('x1', str(float(e['x1']) + 9)) for e in p['count'][1] if e['id'] == 'B4.mark.L12'], 'c12')
    run('the April 20 pair stacked', lambda p, *_: [e.__setitem__('x0', [x for x in p['count'][1] if x['id'] == 'B4.mark.L08'][0]['x0']) or e.__setitem__('x1', [x for x in p['count'][1] if x['id'] == 'B4.mark.L08'][0]['x1']) for e in p['count'][1] if e['id'] == 'B4.mark.L09'], 'c12')
    run('a mark missing', lambda p, *_: p.__setitem__('count', (p['count'][0], [e for e in p['count'][1] if e['id'] != 'B4.mark.L14'])), 'c12')
    run('an end word at the strip', lambda p, *_: [e.__setitem__('text', 'first') for e in p['count'][1] if e['kind'] == 'tick'][:1], 'c12')
    run('an arrow into a grey cell', lambda p, *_: T(p)['threads'][1]['arrows'].append({'from': 1, 'to': 2, 'rests': 'x'}), 'c13')
    run('an arrow label with other words', lambda p, *_: T(p)['threads'][0]['arrows'][1].__setitem__('label', ['so', 'suspended']), 'c13')
    run('two red runs in one quotation', lambda p, *_: T(p)['threads'][0]['cells'][1]['texts'][0]['red'].append('teams'), 'c14')
    run('a string past the margin', lambda p, *_: p['threads'][1][0].__setitem__('x1', '2999'), 'c10')
    run('two strings overlapping', lambda p, *_: p['threads'][1].append(dict(p['threads'][1][0], id='Z')), 'c10')
    run('a handle drawn', lambda p, *_: p['count'][1].append({'id': 'Z', 'kind': 'who', 'text': '@Khamenei_ir', 'x0': '2000', 'y0': '2880', 'x1': '2001', 'y1': '2881'}), 'c15')
    return out

if __name__ == '__main__':
    pics, R, CB, SD = load()
    if '--control' in sys.argv:
        out = controls(pics, R, CB, SD)
        for n, ok in out: print(('reported: ' if ok else 'MISSED: ') + n)
        k = sum(ok for _, ok in out); print(f'controls: {k} of {len(out)} planted faults reported'); sys.exit(0 if k == len(out) else 1)
    bad = check(pics, R, CB, SD)
    for b in bad: print(b)
    nq = sum(len(q['texts']) for p in pics for _, q in quotes_of(pics[p][0], p))
    print(f'CHECK PASS: both pictures, {nq} quotations, c1 to c15' if not bad else f'CHECK FAIL: {len(bad)}'); sys.exit(1 if bad else 0)
