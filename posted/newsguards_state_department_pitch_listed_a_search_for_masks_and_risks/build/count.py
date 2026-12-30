"""Check the tables, the page, the card and all pixels. --papers FOLDER looks up every quotation in its saved document and counts the slide twice."""
import argparse
import csv
import hashlib
import html
import re
import sys
from pathlib import Path
from PIL import Image, ImageChops

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import draw_card
ROOT = Path(__file__).resolve().parent.parent
TITLE = 'NewsGuard\'s State Department pitch listed a search for "Masks" AND "Risks"'
PJ = 'both words in the PJ Media article as saved'
GAS = re.compile('carbon|dioxide|co2|c02|oxygen|hypercapnia|hypoxia', re.I)
GROUPS = {'carbon dioxide or oxygen': 7, 'a doctor': 1, 'an everyday word': 1}


def need(ok, what):
    if not ok:
        raise ValueError(what)


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def flat(t):
    return re.sub(r'[^a-z0-9$%]', '', html.unescape(t).lower())


def bullets(im, x0, x1, top, bottom):
    """second way of counting: the separate dark marks in the narrow column where the slide has its bullets"""
    g = im.crop((x0, top, x1, bottom)).convert('L')
    dark = [min(g.crop((0, y, g.width, y+1)).tobytes()) < 130 for y in range(g.height)]
    return sum(b and not a for a, b in zip([False]+dark, dark))


