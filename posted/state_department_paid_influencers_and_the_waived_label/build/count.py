"""python3 -IB build/count.py --check [--data FOLDER]   checks this page against its tables, and with the four PDFs of the State
records and the standard terms in FOLDER also the files by their hash, the quotations that have a text layer, and the printed numbers."""
import csv, hashlib, re, subprocess, sys
from collections import Counter
from datetime import date
from pathlib import Path
P = Path(__file__).resolve().parents[1]
rd = lambda n: list(csv.DictReader(open(P / n, encoding='utf-8'), delimiter='\t', quoting=csv.QUOTE_NONE))
Q, X, S, A = rd('tables/quotations.tsv'), rd('tables/other_papers.tsv'), rd('sources.tsv'), rd('tables/agreements.tsv')
R, L = (P / 'README.md').read_text(encoding='utf-8'), (P / 'LIMITS.md').read_text(encoding='utf-8')
PIC = 'read on the picture'
def ok(c, w):
    if not c: raise SystemExit('count: FAIL ' + w)
def flat(t):
    for a, b in (('\u2019', "'"), ('\u2018', "'"), ('\u201c', '"'), ('\u201d', '"')): t = t.replace(a, b)
    return re.sub(r'[\s-]+', '', t)
src = {s['source_id']: s for s in S}; by = {q['id']: q for q in Q + X}
ok(len(src) == len(S) == 7 and len(by) == len(Q) + len(X) == 48, 'the ids')
for s in S: ok(re.fullmatch('[0-9a-f]{64}', s['sha256']) and '](' + s['address'] + ')' in R, 'source ' + s['source_id'])
for q in Q: ok(src[q['source_id']]['address'].endswith('/' + q['file']), 'the file of ' + q['id'])
# the 19 agreements
waiver = by['Q17']['words']
ok(len(A) == len({a['agreement'] for a in A}) == 19 and A == sorted(A, key=lambda a: (a['start'], a['agreement'])), 'the 19 agreements')
n = Counter(a['point_14'] for a in A); ok(n == {'waived': 17, 'N/A': 2}, 'the count of point 14')
ok('It waived the label in {} of {} agreements'.format(n['waived'], len(A)) in R.splitlines()[0] and 'In {} agreements point 14 reads'.format(n['waived']) in R and '{} agreements waive the label'.format(n['waived']) in L, 'the count on the page')
M = 'January February March April May June July August September October November December'.split()
day = lambda s: '{} {}, {}'.format(M[int(s[5:7]) - 1], int(s[8:]), s[:4])
for a in A:
    links = ', '.join('[{0}](pages/State3_Part_17_page_{0}.png)'.format(p) for p in a['pages_of_point_14'].split(', '))
    ok('| {} | {} | {} | {} | {} |'.format(day(a['start']), a['recipient'], a['agreement'], links, a['point_14']) in R, 'the row of ' + a['agreement'])
    ok('20' + a['agreement'][6:8] == a['start'][:4] and int(a['first_page']) < int(a['pages_of_point_14'].split(', ')[0]) < int(a['first_page']) + 8, 'the pages of ' + a['agreement'])
for y, (all_, w) in {'2018': (10, 10), '2019': (2, 2), '2020': (4, 4), '2021': (3, 1)}.items():
    g = [a for a in A if a['start'][:4] == y]; ok((len(g), sum(a['point_14'] == 'waived' for a in g)) == (all_, w) and '| {} | {} | {} |'.format(y, all_, w) in R, 'the year ' + y)
