"""python3 -IB build/count.py --check [--data FOLDER]   checks this page against its tables, and with the three PDFs of the release
in FOLDER also every quotation from the emails on its page, and the PDFs by their hash."""
import csv, hashlib, re, subprocess, sys
from datetime import date, datetime, timedelta
from pathlib import Path
P = Path(__file__).resolve().parents[1]
rd = lambda n: list(csv.DictReader(open(P / n, encoding='utf-8'), delimiter='\t', quoting=csv.QUOTE_NONE))
Q, S, W, X = rd('tables/quotations.tsv'), rd('sources.tsv'), rd('tables/search_places.tsv'), rd('tables/news_words.tsv')
R, L = (P / 'README.md').read_text(encoding='utf-8'), (P / 'LIMITS.md').read_text(encoding='utf-8')
def ok(c, w):
    if not c: raise SystemExit('count: FAIL ' + w)
def flat(t):
    for a, b in (('\u2019', "'"), ('\u2018', "'"), ('\u201c', '"'), ('\u201d', '"'), ('\u2026', '...')): t = t.replace(a, b)
    return re.sub(r'\s+', ' ', t)
src = {s['source_id']: s for s in S}
ok(len(src) == len(S) == 7 and len({q['id'] for q in Q}) == len(Q) and {q['source_id'] for q in Q} <= set(src), 'the ids')
for s in S: ok(re.fullmatch('[0-9a-f]{64}', s['sha256']) and '](' + s['address'] + ')' in R, 'source ' + s['source_id'])
for q in Q:
    ok(src[q['source_id']]['address'].endswith('/' + q['file']), 'the file of ' + q['id'])
    f = q['file'][:14]
    ok((P / 'pages' / (f + '_page_' + q['page'] + '.png')).is_file() and '| ' + f + ', ' + q['page'] + ' | STATE-2025-00008-00' in R, 'the picture of ' + q['id'])
ok({(p.name[:14], p.stem.rsplit('_', 1)[1]) for p in (P / 'pages').glob('*.png')} == {(q['file'][:14], q['page']) for q in Q}, 'one picture a quoted page')
words = [q['words'] for q in Q + X]
for q in Q + X: ok(q['where_used'] == 'card' or q['words'] in R or q['id'] in ('Q03', 'Q04'), 'not on the page: ' + q['id'])
rest = '\n'.join(l for l in R.splitlines() if not l.startswith('!['))
for w in sorted(words, key=len, reverse=True): rest = rest.replace('"' + w + '"', '')
short = {'The man is a moron.', 'H', 'TPs', 'R', 'supp', 'moron', 'lunatic', 'This kind of written product'}
for w in re.findall(r'"([^"\n]+)"', rest) + re.findall(r'"([^"\n]+)"', L): ok(w in short, 'a quotation that the table has not: ' + w[:60])
FILE = {'State1_Part_04': 'S1', 'State2_Part_01': 'S2', 'State1_Part_11': 'S3'}
for f, pg, cell in re.findall(r'^\| [^|]+ \| (State\d_Part_\d+), (\d+) \| [^|]+ \| (.+) \|$', R, re.M):
    hit = [q for q in Q if '"' + q['words'] + '"' in cell]
    ok(hit and all(q['page'] == pg and q['source_id'] == FILE[f] for q in hit), 'the page of: ' + cell[:50])
for pg, cell in re.findall(r'^\| \d+:\d\d PM \| (\d+) \| [^|]+ \| (.+) \|$', R, re.M):
    ok(any('"' + q['words'] + '"' == cell and q['page'] == pg and q['source_id'] == 'S1' for q in Q), 'the page of: ' + cell[:50])
t = datetime.strptime([q for q in Q if q['id'] == 'Q04'][0]['words'][5:25], '%d %b %Y %H:%M:%S') - timedelta(hours=5)
ok(t.strftime('%H:%M') == '16:00' and t.date() == date(2024, 2, 12) and t.weekday() == 0 and '| 4:00 PM | 204 |' in R, 'the hour of the answer')
ok(date(2022, 11, 8) == next(date(2022, 11, d) for d in range(2, 9) if date(2022, 11, d).weekday() == 1), 'Election Day 2022')
ok(len(W) == 77 and 'read all 77 places' in R and {w['about'] for w in W} == {'JD Vance', 'Robert Kennedy Jr.', 'Elon Musk', 'conservatives', 'a news story on Donald Trump Jr.', 'something or somebody else'}, 'the 77 places')
ok(len({(w['file'], w['page']) for w in W if w['about'] not in ('something or somebody else', 'a news story on Donald Trump Jr.')}) == 4 and 'Four of the pages' in R, 'the four pages')
if '--data' in sys.argv:
    D = Path(sys.argv[sys.argv.index('--data') + 1]); n = 0
    for i in ('S1', 'S2', 'S3'):
        f = D / src[i]['address'].rsplit('/', 1)[1]
        ok(f.is_file() and hashlib.sha256(f.read_bytes()).hexdigest() == src[i]['sha256'], 'the PDF of ' + i)
        for q in Q:
            if q['source_id'] != i: continue
            if 'read on the picture' in q['where_used']: continue
            x = flat(subprocess.run(['pdftotext', '-layout', '-f', q['page'], '-l', q['page'], str(f), '-'], capture_output=True, text=True).stdout)
            ok(flat(q['words']) in x or flat(q['words']).replace("I don't", "lI don't") in x, q['id'] + ' is not on page ' + q['page']); n += 1
    for f, pg, no in re.findall(r'^\| (State\d_Part_\d+), (\d+) \| (STATE-[0-9-]+) \|', R, re.M):
        ok(no in subprocess.run(['pdftotext', '-f', pg, '-l', pg, str(D / src[FILE[f]]['address'].rsplit('/', 1)[1]), '-'], capture_output=True, text=True).stdout, 'the printed number of ' + f + ' page ' + pg)
    print(n, 'quotations found on their pages, 3 PDFs with the right hash, 8 printed numbers')
print(len(Q) + len(X), 'quotations,', len(W), 'places of the search,', len(S), 'sources')
print('count: PASS')
