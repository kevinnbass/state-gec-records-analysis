"""python3 -IB build/count.py --check [--data FOLDER]   checks this page against its tables, and with the three PDFs of the State
records in FOLDER also the quotations on their pages, the printed numbers and the PDFs by their hash."""
import csv, hashlib, re, subprocess, sys
from datetime import date, timedelta
from decimal import Decimal
from pathlib import Path
P = Path(__file__).resolve().parents[1]
rd = lambda n: list(csv.DictReader(open(P / n, encoding='utf-8'), delimiter='\t', quoting=csv.QUOTE_NONE))
Q, X, S = rd('tables/quotations.tsv'), rd('tables/other_papers.tsv'), rd('sources.tsv')
R, L = (P / 'README.md').read_text(encoding='utf-8'), (P / 'LIMITS.md').read_text(encoding='utf-8')
def ok(c, w):
    if not c: raise SystemExit('count: FAIL ' + w)
def flat(t):
    for a, b in (('\u2019', "'"), ('\u2018', "'"), ('\u201c', '"'), ('\u201d', '"'), ('\u2026', '...')): t = t.replace(a, b)
    return re.sub(r'\s+', ' ', t)
src = {s['source_id']: s for s in S}; by = {q['id']: q for q in Q + X}
ok(len(src) == len(S) == 11 and len(by) == len(Q) + len(X) == 24, 'the ids')
for s in S: ok(re.fullmatch('[0-9a-f]{64}', s['sha256']) and '](' + s['address'] + ')' in R, 'source ' + s['source_id'])
pics = {(p.name[:14], p.stem.rsplit('_', 1)[1]) for p in (P / 'pages').glob('*.png')}
nums = {(f, pg): no for f, pg, no in re.findall(r'^\| (State\d_Part_\d+), (\d+) \| (STATE-[0-9-]+) \|', R, re.M)}
ok(pics == set(nums) == {(q['file'][:14], q['page']) for q in Q} | {('State3_Part_17', '211')}, 'one picture and one printed number a page')
for q in Q: ok(src[q['source_id']]['address'].endswith('/' + q['file']), 'the file of ' + q['id'])
rest = '\n'.join(l for l in R.splitlines() if not l.startswith('!['))
for q in sorted((q for q in Q + X if not q['where_used'].startswith('card, read')), key=lambda q: -len(q['words'])):
    ok('"' + q['words'] + '"' in rest, 'not on the page: ' + q['id']); rest = rest.replace('"' + q['words'] + '"', '')
for w in re.findall(r'"([^"\n]+)"', rest) + re.findall(r'"([^"\n]+)"', L): ok(w in {'hint hint', 'Two weeks ago', 'N/A', 'GLOBSEC', 'Slovakia', 'our work', 'Funded largely by the U.S. Congress'}, 'a quotation that the tables have not: ' + w[:60])
rows = [l for l in R.splitlines() if l.startswith('| ') and '"' in l]
name = {'the letter': 'S4', 'publication-140': 'S5'}
for l in rows:
    c = [x.strip() for x in l.strip('|').split(' | ')]
    hit = [q for q in Q + X if '"' + q['words'] + '"' in l]
    where = c[-1].strip('| ').rsplit(', ', 1)
    if len(where) == 2: ok(hit and all(q['page'] == where[1] and (q.get('file', '').startswith(where[0]) if q in Q else name.get(where[0]) == q['source_id']) for q in hit), 'the page of: ' + l[:70])
    else: ok(hit and all(q['page'] == where[0] for q in hit), 'the page of: ' + l[:70])
a, b = (Decimal(by[i]['words'].split()[0].strip('$').replace(',', '')) for i in ('Q05', 'Q06'))
ok('awarded it ${:,}'.format(a + b) in R and '| ${:,} |'.format(a) in R and '| ${:,} |'.format(b) in R, 'the sum of the two awards')
ok(date(2022, 6, 7) - timedelta(days=14) == date(2022, 5, 24) and 20 <= (date(2022, 5, 24) - date(2022, 4, 26)).days <= 31 and 'counted from June 7, is about May 24.' in R and 'between April 26 and about May 24, 2022' in R, 'the dates')
if '--data' in sys.argv:
    D = Path(sys.argv[sys.argv.index('--data') + 1]); n = 0
    text = lambda f, pg: flat(subprocess.run(['pdftotext', '-f', pg, '-l', pg, str(f), '-'], capture_output=True, text=True).stdout)
    for i in ('S1', 'S2', 'S3'):
        f = D / src[i]['address'].rsplit('/', 1)[1]
        ok(f.is_file() and hashlib.sha256(f.read_bytes()).hexdigest() == src[i]['sha256'], 'the PDF of ' + i)
        for q in Q:
            if q['source_id'] == i and 'read on the picture' not in q['where_used']:
                ok(flat(q['words']).replace('-', '') in text(f, q['page']).replace('-', ''), q['id'] + ' is not on page ' + q['page']); n += 1  # a hyphen at the end of a line is lost in the text layer
        for (g, pg), no in nums.items():
            if f.name.startswith(g): ok(no in text(f, pg), 'the printed number of ' + g + ' page ' + pg)
    print(n, 'quotations found on their pages,', len(nums), 'printed numbers, 3 PDFs with the right hash')
print(len(Q), 'quotations from the State records,', len(X), 'from other papers,', len(S), 'sources')
print('count: PASS')
