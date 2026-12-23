"""python3 -IB build/count.py --check   checks this page and its tables against the saved records in data/. No network, nothing else needed."""
import csv, hashlib, html, json, re
from datetime import date
from decimal import Decimal as D
from pathlib import Path
P = Path(__file__).resolve().parents[1]
rd = lambda n: list(csv.DictReader(open(P / n, encoding='utf-8'), delimiter='\t', quoting=csv.QUOTE_NONE))
J = lambda n: json.loads((P / 'data' / n).read_text(encoding='utf-8'), parse_float=D)
R, L = (P / 'README.md').read_text(encoding='utf-8'), (P / 'LIMITS.md').read_text(encoding='utf-8')
S, Q, C, A, U = rd('sources.tsv'), rd('tables/quotations.tsv'), rd('tables/order_changes.tsv'), rd('tables/accounts.tsv'), rd('tables/subcontracts.tsv')
def ok(c, w):
    if not c: raise SystemExit('count: FAIL ' + w)
M = 'January February March April May June July August September October November December'.split()
day = lambda s: '{} {}, {}'.format(M[int(s[5:7]) - 1], int(s[8:]), s[:4])
usd = lambda x: ('-' if x < 0 else '') + '${:,.2f}'.format(abs(x))
flat = lambda t: re.sub(r'\s+', ' ', t).strip()
# the saved files are the ones of sources.tsv, and none is missing there
have = {p.relative_to(P).as_posix() for p in (P / 'data').iterdir()}
ok({s['file'] for s in S if s['file'].startswith('data/')} == have, 'the list of the files')
for s in S:
    ok(re.fullmatch('[0-9a-f]{64}', s['sha256']) and s['address'].startswith('https://'), 'source ' + s['source_id'])
    if s['file'] in have: ok(hashlib.sha256((P / s['file']).read_bytes()).hexdigest() == s['sha256'], 'the hash of ' + s['file'])
    if s['source_id'] not in ('S05', 'S06', 'S08'): ok('](' + s['address'] + ')' in R + L, 'the address of ' + s['source_id'])