at = {a['agreement']: a for a in A}
for i, a in (('Q17', 'SGECPD18CA0030'), ('Q18', 'SGECPD20CA0007'), ('Q19', 'SGECPD18CA0024')): ok(by[i]['words'] == waiver and by[i]['page'] == at[a]['pages_of_point_14'] and at[a]['point_14'] == 'waived', 'the waiver of ' + a)
ok(by['Q25']['words'] in at and at['SGECPD18CA0030']['start'] == '2018-09-30' and at['SGECPD20CA0007']['start'] == '2020-03-25' and at['SGECPD18CA0024']['start'] == '2018-09-25', 'the starts')
# the two agreements have the same words on the influencers
for a, b in (('Q05', 'Q10'), ('Q06', 'Q11'), ('Q07', 'Q12'), ('Q08', 'Q13'), ('Q09', 'Q14'), ('Q15', 'Q16')): ok(by[a]['words'] == by[b]['words'] and by[a]['page'] != by[b]['page'], 'the same words ' + a)
for i, k in enumerate(('Q05', 'Q06', 'Q07', 'Q08'), 1): ok('| {} | "{}" |'.format(i, by[k]['words']) in R, 'point {}'.format(i))
# the dates
ok((date(2021, 12, 15) - date(2021, 10, 29)).days == 47 and '| December 15, 2021 | The question to YouTube, 47 days later.' in R and date(2021, 12, 15).weekday() == 2, 'the dates')
ok(by['X07']['words'].count('*') == 10 and 'ten stars' in R, 'the stars')
# the pictures and the printed numbers
pics = {(p.name[:14], p.stem.rsplit('_', 1)[1]) for p in (P / 'pages').glob('*.png')}
nums = {(f, pg): no for f, pg, no in re.findall(r'^\| (State\d_Part_\d+), (\d+) \| (STATE-[0-9-]+) \|', R, re.M)}
need = {(q['file'][:14], q['page']) for q in Q} | {('State3_Part_17', p) for a in A for p in a['pages_of_point_14'].split(', ')} | {('State3_Part_17', '161'), ('State3_Part_17', '318'), ('State3_Part_17', '398')}
ok(pics == set(nums) == need and len(set(nums.values())) == len(nums), 'one picture and one printed number a page')
# every quotation on the page, and none that the tables have not
rest = '\n'.join(l for l in R.splitlines() if not l.startswith('![')); lim = L
inlim, part = {'Q20', 'Q39', 'X08'}, {'Q27': 'Q03', 'Q28': 'Q17'}
for a, b in part.items(): ok(by[b]['words'].endswith(by[a]['words']) and by[a]['page'] == by[b]['page'], 'the part ' + a)
for w in sorted({q['words'] for q in Q + X if q['id'] not in inlim and q['id'] not in part}, key=lambda w: -len(w)):
    ok('"' + w + '"' in rest, 'not on the page: ' + w[:60]); rest = rest.replace('"' + w + '"', '')
for i in inlim: ok('"' + by[i]['words'] + '"' in lim, 'not in the limits: ' + i); lim = lim.replace('"' + by[i]['words'] + '"', '')
parts = {'Label': None, 'not required': 'Q17', 'read on the picture': None, 'designated foreign countries': 'Q09', 'foreign local audiences': 'Q09', 'the Recipient': 'Q17', 'materials produced under this award': 'Q17'}
for w in re.findall(r'"([^"\n]+)"', rest) + re.findall(r'"([^"\n]+)"', lim):
    ok(w in parts and (parts[w] is None or w in by[parts[w]]['words']), 'a quotation that the tables have not: ' + w[:60])
pg = lambda w: {q['page'] for q in Q if q['words'] == w}
for w, tail in re.findall(r'"([^"\n]+)"\.? \(pages? ([\d and]+)\)', R):
    want = {x['page'] for x in Q + X if x['words'] == w and x['id'] not in part}; ok(want == set(re.findall(r'\d+', tail)), 'the page of ' + w[:50])
if '--data' in sys.argv:
    D = Path(sys.argv[sys.argv.index('--data') + 1]); k = 0
    text = lambda f, p: subprocess.run(['pdftotext', '-f', p, '-l', p, str(f), '-'], capture_output=True, text=True).stdout
    for i in ('S1', 'S2', 'S3', 'S4', 'S5'):
        f = D / src[i]['address'].rsplit('/', 1)[1]
        ok(f.is_file() and hashlib.sha256(f.read_bytes()).hexdigest() == src[i]['sha256'], 'the PDF of ' + i)
        for q in Q + X:
            if q['source_id'] == i and PIC not in q['where_used']: ok(flat(q['words']) in flat(text(f, q['page'])), q['id'] + ' is not on page ' + q['page']); k += 1
        for (g, p), no in nums.items():
            if f.name.startswith(g): ok(no in text(f, p), 'the printed number of ' + g + ' page ' + p)
    print(k, 'quotations found on their pages,', len(nums), 'printed numbers, 5 PDFs with the right hash')
print(len(Q), 'quotations from the State records,', len(X), 'from other papers,', len(S), 'sources,', n['waived'], 'of', len(A), 'agreements waive the label')
print('count: PASS')
