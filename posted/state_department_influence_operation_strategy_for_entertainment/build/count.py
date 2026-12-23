"""python3 -IB build/count.py --check [--data FOLDER]   checks this page against its tables, and with the three State PDFs and the
printed hearing in FOLDER also the files by their hash, the quotations that have a text layer, the questions and the printed numbers."""
import csv, hashlib, re, subprocess, sys
from datetime import date
from pathlib import Path
P = Path(__file__).resolve().parents[1]
rd = lambda n: list(csv.DictReader(open(P / n, encoding='utf-8'), delimiter='\t', quoting=csv.QUOTE_NONE))
Q, G, S, N = rd('tables/quotations.tsv'), rd('tables/questions_with_an_answer.tsv'), rd('sources.tsv'), rd('tables/pages.tsv')
R, L = (P / 'README.md').read_text(encoding='utf-8'), (P / 'LIMITS.md').read_text(encoding='utf-8')
PIC = 'read on the picture'
def ok(c, w):
    if not c: raise SystemExit('count: FAIL ' + w)
def flat(t):
    for a, b in (('\u2019', "'"), ('\u2018', "'"), ('\u201c', '"'), ('\u201d', '"')): t = t.replace(a, b)
    return re.sub(r'[\s-]+', '', t)
src = {s['source_id']: s for s in S}; by = {q['id']: q for q in Q}
ok(len(src) == len(S) == 4 and len(by) == len(Q) == 22, 'the ids')
for s in S: ok(re.fullmatch('[0-9a-f]{64}', s['sha256']) and '](' + s['address'] + ')' in R, 'source ' + s['source_id'])
for q in Q: ok(src[q['source_id']]['address'].endswith('/' + q['file']), 'the file of ' + q['id'])
# the questions
ok([int(g['number']) for g in G] == list(range(1, 14)) and '13 questions, each with an answer' in R and 'the 13 questions' in R, 'the 13 questions')
for g in G: ok('| {0} | [{1}](pages/State3_Part_17_page_{1}.png) | {2} |'.format(g['number'], g['page'], g['question']) in R, 'question ' + g['number'])
ok(not any(re.search('Roth|influence op|Information Access|IAF', g['question']) for g in G), 'no question on Roth or on the fund')
ok((date(2023, 3, 2) - date(2023, 2, 8)).days == 22 and 'March 2, 2023, 22 days after the hearing' in R, 'the days')
# every quotation stands on the page, and the page has none that the table has not
ok(by['Q11']['words'] == by['Q12']['words'], 'completed, twice')
body = '\n'.join(l for l in R.splitlines() if not l.startswith('!['))
for q in Q:
    w = q['words']; ok(re.search('(?m)^> (.* )?' + re.escape(w) + '( .*)?$', body) or '"' + w + '"' in body, q['id'] + ' is not on the page')
rest = body
for w in sorted([q['words'] for q in Q] + [g['question'] for g in G], key=len, reverse=True): rest = rest.replace('"' + w + '"', '').replace(w, '')
ok(not [l for l in rest.splitlines() if l.startswith('>') and l.strip('> ')], 'a line in a quotation that the table has not')
# every block quotation is made of whole quotations of the table, one by one
words = sorted([q['words'] for q in Q], key=len, reverse=True)
for l in R.splitlines():
    if l.startswith('> '):
        x = l[2:]
        for w in words: x = x.replace(w, '')
        ok(not x.strip(), 'a block quotation that the table has not: ' + l[:70])
