"""Check the tables, the page, the card and all pixels. --papers FOLDER finds every quotation on its page of the saved document again."""
import argparse
import csv
import hashlib
import re
import sys
from pathlib import Path
from PIL import Image, ImageChops

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import draw_card
ROOT = Path(__file__).resolve().parent.parent


def need(ok, what):
    if not ok:
        raise ValueError(what)


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def flat(t):
    return re.sub(r'[^a-z0-9$%]', '', t.lower())


def quoted(t):
    return re.findall(r'"([^"]+)"', re.sub(r'\]\([^)]*\)', ']', t))


def check(args):
    S, J, M, N = [draw_card.table(n) for n in ('the_sentences', 'the_eleven_judges', 'the_three_winners', 'the_ten_and_the_ten')]
    page, limits, alt = [(ROOT/n).read_text(encoding='utf-8') for n in ('README.md', 'LIMITS.md', 'ALT.txt')]
    q = {r['key']: r['its words'] for r in S}
    need((len(S), len(J), len(M), len(N)) == (39, 11, 3, 20), 'a row is missing')
    six = [r for r in J if r['counted among the six'] == 'yes']
    need(len(six) == 6 and six[0]['chair'] == 'chair' and all(re.search('State|Embassy|Global Engagement Center', r['office as printed in the packet']) for r in six), 'the six')
    need(not any(re.search('Department of State|U.S. Embassy|Global Engagement Center', r['office as printed in the packet']) for r in J if r not in six), 'the five')
    money = [int(r['awarded, dollars']) for r in M]
    need(money == [100000, 100000, 50000] and sum(money) == 250000 and '250,000' in q['split'], 'the money')
    hi = [r['site'] for r in N if r['group in the report'].startswith('highest')]
    lo = [r['site'] for r in N if r['group in the report'].startswith('lowest')]
    need(len(hi) == len(lo) == 10 and all(x in q['ten'] for x in hi) and all(x in q['tenlow'] for x in lo), 'the ten and the ten')
    need(page.startswith('# Six of eleven who picked a news rater had State Department titles\n'), 'headline')
    body = page.split('](CARD.png)', 1)[1]
    need(all(f"| {i+1} | {r['office as printed in the packet']}{', **chair**' if r['chair'] else ''} | {r['counted among the six']} |" in body for i, r in enumerate(J)), 'a judge on the page')
    need(all(f"| {r['winner']} | ${int(r['awarded, dollars']):,} |" in body for r in M) and '| Together | $250,000 |' in body and 'won **$100,000**' in body, 'a sum on the page')
    need(all(f'| {a} | {b} |' in body for a, b in zip(hi, lo)), 'a site on the page')
    need(all(flat(q[k]) in flat(body) for k in q if k not in ('sponsor', 'sites69', 'riskiest', 'blacklist', 'ten', 'tenlow', 'public')), 'a passage is wrong below the picture')
    need(all(q[k] in alt for k in ('aim', 'no2017', 'hundred')) and all(x in alt for x in hi) and all(x in alt for x in ('$250,000', 'InVid/WeVerify, a tool for fact-checkers, $100,000', 'rates news sites, $100,000', 'two others $50,000', 'Six of eleven', 'independent consultant')), 'the description')
    known = flat(' '.join(q.values()))
    for n, text in (('README.md', page), ('LIMITS.md', limits), ('ALT.txt', alt)):
        for x in quoted(text):
            need(flat(x) in known, n+' quotes what is in no table: '+x[:60])
    with (ROOT/'sources.tsv').open(encoding='utf-8', newline='') as f:
        for r in csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE):
            if r['address'].startswith('tables/'):
                need(digest(ROOT/r['address']) == r['sha256'], r['file'])
            elif args.papers:
                need(digest(args.papers/r['file']) == r['sha256'], r['file'])
    if args.papers:
        text = lambda n: (args.papers/n).read_text(encoding='utf-8', errors='replace').split('\f')
        for r in S:
            need(flat(r['its words']) in flat(text(r['saved file'])[int(r['page of the saved file'])-1]), f"{r['saved file']}: {r['its words'][:60]}")
        panel = text('packet_judges.txt')[0]
        need(panel.count('\u25cb') == 10 and 'Chair:' in panel, 'ten members and a chair in the packet')
        offices = flat(panel)
        for r in J[1:]:
            need(flat(r['office as printed in the packet']) in offices, 'an office in the packet')
        need('directortechnologyengagementteamglobalengagement' in offices, 'the chair in the packet')
        for p in ('award_report.txt', 'award_report_2.txt'):
            one = flat(text(p)[0]).replace('subaward', '')
            need(all(x in one for x in ('weverify$100000', 'globaldisinformationindex$100000', 'casmtechnology$50000')), 'the three sums in '+p)
        whole = flat(' '.join(text('letter.txt')))
        need('panelofexperts' in whole and not any(x in whole for x in ('judge', 'chair', 'eleven', 'finaldetermination', 'mostlyenglish', 'northamerica')), 'what the letter says of the panel')
        for n in ('contest_page.txt', 'contest_page_2021.txt'):
            web = text(n)[0]
            web = web[web.index('Judges Patricia'):web.index('Collaborating organizations')]
            need(all(flat(web).count(flat(r['office as printed on the web page of the contest'])) == 1 for r in J), 'the judges on '+n)
            # what is left are the word Judges and eleven names
            need(len(flat(web))-sum(len(flat(r['office as printed on the web page of the contest'])) for r in J) == 142, 'the titles on '+n)
        need(len(text('letter.txt')) == 3 and 'atlanticcouncil' not in whole and 'webpage' not in whole, 'the letter has two pages and names no web page')
        need('26outof69' in flat(text('us_report.txt')[4]), 'the 69 sites')
        print(len(S), 'quotations found in their documents, the judges in the packet and on two copies of the web page, the sums and the letter again.')
    for link in re.findall(r'\]\((?!https?:)([^)#]+)[^)]*\)', page+limits):
        need((ROOT/link).is_file(), 'local link '+link)
    for n, im in draw_card.pictures():
        with Image.open(ROOT/n) as saved:
            need(saved.size == im.size and ImageChops.difference(saved.convert('RGB'), im).getbbox() is None, 'Image differs: '+n)
    for line in (ROOT/'MANIFEST.sha256').read_text().splitlines():
        a, n = line.split('  ', 1)
        need(digest(ROOT/n) == a, n)
    print('Card, previews and manifest match.')
    print('count: PASS')


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--check', action='store_true')
    p.add_argument('--papers', type=Path)
    try:
        check(p.parse_args())
    except (ValueError, KeyError) as exc:
        sys.exit('count: FAIL — '+str(exc))
