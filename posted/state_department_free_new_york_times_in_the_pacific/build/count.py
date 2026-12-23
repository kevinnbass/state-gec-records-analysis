"""python3 -IB build/count.py --check [--data FOLDER]   checks this page against its tables and the saved records in data/, and with the three
PDFs of the State records in FOLDER also their hashes, the quotations that the text layer has, and the printed numbers. No network."""
import csv, hashlib, html, json, re, subprocess, sys
from datetime import date
from pathlib import Path
P = Path(__file__).resolve().parents[1]
rd = lambda n: list(csv.DictReader(open(P / n, encoding='utf-8'), delimiter='\t', quoting=csv.QUOTE_NONE))
R, L = (P / 'README.md').read_text(encoding='utf-8'), (P / 'LIMITS.md').read_text(encoding='utf-8')
S, Q, G = rd('sources.tsv'), rd('tables/quotations.tsv'), rd('tables/ap_grants.tsv')
def ok(c, w):
    if not c: raise SystemExit('count: FAIL ' + w)
def flat(t):
    for a, b in (('\u2019', "'"), ('\u2018', "'"), ('\u201c', '"'), ('\u201d', '"')): t = t.replace(a, b)
    return re.sub(r'\s+', ' ', t).strip()
M = 'January February March April May June July August September October November December'.split()
day = lambda s: '{} {}, {}'.format(M[int(s[5:7]) - 1], int(s[8:]), s[:4]); usd = lambda x: '${:,.0f}'.format(x)
T = flat(R + '\n' + L)
# the saved files
have = {p.relative_to(P).as_posix() for p in (P / 'data').iterdir()}
ok({s['file'] for s in S if s['file'].startswith('data/')} == have, 'the list of the files')
for s in S:
    ok(re.fullmatch('[0-9a-f]{64}', s['sha256']) and '](' + s['address'] + ')' in R, 'source ' + s['source_id'])
    if s['file'] in have: ok(hashlib.sha256((P / s['file']).read_bytes()).hexdigest() == s['sha256'], 'the hash of ' + s['file'])
# the grants
total = 0
for g in G:
    a = json.loads((P / 'data' / ('ap_' + g['number'] + '.json')).read_text()); c = json.loads((P / 'data' / ('ap_' + g['number'] + '_changes.json')).read_text())['results']
    ok(a['fain'] == g['number'] and a['date_signed'] == g['signed'] and a['total_obligation'] == float(g['dollars']) == sum(x['federal_action_obligation'] for x in c) and a['description'] == g['words'] and a['recipient']['recipient_name'] == 'THE ASSOCIATED PRESS' and a['awarding_agency']['office_agency_name'] == g['embassy'], 'the grant ' + g['number'])
    ok('| {} | [{}](https://www.usaspending.gov/award/{}) | {} | {} | "{}" |'.format(day(g['signed']), g['number'], a['generated_unique_award_id'], g['embassy'].split()[-1].title(), usd(float(g['dollars'])), g['words']) in R, 'the row of ' + g['number'])
    total += float(g['dollars'])
