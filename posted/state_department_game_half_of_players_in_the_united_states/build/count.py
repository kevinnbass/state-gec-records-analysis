"""python3 -IB build/count.py --check [--data FOLDER]   checks this page against its tables, and with the seven PDFs of the State
records and the hearing record in FOLDER also the quotations on their pages, the printed numbers and the PDFs by their hash."""
import csv, hashlib, re, subprocess, sys
from datetime import date
from pathlib import Path
P = Path(__file__).resolve().parents[1]
rd = lambda n: list(csv.DictReader(open(P / n, encoding='utf-8'), delimiter='\t', quoting=csv.QUOTE_NONE))
Q, X, S, C, A = rd('tables/quotations.tsv'), rd('tables/other_papers.tsv'), rd('sources.tsv'), rd('tables/players_by_country.tsv'), rd('tables/agreements_by_start.tsv')
R, L = (P / 'README.md').read_text(encoding='utf-8').replace("Kenya' &#124; Fox", "Kenya' | Fox"), (P / 'LIMITS.md').read_text(encoding='utf-8')
def ok(c, w):
    if not c: raise SystemExit('count: FAIL ' + w)
def flat(t):
    for a, b in (('\u2019', "'"), ('\u2018', "'"), ('\u201c', '"'), ('\u201d', '"'), ('\u2026', '...')): t = t.replace(a, b)
    return re.sub(r'[\s-]+', '', t)
src = {s['source_id']: s for s in S}; by = {q['id']: q for q in Q + X}
ok(len(src) == len(S) == 13 and len(by) == len(Q) + len(X) == 46, 'the ids')
for s in S: ok(re.fullmatch('[0-9a-f]{64}', s['sha256']) and '](' + s['address'] + ')' in R, 'source ' + s['source_id'])
# the pictures and the printed numbers
pics = {(p.name[:14], p.stem.rsplit('_', 1)[1]) for p in (P / 'pages').glob('*.png')}
nums = {(f, pg): no for f, pg, no in re.findall(r'^\| (State\d_Part_\d+), (\d+) \| (STATE-[0-9-]+) \|', R, re.M)}
whole = {('State3_Part_17', str(n)) for n in list(range(398, 412)) + [215, 269]}
ok(pics == set(nums) == {(q['file'][:14], q['page']) for q in Q} | whole, 'one picture and one printed number a page')
hear = {p.stem.rsplit('_', 1)[1] for p in (P / 'hearing').glob('*.png')}
ok(hear == {b for b, a in re.findall(r'^\| (\d+) \| (\d+) \| \[picture\]\(hearing', R, re.M) if int(b) - int(a) == 4} and {x['page'] for x in X if x['source_id'] == 'S8'} <= hear, 'the pages of the hearing')
for q in Q: ok(src[q['source_id']]['address'].endswith('/' + q['file']), 'the file of ' + q['id'])
# the players
val = lambda t: round(float(t[:-1]) * 1000)
ok([c['country'] + ' ' + c['as_printed'] for c in C] == re.findall(r'((?:United )?[A-Z][a-z]+ [\d.]+K)', by['Q01']['words'][14:]), 'the table of the page and the table here')
for c in C:
    ok(val(c['as_printed']) == int(c['users']) and '%.1f' % (100 * int(c['users']) / 95000) == c['share_of_95000_percent'], 'the numbers of ' + c['country'])
    ok('| {} | {} | {}% |'.format(c['country'], c['as_printed'], c['share_of_95000_percent']) in R, 'the row of ' + c['country'])
