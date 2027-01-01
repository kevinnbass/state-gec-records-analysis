#!/usr/bin/env python3
"""The State Department contractor's reports of 2020: makes the tables from sources/ and tests every number of the post.
  python3 build/count.py           writes tables/*.tsv, then tests
  python3 build/count.py --check   writes nothing; exit 1 when a number or a table has changed
Python 3, standard library only."""
import csv, os, re, sys
from datetime import datetime, timedelta
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def tsv(n):
    with open(f'{ROOT}/{n}.tsv', encoding='utf-8') as f: return list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))
SRC = {r['key']: r for r in tsv('sources')}; REP = tsv('sources/reports'); QUO = tsv('sources/quotations'); ZOOM = tsv('sources/zoom_report_answers'); CLOCK = tsv('sources/ticket_clock')
RUSSIA = re.compile(r'\bRT\b|Russia[n]? Proxy|pro-Russian|Sputnik|Simonyan|SouthFront|Fort Russ')   # outlets, one official (RT's editor in chief), pro-Russian accounts
def words(what):
    r = [q for q in QUO if q['what'] == what]; assert len(r) == 1, what; return r[0]['exact_words']
def huff_day():
    """Ticket 599 has an hour (12:27 AM Eastern) and no day; it lies between 598 and 600, whose days the House data give in Pacific time."""
    t = lambda s: datetime.strptime(s, '%Y-%m-%d %H:%M') + timedelta(hours=3)
    a, b = t(CLOCK[0]['created']), t(CLOCK[2]['created'])
    return [d for d in (datetime(2020, 11, n, 0, 27) for n in range(1, 6)) if a < d < b]
def numbers():
    tw = [z['answer_on_the_evening_of_november_2_2020'] for z in ZOOM if z['platform'] == 'Twitter']; lim = [r for r in REP if r['words_of_the_limit']]
    return [("reports in the State Department's file", len(REP)), ('titles that name Russian outlets, a Russian official or pro-Russian accounts', sum(bool(RUSSIA.search(r['title_in_the_list_on_pdf_page_300'])) for r in REP)),
        ('reports with a sentence on a limit', len(lim)), ('of these, reports that name the Privacy Act', sum('Privacy Act' in r['words_of_the_limit'] for r in lim)),
        ('Twitter posts in the Zoom report', len(tw)), ('of these, marked Removed on the evening of November 2, 2020', tw.count('Removed')), ('minutes into Election Day when the Huff report was filed', huff_day()[0].minute)]
def tables():
    a = [['number', 'title', 'names_russia', 'pdf_page_of_the_limit', 'words_of_the_limit']] + [[r['number'], r['title_in_the_list_on_pdf_page_300'], 'yes' if RUSSIA.search(r['title_in_the_list_on_pdf_page_300']) else 'no', r['pdf_page_of_the_limit'], r['words_of_the_limit']] for r in REP]
    b = [['date', 'what', 'exact_words', 'page', 'source', 'address']] + [[q['date'], q['what'], q['exact_words'], q['page'], SRC[q['source_key']]['source'], SRC[q['source_key']]['address']] for q in QUO]
    c = [['what', 'number']] + [[w, str(n)] for w, n in numbers()]
    return {k: '\n'.join('\t'.join(r) for r in v) + '\n' for k, v in (('1_the_21_reports.tsv', a), ('2_every_quotation_and_its_page.tsv', b), ('3_numbers_of_the_post.tsv', c))}
def check():
    bad = []
    def ok(what, got, want): print('OK ' if got == want else 'BAD', what, got, '' if got == want else f'wanted {want}'); got == want or bad.append(what)
    for n, x in tables().items():
        with open(f'{ROOT}/tables/{n}', encoding='utf-8') as f: ok('table ' + n, f.read() == x, True)
    ok('numbers in order', [n for _, n in numbers()], [21, 16, 5, 4, 13, 9, 27]); ok('the Huff report has one possible day', [str(d.date()) for d in huff_day()], ['2020-11-03'])
    ok('reports with a limit', [r['number'] for r in REP if r['words_of_the_limit']], ['4', '5', '7', '19', '20']); ok('the Farage report is not one of them', REP[7]['words_of_the_limit'], ''); ok('Farage is report 8', 'Farage' in REP[7]['title_in_the_list_on_pdf_page_300'], True)
    ok('every quotation has its source', all(q['source_key'] in SRC for q in QUO), True); ok('quotations', len(QUO), 17)
    print('ALL OK' if not bad else f'{len(bad)} BAD'); return bool(bad)
if __name__ == '__main__':
    if '--check' not in sys.argv:
        for n, x in tables().items():
            with open(f'{ROOT}/tables/{n}', 'w', encoding='utf-8') as f: f.write(x)
    sys.exit(check())