ok(len(G) == 4 and '| {} | together |'.format(usd(total)) in R and usd(total) in L, 'the sum of the grants')
paid = {g['number']: json.loads((P / 'data' / ('ap_' + g['number'] + '.json')).read_text())['total_outlay'] for g in G}
ok([paid[g['number']] for g in G] == [None, 30000.0, 19750.0, None], 'the payments')
# the newsrooms, 4 of 9 and the other five
five = re.findall(r'(?m)^\| ([^|]+) \| "([^"]+)" \|$', R); ok(len(five) == 5 and 'only 4.' in T and '9 media outlets' in T and 4 + len(five) == 9 and '4 of 9 newsrooms' in R.splitlines()[0], 'the nine newsrooms')
# the days
ok((date(2020, 10, 1) - date(2020, 9, 27)).days == 4 and next(x for x in R.splitlines()[1:] if x and not x.startswith('![')).startswith('Four days before'), 'the four days')
ok([x for x in re.findall(r'(?m)^\| ((?:' + '|'.join(M) + r') \d{1,2}, \d{4}) \| [^\[|]*\|', R)] == [day(x) for x in ('2019-04-02', '2020-09-27', '2020-10-01', '2020-11-11', '2020-12-15', '2022-06-16')], 'the order of the days')
known = {day(g['signed']) for g in G} | {day(x) for x in ('2020-09-27', '2020-10-01', '2020-11-11', '2020-12-15', '2022-06-16', '2020-05-12', '2021-02-17', '2022-08-17', '2026-12-03')}
for x in re.findall(r'(?:' + '|'.join(M) + r') \d{1,2}, \d{4}', R + L): ok(x in known, 'a day that no record has: ' + x)
sums = {usd(float(g['dollars'])) for g in G} | {usd(total), '$6,000', '$8.67', '$5', '$30,000'}
for x in re.findall(r'\$\d[\d,]*(?:\.\d+)?', R + L): ok(x in sums, 'a sum that no record has: ' + x)
# the quotations
for q in Q:
    ok(flat(q['words']) in T, 'the quotation {} on the page'.format(q['id']))
    if q['file'].startswith('data/'):
        x = (P / q['file']).read_text(encoding='utf-8'); x = json.loads(x)['description'] if q['file'].endswith('.json') else html.unescape(re.sub(r'<[^>]+>', '', x)); ok(flat(q['words']) in flat(x), 'the quotation {} in {}'.format(q['id'], q['file']))
allq = ' '.join(flat(q['words']) for q in Q).lower()
for l in (R + L).splitlines():
    if l.startswith('> '): ok(flat(l[2:]) in {flat(q['words']) for q in Q}, 'a block quotation that no table has: ' + l[:60])
    for w in re.findall(r'"([^"]*)"', l):
        if w not in ('valued at', 'read on the picture'): ok(flat(w).lower() in allq, 'words in quotation marks that no table has: ' + w[:60])
# the pictures and the printed numbers
nums = {(a, b): c for a, b, c in re.findall(r'(?m)^\| (State\d_Part_\d+), (\d+) \| (STATE-[\d-]+) \|', R)}
pics = {tuple(p.stem.rsplit('_page_', 1)) for p in (P / 'pages').iterdir()}; ok(set(nums) == pics and len(pics) == 14, 'one picture and one printed number a page')
need = {(re.match(r'State\d_Part_\d+', q['file']).group(), q['page']) for q in Q if q['file'].startswith('State')}; ok(need <= pics, 'a picture for every quoted page')
for x in re.findall(r'\]\(((?:pages|data|tables)/[^)]*|LIMITS\.md|sources\.tsv)\)', R): ok((P / x).exists(), 'the link ' + x)
n = 0
if '--data' in sys.argv:
    F = Path(sys.argv[sys.argv.index('--data') + 1]); by = {s['address'].rsplit('/', 1)[1]: s['sha256'] for s in S if 'paul.senate' in s['address']}
    for f, h in by.items():
        d = hashlib.sha256()
        with open(F / f, 'rb') as o:
            for b in iter(lambda: o.read(1 << 20), b''): d.update(b)
        ok(d.hexdigest() == h, 'the hash of ' + f)
    page = lambda f, p: subprocess.run(['pdftotext', '-layout', '-f', p, '-l', p, str(F / f), '-'], capture_output=True, text=True, check=True).stdout
    squeeze = lambda t: re.sub(r'[\s-]+', '', flat(t))
    for (a, b), c in nums.items(): ok(c in page(next(f for f in by if f.startswith(a)), b), 'the printed number of {}, {}'.format(a, b))
    for q in Q:
        if q['file'] in by and 'read on the picture' not in q['where_used']: ok(squeeze(q['words']) in squeeze(page(q['file'], q['page'])), 'the quotation {} on its page'.format(q['id'])); n += 1
print('{} quotations, {} grants, {} pictures, {} looked up in the State files'.format(len(Q), len(G), len(pics), n)); print('count: PASS')