# the order, entry by entry
o, T = J('order.json'), J('order_changes.json')
ok(len(T) == len(C) == 8 and sorted((t['action_date'], t['modification_number'], t['description'], t['federal_action_obligation']) for t in T) == sorted((c['date'], c['entry'], c['words'], D(c['dollars'])) for c in C), 'the entries')
for c in C: ok('| {} | {} | "{}" | {} |'.format(day(c['date']), c['entry'], c['words'], usd(D(c['dollars']))) in R, 'the row of entry ' + c['entry'])
total = sum(D(c['dollars']) for c in C)
ok(total == o['total_obligation'] == D('3080160.99') and '| Together | {} |'.format(usd(total)) in R and usd(total) in L, 'the sum of the order')
ok(o['piid'] == '19AQMM23F1227' and o['date_signed'] == '2023-07-24' and o['parent_award']['piid'] == '19AQMM23D0059' and o['period_of_performance']['start_date'] == '2023-07-19' and o['period_of_performance']['end_date'] == '2025-07-18', 'the order')
ok(o['recipient']['recipient_name'] == 'CP MARINE, LLC' and o['recipient']['parent_recipient_name'] == 'GOLDBELT, INCORPORATED' and o['recipient']['location']['city_name'] == 'JUNEAU' and o['recipient']['location']['address_line1'] == '76 EGAN DRIVE', 'the company')
ok(o['place_of_performance']['city_name'] == 'WASHINGTON' and o['funding_agency']['office_agency_name'].startswith('BUREAU OF EUROPEAN AND EURASIAN AFF'), 'the place and the office')
# the accounts, and the $540
F = J('order_accounts.json')
ok(sorted((str(f['reporting_fiscal_year']), f['federal_account'], f['transaction_obligated_amount']) for f in F) == sorted((a['fiscal_year'], a['account_number'], D(a['dollars'])) for a in A) and len(A) == 3, 'the accounts')
ok(all(f['gross_outlay_amount'] is None for f in F) and all(a['paid_out_as_the_site_has_it'] == 'empty' for a in A) and o['total_account_outlay'] == 0, 'the empty field')
for a in A: ok('| {} | {} | {} |'.format(a['fiscal_year'], a['account'].split(', State')[0].split(', Funds')[0], usd(D(a['dollars']))) in R, 'the row of the account ' + a['dollars'])
y23 = sum(D(a['dollars']) for a in A if a['fiscal_year'] == '2023'); signed = D(C[0]['dollars'])
ok({a['month_of_the_fiscal_year'] for a in A if a['fiscal_year'] == '2023'} == {'11'} and 'accounts, August 2023' in R, 'the month')
ok(signed - y23 == D('540.00') == -D(C[-1]['dollars']) and '$1,600,**71**4.44' in R and '$1,600,**17**4.44' in R and usd(signed) == '$1,600,714.44' and usd(y23) == '$1,600,174.44' and y23 + D('1479986.55') == total, 'the $540')
aid = sum(D(a['dollars']) for a in A if a['account_number'] == '072-0306')
ok('{}, which is {:.1f} percent of the order'.format(usd(aid), aid / total * 100) in R, 'the foreign aid')
# the subcontracts
X = J('order_subcontracts.json')['results']
ok(sorted((x['Sub-Award ID'], x['Sub-Awardee Name'], x['Sub-Award Date'], x['Sub-Award Amount'], x['Sub-Award Description']) for x in X) == sorted((u['number'], u['company'], u['date'], D(u['dollars']), u['words']) for u in U) and len(U) == 2, 'the subcontracts')
ok(len({u['words'] for u in U}) == 1 and {u['date'] for u in U} == {'2023-07-19'} and {u['city'] for u in U} == {'LONDON', 'YORKTOWN'}, 'the same words, day and places')
for u in U: ok(usd(D(u['dollars'])) in R, 'the subcontract ' + u['number'])
ok(all(usd(sum(D(u['dollars']) for u in U)) in t for t in (R, L)), 'the two together')
for n in ('cp_marine.json', 'peregrine.json'): ok('GOLDBELT, INCORPORATED' in {p['parent_name'] for p in J(n)['parents']}, 'the parent in ' + n)
ok(J('zinc.json')['location']['city_name'] == 'LONDON', 'Zinc in London')
# the contract above
i, k = J('contract_above.json'), J('contract_above_orders.json'); f = i['latest_transaction_contract_data']
ok(i['date_signed'] == '2023-03-15' and i['base_and_all_options'] == 18600000 and '$18,600,000' in R and f['number_of_offers_received'] == '1' and f['type_set_aside_description'] == '8(A) SOLE SOURCE', 'the contract above')
ok(k['child_award_count'] == 8 and usd(k['child_award_total_obligation']) in L and usd(k['child_award_total_outlay']) in L and 'all eight orders' in L, 'the eight orders')
ok('$4,500,000' in (P / 'data/cfr_13_124_506.xml').read_text() and 'more than $4,500,000' in R, 'the threshold')
# the order of 2018, and the later ones
b = J('order_2018.json'); bs = J('order_2018_subcontracts.json')
ok(b['date_signed'] == '2018-09-25' and b['period_of_performance']['end_date'] == '2023-05-26' and b['recipient']['recipient_name'].startswith('PEREGRINE') and [x['recipient_name'] for x in bs] == ['ZINC NETWORK LIMITED'], 'the order of 2018')
ok({x['modification_number'] for x in J('order_2018_changes.json')} == {'0', 'P00011', 'PDOB25'} and b['total_outlay'] > b['total_obligation'] and 4 < bs[0]['amount'] / b['total_obligation'] < D('4.5'), 'the gaps in the record of 2018')
ok({x['federal_account'] for x in J('order_2018_accounts.json')} == {'072-0306'}, 'the same account')
for n, d, x, w in (('order_2025_san_salvador.json', '2025-09-12', 'San Salvador', 'EL SALVADOR'), ('order_2026_islamabad.json', '2026-09-30', 'Islamabad', 'PAKISTAN')):
    j = J(n); ok(j['date_signed'] == d and day(d) in L and usd(j['total_obligation']) in L and x in L and j['awarding_agency']['office_agency_name'] == 'U.S. EMBASSY ' + x.upper() and j['place_of_performance']['country_name'] == w, 'the order in ' + n)