us = int(C[0]['users']); ok(C[0]['country'] == 'United States' and us > 5 * int(C[1]['users']) and sum(int(c['users']) for c in C) < 95000, 'the United States first')
ok(100 * (us - 500) // 100000 == 49 and round(100 * (us + 500) / 95000) == 53 and 'between 49 and 53 percent' in L, 'about half, with the rounding')
ok(312 + 369 == 681 and 'It had 681 people' in R, 'the first study')
ok((date(2023, 3, 10) - date(2023, 2, 14)).days == 24 and date(2023, 3, 10).weekday() == 4 and (date(2023, 10, 25) - date(2021, 10, 30)).days in range(700, 731), 'the dates')
# the agreements
ok(len(A) == len({a['agreement'] for a in A}) == 19 and A == sorted(A, key=lambda a: (a['start'], a['agreement'])), 'the 19 agreements')
def grp(f): g = [a for a in A if f(a['start'])]; return len(g), sum(a['page_of_the_rule'] != 'no' for a in g)
for name, f in (('2018', lambda d: d < '2019'), ('September 30, 2019', lambda d: d == '2019-09-30'), ('March 25, 2020', lambda d: d == '2020-03-25'), ('September 30, 2020, or later', lambda d: d >= '2020-09-30')):
    ok('| {} | {} | {} |'.format(name, *grp(f)) in R, 'the agreements of ' + name)
ok(grp(lambda d: True) == (19, 5) and grp(lambda d: d < '2019') == (10, 0) and grp(lambda d: d >= '2020-09-30') == (4, 4) and next(a for a in A if a['agreement'] == 'SGECPD18CA0024')['page_of_the_rule'] == 'no' and 'none of the ten' in L, 'the rule by start')
# every quotation on the page, and none that the tables have not
rest = '\n'.join(l for l in R.splitlines() if not l.startswith('![')); lim = L
ok(by['X10']['words'][0].upper() + by['X10']['words'][1:] in rest, 'the player'); two = '"That is ' + by['X02']['words'] + '"'; ok(two in rest, 'set in stone'); rest = rest.replace(two, '')
for w in sorted({q['words'] for q in Q + X if q['id'] not in ('Q01', 'X02', 'X10', 'X14', 'X15')}, key=lambda w: -len(w)):
    ok('"' + w + '"' in rest, 'not on the page: ' + w[:60]); rest = rest.replace('"' + w + '"', '')
for i in ('X14', 'X15'): ok('"' + by[i]['words'] + '"' in lim, 'the law'); lim = lim.replace('"' + by[i]['words'] + '"', '')
ok('not directed at any environment' in by['X08']['words'], 'the witness on the game')
for w in re.findall(r'"([^"\n]+)"', rest) + re.findall(r'"([^"\n]+)"', lim): ok(w in {'about half', 'Harmony Square', 'Cat Park', 'directed toward U.S. persons', '50K', 'over 95,000', 'provenance', 'not directed at any environment', 'read on the picture', 'CYA'}, 'a quotation that the tables have not: ' + w[:60])
for a, b in (('Q06', 'X04'), ('Q07', 'X05'), ('Q08', 'X06'), ('Q09', 'X07')): ok(by[a]['words'] == by[b]['words'], 'the draft and the answer ' + a)
for hour, pg, cell in re.findall(r'^\| ([^|]+) \| (\d+) \| (.*") ?(?:\(L is [^|]+)?\|$', R, re.M):
    hit = [q for q in Q if '"' + q['words'] + '"' in cell]; ok(hit and all(q['page'] == pg and q['source_id'] == 'S3' for q in hit), 'the page of the email of ' + hour)
ok(len(re.findall(r'^\| (?:\d+:\d\d [AP]M|the next day) \| \d+ \|', R, re.M)) == 11, 'eleven emails')
if '--data' in sys.argv:
    D = Path(sys.argv[sys.argv.index('--data') + 1]); n = 0
    text = lambda f, pg: subprocess.run(['pdftotext', '-f', pg, '-l', pg, str(f), '-'], capture_output=True, text=True).stdout
    for i in ('S1', 'S2', 'S3', 'S4', 'S5', 'S6', 'S7', 'S8'):
        f = D / src[i]['address'].rsplit('/', 1)[1]
        ok(f.is_file() and hashlib.sha256(f.read_bytes()).hexdigest() == src[i]['sha256'], 'the PDF of ' + i)
        for q in Q + X:
            if q['source_id'] == i and 'read on the picture' not in q['where_used']:
                ok(flat(q['words']) in flat(text(f, q['page'])), q['id'] + ' is not on page ' + q['page']); n += 1
        for (g, pg), no in nums.items():
            if f.name.startswith(g): ok(no in text(f, pg), 'the printed number of ' + g + ' page ' + pg)
    print(n, 'quotations found on their pages,', len(nums), 'printed numbers, 8 PDFs with the right hash')
print(len(Q), 'quotations from the State records,', len(X), 'from other papers,', len(S), 'sources,', len(C), 'countries,', len(A), 'agreements')
print('count: PASS')