# every day on the page is a known one, and the countries are as many as the agreement names
DAYS = {'March 25, 2020', 'April 15, 2021', 'December 12, 2022', 'February 8, 2023', 'March 2, 2023', 'December 3, 2026', 'August 10, 2018', 'September 30, 2018'}
MON = '(?:January|February|March|April|May|June|July|August|September|October|November|December)'
seen = set(re.findall(MON + r' \d{1,2}, \d{4}', R + L)); ok(seen == DAYS, 'a day that is not known, or one that is missing: ' + str(sorted(seen ^ DAYS)))
ok(not re.search(MON + r' \d{1,2}(?!\d|, \d{4})', R + L), 'a day without its year')
ok(re.findall(r'(?m)^\| (' + MON + r' \d{1,2}, \d{4}) \|', R) == ['March 25, 2020', 'April 15, 2021', 'December 12, 2022', 'February 8, 2023', 'March 2, 2023'], 'the order of the days')
land = re.split(', | and ', re.search(r'programs in (.+?)\.$', by['Q03']['words']).group(1)); num = dict(zip('one two three four five six seven eight nine ten'.split(), range(1, 11)))
ok(len(land) == 6 and all(num[x] == len(land) for x in re.findall(r'(?i)\b(one|two|three|four|five|six|seven|eight|nine|ten)(?: Arab)? countries', R + L)), 'the number of countries')
extra = {'influence operation strategy': 'Q01', 'offensive influence operations': 'Q21', 'Impact/Discussion': None, 'R/GEC Voluntary Press Guidance': None, PIC: None}
for w in re.findall(r'"([^"\n]+)"', rest): ok(w in extra and (extra[w] is None or w in by[extra[w]]['words']), 'a quotation that the table has not: ' + w[:60])
lim = {'influence operation': 'Q01', 'Gain the ability': 'Q01', 'the U.S. Government': 'Q04', 'foreign non-state': 'Q14', 'some would consider': 'Q21', 'referred': 'Q18', 'influence and control information': None}
for w in re.findall(r'"([^"\n]+)"', L): ok(w in lim and (lim[w] is None or w in by[lim[w]]['words']), 'a quotation in the limits: ' + w[:60])
# the pictures and the printed numbers
pics = {(p.name[:14], p.stem.rsplit('_', 1)[1]) for p in (P / 'pages').glob('*.png')}
nums = {(f, pg): no for f, pg, no in re.findall(r'^\| (State\d_Part_\d+), (\d+) \| (STATE-[0-9-]+) \|', R, re.M)}
ok(nums == {(n['file'], n['page']): n['printed_number'] for n in N}, 'the printed numbers of the table')
need = {(q['file'][:14], q['page']) for q in Q if q['source_id'] != 'S4'} | {('State3_Part_17', g['page']) for g in G} | {('State3_Part_17', '121'), ('State2_Part_09', '209')}
ok(pics == set(nums) == need and len(set(nums.values())) == len(nums), 'one picture and one printed number a page')
for x in re.findall(r'\]\((?!http)([^)#]+)\)', R + L): ok(x == 'CARD.png' or (P / x).exists(), 'link ' + x)
if '--data' in sys.argv:
    D = Path(sys.argv[sys.argv.index('--data') + 1]); k = 0
    text = lambda f, p: subprocess.run(['pdftotext', '-f', p, '-l', p, str(f), '-'], capture_output=True, text=True).stdout
    for s in S:
        f = D / s['address'].rsplit('/', 1)[1]
        ok(f.is_file() and hashlib.sha256(f.read_bytes()).hexdigest() == s['sha256'], 'the PDF of ' + s['source_id'])
        for q in Q:
            if q['source_id'] == s['source_id'] and PIC not in q['where_used']: ok(flat(q['words']) in flat(text(f, q['page'])), q['id'] + ' is not on page ' + q['page']); k += 1
        for (g, p), no in nums.items():
            if f.name.startswith(g): ok(no in text(f, p), 'the printed number of ' + g + ' page ' + p)
        if s['source_id'] == 'S1':
            for p in ('122', '123', '124'):
                t = flat(text(f, p)); mine = [g for g in G if g['page'] == p]
                for g in mine: ok('Q:' + flat(g['question']) in t, 'question {} is not on page {}'.format(g['number'], p))
                ok(t.count('Q:') == len(mine), 'the number of questions on page ' + p)
            ok(not any('Q:' in flat(text(f, p)) for p in ('121', '125', '127', '128', '129')), 'a question on another page')
        if s['source_id'] == 'S3': ok(flat('influence and control information') in flat(text(f, '207')) and 'Blinken' in text(f, '209'), 'the cable')
    print(k, 'quotations found on their pages, 13 questions,', len(nums), 'printed numbers, 4 PDFs with the right hash')
print(len(Q), 'quotations,', len(G), 'questions,', len(S), 'sources'); print('count: PASS')