# the order of 2021 and the subcontracts of 2026
b1, c1, z = J('order_2021.json'), J('order_2026_caci.json'), [x for x in J('zinc_subcontracts.json')['results'] if x['Prime Award ID'] == '47QFCA26F0030']
ok(b1['date_signed'] == '2021-05-27' and [x['recipient_name'] for x in J('order_2021_subcontracts.json')] == ['ZINC NETWORK LIMITED'] and [x['action_date'] for x in J('order_2021_changes.json') if x['description'] == 'STOP WORK ORDER'] == ['2025-02-10'], 'the order of 2021')
ok(len(z) == 2 and {x['Sub-Awardee Name'] for x in z} == {'ZINC NETWORK LIMITED'} and all(day(x['Sub-Award Date']) in L and usd(x['Sub-Award Amount']) in L for x in z) and c1['recipient']['recipient_name'].startswith('CACI') and 'USCENTCOM' in c1['funding_agency']['office_agency_name'], 'the subcontracts of 2026')
# the days
ok((date(2023, 7, 19) - date(2023, 5, 26)).days == 54 and '54 days later' in R and (date(2025, 2, 10) - date(2025, 1, 20)).days == 21 and '21 days after President Trump took office' in R and (date(2023, 7, 24) - date(2023, 7, 19)).days == 5, 'the days')
# the quotations
n = 0
for q in Q:
    t, w = R + L, q['words']; ok(flat(w) in flat(t), 'the quotation {} on the page'.format(q['id']))
    if q['file'].startswith('data/'):
        x = (P / q['file']).read_text(encoding='utf-8')
        x = json.dumps(json.loads(x), ensure_ascii=False) if q['file'].endswith('.json') else html.unescape(re.sub(r'<[^>]+>', ' ', x))
        ok(flat(w) in flat(x), 'the quotation {} in {}'.format(q['id'], q['file'])); n += 1
    else: ok('read on the picture' in q['where_used'] or 'read at the address' in q['where_used'], 'the mark of ' + q['id'])
known = flat(' '.join(q['words'] for q in Q))
for w in [w for l in (re.sub(r'!\[.*?\]\([^)]*\)', '', R) + L).splitlines() for w in re.findall(r'"([^"]*)"', l)]:
    if len(w) > 5 and w not in ('authentic', 'Sub-Awards', 'Federal Account Funding', 'Kyiv Public Affairs - Influencer Staff', 'Alaskan Native Corporation Owned Firm') and not re.match(r'25 to 40', w): ok(flat(w).rstrip('.').lower() in known.lower(), 'words in quotation marks that are in no table: ' + w[:60])
# every sum and every day on the page is one that a record has
sums = {usd(x) for x in [D(c['dollars']) for c in C] + [D(a['dollars']) for a in A] + [D(u['dollars']) for u in U] + [total, aid, y23, signed - y23, sum(D(u['dollars']) for u in U), k['child_award_total_obligation'], k['child_award_total_outlay'], J('order_2025_san_salvador.json')['total_obligation'], J('order_2026_islamabad.json')['total_obligation']] + [x['Sub-Award Amount'] for x in z]} | {'$18,600,000', '$4,500,000', '$1.23', '$3.1', '$540'}
for x in re.findall(r'\$\d[\d,]*(?:\.\d+)?', (R + L).replace('**', '')): ok(x in sums, 'a sum that no record has: ' + x)
days = {day(c['date']) for c in C} | {day(x) for x in ('2023-07-19', '2025-07-18', '2023-03-15', '2018-09-25', '2023-05-26', '2025-09-12', '2026-09-30', '2021-05-27') + tuple(x['Sub-Award Date'] for x in z)} | {'September 30, 2018', 'March 3, 2025', 'January 2, 2023', 'December 3, 2026', 'December 22, 2026', 'January 20, 2025', 'July 16, 2025'}
for x in re.findall(r'(?:' + '|'.join(M) + r') \d{1,2}, \d{4}', R + L): ok(x in days, 'a day that no record has: ' + x)
# the pictures and the links
for x in re.findall(r'\]\(((?:pages|data|tables)/[^)]*|LIMITS\.md|sources\.tsv)\)', R): ok((P / x).exists(), 'the link ' + x)
pics = {p.name for p in (P / 'pages').iterdir()}; ok(pics == {x for x in re.findall(r'\(pages/([^)]+)\)', R)} and len(pics) == 8, 'the pictures')
print('{} entries, {} accounts, {} subcontracts, {} quotations looked up in their files, {} read at their place'.format(len(C), len(A), len(U), n, len(Q) - n))
print('count: PASS')