def check(args):
    W, S, X, H = (draw_card.table(n) for n in ('the_words', 'the_nine_searches', 'the_nineteen_examples', 'the_seven_hashtags'))
    page, limits, alt = [(ROOT/n).read_text(encoding='utf-8') for n in ('README.md', 'LIMITS.md', 'ALT.txt')]
    need((len(W), len(S), len(X), len(H)) == (28, 9, 19, 7), 'a row is missing')
    need({g: sum(r['group'] == g for r in S) for g in GROUPS} == GROUPS, 'the groups of the searches')
    need([r['number'] for r in S if r['second word'] == 'Risks'] == ['5'], 'the place of the search')
    need([r['number'] for r in X if r['website'] == 'pjmedia.com'] == ['8'], 'the place of the article')
    need(page.startswith('# '+TITLE+'\n') and alt.startswith('Title: '+TITLE+'.') and len(alt) <= 1000, 'headline or ALT')
    for r in S:
        need(r['search as printed'] == f"“{r['first word']}” AND “{r['second word']}”", 'a search: '+r['number'])
        need(f"| {r['number']} | {r['search as printed']} | {r['what the second word is']} | {r[PJ]} |" in page, 'a search on the page: '+r['number'])
    need(sum(r[PJ] == 'yes' for r in S) == 7 and page.count('fit 7 of the nine searches') == 2 and 'fit seven of the nine searches' in limits, 'the searches that fit the article')
    for r in H:
        need(f"| {r['number']} | {r['hashtag as printed']} |" in page, 'a hashtag on the page: '+r['number'])
        need(r['names carbon dioxide or oxygen'] == ('yes' if GAS.search(r['hashtag as printed']) else 'no') == 'no', 'a hashtag: '+r['number'])
    need(sum(bool(GAS.search(r['second word'])) for r in S) == 7, 'the pattern for carbon dioxide and oxygen')  # control: it must find the seven
    for r in X:
        need(f"| {r['number']} | {r['website']} |" in page.replace('**', ''), 'an example on the page: '+r['number'])
    for r in W:
        need(r['the words'] in page, 'a passage is wrong on the page: '+r['key'])
    said = [flat(r['the words']) for r in W]+[flat(r['search as printed']) for r in S]+[flat(x) for x in ('Examples of Content', 'MISINFORMATION FINGERPRINTS', 'Masks', 'Risks', 'They', 'Reliable Sources')]
    for name, words in (('the page', page), ('the limits', limits), ('the description', alt)):
        for quoted in re.findall(r'"([^"]+)"', words):
            need(any(flat(quoted) in w for w in said), name+' quotes what is in no table: '+quoted[:60])
    for words in ('Nine searches: 7 on', '1 on a doctor', 'Seven hashtags', 'none names carbon dioxide or oxygen', 'One of 19 examples', 'No document shows an official running', 'whether two words alone make a match', 'it is unlikely'):
        need(words in alt, 'a count in the description: '+words)
    for words in ('No document here shows an official using it', "The slides don't give it", 'The correction has no date', 'Neither award record names the article', 'It makes no medical finding', '57 out of 100', 'May 20, 2020'):
        need(words in limits, 'missing in the limits: '+words)
    with (ROOT/'sources.tsv').open(encoding='utf-8', newline='') as f:
        for r in csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE):
            if r['address'].startswith('tables/'):
                need(digest(ROOT/r['address']) == r['sha256'], r['file'])
            elif args.papers:
                need(digest(args.papers/r['file']) == r['sha256'], r['file'])
    if args.papers:
        text = {n: (args.papers/n).read_text(encoding='utf-8-sig', errors='replace') for n in {r['saved file'] for r in W}}
        for r in W:
            need(flat(r['the words']) in flat(text[r['saved file']]), r['saved file']+': '+r['the words'][:60])
        slide = text['315_379.txt']
        a = [x for x in re.findall(r'“[^”]+” AND “[^”]+”', slide)]
        need(a == [r['search as printed'] for r in S], 'the searches in the words of the slide')
        part = slide.split('Examples of Content', 1)[1].split('Reliable Sources', 1)[0]
        hosts = re.findall(r'https://(?:www\.)?([^/\s]+)', part)
        need(len(hosts) == 19 and len(set(hosts)) == 18, 'the addresses in the words of the slide')
        need(all(r['website'] in (h, "a doctor's website") for r, h in zip(X, hosts)), 'the websites')
        tags = [x.replace('demie', 'demic') for x in re.findall(r'#\w+', slide)]  # the machine transcription misreads two; the picture says Scamdemic
        need(tags == [r['hashtag as printed'] for r in H], 'the hashtags in the words of the slide')
        art = text['pj.txt'].split('Original article:', 1)[1]
        art = re.split('Editor.s Note', art, maxsplit=1)[0].lower()
        need([r[PJ] for r in S] == ['yes' if all(r[k].lower() in art for k in ('first word', 'second word')) else 'no' for r in S] and 'pineapple' not in art, 'the words of the article')
        need('"dateModified":"2020-05-20T' in (args.papers/'pj.html').read_text(errors='replace'), 'the last change of the article')
        need('57 / 100' in text['315_369.txt'] and 'americanindependent.com' in text['315_369.txt'], 'the score of the liberal website')
        need(len(re.findall('https://', slide.split('Reliable Sources', 1)[1].split('Subject Tags', 1)[0])) == 5, 'the reliable sources')
        with Image.open(args.papers/'315_379.png') as im:
            seen = [bullets(im, *box) for box in ((1128, 1135, 762, 926), (985, 991, 220, 585), (985, 991, 742, 771), (985, 991, 800, 900), (1418, 1424, 762, 926))]
        need(seen == [9, 19, 2, 0, 7], f'the marks in the picture of the slide: {seen}')  # the third and fourth are controls
        award = (args.papers/'award.json').read_text()
        need('"total_obligation":749387.0' in award and '"date_signed":"2021-09-07"' in award and 'pjmedia' not in award.lower() and '$749,387' in page, 'the award')
        need(flat('PJ Media score') not in flat(''.join(text[n] for n in text if n.startswith('315_'))), 'control')
        print(len(W), 'quotations found; 9 searches, 7 hashtags and 19 addresses counted in the words and in the picture.')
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
    except (ValueError, KeyError, OSError) as exc:
        sys.exit('count: FAIL — '+str(exc))
