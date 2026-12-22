"""python3 -IB build/count.py --check [--data FOLDER]   checks this page against its tables, and with the three PDFs of the release
in FOLDER also the quotations of the newsletters on their pages, and the PDFs by their hash."""
import csv, hashlib, re, subprocess, sys
from datetime import datetime, timedelta
from pathlib import Path
P = Path(__file__).resolve().parents[1]
rd = lambda n: list(csv.DictReader(open(P / n, encoding='utf-8'), delimiter='\t', quoting=csv.QUOTE_NONE))
Q, S = rd('tables/quotations.tsv'), rd('sources.tsv')
R, L = (P / 'README.md').read_text(encoding='utf-8'), (P / 'LIMITS.md').read_text(encoding='utf-8')
def ok(c, w):
    if not c: raise SystemExit('count: FAIL ' + w)
def flat(t):
    for a, b in (('\u2019', "'"), ('\u2018', "'"), ('\u201c', '"'), ('\u201d', '"')): t = t.replace(a, b)
    return re.sub(r'\blnstagram,? ', '', re.sub(r'\s+', ' ', t))      # the text layer prints this word twice, the second time with a wrong first letter
FILE = {'State1_Part_14': 'S1', 'State1_Part_02': 'S2', 'State3_Part_17': 'S3'}
src = {s['source_id']: s for s in S}
ok(len(src) == len(S) == 3 and len({q['id'] for q in Q}) == len(Q) == 12 and {q['file'] for q in Q} == set(FILE), 'the ids')
for f, i in FILE.items(): ok(re.fullmatch('[0-9a-f]{64}', src[i]['sha256']) and '/' + f + '_pp_' in src[i]['address'] and '](' + src[i]['address'] + ')' in R, 'source ' + i)
rows = re.findall(r'^\| (State\d_Part_\d+), (\d+) \| "(.+)" \|$', R, re.M)
ok(sorted(rows) == sorted((q['file'], q['page'], q['words']) for q in Q), 'the rows of the page are not those of the table')
rest = '\n'.join(l for l in R.splitlines() if not l.startswith('![') and not l.startswith('| State'))
short = {'commendable', 'CDH', 'GEC/RUS', 'Policy trends & updates', 'regular newsletters', 'our colleague', 'actors with a clear impact on public health and safety'}
for w in re.findall(r'"([^"\n]+)"', rest) + re.findall(r'"([^"\n]+)"', L): ok(w in short, 'a quotation that the table has not: ' + w[:60])
for w in ('commendable', 'actors with a clear impact on public health and safety'): ok(any(w in q['words'] for q in Q), w)
money = next(q['words'] for q in Q if q['words'].startswith('$'))
ok('$' + money[1:].split('.')[0] + ' for August 31, 2021 to June 30, 2023' in R, 'the sum of the award')
for f, p in {(q['file'], q['page']) for q in Q}: ok((P / 'pages' / f'{f}_page_{p}.png').is_file() and f'(pages/{f}_page_{p}.png)' in R, f'the picture of {f} page {p}')
ok((datetime(2022, 8, 24, 16, 24) - timedelta(hours=4)).strftime('%I:%M %p') == '12:24 PM' and '12:24 PM in Washington' in R, 'the hour in Washington')
if '--data' in sys.argv:
    D = Path(sys.argv[sys.argv.index('--data') + 1]); n = 0
    for f, i in FILE.items():
        g = D / src[i]['address'].rsplit('/', 1)[1]
        ok(g.is_file() and hashlib.sha256(g.read_bytes()).hexdigest() == src[i]['sha256'], 'the PDF of ' + i)
        if i == 'S3': continue      # pictures without text
        for q in Q:
            if q['file'] != f: continue
            x = flat(subprocess.run(['pdftotext', '-layout', '-f', q['page'], '-l', q['page'], str(g), '-'], capture_output=True, text=True).stdout)
            ok(flat(q['words']) in x, q['id'] + ' is not on page ' + q['page']); n += 1
    print(n, 'quotations of the newsletters found on their pages, 3 PDFs with the right hash')
print(len(Q), 'quotations,', len(S), 'files of the release')
print('count: PASS')
